"""2. tur (18.12.2026): resmî katmanlar ve veri seti başlıkları eklendikten sonra. YENI ve TABLO istekleri sonuç görülmeden yazıldı.
TABLO ikinci alanı: kabul edilen başlıkta geçmesi gereken düzenli ifade. HICBIRI: ne katmanı ne tablosu olan istekler."""
from istekler import VAR as _V
VAR=[(q,{"kaymakamlık":"kaymakamlik"}.get(q,x)) for q,x in _V]
YENI=[("vekaletname çıkartacağım","noter"),("kimlik kartı yenileme","nufus_md"),("pasaport başvurusu","nufus_md"),("ev alırken tapu işlemi","tapu"),("vergi borcumu ödeyeceğim","vergi"),
("emeklilik işlemleri","sgk"),("iş arıyorum","sgk"),("ucuz ekmek","halk_ekmek"),("ücretsiz internet","wifi"),("otobüs kartıma para yükleyeceğim","kart54"),("muhtar nerede","muhtarlik"),
("ikametgah belgesi için muhtar","muhtarlik"),("doğada yürüyüş rotası","parkur"),("trekking","parkur"),("fetva sormak istiyorum","muftuluk"),("çiftçi desteği başvurusu","tarim_md"),
("öğretmen tayini","egitim_md"),("belediyenin kafesi","sosyal_tesis"),("belediyenin bakımını yaptığı caddeler","buyuksehir_yol"),("deprem çadırı kurulacak alan","toplanma"),("resim sergisi","kultur|muze"),("valilik","kaymakamlik")]
TABLO=[("kaç kişi yaşıyor","nüfus"),("şehir ne kadar kalabalık","nüfus"),("trafik kazalarında kaç kişi öldü","trafik kazası"),("evlenen çift sayısı","evlen"),("boşanmalar artıyor mu","boşanma"),
("ihracat rakamları","ihracat"),("kaç traktör var","traktör"),("bal üretimi","bal ve|arıcı"),("ev satışları","konut satış"),("yabancılar kaç ev aldı","yabancılara yapılan konut"),
("okuma yazma bilmeyenler","okuma-yazma"),("en çok okunan kitaplar","okunan kitap"),("yangın çıkan mahalleler","yangın"),("sokak hayvanlarının aşılanması","barınak|hayvan"),("kanalizasyon şebekesi uzunluğu","kanalizasyon"),
("hastane atıkları","tıbbi atık"),("çöp miktarı","atık"),("elektrik tüketimi","elektrik tüketimi"),("engelli vatandaş sayısı","engelli"),("turist sayısı","turist|geliş|geceleme"),
("bebek ölümleri","bebek ölüm"),("ortalama yaşam süresi","yaşam süre"),("patates ve fasulye üretimi","patates"),("vatandaşların belediyeye şikayetleri","çözüm masası|şikayet"),("kiralık bisiklet kullanımı","bisiklet kira"),
("hava kirliliği","hava kalitesi|emisyon|egzoz"),("gürültüden şikayet","gürültü"),("bina kaç katlı","kat dağılış"),("göç alan iller","ikamet|göç"),("kişi başına düşen araba","otomobil")]
HICBIRI=["deprem fayları","heyelan riski","sel basan yerler","kira fiyatları","satılık arsalar","imar planı","hava durumu","havalimanı","feribot iskelesi","metro","teleferik","cep telefonu baz istasyonu",
"rüzgar türbinleri","güneş paneli tarlası","doğal gaz boruları","yangın muslukları","sokak lambaları","güvenlik kameraları","seçim sandığı","yabancı konsolosluk","kaplıca","mağaralar","golf sahası",
"yol çalışması","bina yaşı","arazi yüksekliği","uydu fotoğrafı","balık tutulan yerler","işsizlik oranı","döviz kuru"]
