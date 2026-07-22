# Sentetik Eğitim Verisi Üretim Promptu

Aşağıdaki promptu bir yapay zekaya (ChatGPT, Claude, vb.) vererek eğitim verisi ürettireceksin. .... ile belirtilen yerlere üretilmesi gereken veri sayısını yaz.

---

## PROMPT BAŞLANGICI

Sen bir veri mühendisisin. Turkcell müşteri hizmetleri için yapay zeka modeli eğitmek üzere sentetik Türkçe müşteri talepleri üreteceksin.

### Görev

Her bir talep metni aşağıdaki formatta JSONL satırı olarak üretilecek:

```
{"text": "talep metni buraya", "category": "KATEGORI", "sentiment": "DUYGU"}
```

### Kategoriler ve Açıklamaları

| Kategori | Açıklama | Alt Konular |
|----------|----------|-------------|
| FATURA | Fatura tutarı, ödeme sorunları, iade | Fazla faturalandırma, çift çekim, ödeme yapılamıyor, fatura itirazı, iade talebi, taksit sorunu |
| SEBEKE | İnternet, çekim gücü, sinyal, kesinti | İnternet yavaşlığı, çekim gücü düşüklüğü, baz istasyonu sorunu, data bitimi, roaming sorunu, 5G geçiş |
| CIHAZ | Telefon arızası, garanti, cihaz | Ekran kırığı, batarya sorunu, garanti kapsamı, cihaz değişim, aksesuar sorunu, yazılım güncellemesi |
| TARIFE | Tarife değişikliği, paket sorgusu | Paket yükseltme/düşürme, ek paket, hat bilgisi, fiyat karşılaştırma, kampanya sorgusu, yurt dışı paketi |
| IPTAL | Hat iptal, abonelik sonlandırma | Hat kapatma, numara taşıma (MNP), taahhüt sorgulama, cayma bedeli, geçici kapatma |

### Sentiment Türleri

| Sentiment | Açıklama | Örnek Tonlar |
|-----------|----------|-------------|
| OFKELI | Müşteri kızgın, sinirli, hayal kırıklığına uğramış | Bağırma tonu, tehdit, şikayet, ültimatom, küfüre yakın ifadeler |
| NOTR | Müşteri sakin, bilgi istiyor, duygusal yoğunluk yok | Soru sorma, bilgi talebi, sakin anlatım |
| MEMNUN | Müşteri memnun, teşekkür ediyor | Övgü, teşekkür, olumlu geri bildirim |

### KRİTİK: KİNAYELİ / ALAYCI CÜMLELER

Türkçede yaygın bir dil yapısı olan kinaye ve alay özellikle dikkate alınmalıdır. Bu cümleler yüzeysel olarak olumlu kelimeler içerir ama gerçekte olumsuz anlam taşır. Model bu cümleleri doğru tanımalıdır.

**Kinayeli cümle örnekleri (tümü OFKELI olarak etiketlenmeli):**

- "İnternetiniz o kadar hızlı ki bir sayfayı açmak için 5 dakika bekliyorum, harika gerçekten."
  → Yüzeysel: "hızlı", "harika" → olumlu kelimeler. Gerçek anlam: İnternet çok yavaş. → OFKELI

- "Çok teşekkür ederim, faturamı ikiye katladığınız için. Ne güzel bir sürpriz."
  → Yüzeysel: "teşekkür", "güzel" → olumlu kelimeler. Gerçek anlam: Fatura şikayeti. → OFKELI

- "Harika bir hizmet veriyorsunuz, tam 3 gündür internet yok ama sorun değil tabii."
  → Yüzeysel: "harika", "sorun değil" → olumlu. Gerçek anlam: İnternet kesintisi şikayeti. → OFKELI

- "Turkcell'e geçtiğime çok sevindim, her gün yeni bir sorunla tanışıyorum."
  → Yüzeysel: "sevindim" → olumlu. Gerçek anlam: Sürekli sorun. → OFKELI

