"""Öğrenciyi tarayıcı için yazar: web/ogrenci/{model.bin, model.json, tokenizer.json, tokenizer_config.json, sabit.bin}
Doğrusal katmanlar ve sözcük gömmeleri 8 bit (satır başına ölçek), geri kalanı float32. Sabit metin vektörleri (BİLGE) float16.
Ayrıca ogrenci/model/ornek.json: JavaScript sonucunu karşılaştırmak için Python çıktıları."""
import os,sys,json,shutil
os.environ.setdefault("HF_HUB_OFFLINE","1")
import numpy as np,torch
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); M=os.path.join(B,"model"); W=os.path.join(K,"web","ogrenci"); os.makedirs(W,exist_ok=True)
sd={k:v.float() for k,v in torch.load(os.path.join(M,"ogrenci.pt")).items()}; oz=json.load(open(os.path.join(M,"ozet.json"),encoding="utf-8"))
L=oz["katman"]; buf=bytearray(); T={}
def yaz(ad,a,q=False):
    a=a.detach().cpu().numpy().astype(np.float32)
    if q:
        s=np.abs(a).max(1,keepdims=True)/127; s[s==0]=1; i8=np.clip(np.round(a/s),-127,127).astype(np.int8)
        T[ad]={"tur":"i8","sekil":list(a.shape),"o":len(buf),"so":len(buf)+i8.nbytes}; buf.extend(i8.tobytes()); buf.extend(s.astype(np.float32).ravel().tobytes())
        while len(buf)%4: buf.append(0)
        return torch.tensor(i8.astype(np.float32)*s)
    T[ad]={"tur":"f32","sekil":list(a.shape),"o":len(buf)}; buf.extend(a.tobytes()); return torch.tensor(a)
q={}
e="e.embeddings."
q["kelime"]=yaz("kelime",sd[e+"word_embeddings.weight"],True); q["konum"]=yaz("konum",sd[e+"position_embeddings.weight"][:128]); q["tip"]=yaz("tip",sd[e+"token_type_embeddings.weight"][0])
q["ln0_g"]=yaz("ln0_g",sd[e+"LayerNorm.weight"]); q["ln0_b"]=yaz("ln0_b",sd[e+"LayerNorm.bias"])
for i in range(L):
    p=f"e.encoder.layer.{i}."
    for ad,k in (("q","attention.self.query"),("k","attention.self.key"),("v","attention.self.value"),("o","attention.output.dense"),("ara","intermediate.dense"),("cik","output.dense")):
        q[f"{i}.{ad}.w"]=yaz(f"{i}.{ad}.w",sd[p+k+".weight"],True); q[f"{i}.{ad}.b"]=yaz(f"{i}.{ad}.b",sd[p+k+".bias"])
    for ad,k in (("ln1","attention.output.LayerNorm"),("ln2","output.LayerNorm")):
        q[f"{i}.{ad}_g"]=yaz(f"{i}.{ad}_g",sd[p+k+".weight"]); q[f"{i}.{ad}_b"]=yaz(f"{i}.{ad}_b",sd[p+k+".bias"])
q["bas.w"]=yaz("bas.w",sd["p.weight"],True); q["bas.b"]=yaz("bas.b",sd["p.bias"])
open(os.path.join(W,"model.bin"),"wb").write(bytes(buf)); json.dump({"katman":L,"gizli":384,"bas":12,"cikis":2048,"on":oz["on"],"uzunluk":oz["uzunluk"],"t":T},open(os.path.join(W,"model.json"),"w"),ensure_ascii=False)
for f in ("tokenizer.json","tokenizer_config.json"): shutil.copy2(os.path.join(M,f),os.path.join(W,f))
# sabit metinler (BİLGE, float16): katman adları, olmayan, tablolar, konu örnekleri, konu adları
z=np.load(os.path.join(K,"veri","gomme.npz")); G=[z["g%d"%i] for i in range(5)]
open(os.path.join(W,"sabit.bin"),"wb").write(np.concatenate(G).astype(np.float16).tobytes()); json.dump({"boy":[len(g) for g in G],"iz":str(z["iz"])},open(os.path.join(W,"sabit.json"),"w"))
# 8 bitli ağırlıklarla Python ileri hesabı (JavaScript ile aynı adımlar)
def ln(x,g,b): m=x.mean(-1,keepdim=True); v=((x-m)**2).mean(-1,keepdim=True); return (x-m)/torch.sqrt(v+1e-12)*g+b
def ileri(ids):
    n=len(ids); x=q["kelime"][ids]+q["konum"][:n]+q["tip"]; x=ln(x,q["ln0_g"],q["ln0_b"])
    for i in range(L):
        f=lambda a,y:y@q[f"{i}.{a}.w"].T+q[f"{i}.{a}.b"]
        Q,Kk,V=[f(a,x).view(n,12,32).transpose(0,1) for a in "qkv"]; a=torch.softmax(Q@Kk.transpose(1,2)/32**.5,-1)@V; a=a.transpose(0,1).reshape(n,384)
        x=ln(x+f("o",a),q[f"{i}.ln1_g"],q[f"{i}.ln1_b"]); h=f("ara",x); h=h*.5*(1+torch.erf(h/2**.5)); x=ln(x+f("cik",h),q[f"{i}.ln2_g"],q[f"{i}.ln2_b"])
    v=x.mean(0)@q["bas.w"].T+q["bas.b"]; return v/v.norm()
from transformers import PreTrainedTokenizerFast
yt=PreTrainedTokenizerFast(tokenizer_file=os.path.join(M,"tokenizer.json"))
sys.path.insert(0,B); import ogrenci_py
O=ogrenci_py.Ogrenci()
ORN=["query: kedim hastalandı","query: en yakin eczane nerde","passage: sokağımızdaki lamba üç gündür yanmıyor","query: İzmir'de müze","passage: merhaba nasılsınız"]
R=[]
for s in ORN:
    ids=yt(s)["input_ids"]; v=ileri(torch.tensor(ids)); t=O.ham(s)
    R.append({"metin":s,"ids":ids,"v":[round(float(x),6) for x in v[:16]],"tam_kos":round(float(v@t),5)})
json.dump(R,open(os.path.join(M,"ornek.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("model.bin",round(len(buf)/2**20,1),"MB; elle yazılan hesap ile BertModel arası kosinüs (ikisi de 8 bit):",[r["tam_kos"] for r in R])
