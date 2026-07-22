import json
from app.services.bert_classifier import BERTClassifierService

def test_bert_classifier():
    print("==========================================")
    print("      SPRINT 4 BERT CLASSIFIER TEST       ")
    print("==========================================")

    sample_inputs = [
        {
            "title": "Faturam iki katına çıktı",
            "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm, geçen ay 150 TL ödemiştim. Bu nasıl bir zam!"
        },
        {
            "title": "İnternet yavaşlığı şikayeti",
            "description": "Evde internet sürekli kopuyor ve hız 1 Mbps altına düşüyor, düzeltilmesini istiyorum."
        },
        {
            "title": "Telefon ekran arızası",
            "description": "Cihazın ekranında çizgi oluştu, garanti kapsamına giriyor mu?"
        },
        {
            "title": "Paket değişikliği",
            "description": "Mevcut tarifemi bir üst pakete yükseltmek ve hediye GB almak istiyorum."
        },
        {
            "title": "Hat iptali",
            "description": "Aboneliğimi sonlandırmak ve hattımı tamamen kapatmak istiyorum."
        }
    ]

    for idx, item in enumerate(sample_inputs, 1):
        result = BERTClassifierService.predict(item["title"], item["description"])
        print(f"\n[Ticket #{idx}] {item['title']}")
        print(f" -> Output: Category={result['category']}, Confidence={result['category_confidence']}, Sentiment={result['sentiment']}, Priority={result['priority']}, Model={result['model_used']}")

        assert result["category"] in {"FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL", "BELIRSIZ"}
        assert result["sentiment"] in {"OFKELI", "NOTR", "MEMNUN"}
        assert result["priority"] in {"YUKSEK", "ORTA"}
        assert result["model_used"] == "bert-finetuned"

    print("\n==========================================")
    print("  ALL SPRINT 4 BERT CLASSIFIER TESTS PASS ")
    print("==========================================")

if __name__ == "__main__":
    test_bert_classifier()
