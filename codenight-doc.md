TURKCELL CODENIGHT 2026
FİNAL
────────────────────────────────────────
AsistCell — Turkcell Akıllı Müşteri Deneyimi Platformu
Mimari Mikroservis (zorunlu)
Backend Zorunlu (serbest dil/framework)
Veritabanı Servis başına ayrı DB (zorunlu)
Frontend Web veya Mobil (en az 1 platform)
Deployment Docker Compose (zorunlu)

Turkcell CodeNight 2026 — FİNAL AsistCell
1. Proje Tanımı
Türkiye'nin 7 bölgesinden finale kalan takımlar olarak, Turkcell'in müşteri hizmetleri
operasyonunu uçtan uca dijitalleştiren, yapay zeka destekli, mikroservis mimarili bir müşteri
deneyimi platformu geliştireceksiniz. Bu final case'inde tek bir uygulama değil, birbiriyle
konuşan bir sistem ekosistemi inşa edeceksiniz.
AsistCell dört bağımsız mikroservisten oluşur: kimlik ve yetki yönetimi (Identity), talep yaşam
döngüsü (Ticket), yapay zeka analiz motoru (AI) ve temsilci motivasyon sistemi (Gamification).
Servisler bir API Gateway arkasında çalışır ve tüm sistem Docker Compose ile tek komutta
ayağa kalkar.
1.1 Senaryo
Turkcell müşteri hizmetlerine her gün yüz binlerce talep ulaşır: fatura itirazları, şebeke
sorunları, cihaz arızaları, tarife değişiklikleri, iptal istekleri. Bu taleplerin doğru kategoriye
ayrılması, aciliyetine göre önceliklendirilmesi ve en uygun temsilciye yönlendirilmesi kritik
öneme sahiptir. Yanlış yönlendirilen bir talep, müşteri memnuniyetsizliği ve operasyonel kayıp
demektir.
AsistCell bu süreci akıllı hale getirir: müşteri talebini yazdığı anda yapay zeka talebi analiz
eder, kategorisini belirler, duygu tonunu ölçer, öncelik atar ve en uygun temsilciye yönlendirir.
Temsilciler çözdükçe puan ve rozet kazanır, liderlik tablosunda yükselir. Süpervizörler tüm
operasyonu ve yapay zekanın doğruluk oranını tek ekrandan izler.
1.2 Kullanıcı Rolleri
Rol Kim? Ne Yapar?
Müşteri Turkcell abonesi Talep oluşturur, durumunu takip
eder, temsilciyle mesajlaşır,
çözümü puanlar
Temsilci Müşteri hizmetleri çalışanı Atanan talepleri çözer, müşteriyle
mesajlaşır, puan ve rozet kazanır
Süpervizör Operasyon yöneticisi Dashboard izler, SLA ve AI
doğruluğunu takip eder, manuel
atama yapabilir
Admin Sistem yöneticisi Temsilci/süpervizör hesapları
oluşturur, rol yönetir, audit log görür
Sayfa 3

