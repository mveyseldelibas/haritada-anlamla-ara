"""Öğrenci modelin eğitim cümleleri: bu bilgisayardaki yerel gemma-4-e4b (LM Studio, 127.0.0.1:1234) ile üretilir. Ölçüm istekleri (olcum/) burada AÇILMAZ.
İlk 23 iş EVREN gemma-4-31b ile üretildi; EVREN kredi düştüğü için durduruldu (kredi harcamak onay ister).
Kullanım: python uret.py   (yarıda kalırsa aynı komut kaldığı yerden sürer)"""
import sys,os,json,re,glob,threading,random,time
from concurrent.futures import ThreadPoolExecutor
import requests
B=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(B,".."); sys.path.insert(0,os.path.join(K,"kod"))
from olmayan import OLMAYAN; from konular import KONU
URL="http://127.0.0.1:1234/v1/chat/completions"; CIKTI=os.path.join(B,"metin","uretilen.jsonl"); os.makedirs(os.path.dirname(CIKTI),exist_ok=True)
ADLAR=sorted({x["ad"] for f in glob.glob(os.path.join(K,"veri","il","*","katalog.json")) for x in json.load(open(f,encoding="utf-8"))})
SEHIR=["İstanbul","Ankara","İzmir","Bursa","Konya","Sakarya","Trabzon","Van","Erzurum","Antalya","Kayseri","Eskişehir","Gaziantep","Samsun","Mardin","Edirne"]
STIL=["yarısı kısa anahtar kelimeler (1-3 kelime), yarısı Türkçe harfleri olmadan (ç yerine c, ş yerine s, ı yerine i) aceleyle yazılmış, yazım hatalı istekler","yarısı katmanın adını hiç geçirmeden ihtiyacını ya da durumunu anlatan cümleler, yarısı bir şehir adı ya da 'bana en yakın', 'buralarda' gibi ifade geçen günlük konuşma cümleleri"]
def is_listesi():
    L=[]
    for a in ADLAR:
        for i,s in enumerate(STIL): L.append(("katman",a,i+5,f"Türkiye'de bir şehir haritasında '{a}' katmanını açmak isteyen insanların arama kutusuna yazabileceği 16 farklı istek yaz. Biçim: {s}. Örnek şehirler: {', '.join(random.Random(a+str(i)).sample(SEHIR,3))}."))
    for o in OLMAYAN:
        L.append(("olmayan",o,5,f"Bir harita uygulamasında '{o}' bilgisini arayan insanların yazabileceği 12 farklı istek yaz. Biçim: {STIL[0]}; bazıları da günlük konuşma cümlesi."))
    BS=["kısa ve öfkeli; bazıları Türkçe harfleri olmadan, yazım hatalı","uzun, ayrıntılı, yer tarif eden ya da kibar dilekçe dilinde","yaşlı ya da çocuklu bir vatandaşın kendi durumunu anlatan, sorunu dolaylı anlatıp konunun adını geçirmeyen"]
    for k in KONU:
        for i,s in enumerate(BS): L.append(("basvuru",k[0],i+6,f"Belediyeye sorun bildiren vatandaşların '{k[1]}' konusunda yazabileceği 15 farklı bildirim yaz. Üslup: {s}. Gerçek kişi, adres ya da telefon yazma."))
    GN=["günlük sohbet ve selamlaşma","yemek tarifi ve mutfak","spor ve maç","alışveriş ve fiyat soruları","teknoloji ve telefon","okul, sınav ve ders","hava durumu","sağlık ve hastalık belirtileri","tatil ve gezi planı","iş, maaş ve para","duygular ve dertleşme","film, dizi ve müzik","ev işleri ve tamir","hukuki sorular","sınır dışı rastgele kısa yazılar (anlamsız harfler, tek kelimeler, emoji adları)"]
    for i,g in enumerate(GN):
        for j in range(2): L.append(("genel",g,j+3,f"Bir sohbet kutusuna insanların yazabileceği 15 farklı kısa Türkçe mesaj yaz. Konu: {g}. Harita, adres ya da belediye şikâyeti OLMASIN. Bazıları Türkçe harfsiz ve yazım hatalı olsun."))
    return L
def sor(istem):
    for d in range(5):
        try:
            r=requests.post(URL,timeout=600,json={"model":"gemma-4-e4b-it","temperature":1.0,"max_tokens":700,"messages":[{"role":"user","content":istem+"\nYalnız istekleri yaz: her satıra bir tane, numara, tırnak ya da açıklama yok."}]})
            if r.status_code==200: return r.json()["choices"][0]["message"]["content"]
            time.sleep(20*(d+1))
        except requests.RequestException: time.sleep(20*(d+1))
    return None
def main():
    bitti=set()
    if os.path.exists(CIKTI):
        for l in open(CIKTI,encoding="utf-8"): x=json.loads(l); bitti.add((x["kaynak"],x["konu"],x["is"]))
    L=[x for x in is_listesi() if x[:3] not in bitti]; print("iş",len(L),"bitmiş",len(bitti),flush=True); kilit=threading.Lock(); n=[0]
    def yap(x):
        c=sor(x[3])
        if c is None: return
        S=[re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*","",s).strip().strip('"“”') for s in c.splitlines()]; S=[s for s in S if 2<=len(s)<=200]
        with kilit:
            with open(CIKTI,"a",encoding="utf-8") as f:
                for s in S: f.write(json.dumps({"kaynak":x[0],"konu":x[1],"is":x[2],"metin":s},ensure_ascii=False)+"\n")
            n[0]+=1
            if n[0]%20==0: print(time.strftime("%H:%M"),n[0],"/",len(L),flush=True)
    with ThreadPoolExecutor(2) as h: list(h.map(yap,L))
    print("BITTI",flush=True)
if __name__=="__main__": main()
