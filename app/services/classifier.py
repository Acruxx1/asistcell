import logging
from typing import Dict, Any
from app.services.llm_classifier import LLMClassifierService, LLMClassificationError
from app.services.bert_classifier import BERTClassifierService

logger = logging.getLogger("assistcell.classifier")

class ClassifierOrchestrator:
    """Orchestrator for classifying tickets using Primary LLM with automatic BERTurk Fallback."""

    @classmethod
    async def classify(cls, title: str, description: str) -> Dict[str, Any]:
        """Orchestrates classification:

        1. Attempts Primary 8B LLM Model.
        2. If LLM succeeds and category_confidence >= 0.60 -> Returns LLM result.
        3. If LLM fails (timeout/unreachable) or confidence < 0.60 -> Fallbacks to Fine-tuned BERTurk Model.
        4. If both models have confidence < 0.60 -> Returns category='BELIRSIZ', priority='ORTA'.
        """
        # Step 1: Attempt Primary Model (8B LLM)
        try:
            llm_result = await LLMClassifierService.classify(title, description)
            category = llm_result.get("category", "BELIRSIZ")
            confidence = llm_result.get("category_confidence", 0.0)

            # If LLM returns high confidence prediction, use it
            if category != "BELIRSIZ" and confidence >= 0.60:
                return llm_result

            logger.warning(
                f"[!] Primary LLM returned low confidence ({confidence:.2f}) or BELIRSIZ category. "
                f"Triggering BERTurk Fallback Model..."
            )
        except LLMClassificationError as llm_err:
            logger.warning(
                f"[!] Primary LLM classification unavailable ({llm_err}). "
                f"Triggering BERTurk Fallback Model..."
            )
        except Exception as err:
            logger.error(
                f"[!] Unexpected error during LLM classification ({err}). "
                f"Triggering BERTurk Fallback Model..."
            )

        # Step 2: Fallback Model (BERTurk Fine-Tuned Model)
        try:
            bert_result = BERTClassifierService.predict(title, description)
            bert_category = bert_result.get("category", "BELIRSIZ")
            bert_confidence = bert_result.get("category_confidence", 0.0)

            if bert_category != "BELIRSIZ" and bert_confidence >= 0.60:
                return bert_result

            # Step 3: If both models have low confidence (< 0.60), mark as BELIRSIZ
            return {
                "category": "BELIRSIZ",
                "category_confidence": round(bert_confidence, 2),
                "sentiment": bert_result.get("sentiment", "NOTR"),
                "priority": "ORTA",
                "model_used": "bert-finetuned"
            }

        except Exception as bert_err:
            logger.error(f"[!] BERTurk Fallback Model execution error: {bert_err}")
            # Ultimate safety fallback if all models fail
            return {
                "category": "BELIRSIZ",
                "category_confidence": 0.0,
                "sentiment": "NOTR",
                "priority": "ORTA",
                "model_used": "fallback-safety"
            }
