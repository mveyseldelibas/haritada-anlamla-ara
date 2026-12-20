"""Yalnız tarayıcıda çalışan sürümü yayin/statik/ içine kurar (Hugging Face statik Space ya da herhangi bir dosya sunucusu).
Önce: ogren.py, disari.py, ayarla.py (OGRENCI=1), motor_json.py."""
import os,shutil,json
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); W=os.path.join(K,"web"); C=os.path.join(K,"yayin","statik")
shutil.rmtree(C,ignore_errors=True); os.makedirs(os.path.join(C,"veri"))
s=open(os.path.join(W,"index.html"),encoding="utf-8").read()
for a,b in (('const KIP="sunucu"','const KIP="tarayici"'),
    ('Arama: <a href="https://bilge.gov.tr/license" target="_blank" rel="noopener">Bilge ile geliştirilmiştir</a>. Yazdığın metin bu bilgisayardan çıkmaz.',
     'Arama bu tarayıcıda, BİLGE\'den öğrenen küçük bir modelle yapılır (<a href="https://bilge.gov.tr/license" target="_blank" rel="noopener">Bilge ile geliştirilmiştir</a>). Yazdığın metin bu bilgisayardan çıkmaz. İlk açılışta yaklaşık 40 MB iner; "Gerçek BİLGE" seçilirse 8 bitlik Bilge-embedding-1B ekran kartında (WebGPU) çalışır.')):
    assert s.count(a)==1,a; s=s.replace(a,b)
open(os.path.join(C,"index.html"),"w",encoding="utf-8").write(s)
for f in ("motor.js","ogrenci.js","bilge.js"): shutil.copy2(os.path.join(W,f),C)
shutil.copytree(os.path.join(W,"ogrenci"),os.path.join(C,"ogrenci"))
shutil.copy2(os.path.join(W,"veri","motor.json"),os.path.join(C,"veri"))
shutil.copy2(os.path.join(K,"veri","iller.json"),os.path.join(C,"veri"))
shutil.copytree(os.path.join(K,"veri","il"),os.path.join(C,"veri","il"),ignore=shutil.ignore_patterns("katalog.json"))
shutil.copy2(os.path.join(B,"README_statik.md"),os.path.join(C,"README.md"))
n=sum(len(f) for _,_,f in os.walk(C)); b=sum(os.path.getsize(os.path.join(d,x)) for d,_,f in os.walk(C) for x in f)
print("yayin/statik:",n,"dosya",round(b/2**20),"MB")
