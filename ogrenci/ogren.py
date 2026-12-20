"""Öğrenci: multilingual-e5-small (sözlüğü Türkçeye budanmış) + 384->2048 izdüşüm. BİLGE vektörlerini taklit eder.
Kayıp: kosinüs + sabit metinlere (katman, olmayan, tablo, konu) benzerliklerin farkı.
Kullanım: python ogren.py [katman sayısı=12] [tur=8]   -> model/ (ogrenci.pt, tokenizer.json, ozet.json)"""
import sys,os,json,glob,gzip,time,math,random
os.environ.setdefault("HF_HUB_OFFLINE","1")
import numpy as np,torch,torch.nn.functional as F
from transformers import AutoTokenizer,AutoModel
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); CIK=os.path.join(B,"model"); os.makedirs(CIK,exist_ok=True)
KAT=int(sys.argv[1]) if len(sys.argv)>1 else 12; TUR=int(sys.argv[2]) if len(sys.argv)>2 else 8
ON={"query":"query: ","sts":"passage: "}; UZ=64
torch.manual_seed(0); random.seed(0)
L=[json.loads(l) for l in open(os.path.join(B,"metin","egitim.jsonl"),encoding="utf-8")]; H=np.load(os.path.join(B,"metin","hedef.npy"))
z=np.load(os.path.join(K,"veri","gomme.npz")); A=np.concatenate([z["g%d"%i] for i in range(5)]); bol=np.cumsum([0]+[len(z["g%d"%i]) for i in range(5)])
tok=AutoTokenizer.from_pretrained("intfloat/multilingual-e5-small")
# --- sözlük budama: eğitim metinleri + bütün OSM adları + sabit metinler + tek karakterler
def adlar():
    for p in glob.glob(os.path.join(K,"veri","il","*","*.geojson.gz")):
        for f in json.load(gzip.open(p,"rt",encoding="utf-8"))["features"]:
            a=(f.get("properties") or {}).get("ad")
            if a: yield a
say={}
def ekle(ms):
    for ids in tok(list(ms),add_special_tokens=False)["input_ids"]:
        for i in ids: say[i]=say.get(i,0)+1
ekle([x["m"] for x in L]); ekle([v for v in ON.values()])
tamp=[]
for a in adlar():
    tamp.append(a)
    if len(tamp)==20000: ekle(tamp); tamp=[]
ekle(tamp)
V=tok.convert_ids_to_tokens(list(range(len(tok))))
TEK=set("abcçdefgğhıijklmnoöprsştuüvyzqwxâîûABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWXÂÎÛ0123456789.,;:!?'\"()-/&%+*#@=_<>[]’“”…")
tut=sorted({0,1,2,3}|set(say)|{i for i,t in enumerate(V) if t.lstrip("▁") in TEK and len(t.lstrip("▁"))<=1}); eski2yeni={o:n for n,o in enumerate(tut)}
print("sözlük",len(V),"->",len(tut),flush=True)
tj=json.loads(tok.backend_tokenizer.to_str()); voc=tj["model"]["vocab"]; tj["model"]["vocab"]=[voc[i] for i in tut]; tj["model"]["unk_id"]=3
tj["added_tokens"]=[a for a in tj["added_tokens"] if a["id"]<4]
# transformers.js 3.5.1 yeni Metaspace biçiminde kelime başı işaretini eklemiyor: eski biçimle yaz (Python sonucu değişmez, 14.862 metinde sınandı)
tj["pre_tokenizer"]=tj["decoder"]={"type":"Metaspace","replacement":"▁","add_prefix_space":True,"prepend_scheme":"always","split":True}
json.dump(tj,open(os.path.join(CIK,"tokenizer.json"),"w",encoding="utf-8"),ensure_ascii=False)
json.dump({"tokenizer_class":"XLMRobertaTokenizer","bos_token":"<s>","eos_token":"</s>","cls_token":"<s>","sep_token":"</s>","pad_token":"<pad>","unk_token":"<unk>","model_max_length":512,"clean_up_tokenization_spaces":True},open(os.path.join(CIK,"tokenizer_config.json"),"w"))
from transformers import PreTrainedTokenizerFast
yt=PreTrainedTokenizerFast(tokenizer_file=os.path.join(CIK,"tokenizer.json"),bos_token="<s>",eos_token="</s>",pad_token="<pad>",unk_token="<unk>",cls_token="<s>",sep_token="</s>")
# budanmış belirteçleyici, budanmamışın sonucunu eşlenmiş kimliklerle aynen vermeli (eğitim metinlerinde)
fark=sum(yt(x["m"])["input_ids"]!=[eski2yeni.get(i,3) for i in tok(x["m"])["input_ids"]] for x in L[:3000]); print("belirteç farkı (3000 metin)",fark,flush=True)
# --- model
class Ogr(torch.nn.Module):
    def __init__(s):
        super().__init__(); s.e=AutoModel.from_pretrained("intfloat/multilingual-e5-small"); w=s.e.embeddings.word_embeddings.weight.data[tut].clone()
        s.e.embeddings.word_embeddings=torch.nn.Embedding(len(tut),384,padding_idx=1); s.e.embeddings.word_embeddings.weight.data=w; s.e.config.vocab_size=len(tut)
        s.e.encoder.layer=s.e.encoder.layer[:KAT]; s.e.config.num_hidden_layers=KAT; s.p=torch.nn.Linear(384,2048)
    def forward(s,ids,m):
        h=s.e(input_ids=ids,attention_mask=m).last_hidden_state; h=(h*m[...,None]).sum(1)/m.sum(1,keepdim=True); return F.normalize(s.p(h),dim=-1)
