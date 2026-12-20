import sys,os,json,re
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
from istekler2 import *; from arama import Arama,ESIK,kucuk
a=Arama(); ids={k["id"] for k in a.katalog}; r={"katman":len(a.katalog),"tablo_konu":len(a.tablolar),"esik":ESIK}
for kume,ad in ((VAR,"eski_istekler"),(YENI,"yeni_katman_istekleri")):
    h1=h3=g=0; kac=[]
    for q,b in kume:
        k=b.split("|"); assert any(i in ids for i in k),(q,b); s=a.ara(q); i=[x["id"] for x in s["adaylar"]]; h1+=i[0] in k; h3+=any(x in k for x in i); g+=bool(s["tablolar"])
        if not any(x in k for x in i): kac.append((q,[x["ad"] for x in s["adaylar"]]))
    n=len(kume); r[ad]={"n":n,"ilk":round(100*h1/n,1),"ilk3":round(100*h3/n,1),"gereksiz_tablo":round(100*g/n,1)}; print(ad,r[ad]); print("  ilk üçte yok:",*kac,sep="\n   ")
ok=gos=0; kac=[]
for q,b in TABLO:
    assert any(re.search(b,kucuk(t["ad"])) for t in a.tablolar),(q,b); s=a.ara(q); t=s["tablolar"]; gos+=bool(t); d=any(re.search(b,kucuk(x["ad"])) for x in t); ok+=d
    if not d: kac.append((q,[x["ad"] for x in t],s["adaylar"][0]["ad"],s["adaylar"][0]["puan"]))
n=len(TABLO); r["tablo"]={"n":n,"dogru_tablo_gosterilen":round(100*ok/n,1),"tablo_gosterilen":round(100*gos/n,1)}; print("tablo",r["tablo"]); print("  kaçan:",*kac,sep="\n   ")
red=0; gec=[]
for q in HICBIRI:
    s=a.ara(q); y=not s["bulundu"] and not s["tablolar"]; red+=y
    if not y: gec.append((q,s["adaylar"][0]["ad"],s["adaylar"][0]["puan"],[x["ad"] for x in s["tablolar"]]))
r["hicbiri"]={"n":len(HICBIRI),"emin_degilim_diyen":round(100*red/len(HICBIRI),1)}; print("hiçbiri",r["hicbiri"]); print("  geçen:",*gec,sep="\n   ")
json.dump(r,open(os.path.join(B,"sonuc2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
