"""Tarayıcı çekirdeği (motor.js) ile Python çekirdeğinin (arama.py, OGRENCI=1) aynı sonucu verdiğini sınamak için beklenen çıktılar.
Yalnız geliştirme istekleri (olcum/istekler2.py) ve eğitim metinleri kullanılır; kör set kullanılmaz. Çıktı: yayin/statik/_esitlik.json (yüklemeden önce silinir)"""
import os,sys,json,random
os.environ["OGRENCI"]="1"
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); sys.path[:0]=[os.path.join(K,"kod"),os.path.join(K,"olcum")]
import arama; from istekler2 import VAR,YENI,HICBIRI,TABLO
a=arama.Arama(); R=random.Random(3)
L=[json.loads(l)["m"] for l in open(os.path.join(B,"metin","egitim.jsonl"),encoding="utf-8")]
ORN=R.sample(L,250)+["İSTANBUL'DA OTOPARK","çay ocağı 🙂","Ankara’da müze","kızılay'a nasıl gidilir","ÇÖPLER ALINMADI!!!","konyadaki camiler","Bartın","  hastane   nerede  ","x","Wi-Fi noktası","éèê ñ"]
Q=[q for q,_ in VAR+YENI][:40]+HICBIRI[:10]+[x if isinstance(x,str) else x[0] for x in TABLO][:10]+["İzmir'de denize girilecek yer","Konya'da müze","batman","eczane nöbetçi trabzonda"]
ILLER=["54","34","06","35","42","61"]
ara=[{"q":q,"il":ILLER[i%len(ILLER)],"y":a.ara(q,ILLER[i%len(ILLER)])} for i,q in enumerate(Q)]
BS=["sokağımdaki lamba yanmıyor","yolda kocaman çukur var","cop konteyneri tasti","parkta salincak kirik","komşunun köpeği sürekli havlıyor","merhaba nasılsınız","rögar kapağı açık kaldı çocuk düşecek","otobüs durağının camı kırılmış"]
bas=[{"metin":m,"yakin":[{"id":str(j),"metin":BS[j]} for j in range(len(BS)) if j!=i]} for i,m in enumerate(BS)]
for x in bas: x["y"]=a.basvuru(x["metin"],x["yakin"])
yt=a.kod.__self__.tok
json.dump({"belirtec":[{"m":m,"ids":yt(m)["input_ids"]} for m in ORN],"ara":ara,"basvuru":bas},open(os.path.join(K,"yayin","statik","_esitlik.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("tamam",len(ORN),len(ara),len(bas))
