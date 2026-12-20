"""Eğitim metinlerini toplar: üretilen istekler + OSM adları + tablo başlıkları + sabit metinler. Ölçüm isteklerine (olcum/) denk gelen her metin ATILIR.
Çıktı: metin/egitim.jsonl  {"m": metin (harf düzeltmesi uygulanmış), "t": "query"|"sts"}"""
import sys,os,json,re,glob,gzip,random,ast
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); sys.path.insert(0,os.path.join(K,"kod"))
from olmayan import OLMAYAN; from konular import KONU
R=random.Random(7)
_D=str.maketrans("çğıöşüâîû","cgiosuaiu")
def kucuk(x): return x.replace("I","ı").replace("İ","i").lower()
def sade(x): return kucuk(x).translate(_D)
def anahtar(x): return " ".join(re.findall(r"\w+",sade(x)))
ADLAR=sorted({x["ad"] for f in glob.glob(os.path.join(K,"veri","il","*","katalog.json")) for x in json.load(open(f,encoding="utf-8"))})
SOZ={sade(w):kucuk(w) for a in ADLAR for w in re.findall(r"\w+",a)}
SOZ2={**{sade(w):kucuk(w) for k in KONU for e in [k[1],*k[3]] for w in re.findall(r"\w+",e) if sade(w)!=kucuk(w)},**{a:b for a,b in SOZ.items() if a!=b}}
def duzelt(q,sz): return re.sub(r"\w+",lambda m:sz.get(m[0].lower(),m[0]) if m[0].isascii() else m[0],q)
# ölçüm metinleri: olcum/*.py içindeki bütün dizgiler + olcum/*.json içindeki bütün dizgiler
OLC=set()
def dolas(v):
    if isinstance(v,str): OLC.add(anahtar(v))
    elif isinstance(v,dict): [dolas(x) for x in v.values()]
    elif isinstance(v,(list,tuple)): [dolas(x) for x in v]
for f in glob.glob(os.path.join(K,"olcum","*.py")):
    for n in ast.walk(ast.parse(open(f,encoding="utf-8").read())):
        if isinstance(n,ast.Constant) and isinstance(n.value,str): OLC.add(anahtar(n.value))
for f in glob.glob(os.path.join(K,"olcum","*.json")): dolas(json.load(open(f,encoding="utf-8")))
OLC.discard("")
Q,S=[],[]
U=[json.loads(l) for l in open(os.path.join(B,"metin","uretilen.jsonl"),encoding="utf-8")]
for x in U:
    (S if x["kaynak"]=="basvuru" else Q).append(x["metin"])
    if x["kaynak"]=="genel" or (x["kaynak"]=="katman" and R.random()<.2): S.append(x["metin"])
# OSM adları: katman başına en çok 120 ad (bütün iller), bir kısmı kalıpla
KALIP=["{} nerede","en yakın {}","{} ne tarafta","{}'e nasıl giderim","{} haritada göster"]
ad=0
for kat in sorted({os.path.basename(p)[:-11] for p in glob.glob(os.path.join(K,"veri","il","*","*.geojson.gz"))}):
    A=set()
    for p in glob.glob(os.path.join(K,"veri","il","*",kat+".geojson.gz")):
        for f in json.load(gzip.open(p,"rt",encoding="utf-8"))["features"]:
            a=(f.get("properties") or {}).get("ad")
            if a and 3<=len(a)<=60: A.add(a)
    for a in R.sample(sorted(A),min(120,len(A))): Q.append(R.choice(KALIP).format(a) if R.random()<.3 else a); ad+=1
T=[t["oz"] for v in json.load(open(os.path.join(K,"veri","tablolar.json"),encoding="utf-8")).values() for t in v]
Q+=ADLAR+OLMAYAN+T+[k[1] for k in KONU]; S+=[e for k in KONU for e in k[3]]+[k[1] for k in KONU]
Q+=S; S+=Q   # her metin iki biçimde de öğretilir (arama: "query", başvuru ve benzerlik: "sts"); yinelenenler aşağıda atılır
atilan=0; cikti=[]; gor=set()
for t,L in (("query",Q),("sts",S)):
    for m in L:
        m=" ".join(m.split())
        if not m: continue
        if anahtar(m) in OLC: atilan+=1; continue
        m=duzelt(m,SOZ if t=="query" else SOZ2)
        if (m,t) in gor: continue
        gor.add((m,t)); cikti.append({"m":m,"t":t})
R.shuffle(cikti)
with open(os.path.join(B,"metin","egitim.jsonl"),"w",encoding="utf-8") as f:
    for x in cikti: f.write(json.dumps(x,ensure_ascii=False)+"\n")
print("üretilen",len(U),"osm adı",ad,"tablo",len(T),"ölçümle çakışıp atılan",atilan,"toplam",len(cikti),"query",sum(x["t"]=="query" for x in cikti),"sts",sum(x["t"]=="sts" for x in cikti))
