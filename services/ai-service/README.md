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

## 🛠️ Kurulum ve Çalıştırma (UV Paket Yöneticisi ile)

```bash
# Servis dizinine geçiş
cd services/ai-service

# Bağımlılıkları kurma
uv pip install -e .

# Testleri çalıştırma
uv run python scripts/test_docker_master_e2e.py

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
| `BERT_CATEGORY_MODEL_PATH` | `/app/trained_models/category_model` | Eğitilmiş BERT Kategori model dizini |
| `BERT_SENTIMENT_MODEL_PATH` | `/app/trained_models/sentiment_model` | Eğitilmiş BERT Sentiment model dizini |
| `IDENTITY_SERVICE_URL` | `http://identity-service:8001` | Identity Mikroservisi adresi |
| `TICKET_SERVICE_URL` | `http://ticket-service:8002` | Ticket Mikroservisi adresi |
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
```json
{
  "ticket_id": "TCK-2026-001",
  "title": "Faturam iki katına çıktı",
  "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm."
}
```

### 3. Akıllı Temsilci Ataması (`POST /api/v1/ai/assign`)
Talebe en uygun temsilciyi skorlama formülüne göre atar.
```json
{
  "ticket_id": "TCK-2026-001",
  "category": "FATURA"
}
```

### 4. Kategori Geribildirimi (`POST /api/v1/ai/feedback`)
Temsilcinin kategori düzeltmesini işler ve doğruluk durumunu günceller.
```json
{
  "ticket_id": "TCK-2026-001",
  "new_category": "FATURA",
  "changed_by": "AGENT-001"
}
```

### 5. Doğruluk Takibi Metrikleri (`GET /api/v1/ai/accuracy`)
Sistem genelindeki AI başarı yüzdesini ve kategori kırılımlarını sunar.
