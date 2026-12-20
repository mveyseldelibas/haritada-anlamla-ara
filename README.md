# Haritada anlamla ara

Türkiye'nin 81 ilinin haritasında kendi cümlenle arama: "kedim hastalandı" yazınca veteriner kliniklerini, "depremde nereye gideceğiz" yazınca toplanma alanlarını bulur. Anlam araması [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) ile yapılır.

- Canlı sayfa (sunucusuz, tarayıcıda çalışır): https://huggingface.co/spaces/mvdelibas/haritada-anlamla-ara
- Tarayıcı için 8 bitlik BİLGE ağırlıkları: https://huggingface.co/mvdelibas/haritada-anlamla-ara-bilge-8bit

Bilge ile geliştirilmiştir: https://bilge.gov.tr/license. Resmî bir kurum uygulaması değildir; TÜBİTAK ya da TÜBİTAK BİLGEM tarafından onaylanmamıştır.

Bu depoda kod, ölçüm betikleri ve ölçüm sonuçları var. Veri (`veri/`), eğitim metinleri ve modeller (`ogrenci/metin`, `ogrenci/model`, `web/ogrenci`) ve yayın kopyaları (`yayin/`) betiklerle yeniden üretilir; depoya konmadı.

İki bölüm var. Veri 81 ili kapsıyor, il listeden ya da istekten ("İzmir'de denize girilecek yer") seçiliyor.

1. **Haritada ara:** Kullanıcı ne aradığını kendi cümlesiyle yazar, en yakın üç katman çıkar, seçtiği haritada açılır. Haritada olmayan bir konuysa bunu söyler. İstanbul, İzmir, Konya ve Sakarya'da belediyenin açık veri tablolarını da önerir.
2. **Sorun bildir (deneme):** Yazılan başvurunun konusunu ve olası birimini önerir, 100 metre içindeki benzer kaydı gösterir. Birleştirmeye kullanıcı karar verir. Hiçbir kuruma gönderilmez, kayıtlar yalnız tarayıcıda durur.

## Veri
- © OpenStreetMap katkıcıları (ODbL), 12.11.2026: 81 il, 1,49 milyon kayıt. Katman sayısı ile göre 57-117. Kayıtlar eksik olabilir: örneğin Ankara'da yalnız 14 toplanma alanı, Türkiye genelinde yalnız 14.416 mahalle ve köy sınırı var. "Kayıt yok" o yerin gerçekte olmadığı anlamına gelmez.
- Birkaç ile yayılan alanlar sınırda kesilmez; hangi illere yazılacağı birkaç noktasından bulunur, bu yüzden bir ilde eksik kalabilir.
- Sakarya'da ayrıca Büyükşehir Belediyesi Açık Veri Portalı, 34 katman (lisans: https://veri.sakarya.bel.tr/license, kaynak göstermek şart). Aynı konuda resmî veri OSM'nin yerine geçer. Telefon ve web alanları alınmadı. İlçe sınırları mahallelerden türetildi.
- Askerî alan, cezaevi ve kamera katmanları alınmadı.
- Tablolar: dört kapının veri setlerinin yalnız başlığı ve bağlantısı.
- Başvuru konuları ve örnek cümleler elle yazıldı (`kod/konular.py`), gerçek başvuru yok. Birimlerin görev paylaşımı belediyeye göre değişir.

## Arama
Bilge-embedding-1B, bu bilgisayardaki ekran kartında. Yazılan metin dışarı gitmez. Altlık harita OpenFreeMap'ten gelir.
Olmayanı ayırma: istek, haritada bulunmayan 106 konuya (`kod/olmayan.py`) katmanlardan daha yakınsa "yok" denir.
Bilge ile geliştirilmiştir: https://bilge.gov.tr/license. Resmî bir kurum uygulaması değildir.

## Ölçüm (18.12.2026)
İstekleri kodu görmeyen ayrı bir yapay zekâ yardımcısı yazdı; gerçek kullanıcı verisi değildir. Eşikler yalnız eski isteklerle seçildi (`olcum/ayarla.py`).

| | Türkçe harfli | Harfsiz yazım |
|---|---|---|
| Katman, 120 istek: ilk sırada / ilk üçte | %85,0 / %95,0 | %80,0 / %90,0 |
| Haritada olan istek için "var" dedi | %90,8 | %90,0 |
| Haritada olmayan 60 istek için "yok" dedi | %88,3 | %85,0 |
| Başvuru konusu, 110 başvuru: ilk sırada / ilk üçte | %90,0 / %98,2 | %89,1 / %97,3 |
| Aynı sorunu anlatan 40 çiftten yakalanan | %80,0 | %75,0 |
| Farklı sorunu anlatan 40 çiftten yanlışlıkla benzer denen | %17,5 | %22,5 |

Tablo önerisi eski isteklerle yeniden denendi (Sakarya): 30 sorunun 29'unda doğru tablo çıktı, 118 harita isteğinin 11'inde gereksiz tablo gösterildi.

