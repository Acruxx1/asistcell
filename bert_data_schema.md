# BERT Fine-Tune — Veri Formatı ve Model Spesifikasyonu

## Base Model

- Model: `dbmdz/bert-base-turkish-cased` (BERTurk)
- HuggingFace: https://huggingface.co/dbmdz/bert-base-turkish-cased
- Max token uzunluğu: 512

## İki Ayrı Model Eğitilecek

### 1. Kategori Sınıflandırma Modeli

**Girdi (input):**
| Kolon | Tip | Açıklama |
|-------|-----|----------|
| `text` | string | Talep başlığı + açıklama metni birleştirilmiş |

**Çıktı (output):**
| Kolon | Tip | Olası Değerler |
|-------|-----|----------------|
| `label` | int | 0, 1, 2, 3, 4 |

**Label mapping:**
```json
{
  "FATURA": 0,
  "SEBEKE": 1,
  "CIHAZ": 2,
  "TARIFE": 3,
  "IPTAL": 4
}
```

**Eğitim verisi formatı (JSONL):**
```jsonl
{"text": "Faturam bu ay 350 TL geldi, geçen ay 150 TL'ydi", "label": 0}
{"text": "Evde internet sürekli kopuyor", "label": 1}
{"text": "Telefonumun ekranı çatladı, garanti kapsamında mı?", "label": 2}
{"text": "Tarifemi değiştirmek istiyorum", "label": 3}
{"text": "Hattımı iptal etmek istiyorum", "label": 4}
```

---

### 2. Sentiment Analiz Modeli

**Girdi (input):**
| Kolon | Tip | Açıklama |
|-------|-----|----------|
| `text` | string | Talep başlığı + açıklama metni birleştirilmiş |

**Çıktı (output):**
| Kolon | Tip | Olası Değerler |
|-------|-----|----------------|
| `label` | int | 0, 1, 2 |

**Label mapping:**
```json
{
  "OFKELI": 0,
  "NOTR": 1,
  "MEMNUN": 2
}
```

**Eğitim verisi formatı (JSONL):**
```jsonl
{"text": "Bu nasıl fatura! 350 TL ne demek, kabul etmiyorum!", "label": 0}
{"text": "Tarifem hakkında bilgi almak istiyorum", "label": 1}
{"text": "Sorunum çok hızlı çözüldü, teşekkür ederim", "label": 2}
```

---

## Ham Veriden Eğitim Verisine Dönüşüm

Üretilen ham veri şu formatta olacak:
```jsonl
{"text": "...", "category": "FATURA", "sentiment": "OFKELI"}
```

Bu veri iki ayrı eğitim dosyasına dönüştürülecek:

1. **category_train.jsonl**: `category` → `label` (0-4) olarak map'lenir
2. **sentiment_train.jsonl**: `sentiment` → `label` (0-2) olarak map'lenir

Aynı `text` her iki dosyada da bulunur çünkü her metin hem bir kategoriye hem bir sentiment'e sahiptir.

---

## Eğitim Parametreleri (Önerilen)

| Parametre | Değer |
|-----------|-------|
| Epochs | 3-5 |
| Batch size | 16 |
| Learning rate | 2e-5 |
| Max sequence length | 256 (talep metinleri genelde kısa) |
| Warmup steps | %10 (toplam adımların) |
| Weight decay | 0.01 |
| Train/Test split | %80 / %20 |
| Metric | F1-score (weighted) |

---

## Önerilen Minimum Veri Miktarları

BERT fine-tune için, pre-trained model zaten Türkçeyi bildiği için çok fazla veriye gerek yok. Ancak dengesiz veri seti modelin performansını düşürür. Önerilen minimum miktarlar:

### Kategori verileri (her kategori için):
- Her kategoride toplamda en az **100** örnek olmalı.
- Sentiment dağılımı: ~%50 OFKELI, ~%35 NOTR, ~%15 MEMNUN (gerçek dünya dağılımını yansıtır — müşteri hizmetlerine genelde şikayet gelir).
- Her kategoride en az **15-20 kinayeli** örnek olmalı.

### Toplam hedef:
- 5 kategori × 100 örnek = minimum **500** örnek
- İdeal: 5 kategori × 150 örnek = **750** örnek
- Her durumda kinayeli örnekler toplamda en az **75-100** adet olmalı

### Test seti:
- Toplam verinin %20'si test için ayrılacak
- Test setinde her kategori ve her sentiment dengeli olmalı
