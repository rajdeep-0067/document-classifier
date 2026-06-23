import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import pickle
import os

# Set of standard English stop words to avoid external package dependencies
STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at",
    "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can't", "cannot", "could",
    "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few", "for",
    "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's",
    "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm",
    "i've", "if", "in", "into", "is", "isn't", "it", "its", "itself", "let's", "me", "more", "most", "mustn't", "my",
    "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves",
    "out", "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some",
    "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", "there", "there's",
    "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too", "under",
    "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "weren't", "what", "what's",
    "when", "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't",
    "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves"
}

CLASSES = [
    "Invoice",
    "Receipt",
    "Resume",
    "Legal Document",
    "Research Paper",
    "Medical Record",
    "Bank Statement",
    "Other"
]


def preprocess_text(text):
    """
    Cleans raw text by:
    1. Converting to lowercase
    2. Removing special characters and numbers (retaining letters and spaces)
    3. Tokenizing and removing stop words
    4. Removing excess whitespace
    """
    if not text:
        return ""
    
    # Lowercase
    text = text.lower()
    
    # Replace common line breaks/tabs with spaces
    text = re.sub(r'[\r\n\t]+', ' ', text)
    
    # Remove email addresses and URLs
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Keep only alphabetic characters and spaces
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    
    # Tokenize and remove stop words & short tokens
    words = text.split()
    cleaned_words = [w for w in words if w not in STOP_WORDS and len(w) > 2]
    
    return " ".join(cleaned_words)


