import json
import random
import os
from pathlib import Path

# Fix seed for reproducible dataset generation
random.seed(42)

# Label Mappings
CATEGORY_MAP = {
    "FATURA": 0,
    "SEBEKE": 1,
    "CIHAZ": 2,
    "TARIFE": 3,
    "IPTAL": 4
}

SENTIMENT_MAP = {
    "OFKELI": 0,
    "NOTR": 1,
    "MEMNUN": 2
}

# Sub-topic phrase pools & template generators
TEMPLATES = {
    "FATURA": {
        "OFKELI": [
            "Faturam bu ay {amount1} TL geldi, geçen ay {amount2} TL ödemiştim. Bu nasıl bir zam, kabul etmiyorum!",
            "Kullanmadığım servisler için {amount1} TL ek ücret kesmişsiniz! Derhal iadesini yapın yoksa tüketici hakem heyetine gideceğim.",
            "Otomatik ödeme talimatım olmasına rağmen hattı kısıtlamışsınız, üstüne bir de {amount1} TL açma kapama ücreti yansıtmışsınız. Yazıklar olsun!",
            "Aynı faturadan iki kere çekim yapılmış hesabımdan. {amount1} TL paramı geri ödeyin derhal!",
            "Faturama sürekli gizli kalemler ekliyorsunuz. {amount1} TL nedir ya? İnsanları mağdur etmekten başka bir şey yapmıyorsunuz.",
            "Taahhüdüm bitti diye faturayı {amount1} TL yapmışsınız. Öncesinde bilgilendirme yapmanız gerekmiyor muydu? Tüketiciyi kandırıyorsunuz!",
            "Fatura detayını incelediğimde saçma sapan veri aşım ücretleri gördüm. {amount1} TL fazla çekilmiş. Tüketici mahkemesine başvuruyorum.",
            "Son faturam tam bir skandal! Paketim {amount2} TL iken {amount1} TL fatura gelmiş. Şikayetçiyim!",
            "Faturalandırma sisteminiz tam bir felaket. 3 aydır aynı hatayı yapıp benden fazla para çekiyorsunuz!",
            "Sözleşmedeki fiyata uymuyorsunuz, her ay faturam kafanıza göre {amount1} TL artıyor. Yeter artık!",
            "Taksit tutarımı iki defa faturama eklemişsiniz. {amount1} TL fazladan ödeme çıktı, müşteri hizmetleri de hiçbir şey yapmıyor!",
            "Hesabımdan habersiz {amount1} TL çekilmiş. Bu güpegündüz haksızlıktır!",
            "Paket aşımı yapmadığım halde {amount1} TL ek fatura çıkardınız. Derhal inceleme başlatılsın!",
            "Faturama yansıtılan {amount1} TL'lik uygulama satın alma ücretini kabul etmiyorum, ben böyle bir işlem yapmadım!",
            "İade talebimi onaylamanıza rağmen parayı faturadan düşmemişsiniz. 2 aydır aynı sorunu yaşıyorum."
        ],
        "NOTR": [
            "Bu ayki fatura detayımı PDF olarak e-posta adresime gönderebilir misiniz?",
            "Faturamın son ödeme tarihini 5 gün erteleme imkanım var mı?",
            "Geçen aya ait fatura dökümümde yer alan {amount1} TL'lik kalem ne ödemesidir?",
            "Fatura ödemesini kredi kartı ile 3 taksite böldürebilir miyim?",
            "Otomatik ödeme talimatı verdiğimde faturamda indirim uygulanıyor mu?",
            "Gelecek ayki tahmini fatura tutarımı sorgulamak istiyorum.",
            "Son ödeme tarihi geçen faturam için gecikme faizi ne kadar uygulanır?",
            "Kurumsal fatura bilgilerimi güncellemek için hangi belgeler gerekiyor?",
            "E-fatura üyeliğimi nasıl aktif hale getirebilirim?",
            "Kredi kartımdan çekilen {amount1} TL tutarındaki faturanın makbuzunu almak istiyorum.",
            "Faturam henüz kesilmedi, kesim tarihini nereden öğrenebilirim?",
            "Faturama yansıyan vergi kalemlerinin ayrıntılı açıklamasını alabilir miyim?",
            "Ödenmiş faturalarımın geçmişe dönük 6 aylık dökümünü talep ediyorum.",
            "Fatura ödeme kanallarınız ve anlaşmalı bankalarınız hangileridir?",
            "Hattımın fatura kesim gününü ayın 15'i olarak değiştirmek istiyorum."
        ],
        "MEMNUN": [
            "Faturamdaki hatalı çekim talebimden 10 dakika sonra incelenip {amount1} TL iade edildi. İlgili temsilciye çok teşekkürler!",
            "Fatura kesim tarihim istemim doğrultusunda hemen güncellendi. Müşteri memnuniyetine verdiğiniz önem için teşekkür ederim.",
            "Fatura detaylarım çok net ve anlaşılır düzenlenmiş, ekstra hiçbir sürpriz ücret yok. Harika bir hizmet!",
            "Otomatik ödemede yaşanan küçük aksaklık hızlıca çözüldü ve gecikme faizi iptal edildi. Turkcell kalitesi işte!",
            "Bu ayki faturam taahhüt ettiğiniz tutarla birebir aynı geldi. Şeffaf bilgilendirmeniz için teşekkürler.",
            "Yanlışlıkla yaptığım çift ödeme aynı gün içinde hesabıma iade edildi. Çok memnun kaldım.",
            "Fatura aşım uyarısı SMS'i sayesinde fazla ücret ödemekten kurtuldum. Bu bilgilendirme servisi harika!",
            "Müşteri temsilciniz faturamdaki belirsizliği çok kibar ve detaylı bir şekilde açıkladı. Çok teşekkür ederim.",
            "E-fatura geçiş işlemim anında tamamlandı ve hediyeniz hesabıma yüklendi. Teşekkürler Turkcell!",
            "Fatura ödemelerimde sağladığınız kolaylık ve sadakat indirimi için minnettarım."
        ]
    },
    "SEBEKE": {
        "OFKELI": [
            "İstanbul'un göbeğinde {location} bölgesinde internet hiç çekmiyor, EDGE'e düşüyor! Yılda kaç para ödüyoruz bu hizmete!",
            "Evimde {location} lokasyonunda 3G bile çekmiyor. Görüşmelerim sürekli kesiliyor. Reklam yapmayı biliyorsunuz ama şebeke sıfır!",
            "İnternet hızım {speed} Mbps'ye kadar düştü, video bile izleyemiyorum. Bu nasıl 4.5G teknolojisi!",
            "Baz istasyonunuz mu bozuldu nedir, sabahtan beri 'Servis Yok' uyarısı alıyorum. İletişimimiz koptu!",
            "Yurt dışı seyahatimde roaming paketim olmasına rağmen 2 gündür hattım şebekeye bağlanamıyor. Beni mağdur ettiniz!",
            "İnternet paketim durduk yere bitti uyarısı geldi, background veri kullanımı bile kapalıydı. Data hırsızlığı bu!",
            "5G'ye geçtik diyorsunuz ama daha 4G düzgün çalışmıyor. Şehir merkezinde arama bile yapamıyorum!",
            "Müşteri hizmetlerini arıyorum şebeke sorunu için ama telesabit bant kaydı dışında kimseye ulaşamıyorum!",
            "Evde internet çekmediği için önemli toplantımı kaçırdım. Verdiğiniz hizmet tam bir pişmanlık!",
            "Her yağmur yağdığında şebeke çöküyor. 2026 yılındayız altyapınız bu kadar mı zayıf!",
            "Hattım gün boyu defalarca şebekeden düştü. Arama yapamıyorum, gelen aramalar düşmüyor!",
            "İnternet hızı yerlerde sürünüyor. {speed} Kbps hızla ne yapmamı bekliyorsunuz?",
            "Şehrin merkezinde çekim gücü 1 çubuğa düşüyor. Bu paraya bu hizmet kabul edilemez!",
            "Data paketim yenileneli 2 gün oldu, hemen bitti mesajı geldi. Arkada çalışan hiçbir şey yoktu, sisteminiz hatalı!",
            "Yurt dışına çıktım roaming hattı açılmadı, mahsur kaldım. Tüketici haklarına şikayet edeceğim."
        ],
        "NOTR": [
            "{location} bölgesinde genel bir baz istasyonu çalışması veya altyapı kesintisi var mı?",
            "5G kapsama alanınızı ve destekleyen bölgeleri haritadan nasıl sorgulayabilirim?",
            "Yurt dışı seyahat öncesi roaming (dolaşım) ayarlarımı nasıl aktif hale getirebilirim?",
            "Evimde çekim gücünü artırmak için VoLTE veya Wi-Fi Arama özelliğini nasıl açabilirim?",
            "İnternet hızımın {speed} Mbps olması normal mi, hız testi sonucumu nereye iletebilirim?",
            "Hattıma ait kalan data (internet) miktarını sorgulamak için hangi kodu kullanmalıyım?",
            "Sim kartımın 4.5G / 5G uyumlu olup olmadığını nasıl öğrenebilirim?",
            "Bulunduğum adreste bina içi kapsama sorunu için arıza kaydı oluşturmak istiyorum.",
            "Mobil veri erişim noktası (APN) ayarlarını SMS ile nasıl talep edebilirim?",
            "Yurt dışı internet paketimin geçerli olduğu ülkeler listesini alabilir miyim?",
            "Şebeke kesintilerinden etkilenen bölgeler için duyuru sayfanız var mı?",
            "Hattımın veri indirme ve yükleme (download/upload) hız limitleri nedir?",
            "Çift SIM kartlı telefonlarda şebeke ayarları nasıl yapılmalıdır?",
            "Sinyal kalitesini düşüren çevresel etkenler hakkında bilgi alabilir miyim?",
            "Köyümdeki baz istasyonunun kapasite artırımı planı bulunmakta mıdır?"
        ],
        "MEMNUN": [
            "{location} bölgesindeki çekim gücü sorunu bildirimimden sonra baz istasyonu ayarları yapıldı ve internet hızım {speed} Mbps'ye çıktı. Teşekkürler!",
            "Yolculuk sırasında bile kesintisiz 5G internet kullandım. Şebeke kaliteniz gerçekten mükemmel!",
            "VoLTE özelliğini açtıktan sonra ses kalitesi harika oldu. Müşteri temsilcisinin yönlendirmesi çok başarılıydı.",
            "Yurt dışı roaming paketim sınırı geçer geçmez otomatik bağlandı ve hiçbir sorun yaşamadım. Çok memnun kaldım.",
            "Arıza kaydım 2 saat içinde çözüldü ve tarafıma bilgilendirme araması yapıldı. İlginiz için teşekkür ederim.",
            "Dağ köyünde bile full çeken tek operatör sizsiniz. Helal olsun!",
            "İnternet hız testi sonuçlarım {speed} Mbps çıktı, oyunlarda gecikme süresi sıfır. Tebrikler!",
            "Kapsama alanı şikayetimle özel olarak ilgilenip bölgeye mobil baz istasyonu yönlendirdiğiniz için teşekkürler.",
            "Fırtınaya rağmen şebekede en ufak bir kesinti yaşanmadı. Altyapınıza şapka çıkarıyorum.",
            "Mobil erişim noktası paylaşımında hız düşmemesi harika bir özellik. Çok teşekkür ederim."
        ]
    },
    "CIHAZ": {
        "OFKELI": [
            "Sizden aldığım faturaya ek telefonun ekranı durduk yere karardı. Garantiye yolladım kullanıcı hatası deyip {amount1} TL istiyorsunuz!",
            "Yeni aldığım cihazın bataryası 2 saatte bitiyor. Ayıplı mal sattınız, değişim talebimi de reddediyorsunuz!",
            "Cihazımı servise vereli 25 gün oldu, yasal tamir süresi aşıldı hala yedek parça bekliyor diyorlar. Yeni cihaz verin!",
            "Teknik servis telefonumun kasasını çızıp geri göndermiş! Bu ne sorumsuzluk, hakkımı arayacağım!",
            "Cihaz sigortası yaptırdım, telefon çalınınca poliçe kapsamı dışı dediler. Yalan beyanla sigorta satmışsınız!",
            "Yazılım güncellemesinden sonra telefon çöktü, hiç açılmıyor. Sorumlusu sizin sunduğunuz güncellemedir!",
            "Sıfır kutulu diye satılan cihazın daha önce açıldığı ve teşhir ürünü olduğu ortaya çıktı. Sahtekarlık bu!",
            "Cihaz değişimi onaylandı dediniz 1 aydır stok yok diye oyalıyorsunuz. Tüketici Hakem Heyetine başvuruyorum!",
            "Telefonun mikrofonu arızalı, 3 kere servise gitti her defasında sorun yok deyip geri yolladınız. İnsanla dalga mı geçiyorsunuz!",
            "Kılıf ve ekran koruyucu aldım Mağazadan, 2 günde soyuldu. Kalitesiz ürün satıyorsunuz!",
            "Faturaya ek cihaz aldım, faizsiz denmişti ama faturamda {amount1} TL fazla ücret var. Müşteriyi kandırıyorsunuz!",
            "Batarya şişmesi nedeniyle cihaz patlama riski taşıyor, yetkili servis randevu bile vermiyor. Can güvenliğimiz hiçe sayılıyor!",
            "Telefon görüşmesi yaparken cihaz aşırı ısınıyor ve kapanıyor. Ayıplı ürün iadesi talep ediyorum!",
            "Kuponla aldığım kulaklık tek taraflı çalışmıyor, değişim kabul edilmiyor. Param çöp oldu!",
            "Cihaz taksit tutarı faturama yansıtıldı ama cihaz teslim edilmedi! Mağaza ve müşteri hizmetleri birbirine atıyor!"
        ],
        "NOTR": [
            "Turkcell Pasaj üzerinden aldığım cihazın kargo takip numarasını öğrenebilir miyim?",
            "Faturaya ek telefon alabilmek için gerekli olan puan şartı ve sorgulama yöntemi nedir?",
            "Garanti kapsamındaki cihazımın servis durumunu IMEI numarası ile nasıl sorgulayabilirim?",
            "Cihaz kaskosu veya ekran koruma sigortası şartları nelerdir?",
            "Eski telefonumu getir yeni cihaz al kampanyasında değerleme nasıl yapılıyor?",
            "Cihazıma gelen son sistem güncellemesini kurmadan önce yedekleme yapmalı mıyım?",
            "Cihaz taksit ödemelerimi faturadan bağımsız olarak toplu kapatabilir miyim?",
            "Yetkili teknik servis adreslerinizi ve çalışma saatlerinizi alabilir miyim?",
            "Yeni aldığım telefonun kutu içeriğinde şarj adaptörü bulunmakta mıdır?",
            "Aksesuar alımlarında faturaya ek taksit imkanı sunuluyor mu?",
            "Cihaz değişimi için yasal iade süresi kaç gündür?",
            "İkinci el / yenilenmiş cihaz satışlarınızda garanti süresi ne kadardır?",
            "SIM kartımı yeni aldığım cihaza taktım fakat 'SIM Geçersiz' uyarısı alıyorum.",
            "Cihaz puanımın güncellenmesi için ne kadar süre geçmesi gerekmektedir?",
            "Yurtdışından getirilen cihazların kayıt işlemleri servisiniz üzerinden yapılıyor mu?"
        ],
        "MEMNUN": [
            "Batarya arızalı cihazım 3 gün içinde sıfırı ile değiştirilip tarafıma teslim edildi. Mükemmel servis hizmeti!",
            "Cihaz kaskom sayesinde kırılan ekranım hiçbir ücret ödemeden orijinali ile değiştirildi. Çok teşekkürler Turkcell!",
            "Pasaj üzerinden sipariş verdiğim telefon ertesi gün sipariş adresime ulaştı. Hızlı kargo için tebrikler!",
            "Mağaza çalışanınız cihaz seçiminde bütçeme en uygun modeli bulmam için çok yardımcı oldu. İlginize teşekkürler.",
            "Eski cihazımı yüksek fiyattan değerlendirip yeni modele geçmemi sağladınız. Harika bir kampanya!",
            "Cihazımın teknik servis takip süreci SMS ile adım adım bilgilendirildi. Şeffaf yönetiminiz için teşekkür ederim.",
            "Yazılım güncellemesi sonrası telefonum daha hızlı çalışmaya başladı. Emeği geçenlere teşekkürler.",
            "Kulaklık arızam anında mağazadan birebir değişim yapılarak giderildi. Müşteri odaklı yaklaşımınız takdire şayan.",
            "Cihaz puanım yükseldiğinde bilgilendirme yapıp istediğim telefonu kolayca almama yardımcı oldular.",
            "Teknik destek ekibi cihazımdaki bağlantı sorununu uzaktan bağlanarak 5 dakikada çözdü. Harikasınız!"
        ]
    },
    "TARIFE": {
        "OFKELI": [
            "Taahhüdüm bitmeden tarifemi değiştirmek istediğimde {amount1} TL cayma bedeli çıkardınız. İnsafsızlık bu!",
            "Bana sormadan, onayım olmadan tarifemi bir üst pakete geçirip faturamı artırmışsınız! İzinsiz işlem yapamazsınız!",
            "Telefonda indirimli kampanya dediniz, kabul ettim ama faturama {amount1} TL yansıtmışsınız. Yanıltıcı bilgi verdiniz!",
            "Ek paket almadığım halde hattıma {amount2} TL'lik internet paketi tanımlanmış. İptal edin ve ücreti iade edin!",
            "Yurt dışı tarifesi kullanmadığım halde yurt dışı kullanım ücreti yazmışsınız faturama. Tam bir soygun!",
            "Tarife değişikliği için 4 defa müşteri hizmetlerini aradım, her biri farklı bir şey söylüyor. Kalitesiz hizmet!",
            "Eski müşterilere pahalı, yeni gelenlere ucuz tarife sunuyorsunuz. Yıllardır size ödediğimiz paraların karşılığı bu mu!",
            "Paketimdeki dakika ve internet haklarım yenilenme gününde hesabıma yüklenmedi. Parasını ödediğim hizmeti alamıyorum!",
            "Kampanya dahilinde ücretsiz olduğu söylenen dijital servisler faturama ücretli olarak eklenmiş. İptal edin!",
            "Tarifemi düşürmek istediğimde binbir zorluk çıkarıyorsunuz ama yükseltirken tek tıkla yapıyorsunuz. Ayıp!",
            "Hat bilgilerimi güncellemek istediğimde sistem hatası veriyor, şubeye yönlendiriyorsunuz. Çağ dışı uygulama!",
            "İnternet paketim bittiğinde otomatik ek paket tanımlayıp {amount1} TL geçiriyorsunuz. Otomatik paket yüklemeyi durdurun!",
            "Kampanyalı tarife sözü verdiniz, 2 ay sonra fiyatı güncelledik dediniz. Sözleşmeye sadık kalmıyorsunuz!",
            "Yurt dışı paketi aldım ama sınır kapısını geçer geçmez çalışmadı ve standart tarifeden {amount1} TL yazdı. Şikayetçiyim!",
            "Fiyat karşılaştırması yaptığımda diğer operatörlerin yarı fiyatına sunduğu paketi siz iki katına satıyorsunuz!"
        ],
        "NOTR": [
            "Mevcut tarifemin kalan kullanım haklarını ve taahhüt bitiş tarihini nasıl sorgulayabilirim?",
            "Faturalı tarifelerden faturasız (hazır kart) paketlere geçiş şartları nelerdir?",
            "Yurt dışı kullanımına uygun avantajlı ek internet paketleri hakkında bilgi almak istiyorum.",
            "Tarifemi bir üst pakete yükseltmek istersem cayma bedeli öder miyim?",
            "Genç veya 65 yaş üstü abonelere özel indirimli tarife seçenekleriniz mevcut mu?",
            "Taahhüdümün bitmesine 1 ay kala yeni tarife tekliflerinizi nereden inceleyebilirim?",
            "Ev interneti ve mobil tarifeyi birleştiren ortak kampanya paketleriniz var mı?",
            "Aylık ek 10 GB internet paketinin güncel fiyatı ve katılım kodu nedir?",
            "Hattıma tanımlı olan aktif kampanyaları ve servisleri nasıl listeleyebilirim?",
            "Numaramı değiştirmeden tarife değişikliğini mobil uygulama üzerinden yapabilir miyim?",
            "Sosyal medya paketlerinde YouTube ve Instagram kullanımları kotadan düşüyor mu?",
            "Aileyi kapsayan ortak kotalı tarife seçenekleriniz bulunmakta mıdır?",
            "Kurumsal tarifelerden bireysel tarifeye geçiş süreci nasıl işlemektedir?",
            "Tarifeler arası geçiş yaptığımda kullanmadığım kalan haklar bir sonraki aya devreder mi?",
            "Yurt dışını arama paketlerinin dakika ücretlendirme periyodu kaç saniyedir?"
        ],
        "MEMNUN": [
            "Kullanım alışkanlıklarıma göre bana tam uygun uygun fiyatlı bir tarife önerdiniz. Müşteri temsilcisine teşekkürler!",
            "Tarife değişikliği işlemim mobil uygulama üzerinden 10 saniyede tamamlandı. Çok pratik ve hızlı!",
            "Taahhüt yenilemede sunduğunuz sadakat indirimi ve hediye GB'lar için Turkcell'e çok teşekkür ederim.",
            "Yurt dışı paketiniz sayesinde Avrupa seyahatim boyunca hiç sorunsuz kendi tarifemi kullandım. Süper hizmet!",
            "Paket aşım uyarıları ve durma özelliği sayesinde faturam hiç aşmıyor. Çok memnunum.",
            "Eski abonelere özel hazırlanan kampanya teklifi beklentimin çok üzerindeydi. Teşekkürler!",
            "Ek paket yüklemeleri anında hatta tanımlanıyor. Kampanya çeşitliliğiniz harika.",
            "Tarife içeriğindeki ücretsiz fizy ve TV+ üyeliği çok kaliteli. Severek kullanıyorum.",
            "Gece interneti hediyeli tarife tam aradığım şeydi. Kesintisiz kullanım sunuyorsunuz.",
            "Temsilciniz telefonda tüm tarife detaylarını ve şeffaf fiyatlandırmayı sabırla anlattı. Çok memnun kaldım."
        ]
    },
    "IPTAL": {
        "OFKELI": [
            "Hattımı iptal etmek istediğimde imkansız cayma bedelleri ({amount1} TL) çıkararak müşteri hapsediyorsunuz! Tüketici Hakem Heyetine gidiyorum!",
            "Numara taşıma (MNP) talebinde bulundum, eski operatör olarak işlemleri kasıtlı erteleyip engel çıkarıyorsunuz!",
            "Abonelik sonlandırma dilekçemi bayinize teslim etmeme rağmen 2 aydır hattımı kapatmayıp fatura kesmeye devam ediyorsunuz!",
            "Vefat eden yakınıma ait hattı kapatmak için ölüm belgesiyle gittim, hala zorluk çıkarıp fatura yansıtıyorsunuz. Utanın!",
            "Geçici hat kapatma talebi verdim, hattı tamamen kapatıp numaramı havuza düşürmüşsünüz! İhmalkarlık bu!",
            "Taahhüdümün bittiği gün iptal başvurusu yaptım ama haksız yere son ay faturasını {amount1} TL çıkardınız!",
            "Müşteri hizmetlerini iptal için aradığımda suratıma kapatıyorlar veya hat kopuyor ayağı yapıyorlar! Tüketiciyi kandıramazsınız!",
            "İptal süreci 7 günü aştı, yasal sürede kapatılmayan hat için icra takibi başlatmışsınız. Avukatım aracılığıyla dava açacağım!",
            "Dask/Afet durumunda kapattırmak istediğim hat için cayma bedeli talep ettiniz. İnsanlık dışı muamele!",
            "Yanlış açılan aboneliğin iptalini talep ettiğimde benden evrak ve ücret isteniyor. Sizin hatanızın cezasını ben ödemem!",
            "Numaramı başka operatöre taşıdım diye son faturama anlamsız ceza kalemleri eklemişsiniz. İptal edin derhal!",
            "İptal edilen hattımın teminat bedelini ve alacak bakiyesini 6 aydır hesabıma yatırmadınız. Paramın üzerine yattınız!",
            "Otomatik abonelik yenilemesini iptal etmeme rağmen kartımdan {amount1} TL çekmeye devam etmişsiniz!",
            "Şubedeki çalışan hat kapatma talebimi sisteme işlememiş, 3 aydır borç birikmiş. Sorumsuz personeliniz yüzünden mağdurum!",
            "Aboneliğimi sonlandırdığım halde reklam SMS'leri ve borç ihtarnameleri göndermeye devam ediyorsunuz. Yeter artık!"
        ],
        "NOTR": [
            "Mobil hattımı kapatmak veya iptal etmek için izlemem gereken yasal süreç nedir?",
            "Numara taşıma (MNP) ile başka operatöre geçerken cayma bedeli çıkıp çıkmayacağını nasıl sorgulayabilirim?",
            "Taahhüt sürimin bitmesine kaç gün kaldığını ve erken iptal tutarını öğrenmek istiyorum.",
            "Askerlik veya yurt dışı eğitimi sebebiyle hattımı geçici olarak dondurabilir/kapatabilir miyim?",
            "Vefat eden abonelerin hat kapatma işlemleri için hangi belgeler gerekmektedir?",
            "Abonelik sonlandırma talebimi e-Devlet üzerinden gerçekleştirebilir miyim?",
            "Hat iptal edildikten sonra içeride kalan alacak bakiyemin iadesini nasıl talep edebilirim?",
            "Faturasız hatta geçiş yapmak, hat iptali ile aynı prosedüre mi tabidir?",
            "İptal edilen numaranın yeniden aktivasyonu için ne kadar süre bulunmaktadır?",
            "Kurumsal abonelik iptal dilekçesi örneğine nereden ulaşabilirim?",
            "Hat kapama işlemi sonrasında son fatura ne zaman kesilir ve tarafıma iletilir?",
            "Üzerime kayıtlı aktif hatların listesini ve iptal durumlarını nasıl sorgularım?",
            "Taahhütlü cihaz taksiti devam ederken hat iptali yapılırsa taksitler nasıl faturalandırılır?",
            "Hat iptal başvurusunun işleme alınıp alınmadığını SMS ile teyit edebilir miyim?",
            "Statik IP aboneliğimi ve ek servislerimi ana hattan bağımsız iptal edebilir miyim?"
        ],
        "MEMNUN": [
            "Hat iptal talebim e-Devlet üzerinden başvurmamı takiben 24 saat içinde pürüzsüzce tamamlandı. Teşekkürler!",
            "Taahhüt bitimindeki hat kapatma işlemimde hiç zorluk çıkarılmadı ve kalan bakiye hesabıma iade edildi. Başarılı hizmet!",
            "Numara taşıma sürecim sırasında bilgilendirme SMS'leri ile her aşamadan haberdar edildim. İlginiz için teşekkürler.",
            "Geçici hat dondurma işlemim müşteri hizmetleri aracılığıyla 2 dakikada halledildi. Çok memnun kaldım.",
            "İptal sonrasında faturama hiçbir ekstra haksız ücret yansıtılmadı. Şeffaf ve dürüst yaklaşımınız için tebrikler.",
            "Yurt dışına taşınmam nedeniyle hattımı kapattım, temsilci çok anlayışlı davranıp işlemleri hızlandırdı.",
            "Abonelik sonlandırma dilekçem şubede hemen işleme alındı ve tarafıma alındı belgesi verildi. Çok profesyonelce.",
            "İptal ettiğim hattan kalan fazla ödemem IBAN hesabıma 3 iş gününde yattı. Güvenilir kurum!",
            "Numara taşıma işleminde hattım hiç kesintiye uğramadan yeni operatöre aktarıldı.",
            "Müşteri temsilcisi iptal kararımı saygıyla karşılayıp ikna baskısı yapmadan işlemi onayladı. Nezaketiniz için teşekkürler!"
        ]
    }
}

