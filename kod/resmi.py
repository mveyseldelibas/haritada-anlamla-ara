"""OSM katmanları + Sakarya Büyükşehir resmî katmanları -> veri/katman + katalog.json; ayrıca veri seti başlıkları -> veri/tablolar.json.
Kural: aynı konuda resmî veri varsa OSM'nin YERİNE geçer (karıştırılmaz). Telefon ve web alanları alınmaz. Kullanım: resmi.py <paket_listesi.json>"""
import json,os,re,shutil,sys,collections
from shapely.geometry import mapping
from shapely.ops import unary_union
from kmz import oku
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","veri"); H=os.path.join(V,"ham_sakarya"); O=os.path.join(V,"katman"); B=os.path.join(V,"katman_osm")
liste={x["dosya"]:x for x in json.load(open(os.path.join(H,"liste.json"),encoding="utf-8"))}; R={}
def tr_kucuk(s): return s.replace("I","ı").replace("İ","i").lower()
def baslik(s): return " ".join(w[:1].replace("i","İ").replace("ı","I").upper()+w[1:] for w in tr_kucuk(s).split())
def ekle(kid,ad,dosya,kayit,not_=""):
    f=[]; t=collections.Counter(v.get("aktarimtar") or v.get("aktrmtarih") or v.get("a_tarihi") for v,_ in kayit if v)
    for v,g in kayit:
        if g.geom_type!="Point": g=g.simplify(0.00008)
        if g.is_empty: continue
        f.append({"type":"Feature","properties":{"ad":(v.get("ad") or v.get("yoladi") or "").strip(),"yer":" / ".join(baslik(x) for x in (v.get("ilce"),v.get("mahalle")) if x)},"geometry":json.loads(json.dumps(mapping(g),default=list),parse_float=lambda x:round(float(x),5))})
    R[kid]={"id":kid,"ad":ad,"sayi":len(f),"kaynak":"Sakarya Büyükşehir Belediyesi Açık Veri Portalı","tarih":(max((d for d in t if d),key=lambda d:t[d],default="") or "").replace("01.06.2022","01.06.2022"),"sayfa":liste[dosya]["sayfa"],"not":not_}; R[kid]["_f"]=f
d=lambda f:list(oku(os.path.join(H,f)))
ekle("toplanma","Afet Toplanma Alanları","afet-toplanma-alanlar-kmz-verisi-1.kmz",d("afet-toplanma-alanlar-kmz-verisi-1.kmz"))
ekle("cami","Camiler","camiler-kmz-verileri.kmz",d("camiler-kmz-verileri.kmz")); ekle("mezarlik","Mezarlıklar","mezarlklar-kmz-verileri.kmz",d("mezarlklar-kmz-verileri.kmz"))
ekle("hastane","Hastaneler","hataneler-kmz-verileri.kmz",d("hataneler-kmz-verileri.kmz")); ekle("muhtarlik","Muhtarlıklar","muhtarlklar-kmz-verileri.kmz",d("muhtarlklar-kmz-verileri.kmz"))
ekle("wifi","Ücretsiz Wi-Fi Noktaları","ucretsiz-wi-fi-noktalar-kmz-verileri.kmz",d("ucretsiz-wi-fi-noktalar-kmz-verileri.kmz"))
k=d("ulam-kart54-noktalar-kmz-verileri-1.kmz"); ekle("kart54","Ulaşım Kartı (Kart54) Noktaları","ulam-kart54-noktalar-kmz-verileri-1.kmz",[({**v,"ad":v.get("aciklama") or v.get("ad")},g) for v,g in k])
ekle("bisiklet_yolu","Bisiklet Yolları","bisiklet-yollar-kmz-verileri.kmz",d("bisiklet-yollar-kmz-verileri.kmz")); ekle("parkur","Doğa Yürüyüşü Parkurları","yuruyu-yollar-kmz-verileri.kmz",d("yuruyu-yollar-kmz-verileri.kmz"))
ekle("buyuksehir_yol","Büyükşehir Belediyesi Sorumluluğundaki Yollar","sakarya-yol-a-kmz-verisi.kmz",d("sakarya-yol-a-kmz-verisi.kmz"))
mf="mahalle-snrlar-kmz-verileri.kmz"; m=d(mf); ekle("mahalle_siniri","Mahalle Sınırları",mf,m)
il=collections.defaultdict(list); [il[v["ilce"]].append(g.buffer(1e-6)) for v,g in m]
ekle("ilce_siniri","İlçe Sınırları",mf,[({"ad":a,"a_tarihi":m[0][0]["a_tarihi"]},unary_union(g)) for a,g in il.items()],"Mahalle sınırları birleştirilerek türetildi.")
kf="kultur-ve-sanat-merkezleri-kmz-verileri.kmz"; gr=collections.defaultdict(list)
for v,g in d(kf):
    a=tr_kucuk(v.get("ad","")); gr["kutuphane" if "kütüphane" in a else "muze" if "müze" in a else "sinema_tiyatro" if "sinema" in a or "tiyatro" in a else "kultur"].append((v,g))
