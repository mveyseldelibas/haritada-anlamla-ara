"""Sakarya Büyükşehir açık veri kapısındaki KMZ dosyalarını indirir (ulasav-license: kaynak göstermek şart). Kullanım: indir_sakarya.py <paket_listesi.json> <hedef>"""
import sys,json,os,re,urllib.request
r=json.load(open(sys.argv[1],encoding="utf-8"))["result"]["results"]; D=sys.argv[2]; k=[]
for x in r:
    for y in x["resources"]:
        if (y.get("format") or "").upper()!="KMZ": continue
        assert y["url"].startswith("https://veri.sakarya.bel.tr/"),y["url"]
        ad=re.sub(r"[^a-z0-9-]","",y["url"].rsplit("/",1)[1].rsplit(".",1)[0])+".kmz"
        b=urllib.request.urlopen(urllib.request.Request(y["url"],headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read(30_000_000)
        assert b[:2]==b"PK",(ad,b[:40]); open(os.path.join(D,ad),"wb").write(b); k.append({"baslik":x["title"],"dosya":ad,"lisans":x.get("license_id"),"degisti":x.get("metadata_modified","")[:10],"sayfa":"https://veri.sakarya.bel.tr/dataset/"+x["name"]}); print(ad,len(b)//1024,"KB",x["title"])
json.dump(k,open(os.path.join(D,"liste.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
