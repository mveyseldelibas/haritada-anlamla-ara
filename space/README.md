---
title: Haritada Anlamla Ara
emoji: 🗺️
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 6.33.1
python_version: "3.12"
app_file: app.py
pinned: false
models:
- BILGEM-AI/Bilge-embedding-1B
short_description: Ne aradığını yaz, uygun harita katmanını bulsun
---

# Haritada anlamla ara

[Bilge ile geliştirilmiştir](https://bilge.gov.tr/license).

Ne aradığını kendi cümlenle yaz, en yakın harita katmanlarından birini seçip aç. 81 il var. Haritada olmayan bir şey sorarsan bunu söylemeye çalışır; İstanbul, İzmir, Konya ve Sakarya'da ilgili belediye tablolarının bağlantısını da gösterir.

"Sorun bildir" bölümü bir denemedir. Yazdığın sorunun konusunu ve olası birimini önerir, yakındaki benzer kaydı gösterir. Hiçbir kuruma gönderilmez, kayıtlar yalnız tarayıcında durur.

## Veri
- © OpenStreetMap katkıcıları, ODbL, 12 Kasım 2026.
- Sakarya'da 34 katman: Sakarya Büyükşehir Belediyesi Açık Veri Portalı ([lisans](https://veri.sakarya.bel.tr/license)).
- Altlık harita: OpenFreeMap, OpenMapTiles.

Kayıtlar eksik ya da eski olabilir. Haritada görünmeyen bir yer gerçekte var olabilir. Resmî bir uygulama değildir.

## Ne kadar doğru
Deneme isteklerini bir yapay zekâ yardımcısı yazdı, gerçek kullanıcı verisi değildir. 120 istekte doğru katman %85 ilk sırada, %95 ilk üçte çıktı. Haritada olmayan 60 istekten %88'ine "yok" dendi. 110 başvuruda doğru konu %90 ilk sıradaydı. Türkçe harf kullanmadan yazınca sonuçlar biraz düşüyor.

## Gizlilik
Yazdığın metin aramayı yapmak için Hugging Face sunucusuna gider. Uygulama onu kaydetmez.
