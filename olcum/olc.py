"""Yeni istekleri önceden seçilmiş eşikle ölçer; eşik burada YENİDEN SEÇİLMEZ."""
import sys,os,json
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
from istekler import VAR,YOK; from arama import Arama,ESIK
a=Arama(); ids=[k["id"] for k in a.katalog]; ads={k["id"]:k["ad"] for k in a.katalog}
for _,x in VAR: assert any(i in ids for i in x.split("|")),x
P=a.puanlar([q for q,_ in VAR]); Y=a.puanlar(YOK); h1=h3=gec=0; n=len(VAR); kacan=[]; dus=[]
for (q,b),p in zip(VAR,P):
    s=[ids[i] for i in (-p).argsort()[:3]]; k=b.split("|"); h1+=s[0] in k; h3+=any(i in k for i in s); gec+=p.max()>=ESIK
    if s[0] not in k: kacan.append((q,[ads[i] for i in s],round(float(p.max()),2)))
    if p.max()<ESIK: dus.append((q,round(float(p.max()),2),s[0] in k))
red=int((Y.max(1)<ESIK).sum())
r={"istek":n,"ilk_sira":round(100*h1/n,1),"ilk_3":round(100*h3/n,1),"var_olan_gecen":round(100*gec/n,1),"olmayan":len(YOK),"olmayan_reddedilen":round(100*red/len(YOK),1),"esik":ESIK}
print(r); print("KAÇAN",*kacan,sep="\n "); print("EŞİK ALTINDA KALAN GERÇEK",*dus,sep="\n ")
print("GEÇEN OLMAYAN",*[(q,ads[ids[p.argmax()]],round(float(p.max()),2)) for q,p in zip(YOK,Y) if p.max()>=ESIK],sep="\n ")
json.dump({**r,"kacan":kacan},open(os.path.join(B,"sonuc.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
