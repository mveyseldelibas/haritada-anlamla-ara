"""Başvuru konusu ve benzer başvuru için seçenekleri geliştirme verisinde karşılaştırır (bagimsiz*.json AÇILMAZ)."""
import sys,os
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
import numpy as np; from arama import Arama; from konular import KONU
a=Arama(); M=[e for _,e in a.ko]; kn=a.kn; n=len(M); AD=[k[1] for k in KONU]
print("istemler",list(a.m.prompts))
for tur in ("sts","query","document","classification"):
    if tur not in a.m.prompts: continue
    E=a.kod(M,tur); S=E@E.T; np.fill_diagonal(S,-1)
    for adt in ("document",tur):
        Z=E@a.kod(AD,adt).T
        for k in (1,2,3):
            X=np.array([[np.sort(S[i][kn==c])[-k:].mean() for c in range(len(KONU))] for i in range(n)]); zs=lambda v:(v-v.mean(1,keepdims=True))/v.std(1,keepdims=True)
            r={}
            for w in (0,.3,.5,.7,1): T=(1-w)*zs(X)+w*zs(Z); s=(-T).argsort(1); r[w]=(round(float((s[:,0]==kn).mean()),3),round(float((s[:,:3]==kn[:,None]).any(1).mean()),3))
            print(tur,"ad:",adt,"k",k,r)