# Sarcastic / Kinayeli Sentence Generator Templates (Must be tagged as OFKELI)
SARCASTIC_TEMPLATES = {
    "FATURA": [
        "Faturamı her ay ikiye katladığınız için çok teşekkür ederim, gerçekten harika bir sürpriz yapıyorsunuz!",
        "İnterneti kullanmadığım halde {amount1} TL fatura göndermeniz mükemmel bir hizmet anlayışı, bravo size!",
        "Kullanmadığım servislere para ödetmekte üstünüze yok, ne kadar da müşteri dostusunuz!",
        "Tebrikler Turkcell, bu ayki fatura rekorumuzu da kırdık! Sayenizde maaşı size yatırıyoruz.",
        "Ödemediğim bir şey için açma kapama ücreti geçirmek tam bir deha örneği, tebrik ederim!",
        "Faturaya yine zam koymuşsunuz, ne güzel bir müşteri memnuniyeti politikası gerçekten!",
        "Sözde indirimli tarifem sayenizde servet değerine ulaştı, bravo valla!",
        "Harikasınız, faturayı 1 gün geciktirdim diye hemen hattı kestiniz. Mükemmel hassasiyet!",
        "Çok teşekkür ederim, paket aşım ücretiyle bütçemi sarstığınız için!",
        "Sayenizde fatura okuryazarı olduk, her ay yeni bir gizli kalem icat ediyorsunuz, tebrikler!",
        "Faturam o kadar uygun geldi ki bu ay ev kirasını ödeyemiyorum, harika gerçekten!",
        "Bravo, kampanya bitti diye faturamı 3 katına çıkarıp hiç haber vermemek tam size yakışır bir hareket!",
        "Çok memnunum faturamdan, her ay ne kadar ödeyeceğimi tahmin bile edemiyorum, harika bir heyecan!",
        "Ne kadar bonkördünüz, {amount1} TL faturaya karşılık 1 GB hediye vermişsiniz, gözlerim yaşardı!",
        "Teşekkürler Turkcell, faturadaki detayları anlamak için kuantum fiziği bilmek gerekiyor sanırım!",
        "Harika bir sistem kurmuşsunuz, ödediğim faturayı ödemediniz deyip iki kere çekiyorsunuz, bravo!",
        "Mükemmel bir fiyat politikanız var, sadık müşterilerinizi fahiş faturalarla ödüllendiriyorsunuz!",
        "Tebrik ederim, kullanmadığım paketin parasını 6 aydır tıkır tıkır alıyorsunuz!",
        "Ne güzel bir hizmet, fatura itirazıma 1 ay sonra olumsuz dönüp bir de gecikme faizi eklemişsiniz!",
        "Faturamı o kadar şeffaf hazırlamışsınız ki ekstra ücretlerin nereden geldiğini MİT bile çözemez!"
    ],
    "SEBEKE": [
        "İnternetiniz o kadar hızlı ki bir sayfayı açmak için 5 dakika bekliyorum, harika gerçekten!",
        "Harika bir hizmet veriyorsunuz, tam 3 gündür internet yok ama sorun değil tabii!",
        "Şehrin merkezinde çekim gücünü 1 çubuğa düşürmeyi başardığınız için tebrik ederim, muazzam altyapı!",
        "Çok teşekkürler Turkcell, HD video izlerken 144p kaliteye düşürme teknolojiniz büyüleyici!",
        "5G hızındayız diyorsunuz ama EDGE ile mesaj bile gitmiyor, helal olsun size!",
        "Evimde şebeke çekmediği için balkonda donarak konuşuyorum, harika bir kış aktivitesi yaşattığınız için sağ olun!",
        "Telefon görüşmesinin ortasında 4 kere hat kopması mükemmel bir deneyim, tebrik ederim!",
        "Yağmur yağınca şebekenin tamamen gitmesi harika bir doğa olayı, altyapınız göz yaşartıcı!",
        "Arama yapabilmek için çatıya çıkmam gerekiyor, spor yapmamı düşündüğünüz için teşekkürler!",
        "Mükemmel bir kapsama alanınız var, evimin odaları arasında kapsama alanı farkı yaşıyorum!",
        "İnternet hızı o kadar muazzam ki speedtest bile sunucuya bağlanamadı, tebrikler!",
        "Teşekkür ederim Turkcell, en önemli iş görüşmemin ortasında şebekeyi kesip beni rezil ettiğiniz için!",
        "Ne güzel bir şebeke, yanımdaki arkadaşım başka operatörle full çekerken ben acil arama bile yapamıyorum!",
        "Harika gerçekten, 4.5G logosu var ama hızı dial-up bağlantıdan yavaş!",
        "Baz istasyonunu söküp götürdünüz herhalde, köyde değil İstanbul'un ortasında internetsiz kaldık, bravo!",
        "Ses kalitesi o kadar muazzam ki karşı tarafın sesini telsiz cızırtısı gibi duyuyorum, nostalji yaşatıyorsunuz!",
        "İnternet paketim bittiğinde hızımı {speed} Kbps'ye düşürüp taş devrine ışınladığınız için sağ olun!",
        "Tebrikler, maçı izlerken tam gol anında şebekeyi koparma zamanlamanız takdire şayan!",
        "Roaming paketim olmasına rağmen yurt dışında internetsiz bırakıp harita bile açtırmadığınız için minnettarım!",
        "Çok güzel çekiyor maşallah, SMS bile 2 saat sonra iletiliyor, hızlı iletişim böyle olur!"
    ],
    "CIHAZ": [
        "Garantiye gönderdiğim telefonu 'kullanıcı hatası' diyerek geri yolladığınız için çok teşekkürler, harika müşteri memnuniyeti!",
        "Sıfır aldığım cihazın bataryası 2 saatte bitiyor, harika bir teknoloji satmışsınız bravo!",
        "Serviste 1 ay bekleyen telefonumu çizik içinde geri gönderdiğiniz için tebrik ederim, çok özenlisiniz!",
        "Müşteri hizmetleriniz mükemmel, teknik servis sorumu sormam için sadece 45 dakika bekletti!",
        "Cihaz sigortası satarken her şeyi kapsıyor deyip cam kırılınca kapsam dışı demeniz harika bir sürpriz!",
        "Yazılım güncellemesi verip telefonu tamamen kullanılamaz hale getirdiğiniz için teşekkürler Turkcell!",
        "Yenilenmiş cihaz diye çiziklerle dolu takoz telefon göndermeniz muazzam bir kalite örneği!",
        "Sözde orijinal diye sattığınız kılıfın 2 günde soyulması harika malzeme kalitenizi gösteriyor!",
        "Tebrik ederim, sıfır kutulu cihazın şarj soketi arızalı çıktı. Kalite kontrolünüz mükemmel!",
        "Telefon görüşmesinde cihazın el yakacak kadar ısınması harika bir kış ısınma yöntemi, sağ olun!",
        "Cihaz değişimi onaylandı deyip 2 aydır stok yok diye bekletmeniz harika bir lojistik başarısı!",
        "Ekran koruyucuyu takarken içinde 5 tane hava kabarcığı bırakan Mağaza çalışanınıza bravo!",
        "Cihaz taksitini faturaya 2 defa yansıtıp suçu bankaya atmanız çok şık bir davranış!",
        "Sözde faturaya ek faizsiz telefon aldık, meğer faturaya {amount1} TL gizli faiz bindirmişsiniz, harikasınız!",
        "Kamera odaklama yapmıyor diye servise verdim, kamerayı hiç çalıştırmadan geri göndermişler, tebrikler!",
        "Teknik servisinizin sorun yok deyip arızalı telefonu 3 kez geri göndermesi sabır testimiz herhalde!",
        "Kuponla aldığım kulaklığın tek tarafı çalışmıyor ama iade alamıyoruz diyorsunuz, harika bir esnaflık!",
        "Telefonun hoparlörü patladı, ses cızırtılı geliyor ama siz bunu normal karşılıyorsunuz, muazzam!",
        "Kutudan şarj kablosu çıkmadı deyince şikayetimi kapatmışsınız, müşteri odaklılık böyle olur!",
        "Pasaj üzerinden sipariş verdiğim cihazı 3 haftada teslim edememeniz muazzam bir kargo hızı!"
    ],
    "TARIFE": [
        "Bravo size, ayda bir tarife değişikliği yapıp faturamı artırıyorsunuz, tebrikler!",
        "Haberim ve onayım olmadan tarifemi değiştirdiğiniz için çok teşekkür ederim, harika düşüncelisiniz!",
        "Eski aboneniz olduğum için bana 2 kat pahalı tarife sunmanız muazzam bir vefa örneği!",
        "Paketimdeki dakikalar durduk yere bitti, harika bir sayaç sisteminiz var tebrikler!",
        "Yurt dışı tarifesini otomatik tanımlayıp konuşmadığım halde {amount1} TL yazmanız muhteşem bir jest!",
        "Tarifemi düşürmek istediğimde çıkardığınız {amount1} TL engel ücreti için minnettarım!",
        "Sözde sınırsız internet tarifesi aldık, 15 GB sonra hızı kaplumbağaya çevirmeniz harika bir sınırsız tanımı!",
        "Hediye diye tanımladığınız paket faturama ücretli yansımış, ne güzel bir hediye anlayışı!",
        "Kampanya detayında yazmayan şartları sonradan önüme çıkarmanız tam bir dürüstlük örneği, bravo!",
        "Gece kullanımları kotadan düşmeyecek dediniz, hepsini kotadan düşmüşsünüz, harikasınız!",
        "Yeni gelen müşteriye yarı fiyatına tarife verip bize kazık fiyat uygulamanız harika bir adalet!",
        "Tarife yenileme döneminde aramayı unutup en pahalı paketten devam ettirmeniz müthiş bir müşteri koruma!",
        "İnternet bittiğinde uyarı vermeden otomatik ek paket dayamanız çok düşünceli bir hareket!",
        "Sosyal medya paketi aldım ama Instagram videoları kota yiyor, harika bir paket tanımı yapmışsınız!",
        "Yan Pasaj paketlerinde bedava cayma var deyip {amount1} TL cayma faturası kesmeniz şahane!",
        "Taahhüt bitimine 3 gün kala tarifemi iptal edip ceza kesmeniz muazzam bir zamanlama hassasiyeti!",
        "Tebrikler Turkcell, tarife içeriğini azaltıp fiyatını ikiye katlayan ilk operatör siz oldunuz!",
        "Müşteri temsilcinizin bal gibi 'her şey dahil' dediği tarifede hiçbir şeyin dahil olmaması harika bir sürpriz!",
        "Hat bilgisi güncellemek için 3 kere bayiye yollamanız dijitalleşmede geldiğiniz son noktayı gösteriyor!",
        "Faturalıdan faturasız hatta geçmek istediğimde imkansız bürokrasi çıkarmanız tam bir müşteri sevgisi!"
    ],
    "IPTAL": [
        "Hattımı iptal etmek istediğimde {amount1} TL cayma bedeli çıkarıp beni şirketinize bağladığınız için teşekkürler!",
        "Dilekçemi kaybettik deyip 3 ay daha fatura kesmeniz mükemmel bir arşivcilik başarısı, bravo!",
        "Numara taşıma talebime onay vermeyip süreci kilitlediğiniz için minnettarım, harika operatörsünüz!",
        "Vefat eden akrabamın hattını kapatmak için 5 farklı evrak isteyip işi yokuşa sürmeniz tam bir merhamet örneği!",
        "Aboneliğimi sonlandırdığım halde 6 ay sonra icra takibi başlatmanız harika bir sürpriz oldu!",
        "İptal için aradığımda telefonu yüzüme kapatan temsilcinize terfi vermelisiniz, harika bir iletişim!",
        "Hat dondurma işlemi yapacağıma hattı tamamen kapatıp numaramı sildiğiniz için çok sağ olun!",
        "İptal edilen hattan kalan paramı 1 yıldır iade etmemeniz muazzam bir finansal başarı!",
        "Sözleşme bittiği gün iptal başvurusuna rağmen cayma bedeli yansıtmanız harika bir adalet tecellisi!",
        "e-Devlet üzerinden iptal talebi verdim ama sisteminiz görmezden geldi, harika entegrasyon!",
        "Taahhütsüz hattımı kapatırken bile kapanış ücreti adı altında para almanız müthiş bir yaratıcılık!",
        "Şubedeki elemanınızın 'iptal sistemimiz çöktü yarın gelin' yalanı harika bir müşteri tutma taktiği!",
        "Numaramı başka operatöre taşıdım diye son faturaya {amount1} TL ceza giydirmeniz harika bir veda hediyesi!",
        "Hattımı kapattıktan sonra bile reklam SMS'leri ile darlamaya devam etmeniz müthiş bir bağ kurma!",
        "İptal sürecinde 45 dakika hatta bekletip sonra çağrıyı düşürmeniz muazzam bir müşteri hizmetleri kalitesi!",
        "Otomatik yenilemeyi iptal ettiğim halde kartımdan çekim yapmanız harika bir güven örneği!",
        "Yanlış açılan hattın kapatılması için benden bayiye gitmemi istemeniz tam bir çözüm odaklılık!",
        "Bravo size, hattı kapatmamak için sistemde 'adreste bulunamadı' notu düşmüşsünüz!",
        "Tebrikler Turkcell, hattımı kapatmamak için gösterdiğiniz çabayı altyapıyı geliştirmeye gösterseydiniz keşke!",
        "İptal birimi temsilcinizin telefonda benle kavga etmesi müşteri ilişkilerinde çığır açan bir yaklaşım!"
    ]
}

