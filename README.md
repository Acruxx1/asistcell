# 🚀 AsistCell — Akıllı Müşteri Hizmetleri Monorepo Sistemi (Turkcell CodeNight 2026)

[![Docker Compose](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-CUDA_12.4-orange.svg)](https://pytorch.org/)

**AsistCell**, Turkcell CodeNight 2026 yarışması için geliştirilmiş, müşteri destek taleplerini yapay zeka (LLM & Fine-Tuned BERTurk) ile otomatik kategorize eden, duygu analizini gerçekleştiren, en uygun müşteri temsilcisine atayan ve tahmin doğruluğunu anlık takip eden ölçeklenebilir bir **Monorepo Mikroservis Mimarisi** sistemidir.

---

## 🏛️ Monorepo Proje Yapısı

Projede mikroservisler, frontend arayüzü ve dokümanlar tek bir merkezi monorepo altında toplanmıştır:

```text
assistcell/
├── docker-compose.yml           # Tüm mikroservisleri ve veritabanını orkestre eden ana Docker Compose
├── README.md                    # Sistem genel kurulum ve ana çalıştırma dokümanı
├── docs/                        # Proje içi teknik dokümanlar ve veri şemaları
│   ├── bert_data_schema.md
│   └── data_generation_prompt.md
├── services/
│   ├── ai-service/              # AI Mikroservisi (FastAPI + LLM + BERTurk + PyTorch CUDA)
│   │   ├── app/                 # FastAPI modülleri
│   │   ├── data/                # Sentetik veri seti (JSONL)
│   │   ├── llm_models/          # GGUF LLM model dosyası
│   │   ├── trained_models/      # Fine-tuned BERTurk model ağırlıkları
│   │   ├── scripts/             # Eğitim ve E2E test scriptleri
│   │   ├── Dockerfile           # UV tabanlı multi-stage Dockerfile
│   │   ├── pyproject.toml       # Bağımlılıklar ve PyTorch CUDA ayarları
│   │   ├── README.md            # AI Servisi özel dokümantasyonu
│   │   └── .dockerignore
│   ├── identity-service/        # Kullanıcı & Temsilci Yönetim Mikroservisi
│   │   └── README.md
│   └── ticket-service/          # Müşteri Destek Talepleri Mikroservisi
│       └── README.md
└── frontend/                    # Web Destek Arayüzü (React / Next.js)
    └── README.md
```

---

## ⚡ Sistem Kurulumu ve Tek Komutla Çalıştırma (Docker Compose)

Sistemin tamamını (tüm mikroservisler ve veritabanları ile birlikte) herhangi bir başka bilgisayara kopyaladığınızda **hiçbir ortam veya paket bağımlılığı sorunu olmadan** çalıştırmak için kök dizinde şu tek komutu çalıştırmanız yeterlidir:

```bash
docker compose up --build -d
```

### 📡 Mikroservis Port Eşleşmeleri

| Servis Adı | Klasör Yolu | Port | Açıklama |
|------------|-------------|------|----------|
| **AI Service** | `./services/ai-service` | **8003** | Talep analizi, LLM/BERT orkestrasyonu, temsilci ataması ve doğruluk takibi |
| **AI DB (PostgreSQL)** | - | **5435** | AI servisinin tahmin ve doğruluk verilerini saklayan PostgreSQL 15 |
| **Identity Service** | `./services/identity-service` | **8001** | Kullanıcı yetkilendirme ve temsilci profilleri |
| **Ticket Service** | `./services/ticket-service` | **8002** | Müşteri destek biletleri ve aktif talep durumları |
| **Frontend** | `./frontend` | **3000** | Müşteri temsilcisi ve yönetici web arayüzü |

---

## 🧪 Canlı Docker Tüm Sistem E2E Testi

Sistem Docker üzerinde ayağa kalktıktan sonra tüm mikroservis uç noktalarını canlı olarak test etmek için:

```bash
uv run python services/ai-service/scripts/test_docker_master_e2e.py
```

Bu test scripti sırasıyla:
1. `GET /api/v1/ai/health` ile servis ve veritabanı durumunu,
2. `POST /api/v1/ai/analyze` ile talep analizini,
3. PostgreSQL `ai-db` konteyneri içerisindeki veri kalıcılığını,
4. `POST /api/v1/ai/assign` ile akıllı temsilci atamasını,
5. `POST /api/v1/ai/feedback` ile geribildirim güncellemesini,
6. `GET /api/v1/ai/accuracy` ile canlı doğruluk oranlarını %100 canlı test eder.

---

## ❓ Mimari Hakkında: Her Servisin Kendi `uv` Paket Yöneticisi Olmalı Mı?

**Evet, mikroservis mimarisinin temel ilkesi "Servis Bağımsızlığı (Decoupling)"dır:**

1. **Bağımsız Bağımlılık Yönetimi (Service Isolation)**:
   - **AI Servisi**: PyTorch CUDA (`torch` 2.4 GB), `transformers` ve `scikit-learn` gibi ağır yapay zeka kütüphanelerine ihtiyaç duyar.
   - **Identity veya Ticket Servisleri**: Sadece hafif REST API paketlerine (`fastapi`, `sqlalchemy`) ihtiyaç duyar.
   - Her servisin kendi `pyproject.toml` (veya `uv`) yapılandırması olması sayesinde Identity servisi gereksiz yere 2.4 GB PyTorch paketini **indirmez**. Her Docker imajı minimal, hızlı ve çakışmasız derlenir.

2. **Docker İle Derleme (Production)**:
   - `docker compose up --build -d` çalıştırıldığında Docker, her servisin kendi klasöründeki `Dockerfile`'ı çalıştırır. Her servis kendi sanal ortamına (`.venv`) kendi `uv` paketlerini indirir.

3. **Yerel Geliştirme (Local Development)**:
   - Bir geliştirici sadece tek bir servis üzerinde çalışmak istediğinde (örneğin AI servisi), `cd services/ai-service` yapıp `uv pip install -e .` komutunu vererek sadece o servisi geliştirebilir.

---

## 📖 Servis Özel Dokümantasyonları
- [AI Service Dokümantasyonu](services/ai-service/README.md)
- [Identity Service Dokümantasyonu](services/identity-service/README.md)
- [Ticket Service Dokümantasyonu](services/ticket-service/README.md)
- [Frontend Dokümantasyonu](frontend/README.md)
