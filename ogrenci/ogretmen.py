"""Öğretmen: eğitim metinlerini BİLGE ile kodlar (aynı istem türü: query / sts). Çıktı metin/hedef.npy (float16, N x 2048).
Bilge ile geliştirilmiştir (https://bilge.gov.tr/license)."""
import sys,os,json,time
import numpy as np
B=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(B,"..","kod"))
os.environ.setdefault("HF_HUB_OFFLINE","1")
import arama
L=[json.loads(l) for l in open(os.path.join(B,"metin","egitim.jsonl"),encoding="utf-8")]
m=arama.model_yukle(); H=np.zeros((len(L),2048),np.float16); t0=time.time()
for tur in ("query","sts"):
    i=[n for n,x in enumerate(L) if x["t"]==tur]
    for a in range(0,len(i),512):
        j=i[a:a+512]; H[j]=arama.kodla(m,[L[n]["m"] for n in j],tur).astype(np.float16)
        print(tur,a+len(j),"/",len(i),round(time.time()-t0),"sn",flush=True)
np.save(os.path.join(B,"metin","hedef.npy"),H); print("BITTI",H.shape)
