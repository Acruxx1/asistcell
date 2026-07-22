# AI Service — Sistem Planı

## Genel Bakış

AI Service, AsistCell platformunun yapay zeka analiz motorudur. 3 zorunlu görevi vardır:
1. **Kategori Sınıflandırma** — Talep metninden kategori belirleme
2. **Sentiment Analizi** — Talep metninden duygu tonu belirleme
3. **Akıllı Temsilci Ataması** — Skorlama algoritmasıyla en uygun temsilciye atama

Ek olarak **Doğruluk Takibi** sistemi vardır (bonus +3 puan).

---

## Model Stratejisi

İki model birlikte çalışacak:

**Primary Model — Yerel 8B LLM:**
- Talep metni prompt ile gönderilir, JSON formatında kategori + sentiment + güven skoru döner.
- Yüksek doğruluk beklenir.
- HTTP API üzerinden erişilir (Ollama veya benzeri).

**Eğitilmiş Model — BERTurk Fine-Tune (+8 bonus):**
- `dbmdz/bert-base-turkish-cased` modeli, sentetik Türkçe veri ile fine-tune edilir.
- İki ayrı model eğitilir: biri kategori sınıflandırma (5 sınıf), biri sentiment analizi (3 sınıf).
- LLM erişilemez veya timeout olursa fallback olarak devreye girer.
- Eğitim verisi, eğitim scripti ve model dosyaları repo'da bulunacak.

**Inference akışı:**
1. Talep metni gelir.
2. LLM'e gönderilir (timeout: 10 saniye).
3. LLM yanıt verdiyse ve güven skoru >= 0.60 ise → sonuç kullanılır.
4. LLM yanıt vermediyse veya hata olduysa → BERTurk modeli çalışır.
5. Güven skoru < 0.60 ise → kategori BELIRSIZ olarak döner, talep manuel atama kuyruğuna düşer.

---

## Tech Stack

| Bileşen | Teknoloji |
|---------|-----------|
| Framework | FastAPI (Python 3.11+) |
| ML Framework | HuggingFace Transformers + PyTorch |
| Veritabanı | PostgreSQL (ayrı instance, database-per-service kuralı) |
| LLM Erişimi | HTTP istekleri (Ollama API veya benzeri) |
| Model Kaydetme | HuggingFace save_pretrained |
| API Dokümantasyonu | FastAPI otomatik Swagger/OpenAPI |
| Konteyner | Docker |

---

## Dosya Yapısı

```
ai-service/
├── Dockerfile
├── requirements.txt
├── .env.example
├── README.md
├── app/
│   ├── main.py                        # FastAPI uygulama giriş noktası
│   ├── config.py                      # Environment değişkenleri (DB URL, LLM URL, model path vb.)
│   ├── database.py                    # SQLAlchemy veya asyncpg ile PostgreSQL bağlantısı
│   ├── models.py                      # SQLAlchemy ORM modelleri (ai_predictions tablosu)
│   ├── schemas.py                     # Pydantic request/response şemaları
│   ├── routes/
│   │   ├── analyze.py                 # POST /analyze — kategori + sentiment + öncelik döner
│   │   ├── assign.py                  # POST /assign — temsilci ataması
│   │   ├── accuracy.py                # GET /accuracy, GET /accuracy/breakdown
│   │   ├── feedback.py                # POST /feedback — kategori değişikliği bildirimi
│   │   └── health.py                  # GET /health
│   └── services/
│       ├── llm_classifier.py          # 8B LLM ile sınıflandırma (HTTP çağrısı + prompt)
│       ├── bert_classifier.py         # BERTurk modeli ile sınıflandırma (inference)
│       ├── classifier.py              # Orchestrator: önce LLM dene, fallback BERT
│       ├── agent_assigner.py          # Temsilci atama skorlama algoritması
│       └── accuracy_tracker.py        # Doğruluk takibi CRUD işlemleri
├── scripts/
│   ├── generate_training_data.py      # Sentetik veri üretim scripti (LLM ile)
│   └── train_model.py                 # BERTurk fine-tune scripti
├── data/
│   ├── category_train.jsonl           # Kategori eğitim verisi
│   ├── category_test.jsonl            # Kategori test verisi
│   ├── sentiment_train.jsonl          # Sentiment eğitim verisi
│   └── sentiment_test.jsonl           # Sentiment test verisi
└── trained_models/
    ├── category_model/                # Fine-tune edilmiş kategori modeli
    └── sentiment_model/               # Fine-tune edilmiş sentiment modeli
```

