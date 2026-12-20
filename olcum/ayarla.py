"""Eşikleri YALNIZ geliştirme isteklerinden seçer (istekler*.py + aşağıdaki çiftler). bagimsiz.json burada AÇILMAZ."""
import sys,os,json,itertools
B=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[B,os.path.join(B,"..","kod")]
import numpy as np
from istekler2 import VAR,YENI,HICBIRI,TABLO; from arama import Arama
from konular import KONU
VARSA={"havalimanı","feribot iskelesi","metro","teleferik","cep telefonu baz istasyonu","rüzgar türbinleri","güneş paneli tarlası","yangın muslukları","sokak lambaları","yabancı konsolosluk","kaplıca","mağaralar","golf sahası"}
YOKD=[q for q in HICBIRI if q not in VARSA]+["nüfus yoğunluğu","tapu bilgisi","hava kirliliği","gürültü seviyesi","kanalizasyon hattı","trafik yoğunluğu","kaza olan yerler","bugün yağmur yağacak mı","en ucuz benzin","maç kaç kaç","evimin değeri ne kadar","hangi mahalle güvenli","elektrikler ne zaman gelecek","uçak kaçta","pilav nasıl yapılır","dolar ne kadar oldu","oyumu nerede kullanacağım","seçimi kim kazandı","metrekare fiyatları","yeraltı suları","toprağın verimi"]
CIFT=[("sokak lambası yanmıyor","direğin ışığı sönük kalmış",1),("yolda çukur var","asfalt çökmüş araba geçemiyor",1),("çöpler alınmadı","konteyner ağzına kadar doldu kimse boşaltmıyor",1),("rögar taşıyor","yola lağım suyu akıyor",1),("ağaç devrildi","koca çınar yola yıkılmış",1),("suyumuz akmıyor","musluktan su gelmiyor iki saattir",1),
("salıncak kırılmış","parkta salıncağın zinciri kopuk",1),("yaralı köpek var","bacağı kırık bir köpek yatıyor",1),("müzik sesi çok yüksek","kafenin gürültüsünden uyuyamıyoruz",1),("trafik ışığı bozuk","kavşakta lambalar sürekli sarı yanıyor",1),("moloz dökmüşler","boş arsaya inşaat artığı atmışlar",1),("kaldırım taşları kırık","yürürken takıldım kaldırım parçalanmış",1),
("mazgal tıkalı","yağmurda su gitmiyor burada birikiyor",1),("dükkan masalarını kaldırıma koymuş","lokanta kaldırımı işgal etmiş geçilmiyor",1),("sivrisinek çok","ilaçlama yapılsın sinekten duramıyoruz",1),("yol buz tutmuş","yokuşta buzlanma var araçlar kayıyor",1),
("sokak lambası yanmıyor","trafik ışığı yanmıyor",0),("çöpler alınmadı","boş arsaya moloz dökülmüş",0),("yolda çukur var","kaldırım taşı kırık",0),("rögar taşıyor","musluktan su gelmiyor",0),("salıncak kırılmış","parkın çimleri kurumuş",0),("ağaç devrildi","ağaç dalları pencereme değiyor",0),("yaralı köpek var","köpekler sürü halinde geziyor",0),
("trafik ışığı bozuk","yaya geçidi çizgisi silinmiş",0),("müzik sesi çok yüksek","lokantadan kötü koku geliyor",0),("otobüs gelmedi","durağın camı kırık",0),("konteyner kırık","konteyner taşmış",0),("rögar kapağı açık","mazgal tıkalı",0),("yol buz tutmuş","yolda çukur var",0),("garajımın önüne park etmişler","terk edilmiş araç duruyor",0),("seyyar satıcı yolu kapatmış","yol çalışması yolu kapatmış",0),("komşu kaçak kat çıkıyor","inşaat gece gürültü yapıyor",0)]
a=Arama(); U=[]; hep={x["id"] for v in a.kat.values() for x in v}
for q,b in VAR+YENI:
    p,o,_=a.puanla(q,"54"); U.append((p.max(),o.max()))
Y=[tuple(x.max() for x in a.puanla(q,"54")[:2]) for q in YOKD]; U=np.array(U); Y=np.array(Y)
def puan(T,m): return ((U[:,0]>=T)&(U[:,0]>=U[:,1]+m)).mean(),1-((Y[:,0]>=T)&(Y[:,0]>=Y[:,1]+m)).mean()
en=max(((sum(puan(T,m))/2,T,m) for T in np.arange(.30,.50,.01) for m in np.arange(-.08,.08,.005)),key=lambda x:(round(x[0],4),-x[1])); print("geliştirme: dengeli",[round(float(x),3) for x in en],"var/yok",[round(float(x),3) for x in puan(*en[1:])],"; yalnız eski eşik",[round(float(x),3) for x in puan(.442,-9)])
k=3; KX=a.KV@a.KV.T; np.fill_diagonal(KX,-1); o=lambda v:(v-v.mean())/v.std(); L=[]   # seçenek karşılaştırması: konu_dene.py
for i in range(len(a.kn)):
    p=np.array([np.sort(KX[i][a.kn==c])[-k:].mean() for c in range(len(KONU))]); p=(o(p)+o(a.KA@a.KV[i]))/2; q=np.sort(p)[::-1]; L.append((q[0]-q[1],int(p.argmax()==a.kn[i])))
L=np.array(L); print("konu, birini dışarıda bırak",L[:,1].mean()); pay=next((m for m in np.arange(0,2,.05) if (L[:,0]>=m).sum()>20 and L[L[:,0]>=m,1].mean()>=.9),.5); print("emin payı",pay,"kapsam",(L[:,0]>=pay).mean(),"isabet",L[L[:,0]>=pay,1].mean())
import arama; arama.A["komsu"]=k
DISI=["merhaba nasılsınız","iyi günler","teşekkür ederim","bugün hava çok güzel","en iyi telefon hangisi","maç kaçta başlıyor","makarna nasıl yapılır","doğum günün kutlu olsun","asdf asdf","benim adım ne","bana bir şiir yaz","yarın sınavım var","film önerir misin","tatile nereye gidelim","bilgisayarım açılmıyor"]
ham=np.array([max(KX[i].max(),float((a.KA@a.KV[i]).max())) for i in range(len(a.kn))]); dis=np.array([a.yakinlik(e) for e in a.kod(DISI,"sts")]); hm=max(np.arange(.3,.7,.01),key=lambda t:((ham>=t).mean()+(dis<t).mean(),-t)); print("başvuru mu",round(float(hm),2),"başvuru",(ham>=hm).mean(),"değil",(dis<hm).mean())
z=[]
for x,y,e in CIFT:
    E=a.kod([x,y],"sts"); z.append((float(E[0]@E[1]),int(a.konu(E[0]).argmax()==a.konu(E[1]).argmax()),e))
def cp(T,F): return np.mean([((s>=T if ay else s>=F)==bool(e)) for s,ay,e in z])
eb=max(((cp(T,F),T,F) for T in np.arange(.35,.85,.02) for F in np.arange(.5,.95,.03) if F>=T),key=lambda x:(round(x[0],4),x[2])); print("çift",[round(float(x),3) for x in eb],"n",len(CIFT))
json.dump({"esik":round(float(en[1]),3),"pay":round(float(en[2]),3),"tablo":0.442,"komsu":k,"konu":round(float(pay),3),"konu_ham":round(float(hm),3),"benzer":round(float(eb[1]),3),"benzer_farkli":round(float(eb[2]),3)},open(arama.AYAR,"w"))
print(arama.AYAR,open(arama.AYAR).read())