for i,a in (("kutuphane","Kütüphaneler"),("muze","Müzeler"),("sinema_tiyatro","Sinema ve Tiyatrolar"),("kultur","Kültür ve Sanat Merkezleri")): ekle(i,a,kf,gr[i])
pf="kamu-kurum-ve-kurulular-kmz-verileri.kmz"; gr=collections.defaultdict(list)
ES={"PTT":"postane","Belediye":"belediye","Emniyet Müdürlüğü / Karakol":"polis","Jandarma Komutanlığı / Karakol":"polis","İtfaiye":"itfaiye","Noter":"noter","Müftülük":"muftuluk","Nüfus Müdürlüğü":"nufus_md","Sağlık Müdürlüğü":"saglik_md","Tapu Müdürlüğü":"tapu","Kaymakamlık":"kaymakamlik","Valilik":"kaymakamlik","Milli Eğitim Müdürlüğü":"egitim_md","Tarım ve Orman Müdürlüğü":"tarim_md","Vergi Dairesi":"vergi","Adalet Sarayı":"adliye","Sosyal Güvenlik Kurumuı":"sgk","İşkur":"sgk","Diğer Kamu Kurum ve Kuruluşlar":"diger_kamu"}
for v,g in d(pf): gr[ES[v["altkateg_1"]]].append((v,g))
for i,a in (("postane","Postaneler (PTT)"),("belediye","Belediye Binaları"),("polis","Polis ve Jandarma Karakolları"),("itfaiye","İtfaiye İstasyonları"),("noter","Noterler"),("muftuluk","Müftülükler"),("nufus_md","Nüfus Müdürlükleri"),("saglik_md","İlçe Sağlık Müdürlükleri"),("tapu","Tapu Müdürlükleri"),("kaymakamlik","Valilik ve Kaymakamlıklar"),("egitim_md","Milli Eğitim Müdürlükleri"),("tarim_md","Tarım ve Orman Müdürlükleri"),("vergi","Vergi Daireleri"),("adliye","Adliyeler"),("sgk","Sosyal Güvenlik (SGK) ve İŞKUR Büroları"),("diger_kamu","Diğer Kamu Kurumları")): ekle(i,a,pf,gr[i])
bf="belediye-yerel-hizmet-noktalar-kmz-verileri.kmz"; b=d(bf); e=[x for x in b if "ekmek" in tr_kucuk(x[0].get("ad",""))]
ekle("halk_ekmek","Halk Ekmek Büfeleri",bf,e); ekle("sosyal_tesis","Belediye Sosyal Tesisleri ve Satış Noktaları",bf,[x for x in b if x not in e])
osm=json.load(open(os.path.join(V,"katalog_osm.json"),encoding="utf-8"))["katmanlar"]; kat=[]; shutil.rmtree(O); os.makedirs(O)
for x in osm:
    if x["id"] in R: print(x["ad"],"OSM",x["sayi"],"-> resmî",R[x["id"]]["sayi"]); continue
    shutil.copy(os.path.join(B,x["id"]+".geojson"),O); kat.append({"id":x["id"],"ad":x["ad"],"sayi":x["sayi"],"kaynak":"OpenStreetMap","tarih":"12.11.2026","sayfa":"https://www.openstreetmap.org/copyright","not":""})
for x in R.values():
    f=x.pop("_f"); assert f,x; json.dump({"type":"FeatureCollection","features":f},open(os.path.join(O,x["id"]+".geojson"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":")); kat.append(x)
json.dump({"il":"Sakarya","katmanlar":kat},open(os.path.join(V,"katalog.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1); print("katman",len(kat),"resmî",len(R))
T=[]
for x in json.load(open(sys.argv[1],encoding="utf-8"))["result"]["results"]:
    if any((y.get("format") or "").upper()=="KMZ" for y in x["resources"]): continue
    ad=" ".join(x["title"].split()); ad=tr_kucuk(ad) if ad.upper()==ad or sum(c.isupper() for c in ad)>len(ad)*.5 else ad
    for a,c in (("sakarya","Sakarya"),): ad=re.sub(r"\b"+a,c,ad)
    ad=ad[:1].replace("i","İ").replace("ı","I").upper()+ad[1:]
    oz=tr_kucuk(ad); oz=re.sub(r"\b(19|20)\d\d\b|[-(),%‰]|\byıll?arı?\b|\byılı(nda(ki)?|na)?\b|\barası(nda)?\b|\bitibariyle\b|\bsakarya\b|\bili?(nin|nde(ki)?|ne)?\b"," ",oz); oz=" ".join(oz.split()) or ad
    y=[int(q) for q in re.findall(r"\b20\d\d\b",ad)]; T.append({"ad":ad,"oz":oz,"yil":max(y,default=0),"sayfa":"https://veri.sakarya.bel.tr/dataset/"+x["name"]})
json.dump(T,open(os.path.join(V,"tablolar.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=0); print("tablo",len(T)); [print("  ",t["ad"]," => ",t["oz"]) for t in T[::17]]
