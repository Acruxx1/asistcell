import json
import re
import httpx
from typing import Dict, Any
from app.config import settings

class LLMClassificationError(Exception):
    """Custom exception raised when LLM service fails or returns invalid response."""
    pass

class LLMClassifierService:
    PROMPT_TEMPLATE = """Sen bir Turkcell müşteri hizmetleri AI asistanısın.
Aşağıdaki müşteri talebini analiz et ve JSON formatında yanıt ver.

Talep başlığı: "{title}"
Talep açıklaması: "{description}"

Yanıtını SADECE aşağıdaki JSON formatında ver, başka hiçbir şey yazma:
{{
  "category": "FATURA|SEBEKE|CIHAZ|TARIFE|IPTAL",
  "category_confidence": 0.85,
  "sentiment": "OFKELI|NOTR|MEMNUN"
}}

Kategoriler:
- FATURA: Fatura tutarı, ödeme, iade, fazla çekim
- SEBEKE: İnternet hızı, çekim gücü, sinyal, kesinti
- CIHAZ: Telefon arızası, garanti, cihaz değişim
- TARIFE: Tarife değişikliği, paket sorgulama, hat yükseltme
- IPTAL: Hat iptal, abonelik sonlandırma, numara taşıma

Kurallar:
- Kinayeli/alaycı cümlelere dikkat et. Örneğin "harika hizmet, 3 gündür internet yok" OFKELI'dir.
- category_confidence: Emin değilsen 0.0 ile 1.0 arasında gerçekçi bir skor ver.
- sentiment: Müşterinin gerçek duygusunu belirle, yüzeysel olumlu kelimelere kanma.
"""

    @staticmethod
    def _extract_json(text: str) -> Dict[str, Any]:
        """Extracts JSON object from LLM response text safely."""
        text = text.strip()
        # Remove markdown code fence if present
        if "```" in text:
            match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
            if match:
                text = match.group(1)

        # Fallback: search for first { and last }
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            text = text[start_idx:end_idx+1]

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise LLMClassificationError(f"Failed to parse JSON from LLM response: {e}. Raw text: {text}")

    @classmethod
    def apply_business_rules(cls, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Applies confidence thresholds and priority assignment rules."""
        raw_category = str(raw_data.get("category", "BELIRSIZ")).upper().strip()
        
        try:
            confidence = float(raw_data.get("category_confidence", 0.0))
        except (ValueError, TypeError):
            confidence = 0.0
            
        sentiment = str(raw_data.get("sentiment", "NOTR")).upper().strip()

        # Valid categories and sentiments check
        valid_categories = {"FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL"}
        valid_sentiments = {"OFKELI", "NOTR", "MEMNUN"}

        if raw_category not in valid_categories:
            raw_category = "BELIRSIZ"
        if sentiment not in valid_sentiments:
            sentiment = "NOTR"

        # Rule 1: Determine initial priority based on sentiment
        priority = "YUKSEK" if sentiment == "OFKELI" else "ORTA"

        # Rule 2: If category_confidence < 0.60 -> category becomes BELIRSIZ, priority becomes ORTA
        final_category = raw_category
        if confidence < 0.60 or raw_category == "BELIRSIZ":
            final_category = "BELIRSIZ"
            priority = "ORTA"

        return {
            "category": final_category,
            "category_confidence": round(confidence, 2),
            "sentiment": sentiment,
            "priority": priority,
            "model_used": "llm-8b"
        }

    @classmethod
    async def classify(cls, title: str, description: str) -> Dict[str, Any]:
        """Classifies ticket title & description using HTTP LLM endpoint."""
        prompt = cls.PROMPT_TEMPLATE.format(title=title, description=description)

        payload = {
            "model": settings.LLM_MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        }

        endpoint_url = f"{settings.LLM_BASE_URL.rstrip('/')}/api/generate"

        try:
            async with httpx.AsyncClient(timeout=float(settings.LLM_TIMEOUT_SECONDS)) as client:
                response = await client.post(endpoint_url, json=payload)
                
                if response.status_code != 200:
                    raise LLMClassificationError(
                        f"LLM API returned status code {response.status_code}: {response.text}"
                    )

                res_json = response.json()
                llm_response_text = res_json.get("response", "")
                
                if not llm_response_text:
                    raise LLMClassificationError("LLM API returned empty response text.")

                parsed_data = cls._extract_json(llm_response_text)
                return cls.apply_business_rules(parsed_data)

        except (httpx.TimeoutException, httpx.RequestError) as conn_err:
            # Fallback to local GGUF / embedded LLM engine
            try:
                from app.services.gguf_llm_runner import GGUFLLMRunner
                runner = GGUFLLMRunner()
                llm_response_text = runner.generate(prompt)
                parsed_data = cls._extract_json(llm_response_text)
                return cls.apply_business_rules(parsed_data)
            except Exception as fallback_err:
                raise LLMClassificationError(f"LLM HTTP connection error: {conn_err}. Fallback error: {fallback_err}")
        except LLMClassificationError:
            raise
        except Exception as err:
            raise LLMClassificationError(f"Unexpected error during LLM classification: {err}")
