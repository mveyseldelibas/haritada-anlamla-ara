"""Tarayıcı sürümü için: BİLGE ağırlıkları 8 bit (satır başına ölçek) ya da 4 bit (64'lük gruplar) yapılınca kör ölçüm ne olur.
Yalnız sorgu kodlaması etkilenir; sabit metin vektörleri veri/gomme.npz'den (tam BİLGE) gelir, tarayıcıda da öyle olacak.
Kullanım: bagimsiz_nicem.py 8|4  -> olcum/bilge_nicem8.json"""
import sys,os,runpy,torch
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
BIT=int(sys.argv[1]); import arama
def nicemle(W):
    W=W.float()
    if BIT==8:
        s=W.abs().amax(1,keepdim=True).clamp(min=1e-8)/127; return (W/s).round().clamp(-127,127)*s
    G=64; o,i=W.shape; w=W.view(o,i//G,G); s=w.abs().amax(2,keepdim=True).clamp(min=1e-8)/7
    return ((w/s).round().clamp(-7,7)*s).view(o,i)
_y=arama.model_yukle
def yukle(**ek):
    m=_y(**ek); n=0
    with torch.no_grad():
        for ad,mod in m.named_modules():
            if isinstance(mod,(torch.nn.Linear,torch.nn.Embedding)):
                W=mod.weight
                for a in range(0,W.shape[0],4096): W[a:a+4096].copy_(nicemle(W[a:a+4096]))   # parça parça: bellek taşmasın
                n+=1
    print("nicemlenen katman",n,"bit",BIT,flush=True); return m
arama.model_yukle=yukle
sys.argv=[os.path.join(B,"bagimsiz_olc.py"),"bilge_nicem%d"%BIT]
runpy.run_path(sys.argv[0],run_name="__main__")
