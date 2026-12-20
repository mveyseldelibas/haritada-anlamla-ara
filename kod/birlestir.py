"""veri/tr_osm + Sakarya resmî katmanları -> veri/il/<plaka>; dört kapının veri seti başlıkları -> veri/tablolar.json"""
import json,os,re,gzip,shutil
from resmi_ad import temizle
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","veri"); H=os.path.join(V,"il"); oku=lambda p:json.load(open(p,encoding="utf-8"))
shutil.rmtree(H,ignore_errors=True); os.rename(os.path.join(V,"tr_osm"),H); shutil.move(os.path.join(H,"iller.json"),os.path.join(V,"iller.json"))
R=[x for x in oku(os.path.join(V,"katalog.json"))["katmanlar"] if x["kaynak"]!="OpenStreetMap"]; y=os.path.join(H,"54","katalog.json"); k=[x for x in oku(y) if x["id"] not in {r["id"] for r in R}]
for r in R:
    b=open(os.path.join(V,"katman",r["id"]+".geojson"),"rb").read(); gzip.open(os.path.join(H,"54",r["id"]+".geojson.gz"),"wb",6).write(b); r["kb"]=len(b)//1024
json.dump(k+R,open(y,"w",encoding="utf-8"),ensure_ascii=False)
I=oku(os.path.join(V,"iller.json")); [x.update(katman=len(k+R)) for x in I if x["plaka"]=="54"]; json.dump(I,open(os.path.join(V,"iller.json"),"w",encoding="utf-8"),ensure_ascii=False)
T={}
for p,h,il in (("34","data.ibb.gov.tr","istanbul"),("35","acikveri.bizizmir.com","izmir"),("42","acikveri.konya.bel.tr","konya"),("54","veri.sakarya.bel.tr","sakarya")):
    g={}
    for x in oku(os.path.join(V,"kapilar",h+".json"))["result"]["results"]:
        if p=="54" and any((z.get("format") or "").upper()=="KMZ" for z in x["resources"]): continue
        t=temizle(x["title"],il); t["sayfa"]=f"https://{h}/dataset/{x['name']}"; o=g.get(t["oz"].lower())
        if not o or t["yil"]>o["yil"]: g[t["oz"].lower()]=t
    T[p]=list(g.values()); print(p,len(T[p]))
json.dump(T,open(os.path.join(V,"tablolar.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=0)