Turkcell CodeNight 2026 — FİNAL AsistCell
2. Mimari Gereksinimler
2.1 Zorunlu Mikroservisler
Sistem en az 4 bağımsız mikroservis ve 1 API Gateway'den oluşmalıdır:
┌─────────────────┐
Frontend ─────▶ │ API GATEWAY │
└────────┬────────┘
┌────────────┬────────┴────────┬───────────┐
▼ ▼ ▼ ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌────────────┐
│Identity │ │ Ticket │ │ AI │ │Gamification│
│ Service │ │ Service │ │ Service │ │ Service │
└────┬────┘ └────┬────┘ └────┬────┘ └─────┬──────┘
▼ ▼ ▼ ▼
[DB-1] [DB-2] [DB-3] [DB-4]
Servis Sorumluluk
API Gateway Tek giriş noktası. Routing, rate limiting, JWT doğrulama. Hazır
gateway (Kong, Ocelot, Spring Cloud Gateway, Express Gateway)
veya kendi yazdığınız reverse proxy kabul edilir.
Identity Service Kayıt, giriş, token yönetimi, rol/yetki, audit log, hesap kilitleme.
Ticket Service Talep yaşam döngüsü, mesajlaşma, SLA takibi, müşteri puanlaması.
AI Service Kategori sınıflandırma, sentiment analizi, akıllı temsilci ataması.
Gamification Service Puan, rozet, seviye, liderlik tablosu. Event ile tetiklenir.
2.2 Mimari Kurallar
• Database-per-service: Her servis kendi veritabanına sahip olmalıdır. Bir servis başka
servisin veritabanına doğrudan erişemez. DB tipi servise göre serbesttir (örn: Identity
için PostgreSQL, Gamification için Redis+PostgreSQL).
• Servisler arası iletişim: REST çağrıları minimum kabul edilir. Message queue
(RabbitMQ, Redis pub/sub, Kafka) kullanımı tercih edilir ve ekstra değerlendirilir.
• Bağımsızlık: Bir servis çöktüğünde diğer servisler çalışmaya devam etmelidir.
Örneğin AI Service kapalıyken talep oluşturulabilmeli (kategori 'Belirsiz' olarak
işaretlenir, manuel atamaya düşer).
• Docker Compose: Tüm sistem (servisler + veritabanları + gateway) docker compose
up komutuyla ayağa kalkmalıdır. Bu final seviyesinde zorunludur, bonus değildir.
• Her servisin kendi README'si olmalı: sorumluluk, endpoint listesi, environment
değişkenleri.
Sayfa 4

| Turkcell CodeNight 2026 — FİNAL  |     |     |     | AsistCell  |
| -------------------------------- | --- | --- | --- | ---------- |
3. Identity Service — Fonksiyonel Gereksinimler
3.1 Kayıt ve Giriş
•  Müşteri kaydı: Turkcell GSM numarası + OTP doğrulama (simülasyon: sabit kod
1234). Kayıt sırasında alınacak alanlar: ad, soyad, GSM, e-posta (opsiyonel).
•  Temsilci ve süpervizör hesapları: Admin tarafından oluşturulur, e-posta + şifre ile giriş
yapar. Temsilci oluştururken uzmanlık alanları atanır (Fatura, Şebeke, Cihaz, Tarife,
İptal — birden fazla seçilebilir).
•  Şifre politikası: minimum 8 karakter, en az 1 büyük harf, 1 rakam, 1 özel karakter.
Politika ihlalinde hangi kuralın ihlal edildiğini belirten net hata mesajı dönmelidir (örn:
'Şifre en az 1 büyük harf içermelidir').
•  Şifreler bcrypt veya argon2 ile hash'lenmelidir. Düz metin veya MD5/SHA1 kabul
edilmez.
•  Hesap kilitleme: 5 başarısız giriş denemesinde hesap 15 dakika kilitlenir. Kilitli
hesaba giriş denemesinde kalan süre bilgisi dönmelidir.
3.2 Token Yönetimi
•  Access token: JWT, 15 dakika geçerlilik. Payload'da: user_id, rol, uzmanlık alanları
(temsilci ise).
•  Refresh token: 7 gün geçerlilik, veritabanında saklanır.
•  Token rotation: Refresh token kullanıldığında yeni refresh token üretilir, eskisi
geçersiz kılınır. Geçersiz kılınmış bir refresh token tekrar kullanılmaya çalışılırsa o
kullanıcının tüm oturumları sonlandırılır (token theft koruması).
•  Logout: refresh token geçersiz kılınır.
3.3 Rol ve Yetki Matrisi
Aşağıdaki yetki matrisi endpoint seviyesinde uygulanmalıdır. Yetkisiz erişim denemesi 403
dönmeli ve audit log'a yazılmalıdır:
| İşlem            | Müşteri  | Temsilci  | Süpervizör  | Admin  |
| ---------------- | -------- | --------- | ----------- | ------ |
| Talep oluşturma  | ✓        | –         | –           | –      |
Kendi taleplerini görme
|                                    | ✓   | ✓ (atanan)  | ✓ (tümü)  | ✓ (tümü)  |
| ---------------------------------- | --- | ----------- | --------- | --------- |
| Talep durumu değiştirme            | –   | ✓           | ✓         | –         |
| Manuel temsilci ataması            | –   | –           | ✓         | –         |
| Kategori değiştirme (AI override)  | –   |             |           | –         |
|                                    |     | ✓           | ✓         |           |
| Dashboard görüntüleme              | –   | –           | ✓         | ✓         |
| Temsilci hesabı oluşturma          | –   | –           | –         | ✓         |
| Audit log görüntüleme              | –   | –           | –         | ✓         |
3.4 Audit Log
Aşağıdaki işlemler audit log'a kaydedilmelidir:
•  Başarılı ve başarısız giriş denemeleri
Sayfa 5

