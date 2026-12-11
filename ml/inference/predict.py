"""
Transformer-Based Inference Module
AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

Proposed Primary Model:
- FacebookAI/xlm-roberta-base (Multilingual Transformer)

Features:
- Deep contextual semantic classification across English, Hindi, Hinglish, and Telugu
- Subword SentencePiece tokenization
- High-resolution inference latency measurement (ms)
- Multi-class scam category classification (Police Digital Arrest, Bank KYC, etc.)
- Explainable classification confidence and probability scores
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, Any, Optional

import joblib
import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from ml.preprocessing.pipeline import TextPreprocessor

logger = logging.getLogger("inference")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = BASE_DIR / "models"
XLM_DIR = MODELS_DIR / "xlm_roberta"


class ScamPredictor:
    """Sole classification engine powered exclusively by XLM-RoBERTa-base."""

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.category_classifier = None
        self.vectorizer = None
        self.label_encoder = None
        self.metadata = {}

        # Transformer model & tokenizer
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cpu")

        self._load_artifacts()

    def _load_artifacts(self):
        """Load XLM-RoBERTa transformer and category classifier."""
        # 1. Load XLM-RoBERTa model & tokenizer
        if (XLM_DIR / "config.json").exists():
            load_source = XLM_DIR
        else:
            load_source = "FacebookAI/xlm-roberta-base"

        logger.info(f"Loading XLM-RoBERTa model from {load_source}...")
        self.tokenizer = AutoTokenizer.from_pretrained(str(load_source))
        self.model = AutoModelForSequenceClassification.from_pretrained(str(load_source))
        self.model.to(self.device)
        self.model.eval()
        logger.info("XLM-RoBERTa model loaded successfully.")

        # 2. Load Category Classifier & Metadata
        category_path = MODELS_DIR / "category_classifier.joblib"
        vectorizer_path = MODELS_DIR / "tfidf_vectorizer.joblib"
        encoder_path = MODELS_DIR / "label_encoder.joblib"
        meta_path = MODELS_DIR / "metadata.json"
        xlm_meta_path = XLM_DIR / "evaluation_metrics.json"

        if category_path.exists():
            self.category_classifier = joblib.load(category_path)
        if vectorizer_path.exists():
            self.vectorizer = joblib.load(vectorizer_path)
        if encoder_path.exists():
            self.label_encoder = joblib.load(encoder_path)

        if xlm_meta_path.exists():
            with open(xlm_meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
        elif meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

    def predict(self, raw_text: str, model_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Run inference using the fine-tuned XLM-RoBERTa multilingual transformer.
        Returns:
            cleaned_text, is_scam, label, confidence, scam_probability,
            scam_category, model_used, inference_time_ms, model_probabilities
        """
        t0 = time.perf_counter()
        cleaned = self.preprocessor.clean_text(raw_text)

        if not cleaned:
            return {
                "cleaned_text": "",
                "is_scam": False,
                "label": "Legitimate",
                "confidence": 0.5,
                "scam_probability": 0.0,
                "scam_category": "none",
                "model_used": "XLM-RoBERTa-base (Proposed Transformer)",
                "inference_time_ms": 0.0,
                "model_probabilities": {"Legitimate": 1.0, "Scam": 0.0},
            }

        # Tokenize with SentencePiece
        inputs = self.tokenizer(
            cleaned,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        ).to(self.device)

        # Forward pass through Transformer
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1)[0].cpu().numpy()

        binary_pred = int(np.argmax(probs))
        confidence = float(np.max(probs))
        scam_prob = float(probs[1]) if len(probs) > 1 else (1.0 if binary_pred == 1 else 0.0)

        # Scam category prediction
        category = self._predict_category(cleaned)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        return {
            "cleaned_text": cleaned,
            "is_scam": bool(binary_pred == 1),
            "label": "Scam" if binary_pred == 1 else "Legitimate",
            "confidence": round(confidence, 4),
            "scam_probability": round(scam_prob, 4),
            "scam_category": category,
            "model_used": "XLM-RoBERTa-base (Proposed Transformer)",
            "inference_time_ms": elapsed_ms,
            "model_probabilities": {
                "Legitimate": round(float(probs[0]), 4),
                "Scam": round(float(probs[1]), 4),
            },
        }

    def _predict_category(self, cleaned_text: str) -> str:
        if self.category_classifier is not None and self.label_encoder is not None and self.vectorizer is not None:
            try:
                X = self.vectorizer.transform([cleaned_text])
                cat_idx = self.category_classifier.predict(X)[0]
                return str(self.label_encoder.inverse_transform([cat_idx])[0])
            except Exception:
                return "none"
        return "none"


# Global singleton instance
_predictor = None


def get_predictor() -> ScamPredictor:
    global _predictor
    if _predictor is None:
        _predictor = ScamPredictor()
    return _predictor