dev="cuda"; M=Ogr().to(dev)
n=len(L); ix=list(range(n)); random.shuffle(ix); dog=ix[:1500]; eg=ix[1500:]
At=torch.tensor(A,device=dev); Ht=torch.tensor(H.astype(np.float32))
def paket(j):
    b=yt([ON[L[i]["t"]]+L[i]["m"] for i in j],padding=True,truncation=True,max_length=UZ,return_tensors="pt"); return b["input_ids"].to(dev),b["attention_mask"].to(dev),Ht[j].to(dev)
def kayip(s,t):
    ss=s@At.T; st=t@At.T; d=bol[1]  # ilk blok katman adları: sıralama için yumuşak dağılım farkı
    kl=F.kl_div(F.log_softmax(ss[:,:d]/.02,-1),F.softmax(st[:,:d]/.02,-1),reduction="batchmean")
    return (1-(s*t).sum(-1)).mean()+20*((ss-st)**2).mean()+.05*kl
op=torch.optim.AdamW([{"params":M.e.parameters(),"lr":6e-5},{"params":M.p.parameters(),"lr":1e-3}],weight_decay=.01)
BS=64; adim=TUR*math.ceil(len(eg)/BS); sch=torch.optim.lr_scheduler.LambdaLR(op,lambda a:min(1,a/300)*max(.02,1-a/adim))
@torch.no_grad()
def olc():
    M.eval(); c=[];u=[]
    for a in range(0,len(dog),256):
        j=dog[a:a+256]; ids,m,t=paket(j)
        with torch.autocast("cuda",dtype=torch.bfloat16): s=M(ids,m).float()
        c+=(s*t).sum(-1).tolist(); ss=s@At[:bol[1]].T; st=t@At[:bol[1]].T; u+=(ss.argmax(1)==st.argmax(1)).tolist()
    M.train(); return round(float(np.mean(c)),4),round(float(np.mean(u)),4)
print("başta doğrulama (kosinüs, katman ilk sıra uyumu)",olc(),flush=True); t0=time.time()
for tur in range(TUR):
    random.shuffle(eg)
    for a in range(0,len(eg)-BS+1,BS):
        ids,m,t=paket(eg[a:a+BS])
        with torch.autocast("cuda",dtype=torch.bfloat16): s=M(ids,m).float()
        k=kayip(s,t); op.zero_grad(); k.backward(); torch.nn.utils.clip_grad_norm_(M.parameters(),1); op.step(); sch.step()
    print("tur",tur+1,"kayıp",round(k.item(),4),"doğrulama",olc(),round(time.time()-t0),"sn",flush=True)
sd={k:v.half() for k,v in M.state_dict().items()}; torch.save(sd,os.path.join(CIK,"ogrenci.pt"))
json.dump({"katman":KAT,"tur":TUR,"sozluk":len(tut),"egitim":len(eg),"dogrulama":olc(),"on":ON,"uzunluk":UZ},open(os.path.join(CIK,"ozet.json"),"w"),ensure_ascii=False); print("BITTI")
