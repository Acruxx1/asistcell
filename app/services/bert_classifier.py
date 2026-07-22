import os
import torch
import torch.nn.functional as F
from pathlib import Path
from typing import Dict, Any
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from app.config import settings

class BERTClassifierService:
    """Service to load fine-tuned BERTurk models and perform fast CPU/GPU inference."""
    
    _category_model = None
    _category_tokenizer = None
    _sentiment_model = None
    _sentiment_tokenizer = None
    _device = None

    REV_CATEGORY_MAP = {0: "FATURA", 1: "SEBEKE", 2: "CIHAZ", 3: "TARIFE", 4: "IPTAL"}
    REV_SENTIMENT_MAP = {0: "OFKELI", 1: "NOTR", 2: "MEMNUN"}

    @classmethod
    def initialize_models(cls):
        """Loads fine-tuned category & sentiment models into memory lazily."""
        if cls._category_model is not None and cls._sentiment_model is not None:
            return

        cls._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        cat_path = Path(settings.BERT_CATEGORY_MODEL_PATH)
        sent_path = Path(settings.BERT_SENTIMENT_MODEL_PATH)

        base_model_name = "dbmdz/bert-base-turkish-cased"

        # 1. Load Category Model
        if cat_path.exists() and (cat_path / "config.json").exists():
            print(f"[+] Loading fine-tuned Category BERT model from {cat_path}...")
            cls._category_tokenizer = AutoTokenizer.from_pretrained(str(cat_path))
            cls._category_model = AutoModelForSequenceClassification.from_pretrained(str(cat_path))
        else:
            print(f"[!] Warning: Fine-tuned category model not found at {cat_path}. Loading base model {base_model_name}...")
            cls._category_tokenizer = AutoTokenizer.from_pretrained(base_model_name)
            cls._category_model = AutoModelForSequenceClassification.from_pretrained(base_model_name, num_labels=5)

        cls._category_model.to(cls._device)
        cls._category_model.eval()

        # 2. Load Sentiment Model
        if sent_path.exists() and (sent_path / "config.json").exists():
            print(f"[+] Loading fine-tuned Sentiment BERT model from {sent_path}...")
            cls._sentiment_tokenizer = AutoTokenizer.from_pretrained(str(sent_path))
            cls._sentiment_model = AutoModelForSequenceClassification.from_pretrained(str(sent_path))
        else:
            print(f"[!] Warning: Fine-tuned sentiment model not found at {sent_path}. Loading base model {base_model_name}...")
            cls._sentiment_tokenizer = AutoTokenizer.from_pretrained(base_model_name)
            cls._sentiment_model = AutoModelForSequenceClassification.from_pretrained(base_model_name, num_labels=3)

        cls._sentiment_model.to(cls._device)
        cls._sentiment_model.eval()

        print(f"[PASS] BERTurk Classifier models initialized on {cls._device}!")

    @classmethod
    def predict(cls, title: str, description: str) -> Dict[str, Any]:
        """Predicts ticket category & sentiment using fine-tuned BERTurk models."""
        cls.initialize_models()

        text = f"{title} - {description}"

        # 1. Category Inference
        cat_inputs = cls._category_tokenizer(
            text,
            truncation=True,
            max_length=256,
            padding="max_length",
            return_tensors="pt"
        ).to(cls._device)

        with torch.no_grad():
            cat_outputs = cls._category_model(**cat_inputs)
            cat_probs = F.softmax(cat_outputs.logits, dim=1)
            cat_confidence, cat_pred_id = torch.max(cat_probs, dim=1)
            category_id = cat_pred_id.item()
            confidence_score = round(cat_confidence.item(), 2)

        # 2. Sentiment Inference
        sent_inputs = cls._sentiment_tokenizer(
            text,
            truncation=True,
            max_length=256,
            padding="max_length",
            return_tensors="pt"
        ).to(cls._device)

        with torch.no_grad():
            sent_outputs = cls._sentiment_model(**sent_inputs)
            sent_probs = F.softmax(sent_outputs.logits, dim=1)
            _, sent_pred_id = torch.max(sent_probs, dim=1)
            sentiment_id = sent_pred_id.item()

        category = cls.REV_CATEGORY_MAP.get(category_id, "BELIRSIZ")
        sentiment = cls.REV_SENTIMENT_MAP.get(sentiment_id, "NOTR")

        # Business Rule 1: Priority assignment
        priority = "YUKSEK" if sentiment == "OFKELI" else "ORTA"

        # Business Rule 2: Low confidence check (< 0.60 -> BELIRSIZ)
        if confidence_score < 0.60:
            category = "BELIRSIZ"
            priority = "ORTA"

        return {
            "category": category,
            "category_confidence": confidence_score,
            "sentiment": sentiment,
            "priority": priority,
            "model_used": "bert-finetuned"
        }