Harfli sütun ilk kör ölçümdür. Harfsiz sütunda başvuruya harf tamamlama, ilk ölçüm görüldükten sonra eklendi; ilk ölçümde konu %83,6, benzer %55,0, yanlış %17,5 idi (`olcum/bagimsiz_sonuc_ilk_kor.json`).
Önceki sürüm, olmayan isteklerin %33,3'ünü ayırabiliyordu (17.12 gecesi, başka 30 istek; doğrudan aynı test değil).

## Şehir kapılarını eşleştirme
`kod/eslestir.py` Konya, İstanbul ve İzmir kapılarındaki 75 harita veri setini başlığından bizim katman adlarıyla eşleştirir (`veri/eslesme.json`). Yalnız öneridir, yüksek puanlı yanlışlar var ("Sağlık Tesisleri" → Hastaneler), elle onay ister. İndirme yapmaz.

## Çalıştırma
`python kod/sunucu.py 8817`, sonra http://localhost:8817
Veriyi yenileme: `kod/cikar_tr.py <turkey.osm.pbf> veri/tr_osm` (yaklaşık 27 dakika, 2 GB geçici disk), sonra `kod/birlestir.py`. Sakarya resmî katmanları: `kod/indir_sakarya.py`, `kod/resmi.py`.
Eski sürümden kalanlar: `kod/cikar.py`, `olcum/olc.py`, `olcum/olc2.py`.

## Hugging Face sürümü (kurulmadı)
`kod/space_hazirla.py` dosyaları `yayin/space` altında toplar, yükleme yapmaz. 18.12.2026'da özel Space denemesi reddedildi: hesap ücretsiz ZeroGPU barındırmaya uygun görülmüyor. Bu sürüm henüz hiç çalıştırılmadı.

## Tarayıcı sürümü (statik)
Sunucusuz sürüm `yayin/statik` altında (131 MB, ilk açılışta ~41 MB iner). Sorguyu Bilge-embedding-1B'yi taklit eden küçük bir öğrenci model (multilingual-e5-small, sözlük 22.521, 8 bit, düz JavaScript) çevirir; katman ve konu vektörleri BİLGE'den hazır gelir.
Yeniden üretmek için `sh ogrenci/hepsi.sh` (öğretmen vektörleri ~50 dk, eğitim ~10 dk, işlemcide). Ayrıntılar ve ölçüm tablosu `yayin/statik/README.md`.
Kör ölçümde (19.12.2026) öğrenci BİLGE'nin gerisinde: doğru katman ilk sırada %80,0 (BİLGE %85,0), "haritada yok" %81,7 (%88,3), şikâyet konusu %80,9 (%90,0), aynı şikâyeti eşleme %65,0 (%80,0). Tarayıcı ile Python sonuçları birebir aynı (261 belirteç, 64 arama, 8 şikâyet).
Yerel deneme: `python -m http.server 8818 --directory yayin/statik`, sonra http://localhost:8818

## Gerçek BİLGE tarayıcıda (WebGPU)
Sayfadaki "Gerçek BİLGE modeliyle ara" kutusu işaretlenince sorguyu öğrenci yerine Bilge-embedding-1B çevirir. Ağırlıklar satır başına 8 bite indirildi (`bilge_web/disari.py`), motor `web/bilge.js`: matris çarpımları ekran kartında (WGSL), norm, RoPE, dikkat ve havuzlama işlemcide. Sözcük tablosunun yalnız gereken satırları HTTP Range ile okunur. İlk seferde ~1,3 GB iner, tarayıcıda saklanır; arama başına 1,5–3 saniye (tümleşik Intel ekran kartı). WebGPU yoksa ya da ekran kartı bağlantısı koparsa öğrenci model sürer. "Sorun bildir" sekmesi her zaman öğrenci modeli kullanır.
8 bit sürümün kör ölçümü (`olcum/bagimsiz_nicem.py`, `olcum/bilge_nicem8.json`): doğru katman ilk sırada %85,0 (tam BİLGE %85,0), "haritada yok" %88,3 (%88,3), konu ilk sırada %90,0 (%90,0), aynı şikâyeti eşleme %77,5 (%80,0).
Eşitlik sınaması: `bilge_web/esitlik.py` aynı 8 bit ağırlıklarla PyTorch vektörlerini üretir, `bilge_web/dene.html` tarayıcıda karşılaştırır (20 örnek, kosinüs 1,000000, belirteç farkı yok). Yerel deneme sunucusu Range destekler: `python bilge_web/sunucu.py . 8819`, sonra http://localhost:8819/bilge_web/dene.html

## Lisans
Kod MIT lisanslı (`LICENSE`). Bilge-embedding-1B ve ondan türetilen ağırlıklar TÜBİTAK Bilge Community License 1.0'a tabidir. Veri: © OpenStreetMap katkıcıları (ODbL); Sakarya Büyükşehir Belediyesi Açık Veri Portalı (kaynak gösterilerek).
