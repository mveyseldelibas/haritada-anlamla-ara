"""BİLGE ile arama çekirdeği: katman, "haritada yok", tablo, başvuru yönlendirme, benzer başvuru. Bilge ile geliştirilmiştir (https://bilge.gov.tr/license)."""
import json,os,re,threading,hashlib
import numpy as np
from olmayan import OLMAYAN
from konular import KONU
KOK=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
AYAR=os.path.join(KOK,"kod","ayar_ogrenci.json" if os.environ.get("OGRENCI") else "ayar.json")
A=json.load(open(AYAR,encoding="utf-8")) if os.path.exists(AYAR) else json.load(open(os.path.join(KOK,"kod","ayar.json"),encoding="utf-8"))   # eşikler: olcum/ayarla.py, yalnız geliştirme isteklerinden
MODEL="BILGEM-AI/Bilge-embedding-1B"; SURUM="fe80faa4a8fbf0844916e9e6933da7984f9ec229"
_D=str.maketrans("çğıöşüâîû","cgiosuaiu")
def kucuk(x): return x.replace("I","ı").replace("İ","i").lower()
def sade(x): return kucuk(x).translate(_D)
KAPI={"34":"İBB Açık Veri Portalı","35":"İzmir Büyükşehir Belediyesi Açık Veri Portalı","42":"Konya Büyükşehir Belediyesi Açık Veri Portalı","54":"Sakarya Büyükşehir Belediyesi Açık Veri Portalı"}
def model_yukle(**ek):
    import torch; from sentence_transformers import SentenceTransformer
    g=torch.cuda.is_available(); return SentenceTransformer(MODEL,revision=SURUM,device="cuda" if g else "cpu",trust_remote_code=True,model_kwargs={"torch_dtype":torch.bfloat16 if g else torch.float32},**ek)
