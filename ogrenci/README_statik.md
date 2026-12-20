---
title: Haritada anlamla ara
emoji: 🗺️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
pinned: false
license: odbl
short_description: Türkiye haritasında katmanı kendi cümlenle bul
---

# Haritada anlamla ara

Ne aradığını kendi cümlenle yazıyorsun ("kedim hastalandı", "depremde nereye gideceğiz"), uygulama 81 ilin haritasında en yakın üç katmanı buluyor. Aradığın şey haritada yoksa bunu söylüyor. "Sorun bildir" sekmesi bir şikâyetin konusunu ve olası birimini öneriyor, 100 metre içinde aynı sorun daha önce yazılmışsa gösteriyor. Bu sekme bir denemedir: hiçbir kuruma gönderilmez, kayıtlar yalnız senin tarayıcında durur.

## Nasıl çalışıyor

Her şey tarayıcında çalışır, yazdığın metin bilgisayarından çıkmaz. İlk açılışta yaklaşık 40 MB iner ("Gerçek BİLGE" seçilirse ayrıca 1,3 GB).

Arama için iki model var:
- Katman adları, "haritada yok" konuları, tablo başlıkları ve şikâyet örnekleri bir kez [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) ile vektöre çevrildi. Bu vektörler sayfayla birlikte gelir.
- Senin yazdığın cümleyi ise BİLGE'nin vektörlerini taklit etmeyi öğrenen küçük bir model çevirir. Model, [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) (MIT lisansı) üzerine kuruldu; sözlüğü Türkçe metinlere göre küçültüldü ve ağırlıkları 8 bite indirildi. Hesabı düz JavaScript ile yapılır.

Küçük model BİLGE kadar iyi değil. Aşağıdaki tablo farkı gösteriyor.

### Gerçek BİLGE seçeneği

Arama kutusunun altındaki "Gerçek BİLGE modeliyle ara" işaretlenirse senin cümleni de Bilge-embedding-1B çevirir. Model, ağırlıkları 8 bite indirilmiş olarak ([mvdelibas/haritada-anlamla-ara-bilge-8bit](https://huggingface.co/mvdelibas/haritada-anlamla-ara-bilge-8bit)) ekran kartında (WebGPU) çalışır. İlk seferde yaklaşık 1,3 GB iner ve tarayıcıda saklanır; sonraki açılışlar daha hızlıdır. Tümleşik bir Intel ekran kartında arama başına 2–3 saniye sürdü. Ekran kartı desteği olmayan tarayıcıda küçük model kullanılır. Seçim bu tarayıcıda hatırlanır.

8 bit sürüm kör ölçümde özgün modelle hemen hemen aynı sonucu verdi (katman ilk sırada %85,0, "haritada yok" %88,3, konu ilk sırada %90,0). Tarayıcıdaki hesap aynı ağırlıklarla Python'un ürettiği vektörlerle sınandı: 20 örnekte kosinüs benzerliği 1,000000. Metin en çok 64 belirteç olabilir. "Sorun bildir" sekmesi her zaman küçük modeli kullanır: orada yakındaki her şikâyet ayrıca çevrildiği için BİLGE çok yavaş kalırdı.

Bilge ile geliştirilmiştir: https://bilge.gov.tr/license

## Doğruluk

Kör ölçüm seti: 120 katman isteği, haritada olmayan şeyi soran 60 istek, 110 şikâyet cümlesi ve 80 şikâyet çifti (40'ı aynı sorun, 40'ı farklı). Sayılar yüzde.

| Ölçüm | BİLGE (sunucuda, Bilge-embedding-1B) | Bu sayfa (küçük model) |
|---|---|---|
| Doğru katman ilk sırada | 85,0 | 80,0 |
| Doğru katman ilk üçte | 95,0 | 94,2 |
| "Haritada yok" doğru söylendi | 88,3 | 81,7 |
| Şikâyet konusu ilk sırada | 90,0 | 80,9 |
| Şikâyet konusu ilk üçte | 98,2 | 95,5 |
| Aynı sorunu yazan iki şikâyet eşleşti | 80,0 | 65,0 |
| Farklı iki şikâyet yanlışlıkla eşleşti (düşük iyi) | 17,5 | 20,0 |

Türkçe harfler olmadan yazınca ("cocuk parki") küçük model daha çok düşüyor: doğru katman ilk sırada %70,0 (BİLGE %80,0), "haritada yok" %75,0 (BİLGE %85,0), şikâyet konusu ilk sırada %76,4 (BİLGE %89,1).

Tarayıcıdaki hesabın Python'daki modelle aynı sonucu verdiği ayrıca sınandı: 261 metnin belirteçleri, 64 arama ve 8 şikâyet sonucu birebir aynı.

İstekleri, kodu görmeyen ayrı bir yapay zekâ yardımcısı yazdı; gerçek kullanıcı verisi değildir. Eşikler yalnız geliştirme istekleriyle seçildi.

## Eğitim

Küçük model, BİLGE'nin aynı metinlere verdiği vektörlere yaklaşmayı öğrendi (BİLGE öğretmen, küçük model öğrenci). Yaklaşık 21.700 farklı Türkçe metin kullanıldı, her biri iki kipte (arama ve benzerlik), toplam 43.306 örnek:

- 7.468 arama ve şikâyet cümlesi bu bilgisayarda çalışan açık bir dil modeliyle (Gemma) üretildi,
- 12.937 OSM yer ve katman adı,
- 1.351 açık veri tablosu başlığı ve sayfadaki sabit metinler.

Ölçüm isteklerine benzeyen 655 metin eğitimden çıkarıldı; ölçüm seti eğitimde hiç görülmedi. Eğitim 12 katmanın hepsiyle 10 tur sürdü, işlemcide yaklaşık 10 dakika. Ayrı doğrulama metinlerinde öğrenci ile öğretmen vektörleri arasındaki ortalama kosinüs benzerliği 0,856.

## Veri

- © OpenStreetMap katkıcıları (ODbL), 12.11.2026: 81 il, 1,49 milyon kayıt. Kayıtlar eksik olabilir; "kayıt yok" o yerin gerçekte olmadığı anlamına gelmez.
- Sakarya'da ayrıca Sakarya Büyükşehir Belediyesi Açık Veri Portalı'nın 34 katmanı (https://veri.sakarya.bel.tr/license).
- Tablo önerileri İstanbul, İzmir, Konya ve Sakarya açık veri kapılarındaki veri setlerinin yalnız başlığı ve bağlantısıdır.
- Şikâyet konuları ve örnek cümleler elle yazıldı, gerçek başvuru yok. Birimlerin görev paylaşımı belediyeye göre değişir.

Resmî bir kurum uygulaması değildir.
