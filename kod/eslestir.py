"""Başka şehirlerin harita veri setlerini kendi katman adlarımızla eşleştirir (yalnız başlık). Çıktı: veri/eslesme.json"""
import json,os,sys
from arama import Arama,KOK
from resmi_ad import temizle
a=Arama(); out=[]
for p,h,il in (("42","acikveri.konya.bel.tr","konya"),("34","data.ibb.gov.tr","istanbul"),("35","acikveri.bizizmir.com","izmir")):
    R=[x for x in json.load(open(os.path.join(KOK,"veri","kapilar",h+".json"),encoding="utf-8"))["result"]["results"] if {(y.get("format") or "").upper() for y in x["resources"]}&{"GEOJSON","KML","KMZ","SHP"}]
    E=a.kod([temizle(x["title"],il)["oz"] for x in R],"sts"); D=a.kod(a.adlar,"sts"); S=E@D.T; N=E@a.kod(__import__("olmayan").OLMAYAN,"sts").T
    for x,s,n in zip(R,S,N):
        i=int(s.argmax()); out.append({"il":p,"baslik":x["title"],"katman":a.adlar[i],"puan":round(float(s[i]),3),"lisans":x.get("license_title"),"sayfa":f"https://{h}/dataset/{x['name']}"}); print(p,round(float(s[i]),2),x["title"][:62],"->",a.adlar[i])
json.dump(out,open(os.path.join(KOK,"veri","eslesme.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