def kodla(m,x,tur): return m.encode(list(x),prompt_name=tur,normalize_embeddings=True,batch_size=32,show_progress_bar=False).astype("float32")
class Arama:
    def __init__(s,kod=None):
        """kod: (metinler, tür) -> vektörler. Verilmezse model bu süreçte yüklenir. Sabit metinlerin vektörleri veri/gomme.npz içinde saklanır."""
        V=os.path.join(KOK,"veri"); oku=lambda *p:json.load(open(os.path.join(V,*p),encoding="utf-8"))
        s.iller=oku("iller.json"); s.kat={i["plaka"]:oku("il",i["plaka"],"katalog.json") for i in s.iller}; s.kilit=threading.Lock()
        s.adlar=sorted({k["ad"] for v in s.kat.values() for k in v}); s.no={a:i for i,a in enumerate(s.adlar)}
        s.idler={k["ad"]:k["id"] for v in s.kat.values() for k in v}
        s.sozluk={sade(w):kucuk(w) for a in s.adlar for w in re.findall(r"\w+",a)}
        s.sozluk2={**{sade(w):kucuk(w) for k in KONU for e in [k[1],*k[3]] for w in re.findall(r"\w+",e) if sade(w)!=kucuk(w)},**{a:b for a,b in s.sozluk.items() if a!=b}}   # yalnız başvuru metni için
        s.il_ad={**{sade(i["ad"]):i["plaka"] for i in s.iller},"urfa":"63","antep":"27","maras":"46","afyon":"03","izmit":"41","adapazari":"54","icel":"33"}
        s.tablo=oku("tablolar.json"); T=[t["oz"] for v in s.tablo.values() for t in v]
        if kod: s.kod=kod
        elif os.environ.get("OGRENCI"):   # tarayıcıdaki küçük modelin Python eşi
            import sys; sys.path.insert(0,os.path.join(KOK,"ogrenci")); from ogrenci_py import Ogrenci; s.kod=Ogrenci().kodla
        else: s.m=model_yukle()
        s.ko=[(i,e) for i,k in enumerate(KONU) for e in k[3]]; s.kn=np.array([i for i,_ in s.ko])
        G=[(s.adlar,"document"),(OLMAYAN,"document"),(T,"document"),([e for _,e in s.ko],"sts"),([k[1] for k in KONU],"document")]
        iz=hashlib.sha256(json.dumps([SURUM,G],ensure_ascii=False).encode()).hexdigest(); y=os.path.join(V,"gomme.npz"); z=np.load(y,allow_pickle=False) if os.path.exists(y) else None
        if z is not None and str(z["iz"])==iz: g=[z["g%d"%i] for i in range(5)]
        else:
            assert not os.environ.get("OGRENCI"),"sabit metin vektörleri BİLGE ile üretilmeli (veri/gomme.npz eski)"
            g=[s.kod(*x) for x in G]; np.savez(y,iz=iz,**{"g%d"%i:v for i,v in enumerate(g)})
        s.D,s.N,tv,s.KV,s.KA=g; s.TV={}; n=0
        for p,v in s.tablo.items(): s.TV[p]=tv[n:n+len(v)]; n+=len(v)
    def kod(s,x,tur):
        with s.kilit: return kodla(s.m,x,tur)
    def duzelt(s,q,sz=None): return re.sub(r"\w+",lambda m:(sz or s.sozluk).get(m[0].lower(),m[0]) if m[0].isascii() else m[0],q)
    def yakinlik(s,e): return float(max((s.KV@e).max(),(s.KA@e).max()))
    def il_bul(s,q):
        """'Konya'da müze' -> ('42','müze'). Yalnız tam il adı ve ek; ilin adı tek başınaysa istek boşalmaz."""
        for m in re.finditer(r"\w+",q):
            p=s.il_ad.get(sade(m[0])); son=re.match(r"['’]?(da|de|ta|te|daki|deki|taki|teki|nın|nin|nun|nün|ın|in|un|ün)?\b",q[m.end():])
            if p and (m[0][:1].isupper() or son and son[1] and q[m.end():m.end()+1] in "'’" and q[m.end():]):
                k=" ".join((q[:m.start()]+" "+q[m.end()+(son.end() if son and q[m.end():m.end()+1] in "'’" else 0):]).split())
                if len(k)>2: return p,k
            b=re.fullmatch(r"(.+?)(da|de|ta|te|daki|deki|taki|teki)",sade(m[0]))
            if b and b[1] in s.il_ad:
                k=" ".join((q[:m.start()]+" "+q[m.end():]).split())
                if len(k)>2: return s.il_ad[b[1]],k
        return None,q
    def puanla(s,q,il):
        e=s.kod([s.duzelt(q)],"query")[0]; return s.D@e,s.N@e,(s.TV[il]@e if il in s.TV else np.zeros(0))
    def ara(s,q,il,n=3):
        yalniz=s.il_ad.get(sade(q.strip(" ?.!,")))
        if yalniz: return {"istek":q,"il":yalniz,"yalniz_il":True,"bulundu":False,"kayit_yok":None,"olmayan":None,"adaylar":[],"tablolar":[]}
        yeni,q2=s.il_bul(q); il=yeni or il; p,o,t=s.puanla(q2,il); k={x["ad"]:x for x in s.kat[il]}
        ust=float(p.max()); yok=float(o.max()); var=ust>=A["esik"] and ust>=yok+A["pay"]
        sira=[s.adlar[i] for i in (-p).argsort()]; ad=[a for a in sira if a in k][:n]; en=sira[0]
        j=[i for i in (-t).argsort()[:2] if t[i]>=A["tablo"]] if len(t) and t.max()>ust else []
        # İstenen katman tanımlı ama bu ilde kaydı yoksa bunu söyle (aynı kimlikli başka ad varsa var sayılır)
        bos=en if var and en not in k and not any(x["id"]==s.idler[en] for x in s.kat[il]) else None
        return {"istek":q,"il":il,"bulundu":var and not bos,"kayit_yok":bos,"olmayan":OLMAYAN[int(o.argmax())] if not var and yok>ust else None,
            "adaylar":[{**k[a],"puan":round(float(p[s.no[a]]),3)} for a in ad],"tablolar":[{"ad":s.tablo[il][i]["ad"],"sayfa":s.tablo[il][i]["sayfa"],"kapi":KAPI[il],"puan":round(float(t[i]),3)} for i in j]}
    def konu(s,e):
        """Örnek cümlelere ve konu adına yakınlığın ortalaması (ikisi de ortalama 0, sapma 1 yapılır)."""
        z=s.KV@e; p=np.array([np.sort(z[s.kn==i])[-A["komsu"]:].mean() for i in range(len(KONU))]); o=lambda v:(v-v.mean())/v.std(); return (o(p)+o(s.KA@e))/2
    def basvuru(s,metin,digerleri=()):
        """digerleri: [{'id','metin','uzaklik'}] yakındaki açık başvurular (istemci süzer)."""
        d=list(digerleri)[:50]; E=s.kod([s.duzelt(x,s.sozluk2) for x in [metin]+[x["metin"] for x in d]],"sts"); p=s.konu(E[0]); i=(-p).argsort()[:3]; b=[]
        for x,e in zip(d,E[1:]):
            z=float(E[0]@e); ay=int(s.konu(e).argmax())==int(i[0])
            if z>=(A["benzer"] if ay else A["benzer_farkli"]): b.append({"id":x["id"],"puan":round(z,3)})
        return {"emin":bool(p[i[0]]-p[i[1]]>=A["konu"] and s.yakinlik(E[0])>=A["konu_ham"]),"konular":[{"id":KONU[k][0],"ad":KONU[k][1],"birim":KONU[k][2],"puan":round(float(p[k]),3)} for k in i],"benzer":sorted(b,key=lambda x:-x["puan"])}