Turkcell CodeNight 2026 — FİNAL AsistCell
• Hesap kilitlenmesi
• Rol değişiklikleri
• Yetkisiz erişim denemeleri (403)
• Talep silme ve kritik durum değişiklikleri
Her log kaydında bulunması gereken alanlar: kim (user_id), ne (işlem tipi), ne zaman
(timestamp), nereden (IP), sonuç (başarılı/başarısız), detay (ilgili kaynak id'si).
Sayfa 6

Turkcell CodeNight 2026 — FİNAL  AsistCell
4. Ticket Service — Fonksiyonel Gereksinimler
4.1 Talep Oluşturma
•  Zorunlu alanlar: başlık (5-100 karakter), açıklama (minimum 20 karakter), kanal (APP
veya WEB).
•  Talep oluşturulduğunda otomatik olarak AI Service'e gönderilir: kategori, sentiment
ve öncelik atanır.
•  AI Service erişilemez durumdaysa talep yine oluşturulmalı (kategori: BELIRSIZ,
öncelik: ORTA) ve manuel atama kuyruğuna düşmelidir.
•  Talep numarası: Tüm sistemde benzersiz, okunabilir format (örn: TCK-2026-000123).
4.2 Talep Yaşam Döngüsü
Talep durumları ve geçiş kuralları aşağıdaki state machine'e uymalıdır. Kural dışı geçiş
denemesi 422 hatası dönmelidir:
| Mevcut Durum  | Hedef Durum  | Kim Yapabilir  | Koşul                |
| ------------- | ------------ | -------------- | -------------------- |
| YENI          | ATANDI       | Sistem (AI) /  | Temsilci belirlendi  |
Süpervizör
| ATANDI  | ISLEMDE  | Temsilci  | Temsilci işe  |
| ------- | -------- | --------- | ------------- |
başladı
| ISLEMDE  | MUSTERI_BEKLENIYOR  | Temsilci  |     |
| -------- | ------------------- | --------- | --- |
Müşteriden bilgi
istendi
| MUSTERI_BEKLENIYOR  | ISLEMDE  | Sistem    | Müşteri yanıt verdi  |
| ------------------- | -------- | --------- | -------------------- |
| ISLEMDE             | COZULDU  | Temsilci  | Çözüm notu           |
zorunlu
| COZULDU  | KAPANDI  | Müşteri / Sistem  | Müşteri onayı veya  |
| -------- | -------- | ----------------- | ------------------- |
48 saat
| COZULDU  | ISLEMDE  | Müşteri  | Müşteri çözümü  |
| -------- | -------- | -------- | --------------- |
reddetti
4.3 Kategori ve Öncelik
•  Kategoriler: FATURA, SEBEKE, CIHAZ, TARIFE, IPTAL, BELIRSIZ. Kategori AI
tarafından atanır; temsilci veya süpervizör değiştirebilir.
•  Temsilci kategori değiştirdiğinde bu değişiklik AI Service'e bildirilmelidir (doğruluk
metriği için).
•  Öncelik seviyeleri: DUSUK, ORTA, YUKSEK, KRITIK. AI sentiment analizine göre
otomatik atanır: Öfkeli → minimum YUKSEK. Süpervizör manuel değiştirebilir.
4.4 SLA Kuralları
| Öncelik  | SLA Süresi  | Aşım Durumunda  |     |
| -------- | ----------- | --------------- | --- |
KRITIK  1 saat  Talep kırmızı işaretlenir, süpervizör panelinde
en üstte görünür
| YUKSEK  | 4 saat  | Talep turuncu işaretlenir  |     |
| ------- | ------- | -------------------------- | --- |
Sayfa 7