# Noise & Variations Generators
TYPO_REPLACEMENTS = {
    "faturam": ["faturan", "faturam", "fatram", "fatramı"],
    "internet": ["internrt", "internet", "intrnety", "internetim"],
    "paketim": ["pakitim", "paketim", "paketm"],
    "geldi": ["geldi", "gelmıs", "geldı"],
    "çekmiyor": ["cekmiyor", "cekmiyo", "çekmiyor"],
    "teşekkür": ["tesekkur", "teşekür", "tesekkurler"],
    "müşteri": ["musteri", "müşteri"],
    "şikayetçiyim": ["sikayetciyim", "sikayetciyim"],
    "iptal": ["ıptal", "iptal"],
    "çözüldü": ["cozuldu", "çözüldü"]
}

EMOJIS = ["😡", "🤬", "😤", "👍", "👏", "😃", "🙏", "💯", "👎", "❓", "❗", "‼️", "💀"]

def inject_noise(text, allow_typo=True, allow_emoji=True, allow_caps=False):
    words = text.split()
    if allow_typo and random.random() < 0.25:
        idx = random.randint(0, len(words) - 1)
        w_lower = words[idx].lower()
        if w_lower in TYPO_REPLACEMENTS:
            words[idx] = random.choice(TYPO_REPLACEMENTS[w_lower])
    
    res = " ".join(words)
    
    if allow_caps and random.random() < 0.15:
        res = res.upper()
        
    if allow_emoji and random.random() < 0.3:
        emoji = random.choice(EMOJIS)
        if random.random() < 0.5:
            res += " " + emoji
        else:
            res = emoji + " " + res
            
    return res

