"""Bağımsız ölçüm: istekleri kodu görmeyen ayrı bir yazar (yapay zekâ yardımcısı) yazdı. Eşikler ayar.json'dan, burada seçilmez. Kullanım: bagimsiz_olc.py <çıktı adı>"""
import sys,os,json
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
from arama import Arama,A
a=Arama(); R={"ayar":A}; HATA={}
for yazim,dosya in (("harfli","bagimsiz_harfli.json"),("harfsiz","bagimsiz.json")):
    v=json.load(open(os.path.join(B,dosya),encoding="utf-8")); r={}; ht={}
    # Katman isabeti bütün Türkiye kataloğunda ölçülür (bir ilde kaydı olmayan katman yüzünden haksız hata yazılmasın)
    h1=h3=var=0; ht["var"]=[]
    for x in v["var"]:
        p,o,_=a.puanla(x["q"],"54"); i=[a.idler[a.adlar[j]] for j in (-p).argsort()]; i=list(dict.fromkeys(i))[:3]; bul=p.max()>=A["esik"] and p.max()>=o.max()+A["pay"]
        h1+=i[0] in x["katman"]; h3+=any(q in x["katman"] for q in i); var+=bool(bul)
        if i[0] not in x["katman"] or not bul: ht["var"].append((x["q"],x["katman"],i,bool(bul)))
    n=len(v["var"]); r["katman"]={"n":n,"ilk":round(100*h1/n,1),"ilk3":round(100*h3/n,1),"var_denilen":round(100*var/n,1)}
    y=0; ht["yok"]=[]
    for q in v["yok"]:
        p,o,_=a.puanla(q,"54"); bul=p.max()>=A["esik"] and p.max()>=o.max()+A["pay"]; y+=not bul
        if bul: ht["yok"].append((q,a.adlar[int(p.argmax())],round(float(p.max()),2),round(float(o.max()),2)))
    r["yok"]={"n":len(v["yok"]),"ayirilan":round(100*y/len(v["yok"]),1)}
    k1=k3=0; ht["konu"]=[]
    for x in v["basvuru"]:
        i=[k["id"] for k in a.basvuru(x["metin"])["konular"]]; k1+=i[0] in x["konu"]; k3+=any(q in x["konu"] for q in i)
        if i[0] not in x["konu"]: ht["konu"].append((x["metin"],x["konu"],i))
    n=len(v["basvuru"]); r["konu"]={"n":n,"ilk":round(100*k1/n,1),"ilk3":round(100*k3/n,1)}
    dp=yp=0; ht["cift"]=[]
    for x in v["ciftler"]:
        b=bool(a.basvuru(x["a"],[{"id":"1","metin":x["b"]}])["benzer"]); dp+=b and x["ayni"]; yp+=b and not x["ayni"]
        if b!=x["ayni"]: ht["cift"].append((x["a"],x["b"],x["ayni"]))
    t=sum(x["ayni"] for x in v["ciftler"]); r["cift"]={"ayni":t,"yakalanan":round(100*dp/t,1),"farkli":len(v["ciftler"])-t,"yanlis_birlestirme":round(100*yp/(len(v["ciftler"])-t),1)}
    R[yazim]=r; HATA[yazim]=ht; print(yazim,json.dumps(r,ensure_ascii=False))
ad=sys.argv[1] if len(sys.argv)>1 else "bagimsiz_sonuc"; json.dump(R,open(os.path.join(B,ad+".json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1); json.dump(HATA,open(os.path.join(B,ad+"_hatalar.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