Turkcell CodeNight 2026 — FİNAL AsistCell
ORTA 24 saat Görsel uyarı
DUSUK 72 saat Görsel uyarı
SLA süresi talep oluşturma anından itibaren sayılır. COZULDU durumuna geçince durur.
Kalan SLA süresi hem temsilci hem süpervizör ekranlarında görünür olmalıdır.
4.5 Talep İçi Mesajlaşma
• Müşteri ve atanan temsilci talep üzerinden mesajlaşabilmelidir (thread yapısı).
• Her mesajda: gönderen, zaman damgası, içerik. Mesajlar kronolojik sırayla gösterilir.
• Temsilci mesaj yazdığında durum MUSTERI_BEKLENIYOR'a çekilebilir; müşteri
yanıt verdiğinde otomatik ISLEMDE'ye döner.
4.6 Müşteri Puanlaması
• Talep KAPANDI durumuna geçtikten sonra müşteri 1-5 yıldız puan ve opsiyonel
yorum verebilir.
• Puanlama tek seferliktir, değiştirilemez.
• Puan verildiğinde Gamification Service'e event gönderilir.
Sayfa 8

Turkcell CodeNight 2026 — FİNAL AsistCell
5. AI Service — Fonksiyonel Gereksinimler
Bu servis final case'inin kalbidir. Üç görevi vardır ve her üçü de zorunludur.
5.1 Görev 1: Kategori Sınıflandırma
• Girdi: talep başlığı + açıklama metni. Çıktı: kategori (FATURA, SEBEKE, CIHAZ,
TARIFE, IPTAL) + güven skoru (0.0-1.0).
• Güven skoru 0.60'ın altındaysa kategori BELIRSIZ dönmeli, talep manuel atama
kuyruğuna düşmelidir.
• Yaklaşım serbesttir: (a) kendi eğittiğiniz klasik ML modeli (TF-IDF + Naive
Bayes/Logistic Regression, scikit-learn vb.), (b) kural tabanlı + ML hibrit, (c) LLM API
entegrasyonu (OpenAI, Anthropic, yerel model). Hepsi kabul edilir.
• Kendi veri setinizle model eğiten takımlar ekstra değerlendirilir. Bu durumda eğitim
verinizi (etiketli örnek talepler) repository'de paylaşmanız ve README'de eğitim
sürecini anlatmanız gerekir.
• Eğitim/test verisini kendiniz oluşturacaksınız: gerçekçi Türkçe talep metinleri (örn:
'Faturam bu ay iki katı geldi, açıklama istiyorum', 'Evde çekim gücü çok düşük, sürekli
kesiliyor'). Minimum 100 örnek önerilir; AI araçlarıyla üretebilirsiniz.
5.2 Görev 2: Sentiment Analizi
• Girdi: talep metni. Çıktı: OFKELI, NOTR, MEMNUN.
• OFKELI sentiment tespit edildiğinde talep önceliği otomatik olarak minimum
YUKSEK'e çekilmelidir.
• Sentiment sonucu temsilci ekranında görsel olarak gösterilmelidir (renk/ikon),
böylece temsilci konuşma tonunu ayarlayabilir.
5.3 Görev 3: Akıllı Temsilci Ataması
Kategorisi belirlenen talep, uygun temsilciye otomatik atanmalıdır. Atama bir skorlama
algoritmasına dayanmalıdır. Örnek formül (kendi formülünüzü tasarlayabilirsiniz):
skor = (uzmanlik_eslesme × 0.5) + (bosluk_orani × 0.3) + (performans × 0.2)
• uzmanlik_eslesme: Temsilcinin uzmanlık alanı talep kategorisiyle eşleşiyorsa 1,
eşleşmiyorsa 0.
• bosluk_orani: 1 - (aktif talep sayısı / maksimum kapasite). Maksimum kapasite
temsilci başına 10 aktif talep kabul edilebilir.
• performans: Temsilcinin ortalama müşteri puanı / 5.
• En yüksek skorlu temsilciye atama yapılır. Hiçbir temsilcide kapasite yoksa talep
kuyruğa alınır ve kapasite açıldığında atanır.
• Süpervizör her zaman manuel atama yapabilir (AI atamasını override eder).
5.4 Doğruluk Takibi
• Temsilci veya süpervizör AI'ın atadığı kategoriyi değiştirirse bu 'yanlış sınıflandırma'
olarak kaydedilmelidir.
• Süpervizör dashboard'unda AI doğruluk oranı gösterilmelidir: doğru sınıflandırma /
toplam sınıflandırma × 100.
• Kategori bazlı doğruluk kırılımı (hangi kategoride ne kadar isabetli) ekstra
değerlendirilir.
Sayfa 9

Turkcell CodeNight 2026 — FİNAL AsistCell
Sayfa 10

Turkcell CodeNight 2026 — FİNAL  AsistCell
6. Gamification Service — Fonksiyonel
Gereksinimler
Temsilcilerin motivasyonunu artıran puan, rozet, seviye ve liderlik sistemi. Bu servis Ticket
Service'ten gelen event'lerle çalışır — doğrudan çağrı değil, olay tabanlı mimari beklenir.
6.1 Puan Tablosu
| Olay                           |     | Puan  | Koşul              |
| ------------------------------ | --- | ----- | ------------------ |
| Talep çözüldü (COZULDU)        |     | +10   | Her çözüm          |
| Hızlı çözüm bonusu             |     | +5    | 30 dakikadan kısa  |
| Müşteri 5 yıldız verdi         |     | +10   | Puanlama sonrası   |
| Müşteri 4 yıldız verdi         |     | +5    | Puanlama sonrası   |
| KRITIK öncelikli talep çözümü  |     | +15   | SLA içinde         |
| SLA aşımı                      |     | -5    | Her aşım           |
| Müşteri çözümü reddetti        |     | -3    | COZULDU →          |
ISLEMDE
6.2 Rozetler
| Rozet            | Kazanılma Koşulu                      |     |     |
| ---------------- | ------------------------------------- | --- | --- |
| İlk Adım         | İlk talebi çözme                      |     |     |
| Hız Ustası       | 30 dakikanın altında 10 talep çözümü  |     |     |
| Müşteri Dostu    | En az 20 puanlamada 4.5+ ortalama     |     |     |
| Maratoncu        | Bir günde 20 talep çözümü             |     |     |
| Kriz Yöneticisi  | 10 KRITIK talebi SLA içinde çözme     |     |     |
| Uzman            | Tek kategoride 50 talep çözümü        |     |     |
6.3 Seviye Sistemi
| Seviye  | Puan Aralığı   | Görsel                |     |
| ------- | -------------- | --------------------- | --- |
| Bronz   | 0 – 499        | Bronz rozet/çerçeve   |     |
| Gümüş   | 500 – 1.499    | Gümüş rozet/çerçeve   |     |
| Altın   | 1.500 – 2.999  | Altın rozet/çerçeve   |     |
| Platin  | 3.000+         | Platin rozet/çerçeve  |     |
6.4 Liderlik Tablosu ve Profil
•  Günlük ve haftalık liderlik tablosu: ilk 10 temsilci, puan sıralı.
•  Liderlik tablosu gerçek zamanlı veya sayfa yenilemede güncel olmalıdır.
•  Temsilci profil ekranı: toplam puan, seviye, kazanılan rozetler, günlük/haftalık
sıralama, çözülen talep sayısı, ortalama müşteri puanı.
Sayfa 11

Turkcell CodeNight 2026 — FİNAL AsistCell
• Rozet kazanıldığı anda temsilciye görsel bildirim gösterilmelidir (toast/modal).
Sayfa 12

Turkcell CodeNight 2026 — FİNAL AsistCell
7. Süpervizör Dashboard
Süpervizör rolündeki kullanıcılar için operasyonel görünürlük ekranı. Aşağıdaki bileşenler
zorunludur:
• Talep dağılımı: kategori bazlı pasta veya bar grafik (aktif talepler)
• Sentiment dağılımı: öfkeli/nötr/memnun oranları
• SLA uyum oranı: zamanında çözülen / toplam çözülen yüzdesi + SLA aşmış aktif
talepler listesi
• AI doğruluk metriği: kategori sınıflandırma isabet oranı
• Takım performansı tablosu: temsilci bazlı çözülen talep, ortalama çözüm süresi,
ortalama müşteri puanı
• Bekleyen atama kuyruğu: BELIRSIZ kategorili veya kapasite bekleyen talepler,
manuel atama butonu
Sayfa 13

Turkcell CodeNight 2026 — FİNAL AsistCell
8. API Tasarım Beklentisi
Bu dokümanda tüm endpoint listesi verilmemektedir. API'nizi RESTful prensiplere uygun
olarak kendiniz tasarlayacaksınız — tasarım kaliteniz değerlendirme konusudur. Aşağıda
beklentiyi netleştiren örnekler verilmiştir.
8.1 Gateway Routing Örneği
/api/v1/auth/** → Identity Service
/api/v1/tickets/** → Ticket Service
/api/v1/ai/** → AI Service
/api/v1/game/** → Gamification Service
8.2 Örnek Endpointler
Method Endpoint Açıklama
POST /api/v1/tickets Talep oluştur (AI analizi tetiklenir)
POST /api/v1/ai/classify Metin sınıflandırma (Ticket Service çağırır)
GET /api/v1/game/leaderboard?period=daily Günlük liderlik tablosu
GET /api/v1/tickets/:id/messages Talep mesaj thread'i
Geri kalan tüm endpoint'leri kendiniz tasarlayın. Standart response formatı kullanın ({ success,
data, error }) ve API'nizi Swagger/OpenAPI ile dokümante edin.
9. Servisler Arası Event Akışı
Servisler arası iletişimde olay (event) tabanlı tasarım beklenir. Aşağıda bir uçtan uca örnek
verilmiştir; diğer tüm event'leri kendiniz tasarlayıp dokümante edeceksiniz. Event tasarımınız
değerlendirme konusudur.
9.1 Örnek: 'Talep Çözüldü' Akışı
1. Temsilci talebi COZULDU durumuna çeker (Ticket Service) → 2. Ticket Service
'ticket.resolved' event'i yayınlar → 3. Gamification Service event'i dinler, çözüm süresini
hesaplar → 4. Puan ekler (+10, hızlıysa +5) → 5. Rozet koşullarını kontrol eder, kazanıldıysa
'badge.earned' event'i üretir → 6. Frontend'e bildirim yansır.
9.2 Örnek Event Payload
{
"event_type": "ticket.resolved",
"timestamp": "2026-07-18T22:41:03Z",
"payload": {
"ticket_id": "TCK-2026-000123",
"agent_id": "a7f3...",
"category": "FATURA",
"priority": "YUKSEK",
"created_at": "2026-07-18T22:14:50Z",
Sayfa 14

Turkcell CodeNight 2026 — FİNAL AsistCell
"resolved_at": "2026-07-18T22:41:03Z"
}
}
Tasarlamanız gereken diğer olaylara örnekler: talep oluşturuldu, kategori değiştirildi (AI
doğruluk takibi için), müşteri puan verdi, SLA aşıldı. Event'lerinizi README veya ayrı bir
EVENTS.md dosyasında dokümante edin.
Sayfa 15

Turkcell CodeNight 2026 — FİNAL AsistCell
10. Güvenlik Uyarısı
JÜRİ CANLI GÜVENLİK TESTİ YAPACAKTIR
Demo sırasında jüri üyeleri sisteminize kasıtlı saldırı senaryoları deneyecektir. Hazırlıklı
olun.
Denenecek senaryolara örnekler (tam liste değildir):
• SQL injection: form alanlarına ' OR 1=1 -- benzeri girdiler
• Yetkisiz endpoint erişimi: müşteri token'ıyla süpervizör endpoint'i çağırma
• Başka kullanıcının verisine erişim: talep ID değiştirerek başkasının talebini görme
(IDOR)
• Token manipülasyonu: süresi dolmuş veya değiştirilmiş JWT ile istek
• Geçersiz kılınmış refresh token'ın yeniden kullanımı
• XSS: mesaj içeriğine script etiketi enjeksiyonu
• Brute-force: ardışık hızlı giriş denemeleri (rate limit testi)
Sayfa 16

Turkcell CodeNight 2026 — FİNAL AsistCell
11. Kullanıcı Akışları ve Demo Senaryosu
11.1 Müşteri Akışı
1. GSM + OTP ile giriş → 2. Talep oluştur ('Faturam iki katı geldi, bu kabul edilemez!') → 3.
AI analizi: kategori FATURA, sentiment OFKELI, öncelik YUKSEK → 4. Uygun temsilciye
otomatik atama → 5. Talep durumunu ve mesajları takip et → 6. Çözüm sonrası 1-5 yıldız
puanla.
11.2 Temsilci Akışı
1. Panele giriş → 2. Atanan talepleri öncelik sıralı gör → 3. Talebi aç: AI'ın kategori + sentiment
analizi görünür → 4. Müşteriyle mesajlaş → 5. Çözüm notuyla kapat → 6. Puan ve rozet kazan,
liderlik tablosunda yüksel.
11.3 Zorunlu Demo Senaryosu
Sunumunuzda aşağıdaki uçtan uca akışı canlı göstermeniz zorunludur:
1. docker compose up ile tüm sistemi ayağa kaldır → 2. Müşteri olarak öfkeli bir talep oluştur
→ 3. AI'ın kategori + sentiment + öncelik atamasını göster → 4. Talebin doğru temsilciye
atandığını göster → 5. Temsilci olarak talebi çöz → 6. Puanın liderlik tablosuna yansıdığını
göster → 7. Bir servisi kapat (docker stop) ve sistemin geri kalanının çalışmaya devam ettiğini
kanıtla → 8. Jürinin güvenlik testlerine hazır ol.
7. adım (servis kapatma) final jürisinin en çok önem verdiği andır: mikroservis
mimarinizin gerçekten bağımsız çalıştığını burada kanıtlarsınız.
Sayfa 17

Turkcell CodeNight 2026 — FİNAL AsistCell
12. Değerlendirme Kriterleri
Toplam puan 100 üzerinden hesaplanır. Final değerlendirmesi 6 kategoride yapılır:
Kategori Ağırlık Değerlendirme Detayı
Mimari ve Kod Kalitesi 25 puan Mikroservis bağımsızlığı, database-per-service
uyumu, event tasarımı, gateway kurgusu, clean
code, SOLID, anlamlı commit geçmişi
Fonksiyonellik 25 puan Dört servisin zorunlu özelliklerinin çalışması: AI
sınıflandırma + sentiment + atama, talep yaşam
döngüsü, gamification kuralları, edge case yönetimi
Güvenlik 15 puan Jüri güvenlik testlerinden geçme, token rotation, rol
yetki matrisi uyumu, audit log, rate limiting
UI/UX Kalitesi 10 puan Görsel tutarlılık, responsive tasarım,
loading/error/empty state, kullanıcı deneyimi akışı
Test ve Dokümantasyon 10 puan Unit/integration test, Swagger/OpenAPI,
README'ler, EVENTS.md, AI yaklaşım dokümanı
Sunum ve Canlı Demo 15 puan Zorunlu demo senaryosunun eksiksiz gösterimi
(servis kapatma dahil), mimari anlatımı, teknik
kararların savunulması
12.1 Bonus Puanlama (+20 puan)
Aşağıdaki her özellik ek puan getirir. Toplam bonus 20 puanı aşamaz.
• Kendi eğittiğiniz ML modeli (eğitim verisi + süreç dokümante edilmiş) (+8)
• Message queue ile event iletimi (RabbitMQ, Kafka, Redis pub/sub) (+5)
• Kategori bazlı AI doğruluk kırılımı (süpervizör panelinde) (+3)
• Gerçek zamanlı bildirimler (WebSocket/SSE: yeni talep, rozet kazanımı, liderlik
güncellemesi) (+2)
• CI/CD pipeline (GitHub Actions vb.) (+2)
Sayfa 18

Turkcell CodeNight 2026 — FİNAL AsistCell
13. Kurallar ve Diskalifiye Koşulları
13.1 Genel Kurallar
• Takım: 3 kişi, değiştirilemez
• Tüm takımlar aynı case'i çözer
• AI araçları (Copilot, ChatGPT, Claude, Cursor vb.) tamamen serbest
• Boş proje scaffold/boilerplate ile başlamak serbest
• Önceden yazılmış iş mantığı kodu ile başlamak yasak
13.2 Diskalifiye Koşulları
• Monolith projeler (tek servis, tek DB) değerlendirme dışıdır
• docker compose up ile ayağa kalkmayan projeler değerlendirme dışıdır
• AI servisi mock/hardcoded olan projeler (sabit kategori dönen) değerlendirme dışıdır
• Servisler tek veritabanını paylaşıyorsa değerlendirme dışıdır
• Çalışmayan (build edilemeyen) projeler değerlendirme dışıdır
14. Teslimat
14.1 Kod
• GitHub/GitLab repository (public veya davetli erişim). Monorepo veya servis başına
ayrı repo — ikisi de kabul.
• Ana branch'te çalışır durumda kod, anlamlı commit geçmişi
• Kök dizinde docker-compose.yml: tüm servisler + veritabanları + gateway
• .env.example dosyaları (servis başına)
14.2 Dokümantasyon
• Ana README: sistem genel bakış, mimari diyagram, kurulum (docker compose up +
seed), demo kullanıcı bilgileri
• Servis başına README: sorumluluk, endpoint listesi, environment değişkenleri
• EVENTS.md: tasarladığınız tüm event'ler ve payload'ları
• AI yaklaşım dokümanı: hangi yöntemi seçtiniz, neden, nasıl çalışıyor. Model
eğittiyseniz eğitim verisi ve süreci
• Swagger/OpenAPI dokümantasyonu (en az Ticket ve AI servisleri için)
14.3 Sunum (Maks. 15 Dakika)
• Canlı demo (6-7 dk): Zorunlu demo senaryosunun tamamı (bölüm 11.3)
• Mimari anlatımı (4 dk): servis sorumlulukları, event akışı, AI yaklaşımı, güvenlik
önlemleri
• Zorluklar ve çözümler (2 dk)
• Soru-cevap ve güvenlik testi (jüri yönetiminde)
Sayfa 19

Turkcell CodeNight 2026 — FİNAL AsistCell
Sorularınız için mentorlara danışabilirsiniz. Mentorlar teknik yönlendirme yapabilir ancak kod
yazamazlar.
Finale hoş geldiniz. 🏆 Türkiye'nin en iyileri burada — kanıtlayın.
Sayfa 20