def generate_samples_per_category(cat, target_count=150):
    """
    Generates target_count (150) samples for a given category.
    Distribution:
    - 75 OFKELI (including 20 Sarcastic)
    - 52 NOTR
    - 23 MEMNUN
    Total = 150
    """
    samples = []
    
    # Amounts and Locations for format interpolation
    amounts1 = ["250", "350", "450", "600", "750", "1200", "1500", "2200"]
    amounts2 = ["100", "120", "150", "180", "200", "300"]
    locations = ["Kadıköy", "Çankaya", "Konak", "Nilüfer", "Seyhan", "Muratpaşa", "Beşiktaş", "Keçiören", "Köyümde", "Yayla evinde"]
    speeds = ["0.5", "1.2", "2.0", "5.0", "10", "50", "250"]

    def fmt(t):
        return t.format(
            amount1=random.choice(amounts1),
            amount2=random.choice(amounts2),
            location=random.choice(locations),
            speed=random.choice(speeds)
        )

    # 1. Generate 20 Sarcastic (OFKELI)
    sarc_list = SARCASTIC_TEMPLATES[cat]
    selected_sarc = random.sample(sarc_list, min(20, len(sarc_list)))
    for s in selected_sarc:
        text = fmt(s)
        text = inject_noise(text, allow_typo=True, allow_emoji=True, allow_caps=True)
        samples.append({
            "text": text,
            "category": cat,
            "sentiment": "OFKELI"
        })

    # 2. Generate 55 regular OFKELI
    ofk_pool = TEMPLATES[cat]["OFKELI"]
    for i in range(55):
        raw_t = random.choice(ofk_pool)
        text = fmt(raw_t)
        if i % 4 == 0:
            prefix = random.choice(["Daha önce de aradım ama, ", "3. kez yazıyorum! ", "Geçen hafta da bildirdim, ", "Bakın kaçıncı şikayetim bu: "])
            text = prefix + text
        text = inject_noise(text, allow_typo=True, allow_emoji=True, allow_caps=(i % 5 == 0))
        samples.append({
            "text": text,
            "category": cat,
            "sentiment": "OFKELI"
        })

    # 3. Generate 52 NOTR
    notr_pool = TEMPLATES[cat]["NOTR"]
    for i in range(52):
        raw_t = notr_pool[i % len(notr_pool)]
        text = fmt(raw_t)
        if i % 5 == 0:
            prefix = random.choice(["Merhaba, ", "İyi günler, ", "Selamlar, ", "Sayın yetkili, "])
            text = prefix + text
        text = inject_noise(text, allow_typo=(i % 3 == 0), allow_emoji=False, allow_caps=False)
        samples.append({
            "text": text,
            "category": cat,
            "sentiment": "NOTR"
        })

    # 4. Generate 23 MEMNUN
    mem_pool = TEMPLATES[cat]["MEMNUN"]
    for i in range(23):
        raw_t = mem_pool[i % len(mem_pool)]
        text = fmt(raw_t)
        if i % 3 == 0:
            suffix = random.choice([" Harika hizmet!", " Çok memnunum.", " Herkese tavsiye ederim.", " Teşekkürler Turkcell!"])
            text += suffix
        text = inject_noise(text, allow_typo=False, allow_emoji=True, allow_caps=False)
        samples.append({
            "text": text,
            "category": cat,
            "sentiment": "MEMNUN"
        })

    return samples