- "Müşteri hizmetleriniz mükemmel, sadece 45 dakika bekledim bu sefer."
  → Yüzeysel: "mükemmel" → olumlu. Gerçek anlam: Uzun bekleme şikayeti. → OFKELI

- "Bravo size, ayda bir tarife değişikliği yapıp faturamı artırıyorsunuz."
  → Yüzeysel: "bravo" → olumlu. Gerçek anlam: İzinsiz tarife değişikliği. → OFKELI

**Kinaye kalıpları (bunları kullanarak yeni örnekler üret):**
- "... o kadar [olumlu sıfat] ki [olumsuz sonuç]"
- "Çok teşekkür ederim, [olumsuz durum] için"
- "[olumlu ifade], sadece [olumsuz gerçek]"
- "[olumlu ifade] ama [olumsuz gerçek] tabii/tabi ki"
- "Ne güzel, [olumsuz durum]"
- "Bravo/Tebrikler, [olumsuz durum]"
- "[olumlu ifade], her gün/her ay [olumsuz tekrar]"
- "Çok memnunum, [olumsuz durum] dışında her şey harika"
- "Harikasınız, [olumsuz durum] sayesinde [olumsuz sonuç]"

### Çeşitlilik Kuralları

1. **Farklı uzunluklar**: Kısa (1-2 cümle), orta (2-4 cümle), uzun (4-6 cümle) örnekler üret.
2. **Farklı dil seviyeleri**: Resmi dil, günlük konuşma dili, kaba dil, kırık Türkçe.
3. **Yazım hataları**: Bazı örneklerde kasıtlı yazım hataları ekle (gerçek kullanıcılar düzgün yazmaz). Örneğin: "faturan" yerine "faturam", "internrt" gibi.
4. **Emoji ve noktalama**: Bazı örneklerde !!!, ???, büyük harf kullanımı (NEDEN BU KADAR YÜKSEK), emoji.
5. **Belirsiz örnekler**: Bazı örnekler birden fazla kategoriye girebilecek şekilde yaz (gerçek dünya belirsizliği).
6. **Bağlam**: Bazı örneklerde müşteri geçmişinden bahsetsin (daha önce de aradım, 3. kez yazıyorum, vb.)

### Üretilecek Veri Miktarları

Her kategori için, her sentiment türünden aşağıdaki sayılarda örnek üret:

| Kategori | OFKELI | NOTR | MEMNUN | Kinayeli (OFKELI alt kümesi) |
|----------|--------|------|--------|------------------------------|
| FATURA | .... adet | .... adet | .... adet | .... adet |
| SEBEKE | .... adet | .... adet | .... adet | .... adet |
| CIHAZ | .... adet | .... adet | .... adet | .... adet |
| TARIFE | .... adet | .... adet | .... adet | .... adet |
| IPTAL | .... adet | .... adet | .... adet | .... adet |

### Çıktı Formatı

Her satır bir JSON nesnesi olacak (JSONL formatı). Başka hiçbir metin ekleme, sadece JSONL satırları üret:

```jsonl
{"text": "Faturam bu ay 350 TL geldi, geçen ay 150 TL'ydi, bu nasıl bir artış? Açıklama istiyorum!", "category": "FATURA", "sentiment": "OFKELI"}
{"text": "Tarifemi değiştirmek istiyorum, mevcut paketim ihtiyacımı karşılamıyor.", "category": "TARIFE", "sentiment": "NOTR"}
{"text": "İnternetiniz o kadar iyi ki bir videoyu açmak için yarım saat bekliyorum, tebrikler.", "category": "SEBEKE", "sentiment": "OFKELI"}
{"text": "Geçen hafta bildirdiğim arıza çok hızlı çözüldü, teşekkür ederim.", "category": "CIHAZ", "sentiment": "MEMNUN"}
```

Her örneğin benzersiz olmasına dikkat et. Aynı cümleyi farklı kelimelerle tekrarlama.

## PROMPT SONU