---

## Veritabanı Şeması (PostgreSQL — DB-3)

```sql
CREATE TABLE ai_predictions (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(20) UNIQUE NOT NULL,
    input_text TEXT NOT NULL,
    predicted_category VARCHAR(20) NOT NULL,
    category_confidence FLOAT NOT NULL,
    predicted_sentiment VARCHAR(20) NOT NULL,
    predicted_priority VARCHAR(20) NOT NULL,
    final_category VARCHAR(20),
    is_correct BOOLEAN DEFAULT TRUE,
    model_used VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    corrected_at TIMESTAMP,
    corrected_by UUID
);
```

- `predicted_category`: AI'ın atadığı kategori (FATURA, SEBEKE, CIHAZ, TARIFE, IPTAL, BELIRSIZ)
- `final_category`: Temsilci/süpervizör değiştirdiyse son kategori. NULL ise değiştirilmemiş.
- `is_correct`: final_category NULL ise TRUE, değiştirildiyse FALSE.
- `model_used`: "llm-8b" veya "bert-finetuned"

---

## API Endpoint'leri

### POST /api/v1/ai/analyze
Talep metnini analiz eder. Ticket Service tarafından çağrılır.

**Request:**
```json
{
  "ticket_id": "TCK-2026-000123",
  "title": "Faturam iki katına çıktı",
  "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm, geçen ay 150 TL'ydi."
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "category": "FATURA",
    "category_confidence": 0.92,
    "sentiment": "OFKELI",
    "priority": "YUKSEK",
    "model_used": "llm-8b"
  }
}
```

**Öncelik atama mantığı:**
- sentiment == OFKELI → priority = minimum YUKSEK
- category_confidence < 0.60 → category = BELIRSIZ, priority = ORTA
- Diğer durumlar → priority = ORTA (varsayılan)

### POST /api/v1/ai/assign
Talep için en uygun temsilciyi bulur.

**Request:**
```json
{
  "ticket_id": "TCK-2026-000123",
  "category": "FATURA"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "agent_id": "uuid",
    "agent_name": "Ahmet Yılmaz",
    "assignment_score": 0.85,
    "reason": "Uzmanlık eşleşmesi + düşük iş yükü"
  }
}
```

Bu endpoint Identity Service'e REST çağrısı yaparak temsilci listesini ve uzmanlık alanlarını alır. Ticket Service'e çağrı yaparak her temsilcinin aktif talep sayısını alır.

### POST /api/v1/ai/feedback
Kategori değişikliği bildirimi. Ticket Service, temsilci veya süpervizör kategoriyi değiştirdiğinde çağırır.

**Request:**
```json
{
  "ticket_id": "TCK-2026-000123",
  "new_category": "SEBEKE",
  "changed_by": "uuid"
}
```

### GET /api/v1/ai/accuracy
Genel doğruluk oranı.

**Response:**
```json
{
  "success": true,
  "data": {
    "overall_accuracy": 87.5,
    "total_predictions": 200,
    "correct_predictions": 175
  }
}
```

### GET /api/v1/ai/accuracy/breakdown
Kategori bazlı doğruluk kırılımı (+3 bonus).

