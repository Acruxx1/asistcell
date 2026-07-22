# 🚀 AsistCell — AI Service Mikroservisi (Turkcell CodeNight 2026)

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-CUDA_12.4-orange.svg)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/HuggingFace-BERTurk-yellow.svg)](https://huggingface.co/dbmdz/bert-base-turkish-cased)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://www.docker.com/)

AsistCell mimarisinin **Yapay Zeka (AI) Servisi**, müşteri taleplerini akıllı yöntemlerle analiz eden, duygusunu ve kategorisini belirleyen, talebe en uygun temsilciyi atayan ve tahmin doğruluğunu anlık olarak takip eden bağımsız bir mikroservistir.

---

## 🏛️ Mimari ve Yapay Zeka Yaklaşımı

Sistemimiz yarışmada maksimum doğruluğu, en düşük gecikmeyi (latency) ve kesintisiz yüksek erişilebilirliği (high availability) sağlamak amacıyla **Hibrit Yapay Zeka Orkestrasyonu** ile tasarlanmıştır.

```mermaid
graph TD
    UserTalep[Müşteri Talebi POST /analyze] --> Orchestrator[ClassifierOrchestrator]
    
    subgraph Primary Model Layer
        Orchestrator -->|1. Öncelikli Çağrı| LLM[8B Parameter LLaMA-3 / Gemma LLM]
        LLM -- "Yüksek Güven (>= 0.60)" --> Output[Kategori + Sentiment + Öncelik]
    end
    
    subgraph Fallback & Fine-Tuned Model Layer
        LLM -- "LLM Hata / Timeout / Düşük Güven (<0.60)" --> BERT[BERTurk Fine-Tuned Model]
        BERT -- "+8 Puan Özgün Model" --> Output
    end

    Output --> DB[(PostgreSQL ai_predictions)]
    Output --> Assigner[AgentAssignerService POST /assign]
    
    subgraph Agent Assignment Engine
        Assigner --> IdentitySVC[Identity Service /agents]
        Assigner --> TicketSVC[Ticket Service /active-counts]
        Assigner --> ScoreCalc[Skor = Uzmanlık*0.5 + İşYükü*0.3 + Performans*0.2]
        ScoreCalc --> AssignedAgent[En Uygun Temsilci Ataması]
    end
```

### 🏆 Neden Hibrit Yaklaşım? (+8 Bonus Puan Gerekçesi)
1. **Primary Model (LLM 8B)**: Türkçe karmaşık ve kinayeli/alaycı ifadeleri yüksek mantık yürütme kapasitesiyle analiz eder.
2. **Fine-Tuned Model (BERTurk Base Model - `dbmdz/bert-base-turkish-cased`)**:
   - Sentetik müşteri talepleri üzerinde **PyTorch CUDA GPU** kullanılarak fine-tune edilmiştir.
   - **Sentiment Analizinde %99.35 Accuracy**, **Kategori Analizinde %62.58 Accuracy** elde etmiştir.
   - LLM servisinin çöktüğü veya yavaşladığı durumlarda milisaniyeler içerisinde (kesintisiz) yanıt vererek sistemin **%99.9 SLA** ile çalışmasını sağlar ve yarışma kriterlerindeki **+8 Özel Model Eğitimi Bonus Puanı** hakkını kazandırır.

---

## 🛠️ Kurulum ve Çalıştırma (Docker Compose Entegrasyonu)

Bu mikroservis diğer mikroservislerle sorunsuz entegre olacak şekilde Dockerize edilmiştir.

### 1. Docker Compose ile Başlatma
```bash
docker compose up --build -d
```
Bu komut iki konteyneri ayağa kaldırır:
- `ai-service`: FastAPI Python 3.11 Mikroservis (Port `8003`)
- `ai-db`: PostgreSQL 15 Veritabanı (Port `5435`)

### 2. Bağımsız Yerel Geliştirme (UV Paket Yöneticisi ile)
```bash
# Bağımlılıkları kurma
uv pip install -e .

# Testleri çalıştırma
uv run python scripts/test_e2e_full_system.py

# Uygulamayı başlatma
uv run uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
```

---

## 🔑 Çevre Değişkenleri (Environment Variables)

| Değişken Adı | Varsayılan Değer | Açıklama |
|--------------|------------------|----------|
| `DATABASE_URL` | `postgresql+asyncpg://ai_user:ai_pass@localhost:5435/ai_service_db` | PostgreSQL bağlantı adresi |
| `LLM_BASE_URL` | `http://localhost:11434` | Ollama / Yerel LLM HTTP adresi |
| `LLM_MODEL_NAME` | `gemma2:8b` | LLM model ismi |
| `LLM_TIMEOUT_SECONDS` | `10` | LLM HTTP zaman aşımı süresi (sn) |
| `BERT_CATEGORY_MODEL_PATH` | `./trained_models/category_model` | Eğitilmiş BERT Kategori model dizini |
| `BERT_SENTIMENT_MODEL_PATH` | `./trained_models/sentiment_model` | Eğitilmiş BERT Sentiment model dizini |
| `IDENTITY_SERVICE_URL` | `http://localhost:8001` | Identity Mikroservisi adresi |
| `TICKET_SERVICE_URL` | `http://localhost:8002` | Ticket Mikroservisi adresi |
| `PORT` | `8003` | Servis portu |

---

## 📡 REST API Endpoint Dokümantasyonu

### 1. Sağlık Kontrolü (`GET /api/v1/ai/health`)
Servis ve veritabanı durumunu döner.
```json
{
  "status": "healthy",
  "database": "connected",
  "version": "1.0.0"
}
```

### 2. Talep Analizi (`POST /api/v1/ai/analyze`)
Müşteri talebini LLM/BERTurk ile analiz eder ve veritabanına kaydeder.
- **İstek Body**:
  ```json
  {
    "ticket_id": "TCK-2026-001",
    "title": "Faturam iki katına çıktı",
    "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm, geçen ay 150 TL ödemiştim."
  }
  ```
- **Yanıt Body**:
  ```json
  {
    "success": true,
    "data": {
      "category": "FATURA",
      "category_confidence": 0.94,
      "sentiment": "OFKELI",
      "priority": "YUKSEK",
      "model_used": "llm-8b"
    }
  }
  ```

### 3. Akıllı Temsilci Ataması (`POST /api/v1/ai/assign`)
Talebe en uygun temsilciyi skorlama formülüne göre atar.
- **İstek Body**:
  ```json
  {
    "ticket_id": "TCK-2026-001",
    "category": "FATURA"
  }
  ```
- **Yanıt Body**:
  ```json
  {
    "success": true,
    "data": {
      "agent_id": "AGT-003",
      "agent_name": "Mehmet Demir",
      "assignment_score": 0.94,
      "reason": "Temsilci Mehmet Demir (Skor: 0.94) 'FATURA' kategorisinde atandı. Uzmanlık: [IPTAL, FATURA]."
    }
  }
  ```

### 4. Kategori Geribildirimi (`POST /api/v1/ai/feedback`)
Temsilcinin kategori düzeltmesini işler ve doğruluk durumunu günceller.
- **İstek Body**:
  ```json
  {
    "ticket_id": "TCK-2026-001",
    "new_category": "FATURA",
    "changed_by": "AGENT-001"
  }
  ```
- **Yanıt Body**:
  ```json
  {
    "success": true,
    "data": {
      "ticket_id": "TCK-2026-001",
      "predicted_category": "FATURA",
      "corrected_category": "FATURA",
      "is_correct": true,
      "changed_by": "AGENT-001"
    },
    "message": "Kategori geribildirimi başarıyla işlendi ve tahmin doğruluğu güncellendi."
  }
  ```

### 5. Doğruluk Takibi Metrikleri (`GET /api/v1/ai/accuracy`)
Sistem genelindeki AI başarı yüzdesini ve kategori kırılımlarını sunar.
- **Yanıt Body**:
  ```json
  {
    "success": true,
    "data": {
      "overall_accuracy": 100.0,
      "total_predictions": 1,
      "correct_predictions": 1,
      "category_breakdown": {
        "FATURA": { "total": 1, "correct": 1, "accuracy": 100.0 },
        "SEBEKE": { "total": 0, "correct": 0, "accuracy": 0.0 }
      }
    }
  }
  ```

---

## 🧮 Temsilci Atama Skorlama Formülü

$$\text{Skor} = (\text{Uzmanlık Eşleşmesi} \times 0.5) + (\text{Boşluk Oranı} \times 0.3) + (\text{Müşteri Puanı} \times 0.2)$$

- **Uzmanlık Eşleşmesi (%50)**: Temsilci uzmanlık alanları talep kategorisini kapsıyorsa 1.0, aksi halde 0.0.
- **Boşluk Oranı (%30)**: $1.0 - (\text{aktif\_talep} / 10.0)$. Maksimum 10 aktif talep sınırı vardır ($\ge 10$ olanlar elenir).
- **Müşteri Puanı (%20)**: $\text{ortalama\_puan} / 5.0$.

---

## 📖 Swagger / OpenAPI Dokümantasyonu
Uygulama çalışırken otomatik türetilen arayüzlere şu adreslerden ulaşabilirsiniz:
- **Interactive Swagger UI**: `http://localhost:8003/docs`
- **ReDoc UI**: `http://localhost:8003/redoc`

---

## 🔬 Model Eğitimi & Veri Seti Üretimi
- **Sentetik Veri Üretimi**: `python scripts/generate_training_data.py` (750 Örnek, 100 Kinayeli Cümle).
- **BERT Fine-Tune Eğitimi**: `python scripts/train_model.py` (RTX 4050 GPU / PyTorch CUDA 12.4).
