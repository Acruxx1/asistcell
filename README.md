# AsistCell — AI Service Microservice

Turkcell CodeNight 2026 yarışması kapsamındaki AsistCell platformunun yapay zeka analiz motorudur.

## 🚀 Görevleri
1. **Kategori Sınıflandırma** — Müşteri taleplerinin kategorisini belirler (`FATURA`, `SEBEKE`, `CIHAZ`, `TARIFE`, `IPTAL`).
2. **Sentiment Analizi** — Talep metnindeki duygu tonunu tespit eder (`OFKELI`, `NOTR`, `MEMNUN`).
3. **Akıllı Temsilci Ataması** — Temsilci uzmanlığı, iş yükü ve performans puanı ile skorlama yapar.
4. **Doğruluk Takibi (+3 Bonus)** — Kategori tahminlerinin doğruluğunu ve düzeltmelerini kaydeder.

---

## 🛠️ Kurulum ve Çalıştırma (UV ile)

### 1. Yerel Ortam (Local Virtualenv)
```bash
# Sanal ortam oluştur ve bağımlılıkları yükle
uv venv
uv pip install -e .

# Uygulamayı başlat (Port 8003)
uv run uvicorn app.main:app --port 8003 --reload
```

### 2. Docker Compose (Ortak Mikroservis Ağı)
```bash
# Servisi ve PostgreSQL veritabanını ayağa kaldır
docker compose up --build -d
```

---

## 📌 API Endpointleri
- `GET /api/v1/ai/health` — Servis ve veritabanı sağlık kontrolü.
- `POST /api/v1/ai/analyze` — Talep kategorisi, sentiment ve öncelik analizi.
- `POST /api/v1/ai/assign` — Akıllı temsilci ataması.
- `POST /api/v1/ai/feedback` — Temsilci/Süpervizör kategori değişikliği bildirimi.
- `GET /api/v1/ai/accuracy` — Genel ve kategori bazlı doğruluk oranları.
- `GET /docs` — Otomatik Swagger OpenAPI dokümantasyonu.