def main():
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    print(f"[+] Output directory: {data_dir}")

    all_samples = []
    categories = ["FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL"]

    for cat in categories:
        cat_samples = generate_samples_per_category(cat, target_count=150)
        all_samples.extend(cat_samples)
        print(f"  -> Generated {len(cat_samples)} samples for category {cat}")

    # Shuffle to mix categories and sentiments
    random.shuffle(all_samples)

    total_count = len(all_samples)
    print(f"[+] Total samples generated: {total_count}")

    # Write raw_dataset.jsonl
    raw_path = data_dir / "raw_dataset.jsonl"
    with open(raw_path, "w", encoding="utf-8") as f:
        for item in all_samples:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"  -> Saved raw dataset to {raw_path}")

    # Stratified Train/Test Split (80% train, 20% test)
    grouped = {}
    for s in all_samples:
        key = (s["category"], s["sentiment"])
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(s)

    train_samples = []
    test_samples = []

    for key, items in grouped.items():
        random.shuffle(items)
        split_idx = int(len(items) * 0.8)
        train_samples.extend(items[:split_idx])
        test_samples.extend(items[split_idx:])

    random.shuffle(train_samples)
    random.shuffle(test_samples)

    print(f"[+] Stratified Split: Train={len(train_samples)}, Test={len(test_samples)}")

    # 1. category_train.jsonl & category_test.jsonl
    cat_train_path = data_dir / "category_train.jsonl"
    cat_test_path = data_dir / "category_test.jsonl"

    with open(cat_train_path, "w", encoding="utf-8") as f:
        for item in train_samples:
            row = {"text": item["text"], "label": CATEGORY_MAP[item["category"]]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    with open(cat_test_path, "w", encoding="utf-8") as f:
        for item in test_samples:
            row = {"text": item["text"], "label": CATEGORY_MAP[item["category"]]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # 2. sentiment_train.jsonl & sentiment_test.jsonl
    sent_train_path = data_dir / "sentiment_train.jsonl"
    sent_test_path = data_dir / "sentiment_test.jsonl"

    with open(sent_train_path, "w", encoding="utf-8") as f:
        for item in train_samples:
            row = {"text": item["text"], "label": SENTIMENT_MAP[item["sentiment"]]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    with open(sent_test_path, "w", encoding="utf-8") as f:
        for item in test_samples:
            row = {"text": item["text"], "label": SENTIMENT_MAP[item["sentiment"]]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("[OK] Dataset generation and JSONL preparation completed successfully!")

if __name__ == "__main__":
    main()