class DocumentClassifier:
    def __init__(self, model_dir=None):
        self.model_dir = model_dir
        self.vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
        self.classifier = LogisticRegression(C=1.5, class_weight='balanced', max_iter=1000)
        self.is_trained = False
        
    def train(self, texts, labels):
        """
        Preprocesses texts, vectorizes, splits into train/test (80/20),
        trains the classifier, and evaluates performance.
        """
        # Preprocess all texts
        cleaned_texts = [preprocess_text(t) for t in texts]
        
        # Vectorize
        X = self.vectorizer.fit_transform(cleaned_texts)
        y = np.array(labels)
        
        # Split into training (80%) and testing (20%) sets
        # Using a fixed random state for reproducibility
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=42, stratify=y
        )
        
        # Train Logistic Regression model
        self.classifier.fit(X_train, y_train)
        self.is_trained = True
        
        # Evaluate model
        metrics = self.evaluate_model(X_test, y_test)
        
        # Save model if directory specified
        if self.model_dir:
            self.save()
            
        return metrics

    def evaluate_model(self, X_test, y_test):
        """Computes Accuracy, Precision, Recall, F1-Score, and Confusion Matrix."""
        y_pred = self.classifier.predict(X_test)
        
        # Calculate overall accuracy
        accuracy = accuracy_score(y_test, y_pred)
        
        # Calculate precision, recall, f1-score (macro and per-class)
        precision, recall, f1, support = precision_recall_fscore_support(
            y_test, y_pred, average=None, labels=CLASSES, zero_division=0
        )
        
        # Macro averages
        macro_prec, macro_rec, macro_f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='macro', zero_division=0
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred, labels=CLASSES)
        
        # Structure class metrics
        class_metrics = {}
        for idx, cls in enumerate(CLASSES):
            class_metrics[cls] = {
                "precision": float(precision[idx]),
                "recall": float(recall[idx]),
                "f1_score": float(f1[idx]),
                "support": int(support[idx])
            }
            
        return {
            "accuracy": float(accuracy),
            "macro_precision": float(macro_prec),
            "macro_recall": float(macro_rec),
            "macro_f1_score": float(macro_f1),
            "class_metrics": class_metrics,
            "confusion_matrix": cm.tolist()
        }

    def predict(self, raw_text):
        """
        Predicts the class and returns the prediction, confidence,
        and an explanation for the decision.
        """
        if not self.is_trained:
            raise ValueError("Model is not trained yet.")
            
        cleaned_text = preprocess_text(raw_text)
        if not cleaned_text:
            return {
                "class": "Other",
                "confidence": 0.0,
                "explanations": ["Empty document content after preprocessing."]
            }
            
        # Vectorize text
        vec = self.vectorizer.transform([cleaned_text])
        
        # Predict probability
        probs = self.classifier.predict_proba(vec)[0]
        pred_idx = np.argmax(probs)
        pred_class = self.classifier.classes_[pred_idx]
        confidence = probs[pred_idx]
        
        # Generate explanations
        explanations = self.generate_explanations(raw_text, cleaned_text, vec, pred_class)
        
        return {
            "class": pred_class,
            "confidence": float(confidence),
            "explanations": explanations
        }

    def generate_explanations(self, raw_text, cleaned_text, tfidf_vector, pred_class):
        """
        Generates explanation details:
        1. Find top words contributing to the prediction using model coefficients.
        2. Find snippet sections containing those words.
        """
        # Get class index
        class_idx = list(self.classifier.classes_).index(pred_class)
        
        # Get coefficients for predicted class
        coefs = self.classifier.coef_[class_idx]
        
        # Get tf-idf weights of the document
        feature_names = self.vectorizer.get_feature_names_out()
        tfidf_array = tfidf_vector.toarray()[0]
        
        # Find features present in document (non-zero tf-idf)
        active_indices = np.where(tfidf_array > 0)[0]
        
        # Calculate contribution: tf-idf value * model coefficient
        contributions = []
        for idx in active_indices:
            word = feature_names[idx]
            weight = tfidf_array[idx]
            coeff = coefs[idx]
            contrib = weight * coeff
            contributions.append((word, float(contrib), float(coeff), float(weight)))
            
        # Sort contributions in descending order
        contributions.sort(key=lambda x: x[1], reverse=True)
        
        # Get top 5 positive contributing keywords
        top_contribs = [item for item in contributions if item[1] > 0][:5]
        
        # Build explanation messages
        explanation_details = []
        
        if not top_contribs:
            explanation_details.append(
                f"No specific keywords strongly support this classification. The model fell back to '{pred_class}' based on overall content distribution."
            )
            return {
                "keywords": [],
                "highlights": [],
                "details": explanation_details
            }
            
        keywords_list = [item[0] for item in top_contribs]
        
        # Extract surrounding context/sections from raw text for top keywords
        highlights = []
        for word in keywords_list:
            # We match simple words or bi-grams. If it's a bigram, replace space with regex space
            pattern = r'\b' + re.escape(word).replace(r'\ ', r'\s+') + r'\b'
            matches = list(re.finditer(pattern, raw_text, re.IGNORECASE))
            
            for m in matches[:2]:  # Limit to first 2 occurrences of each keyword
                start = max(0, m.start() - 40)
                end = min(len(raw_text), m.end() + 40)
                snippet = raw_text[start:end].replace('\n', ' ').replace('\r', ' ').strip()
                snippet = "..." + snippet + "..."
                highlights.append({
                    "keyword": word,
                    "snippet": snippet
                })
                
        # Format human-readable details
        for word, contrib, coeff, weight in top_contribs:
            explanation_details.append(
                f"Keyword '{word}' (TF-IDF: {weight:.2f}) had a strong positive impact of {contrib:.2f}."
            )
            
        return {
            "keywords": keywords_list,
            "highlights": highlights,
            "details": explanation_details
        }

    def save(self):
        """Pickles the vectorizer and classifier to files."""
        os.makedirs(self.model_dir, exist_ok=True)
        
        with open(os.path.join(self.model_dir, "vectorizer.pkl"), "wb") as f:
            pickle.dump(self.vectorizer, f)
            
        with open(os.path.join(self.model_dir, "classifier.pkl"), "wb") as f:
            pickle.dump(self.classifier, f)
            
        with open(os.path.join(self.model_dir, "meta.pkl"), "wb") as f:
            pickle.dump({"is_trained": self.is_trained}, f)

    def load(self):
        """Loads vectorizer and classifier files from model directory."""
        vec_path = os.path.join(self.model_dir, "vectorizer.pkl")
        cls_path = os.path.join(self.model_dir, "classifier.pkl")
        meta_path = os.path.join(self.model_dir, "meta.pkl")
        
        if os.path.exists(vec_path) and os.path.exists(cls_path):
            with open(vec_path, "rb") as f:
                self.vectorizer = pickle.load(f)
            with open(cls_path, "rb") as f:
                self.classifier = pickle.load(f)
            if os.path.exists(meta_path):
                with open(meta_path, "rb") as f:
                    meta = pickle.load(f)
                    self.is_trained = meta.get("is_trained", False)
            else:
                self.is_trained = True
            return True
        return False