**Response:**
```json
{
  "success": true,
  "data": {
    "overall_accuracy": 87.5,
    "category_breakdown": {
      "FATURA": {"total": 50, "correct": 46, "accuracy": 92.0},
      "SEBEKE": {"total": 40, "correct": 35, "accuracy": 87.5},
      "CIHAZ": {"total": 35, "correct": 30, "accuracy": 85.7},
      "TARIFE": {"total": 45, "correct": 40, "accuracy": 88.9},
      "IPTAL": {"total": 30, "correct": 24, "accuracy": 80.0}
    }
  }
}
```

### GET /api/v1/ai/health
Servis sağlık kontrolü.

---

## Temsilci Atama Algoritması

```
skor = (uzmanlik_eslesme × 0.5) + (bosluk_orani × 0.3) + (performans × 0.2)
```

- `uzmanlik_eslesme`: Temsilcinin uzmanlık alanları talep kategorisini içeriyorsa 1, içermiyorsa 0.
- `bosluk_orani`: `1 - (aktif_talep_sayisi / 10)`. Temsilci başına maksimum 10 aktif talep. Eğer aktif talep 10 ise, bu temsilci atama dışı kalır.
- `performans`: `ortalama_musteri_puani / 5.0`. Hiç puan yoksa 0.5 varsayılır.

**Adımlar:**
1. Identity Service'ten aktif temsilci listesini al (uzmanlık alanları ile birlikte).
2. Ticket Service'ten her temsilcinin aktif talep sayısını al.
3. Her temsilci için skoru hesapla.
4. Kapasitesi dolu olan temsilcileri (aktif >= 10) listeden çıkar.
5. En yüksek skorlu temsilciyi seç.
6. Hiç uygun temsilci yoksa → atama yapılmaz, talep kuyruğa alınır.

**Servis erişilemezse:**
- Identity Service erişilemezse → atama yapılamaz, talep kuyruğa alınır.
- Ticket Service erişilemezse → bosluk_orani 0.5 varsayılır (fallback).

---

## LLM Prompt Tasarımı

LLM'e gönderilecek prompt:

```
Sen bir Turkcell müşteri hizmetleri AI asistanısın.
Aşağıdaki müşteri talebini analiz et ve JSON formatında yanıt ver.

Talep başlığı: "{title}"
Talep açıklaması: "{description}"

Yanıtını SADECE aşağıdaki JSON formatında ver, başka hiçbir şey yazma:
{
  "category": "FATURA|SEBEKE|CIHAZ|TARIFE|IPTAL",
  "category_confidence": 0.0-1.0,
  "sentiment": "OFKELI|NOTR|MEMNUN"
}

Kategoriler:
- FATURA: Fatura tutarı, ödeme, iade, fazla çekim
- SEBEKE: İnternet hızı, çekim gücü, sinyal, kesinti
- CIHAZ: Telefon arızası, garanti, cihaz değişim
- TARIFE: Tarife değişikliği, paket sorgulama, hat yükseltme
- IPTAL: Hat iptal, abonelik sonlandırma, numara taşıma

Kurallar:
- Kinayeli/alaycı cümlelere dikkat et. Örneğin "harika hizmet, 3 gündür internet yok" OFKELI'dir.
- category_confidence: Emin değilsen düşük skor ver.
- sentiment: Müşterinin gerçek duygusunu belirle, yüzeysel kelimelere bakma.
```

---

## Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8003

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
```

## Environment Değişkenleri (.env.example)

```env
DATABASE_URL=postgresql://ai_user:ai_pass@ai-db:5432/ai_service_db
LLM_BASE_URL=http://host.docker.internal:11434
LLM_MODEL_NAME=model-adi
LLM_TIMEOUT_SECONDS=10
BERT_CATEGORY_MODEL_PATH=./trained_models/category_model
BERT_SENTIMENT_MODEL_PATH=./trained_models/sentiment_model
IDENTITY_SERVICE_URL=http://identity-service:8001
TICKET_SERVICE_URL=http://ticket-service:8002
```

---

## Sprint Sıralaması

### Sprint 1 — Temel İskelet
1. FastAPI projesi oluştur (main.py, config.py, .env.example)
2. PostgreSQL bağlantısı kur (database.py)
3. ai_predictions tablosunu oluştur (models.py)
4. Pydantic request/response şemalarını yaz (schemas.py)
5. Health endpoint'ini yaz ve test et
6. Dockerfile ve requirements.txt oluştur
7. Docker ile ayağa kalkıp kalkmadığını doğrula

### Sprint 2 — LLM Entegrasyonu
1. llm_classifier.py yaz: LLM'e HTTP isteği gönderen fonksiyon
2. Prompt'u hazırla ve JSON parse mantığını yaz
3. Timeout ve hata yönetimini ekle (LLM yanıt vermezse exception fırlat)
4. Güven skoru kontrolünü ekle (< 0.60 → BELIRSIZ)
5. Sentiment'e göre öncelik atama mantığını yaz (OFKELI → minimum YUKSEK)
6. POST /analyze endpoint'ini yaz (LLM ile çalışır halde)
7. Manuel test et: örnek talepler gönder, sonuçları kontrol et

### Sprint 3 — Sentetik Veri Üretimi
1. Veri üretim promptunu LLM'e ver
2. Her kategori için .... adet örnek üret
3. Her sentiment için .... adet örnek üret
4. Kinayeli/alaycı örneklerin yeterli olduğunu kontrol et
5. Veriyi JSONL formatına dönüştür
6. %80/%20 train/test split yap
7. Veri kalitesini gözden geçir (yanlış etiketli var mı?)

### Sprint 4 — BERT Fine-Tune
1. train_model.py yaz: BERTurk fine-tune scripti
2. Kategori modeli eğit (dbmdz/bert-base-turkish-cased, 5 sınıf, 3-5 epoch)
3. Test setinde classification report çıkar, doğruluğu kontrol et
4. Sentiment modeli eğit (3 sınıf, 3-5 epoch)
5. Test setinde classification report çıkar
6. Modelleri trained_models/ dizinine kaydet
7. bert_classifier.py yaz: eğitilmiş modeli yükleyip inference yapan fonksiyon

### Sprint 5 — Classifier Orchestrator ve Fallback
1. classifier.py yaz: önce LLM dene, başarısızsa BERT'e düş
2. POST /analyze endpoint'ini güncelle: orchestrator kullanacak şekilde
3. LLM kapalıyken BERT'in devreye girdiğini test et
4. Her iki modelin de doğru JSON döndüğünü doğrula

### Sprint 6 — Temsilci Ataması
1. agent_assigner.py yaz: skorlama formülü
2. Identity Service'e REST çağrısı (temsilci listesi + uzmanlık alanları)
3. Ticket Service'e REST çağrısı (aktif talep sayıları)
4. Performans verisini al (ortalama müşteri puanı)
5. Skor hesapla, en yüksek skorlu temsilciyi seç
6. Kapasite dolu / servis erişilemez senaryolarını yönet
7. POST /assign endpoint'ini yaz ve test et

### Sprint 7 — Doğruluk Takibi
1. accuracy_tracker.py yaz: tahmin kaydetme + düzeltme işleme
2. POST /feedback endpoint'ini yaz: kategori değişikliğini kaydet
3. GET /accuracy endpoint'ini yaz: genel doğruluk oranı
4. GET /accuracy/breakdown endpoint'ini yaz: kategori bazlı kırılım
5. Örnek veri ile doğruluğun doğru hesaplandığını test et

### Sprint 8 — Dokümantasyon ve Final
1. README.md yaz: AI yaklaşımı, model seçimi gerekçesi, eğitim süreci, endpoint listesi, environment değişkenleri
2. Swagger/OpenAPI çıktısını kontrol et (FastAPI otomatik üretir)
3. Tüm endpoint'leri uçtan uca test et
4. Docker build ve çalışma testi
5. Diğer servislerle entegrasyon testi (docker compose ortamında)
