import os
import shutil
import sys

# Ensure app package is importable
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.backend.classifier import DocumentClassifier, CLASSES
from app.backend.dataset import DatasetManager, generate_sample_files
from app.backend.document_parser import extract_document_text, is_tesseract_available

def run_tests():
    print("==================================================")
    print("STARTING END-TO-END PIPELINE VERIFICATION")
    print("==================================================")
    
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(workspace_dir, "test_data")
    model_dir = os.path.join(data_dir, "model")
    samples_dir = os.path.join(workspace_dir, "test_samples")
    
    # Reset directories
    if os.path.exists(data_dir):
        shutil.rmtree(data_dir)
    if os.path.exists(samples_dir):
        shutil.rmtree(samples_dir)
        
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(samples_dir, exist_ok=True)
    
    # ----------------------------------------------------
    # TEST 1: Dataset Generation
    # ----------------------------------------------------
    print("\n--- Test 1: Loading/Creating Synthetic Dataset ---")
    db_manager = DatasetManager(data_dir)
    examples = db_manager.load_or_create()
    
    print(f"Total training examples created: {len(examples)}")
    assert len(examples) == 240, f"Expected 240 examples, got {len(examples)}"
    
    counts = {}
    for item in examples:
        counts[item["label"]] = counts.get(item["label"], 0) + 1
        
    print("Class distribution:")
    for cls, count in counts.items():
        print(f"  - {cls}: {count}")
        assert count == 30, f"Expected 30 examples for {cls}, got {count}"
    print("Test 1 Passed!")
    
    # ----------------------------------------------------
    # TEST 2: Model Training and Evaluation
    # ----------------------------------------------------
    print("\n--- Test 2: Training Classifier Model ---")
    classifier = DocumentClassifier(model_dir)
    
    texts = [ex["text"] for ex in examples]
    labels = [ex["label"] for ex in examples]
    
    metrics = classifier.train(texts, labels)
    
    print(f"Model Accuracy: {metrics['accuracy']:.4f}")
    print(f"Macro Precision: {metrics['macro_precision']:.4f}")
    print(f"Macro Recall: {metrics['macro_recall']:.4f}")
    print(f"Macro F1-Score: {metrics['macro_f1_score']:.4f}")
    
    assert metrics['accuracy'] > 0.85, "Accuracy is lower than 85%"
    assert metrics['macro_f1_score'] > 0.85, "Macro F1-Score is lower than 85%"
    print("Test 2 Passed!")
    
    # ----------------------------------------------------
    # TEST 3: Text Inference & Explainability
    # ----------------------------------------------------
    print("\n--- Test 3: Prediction and Keyword Explanations ---")
    test_resume = """
    Jane Miller
    Resume / CV
    OBJECTIVE: Software Engineer seeking new challenges.
    EXPERIENCE: 
    - Lead Python developer at TechCorp, writing REST APIs, FastAPI and SQL databases.
    - Software programmer using Docker, Git, CI/CD pipelines.
    EDUCATION: BS in Computer Science from Berkeley.
    SKILLS: Python, SQL, REST APIs, Git, Kubernetes, Docker.
    """
    
    res = classifier.predict(test_resume)
    print(f"Predicted Class: {res['class']}")
    print(f"Confidence Score: {res['confidence']:.4f}")
    print(f"Top keywords: {res['explanations']['keywords']}")
    print("Coefficients details:")
    for detail in res['explanations']['details'][:3]:
        print(f"  {detail}")
        
    assert res['class'] == "Resume", f"Expected prediction 'Resume', got {res['class']}"
    assert res['confidence'] > 0.2, "Confidence score is lower than 20%"
    assert len(res['explanations']['keywords']) > 0, "No keywords extracted in explanation"
    print("Test 3 Passed!")
    
    # ----------------------------------------------------
    # TEST 4: Generate and Parse Sample Files (PDF, DOCX, PNG)
    # ----------------------------------------------------
    print("\n--- Test 4: Generating and Parsing File Formats ---")
    generate_sample_files(samples_dir)
    print("Generated sample files successfully:")
    for f in os.listdir(samples_dir):
        print(f"  - {f}")
        
    # Check PDF Invoice
    invoice_path = os.path.join(samples_dir, "sample_invoice.pdf")
    inv_text = extract_document_text(invoice_path)
    print(f"Extracted Invoice characters: {len(inv_text)}")
    inv_pred = classifier.predict(inv_text)
    print(f"Invoice Classification: {inv_pred['class']} (Confidence: {inv_pred['confidence']:.4f})")
    assert inv_pred['class'] == "Invoice", f"Expected 'Invoice', got {inv_pred['class']}"
    
    # Check DOCX Resume
    resume_path = os.path.join(samples_dir, "sample_resume.docx")
    res_text = extract_document_text(resume_path)
    print(f"Extracted Resume characters: {len(res_text)}")
    res_pred = classifier.predict(res_text)
    print(f"Resume Classification: {res_pred['class']} (Confidence: {res_pred['confidence']:.4f})")
    assert res_pred['class'] == "Resume", f"Expected 'Resume', got {res_pred['class']}"
    
    # Check Receipt Image (with OCR or Fallback)
    receipt_path = os.path.join(samples_dir, "sample_receipt.png")
    ocr_working = is_tesseract_available()
    print(f"Tesseract OCR Working: {ocr_working}")
    
    rec_text = extract_document_text(receipt_path)
    print(f"Extracted Receipt characters: {len(rec_text)}")
    rec_pred = classifier.predict(rec_text)
    print(f"Receipt Classification: {rec_pred['class']} (Confidence: {rec_pred['confidence']:.4f})")
    assert rec_pred['class'] == "Receipt", f"Expected 'Receipt', got {rec_pred['class']}"
    
    print("Test 4 Passed!")
    
    # ----------------------------------------------------
    # TEST 5: Model Save and Load Persistence
    # ----------------------------------------------------
    print("\n--- Test 5: Model Serialization & Re-loading ---")
    new_classifier = DocumentClassifier(model_dir)
    loaded = new_classifier.load()
    assert loaded, "Failed to load saved model pickle files"
    
    loaded_pred = new_classifier.predict(test_resume)
    print(f"Reloaded Model Prediction: {loaded_pred['class']} (Confidence: {loaded_pred['confidence']:.4f})")
    assert loaded_pred['class'] == "Resume", "Reloaded model returned incorrect prediction"
    print("Test 5 Passed!")
    
    print("\n==================================================")
    print("ALL TESTS PASSED SUCCESSFULLY! PIPELINE STABLE.")
    print("==================================================")
    
    # Clean up test files
    if os.path.exists(data_dir):
        shutil.rmtree(data_dir)
    if os.path.exists(samples_dir):
        shutil.rmtree(samples_dir)


if __name__ == "__main__":
    run_tests()
