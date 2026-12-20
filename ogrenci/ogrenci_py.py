"""Tarayıcıdaki öğrenci modelin Python eşi: web/ogrenci/model.bin (8 bit) okunur, aynı ağırlıklarla çalışır. Ölçümler bununla yapılır.
arama.py içinde OGRENCI=1 ortam değişkeniyle kullanılır."""
import os,json
import numpy as np,torch,torch.nn.functional as F
from transformers import BertConfig,BertModel,PreTrainedTokenizerFast
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","web","ogrenci")
class Ogrenci:
    def __init__(s,cihaz="cpu"):
        j=json.load(open(os.path.join(W,"model.json"),encoding="utf-8")); b=open(os.path.join(W,"model.bin"),"rb").read(); T=j["t"]; s.on=j["on"]; s.uz=j["uzunluk"]
        def al(ad):
            t=T[ad]; n=int(np.prod(t["sekil"]))
            if t["tur"]=="f32": return torch.tensor(np.frombuffer(b,np.float32,n,t["o"]).reshape(t["sekil"]).copy())
            w=np.frombuffer(b,np.int8,n,t["o"]).reshape(t["sekil"]).astype(np.float32); sc=np.frombuffer(b,np.float32,t["sekil"][0],t["so"])[:,None]; return torch.tensor(w*sc)
        L=j["katman"]; kel=al("kelime")
        c=BertConfig(vocab_size=kel.shape[0],hidden_size=384,num_hidden_layers=L,num_attention_heads=12,intermediate_size=1536,max_position_embeddings=128,type_vocab_size=1,layer_norm_eps=1e-12,hidden_act="gelu")
        m=BertModel(c,add_pooling_layer=False); e=m.embeddings; sd={"embeddings.word_embeddings.weight":kel,"embeddings.position_embeddings.weight":al("konum"),"embeddings.token_type_embeddings.weight":al("tip")[None],
            "embeddings.LayerNorm.weight":al("ln0_g"),"embeddings.LayerNorm.bias":al("ln0_b")}
        for i in range(L):
            p=f"encoder.layer.{i}."
            for ad,k in (("q","attention.self.query"),("k","attention.self.key"),("v","attention.self.value"),("o","attention.output.dense"),("ara","intermediate.dense"),("cik","output.dense")):
                sd[p+k+".weight"]=al(f"{i}.{ad}.w"); sd[p+k+".bias"]=al(f"{i}.{ad}.b")
            for ad,k in (("ln1","attention.output.LayerNorm"),("ln2","output.LayerNorm")): sd[p+k+".weight"]=al(f"{i}.{ad}_g"); sd[p+k+".bias"]=al(f"{i}.{ad}_b")
        sd={k:v for k,v in sd.items()}; eks=m.load_state_dict(sd,strict=False); assert not [k for k in eks.missing_keys if "position_ids" not in k],eks
        s.m=m.eval().to(cihaz); s.bw=al("bas.w").to(cihaz); s.bb=al("bas.b").to(cihaz); s.c=cihaz
        s.tok=PreTrainedTokenizerFast(tokenizer_file=os.path.join(W,"tokenizer.json"),pad_token="<pad>")
    @torch.no_grad()
    def ham(s,x):
        return s.toplu([x])[0]
    @torch.no_grad()
    def toplu(s,X):
        out=[]
        for a in range(0,len(X),64):
            b=s.tok(X[a:a+64],padding=True,truncation=True,max_length=s.uz,return_tensors="pt").to(s.c); m=b["attention_mask"]
            h=s.m(input_ids=b["input_ids"],attention_mask=m,token_type_ids=torch.zeros_like(m)).last_hidden_state; h=(h*m[...,None]).sum(1)/m.sum(1,keepdim=True)
            out.append(F.normalize(h@s.bw.T+s.bb,dim=-1).cpu())
        return torch.cat(out)
    def kodla(s,x,tur): return s.toplu([s.on[tur]+t for t in x]).numpy().astype("float32")
