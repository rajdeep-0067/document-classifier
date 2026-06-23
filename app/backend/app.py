import os
import shutil
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, Any

from app.backend.document_parser import extract_document_text
from app.backend.classifier import DocumentClassifier, CLASSES, preprocess_text
from app.backend.dataset import DatasetManager, generate_sample_files

app = FastAPI(title="Document Classification System")

# Define directories relative to workspace root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
TEMP_DIR = os.path.join(BASE_DIR, "temp_uploads")
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")
FRONTEND_DIR = os.path.join(BASE_DIR, "app", "frontend")
MODEL_DIR = os.path.join(DATA_DIR, "model")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(SAMPLES_DIR, exist_ok=True)

# Initialize dataset manager and classifier
dataset_manager = DatasetManager(DATA_DIR)
classifier = DocumentClassifier(MODEL_DIR)

# Store training metrics in-memory
current_metrics = {}


class DatasetItem(BaseModel):
    text: str
    label: str


@app.on_event("startup")
def startup_event():
    """Initializes samples, dataset, and trains the model if needed."""
    print("Starting up Document Classifier Server...")
    
    # 1. Generate sample download files
    print("Generating sample document files for testing...")
    generate_sample_files(SAMPLES_DIR)
    
    # 2. Load dataset
    print("Loading/Creating training dataset...")
    dataset_manager.load_or_create()
    
    # 3. Load or train model
    print("Initializing classification model...")
    model_loaded = classifier.load()
    
    if not model_loaded:
        print("No pre-trained model found. Training initial model on synthetic dataset...")
        retrain_model_internal()
    else:
        # If loaded, compute metrics to have them available
        print("Pre-trained model loaded successfully. Evaluating performance...")
        evaluate_model_internal()


def retrain_model_internal():
    """Helper to train the model on the full current dataset and cache metrics."""
    global current_metrics
    examples = dataset_manager.get_all()
    texts = [ex["text"] for ex in examples]
    labels = [ex["label"] for ex in examples]
    
    metrics = classifier.train(texts, labels)
    current_metrics = metrics
    return metrics


def evaluate_model_internal():
    """Helper to evaluate the current model on the dataset and cache metrics."""
    global current_metrics
    # We will run a train/test split to compute evaluation metrics
    examples = dataset_manager.get_all()
    texts = [ex["text"] for ex in examples]
    labels = [ex["label"] for ex in examples]
    
    # If the model has already been fitted, we can evaluate on a temporary train-test split
    # Or just use the model's train logic to evaluate
    try:
        # Standard evaluate using classifier's internal method
        # To avoid retrain, we reconstruct a split and evaluate
        # If classifier is loaded, we can evaluate it directly
        from sklearn.model_selection import train_test_split
        cleaned_texts = [preprocess_text(t) for t in texts]
        X = classifier.vectorizer.transform(cleaned_texts)
        from sklearn.preprocessing import LabelEncoder
        _, X_test, _, y_test = train_test_split(
            X, labels, test_size=0.20, random_state=42, stratify=labels
        )
        current_metrics = classifier.evaluate_model(X_test, y_test)
    except Exception as e:
        print(f"Error evaluating loaded model: {str(e)}. Retraining instead...")
        retrain_model_internal()


@app.post("/api/classify")
async def classify_file(file: UploadFile = File(...)):
    """Uploads a file, extracts text, predicts class, and returns explanation."""
    if not classifier.is_trained:
        raise HTTPException(status_code=400, detail="Classifier model is not trained yet.")
        
    temp_path = os.path.join(TEMP_DIR, file.filename)
    
    try:
        # Save file to temp directory
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
            
        # Extract text from file
        try:
            extracted_text = extract_document_text(temp_path)
        except Exception as parser_err:
            raise HTTPException(status_code=422, detail=str(parser_err))
            
        # Classify text
        prediction_result = classifier.predict(extracted_text)
        
        # Limit extracted text snippet to 2000 characters for response
        snippet = extracted_text[:2000]
        if len(extracted_text) > 2000:
            snippet += "\n\n... [Truncated due to size] ..."
            
        return {
            "filename": file.filename,
            "extracted_text": snippet,
            "prediction": prediction_result["class"],
            "confidence": prediction_result["confidence"],
            "explanations": prediction_result["explanations"]
        }
        
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
    finally:
        # Ensure temp file is cleaned up
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/api/train")
def train_model():
    """API endpoint to re-train the model."""
    try:
        metrics = retrain_model_internal()
        return {
            "status": "success",
            "message": "Model re-trained successfully.",
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.get("/api/metrics")
def get_metrics():
    """Returns the cached model metrics."""
    if not current_metrics:
        raise HTTPException(status_code=400, detail="No training metrics available.")
    return current_metrics


@app.get("/api/dataset")
def get_dataset():
    """Returns all examples in the dataset."""
    examples = dataset_manager.get_all()
    # Group by class for easier visualization
    grouped = {cls: [] for cls in CLASSES}
    for item in examples:
        # Truncate text for UI list view
        snippet = item["text"][:150]
        if len(item["text"]) > 150:
            snippet += "..."
        grouped[item["label"]].append({
            "text_snippet": snippet,
            "full_text": item["text"]
        })
    return {
        "total_count": len(examples),
        "classes": CLASSES,
        "grouped_data": grouped
    }


@app.post("/api/dataset/add")
def add_dataset_item(item: DatasetItem):
    """Adds a new text example to the dataset."""
    if not item.text.strip():
        raise HTTPException(status_code=400, detail="Text content cannot be empty.")
    if item.label not in CLASSES:
        raise HTTPException(status_code=400, detail=f"Invalid label. Must be one of {CLASSES}")
        
    try:
        dataset_manager.add_example(item.text, item.label)
        return {
            "status": "success",
            "message": "Example added successfully to dataset."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/samples/download/{filename}")
def download_sample(filename: str):
    """Downloads a sample document for testing."""
    filepath = os.path.join(SAMPLES_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Sample file not found.")
        
    # Set appropriate media type
    ext = os.path.splitext(filename)[1].lower()
    media_types = {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".png": "image/png",
    }
    media_type = media_types.get(ext, "application/octet-stream")
    
    return FileResponse(filepath, media_type=media_type, filename=filename)


# Mount frontend static files
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
def read_root():
    """Serves the main single-page application at the root route."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(
        status_code=404,
        content={"message": "Frontend files not found. Please place index.html in app/frontend/"}
    )


if __name__ == "__main__":
    uvicorn.run("app.backend.app:app", host="127.0.0.1", port=8055, reload=False)
