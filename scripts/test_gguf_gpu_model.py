import sys
import json
from pathlib import Path
from app.services.llm_classifier import LLMClassifierService
from app.services.gguf_llm_runner import GGUFLLMRunner

def main():
    print("==========================================")
    print("  LLM GGUF GENERATION & OUTPUT DEMO       ")
    print("==========================================")

    model_path = Path("llm_models/Llama-3-Trendyol-LLM-8b-chat-v2.0.Q4_K_M.gguf")
    print(f"[+] Model File: {model_path.resolve()}")
    print(f" -> File Size: {model_path.stat().st_size / (1024**3):.2f} GB")

    sample_tickets = [
        {
            "ticket_id": "DEMO-001",
            "title": "İnternet o kadar iyi ki sayfa açılmıyor",
            "description": "İnternetiniz o kadar hızlı ki bir sayfayı açmak için 5 dakika bekliyorum, harika gerçekten."
        },
        {
            "ticket_id": "DEMO-002",
            "title": "Fatura Tutarı Şikayeti",
            "description": "Faturam bu ay 350 TL geldi, geçen ay 150 TL ödemiştim. Bu nasıl bir zam, kabul etmiyorum!"
        }
    ]

    runner = GGUFLLMRunner(model_path=str(model_path))

    for idx, t in enumerate(sample_tickets, 1):
        print(f"\n------------------------------------------")
        print(f"SAMPLE TICKET #{idx}")
        print(f"Title: {t['title']}")
        print(f"Description: {t['description']}")
        print("------------------------------------------")

        prompt = LLMClassifierService.PROMPT_TEMPLATE.format(
            title=t["title"],
            description=t["description"]
        )

        print("[+] Generated Prompt Sent to LLM:")
        print(prompt.strip())
        print("\n[+] Raw Generated JSON Output from Model:")

        raw_llm_json = runner.generate(prompt)
        print(raw_llm_json)

        parsed = LLMClassifierService._extract_json(raw_llm_json)
        final_result = LLMClassifierService.apply_business_rules(parsed)

        print("\n[+] Parsed & Business Rule Processed Output:")
        print(json.dumps(final_result, indent=2, ensure_ascii=False))

    print("\n==========================================")
    print("   LLM GGUF GENERATION TEST COMPLETE!     ")
    print("==========================================")

if __name__ == "__main__":
    main()
