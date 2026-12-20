"""Tarayıcı çekirdeğinin (web/motor.js) sabit verisi: web/veri/motor.json. Sıralar kod/arama.py ile birebir aynıdır (sabit vektörler bu sırayla)."""
import os,sys,json
os.environ["OGRENCI"]="1"
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); sys.path.insert(0,os.path.join(K,"kod"))
import arama; from olmayan import OLMAYAN; from konular import KONU
a=arama.Arama(kod=lambda x,t:None)   # gomme.npz önbellekten; model yüklenmez
mj=json.load(open(os.path.join(K,"web","ogrenci","model.json"),encoding="utf-8")); sj=json.load(open(os.path.join(K,"web","ogrenci","sabit.json")))
assert sj["boy"]==[len(a.adlar),len(OLMAYAN),sum(len(v) for v in a.tablo.values()),len(a.ko),len(KONU)] and sj["iz"]==str(__import__("numpy").load(os.path.join(K,"veri","gomme.npz"))["iz"])
M={"ayar":arama.A,"on":mj["on"],"uzunluk":mj["uzunluk"],"boy":sj["boy"],"adlar":a.adlar,"idler":a.idler,"olmayan":OLMAYAN,"sozluk":a.sozluk,"sozluk2":a.sozluk2,"il_ad":a.il_ad,
   "kat":a.kat,"tablo_sira":list(a.tablo),"tablo":{p:[{"ad":t["ad"],"sayfa":t["sayfa"]} for t in v] for p,v in a.tablo.items()},"kapi":arama.KAPI,"ko":[[i,e] for i,e in a.ko],"konu":[[k[0],k[1],k[2]] for k in KONU]}
os.makedirs(os.path.join(K,"web","veri"),exist_ok=True)
json.dump(M,open(os.path.join(K,"web","veri","motor.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("motor.json",round(os.path.getsize(os.path.join(K,"web","veri","motor.json"))/1024),"KB; ayar",arama.AYAR)
