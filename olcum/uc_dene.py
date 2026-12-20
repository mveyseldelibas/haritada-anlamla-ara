"""Çalışan sunucuya örnek istekler gönderir (ölçüm değil, gözle kontrol)."""
import json,urllib.request as u,urllib.parse as p
def g(il,q):
    v=json.load(u.urlopen("http://localhost:8817/ara?"+p.urlencode({"il":il,"q":q}))); print(il+">"+v["il"],q,"|","BULUNDU" if v["bulundu"] else "yok",v["olmayan"] or "",("kayıt yok: "+v["kayit_yok"]) if v["kayit_yok"] else "","|",[(a["ad"],a["puan"],a["sayi"]) for a in v["adaylar"]],[t["ad"][:50] for t in v["tablolar"]])
for x in (("42","kedim hastalandı"),("54","İzmir'de denize girilecek yer"),("42","konyada müze"),("54","Antalya'nın plajları"),("34","Ordu"),("35","nüfus"),("65","Van gölü"),("65","Van kedisi"),("54","ağrı kesici"),("54","batman"),("54","Muş lalesi nerede"),("42","hastane yatak sayısı"),("06","metro"),("42","kayak yapmak istiyorum"),("42","vapur iskelesi"),("54","bartın"),("54","Ağrı dağı"),("34","iskele")): g(*x)
def b(m,*y): v=json.load(u.urlopen(u.Request("http://localhost:8817/basvuru",json.dumps({"metin":m,"yakin":[{"id":str(i),"metin":t} for i,t in enumerate(y)]}).encode(),{"Content-Type":"application/json"}))); print(m,"|",v["emin"],[(k["ad"],k["puan"]) for k in v["konular"]],v["benzer"])
b("sokaktaki lamba yanmiyor","direğin ışığı sönük","yolda çukur var"); b("merhaba nasılsınız"); b("çöpler alınmadı","konteyner taştı","moloz dökmüşler")
