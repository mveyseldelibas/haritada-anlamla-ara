"""OSM pbf -> 81 il x katman (gzip GeoJSON). Kullanım: cikar_tr.py <pbf> <çıktı>. Yalnız ad tutulur. Birden çok ile değen nesne her ile yazılır, il sınırında kesilmez."""
import numpy as np, sys,json,time,os,gzip,collections,shutil,osmium
from shapely.geometry import Point,LineString,Polygon,mapping
from shapely.ops import polygonize,unary_union
from shapely import STRtree,set_precision
from katmanlar import K,uyan
P,O=sys.argv[1:3]; G=O+"_gecici"; shutil.rmtree(G,ignore_errors=True); os.makedirs(G); E=osmium.osm; t0=time.time()
def yaz(*a): print(f"{time.time()-t0:5.0f} sn",*a,flush=True)
CIZGI={"demiryolu","bisiklet_yolu","yaya_yolu","otoyol","kopru","tunel","akarsu","enerji_hatti","teleferik","kayak"}; GENIS={"orman","tarim","akarsu","ilce_siniri","mahalle_siniri","konut","gol"}
rel=[]; gerek=set()
for r in osmium.FileProcessor(P,E.RELATION):
    t={k:v for k,v in r.tags}; idari=t.get("boundary")=="administrative" and t.get("admin_level") in ("4","6","8","9","10")
    if not(idari or (t.get("type")=="multipolygon" and uyan(t))): continue
    w=[(m.ref,m.role=="inner") for m in r.members if m.type=="w"]; rel.append((t,w)); gerek.update(x for x,_ in w)
yaz("ilişki",len(rel))
tampon=collections.defaultdict(list); sayac=collections.Counter(); n_t=0
def bosalt():
    global n_t
    for (il,k),v in tampon.items():
        with open(f"{G}/{il}_{k}.txt","a",encoding="utf-8") as f: f.write("\n".join(v)+"\n")
    tampon.clear(); n_t=0
def ekle(k,t,g,iller):
    global n_t
    if g.is_empty: return
    if g.geom_type!="Point": g=g.simplify(0.0002 if k in GENIS else 0.00005)
    if g.is_empty: return
    g=set_precision(g,1e-5,mode="pointwise") if g.geom_type!="Point" else g
    if g.is_empty: return
    m=mapping(g); s=json.dumps({"type":"Feature","properties":{"ad":t.get("name:tr") or t.get("name") or ""},"geometry":{"type":m["type"],"coordinates":m.get("coordinates")}},ensure_ascii=False,separators=(",",":")) if g.geom_type!="GeometryCollection" else None
    if not s: return
    for il in iller: tampon[il,k].append(s); sayac[il,k]+=1; n_t+=1
    if n_t>60000: bosalt()
# 1: nokta ve etiketli yollar; il ataması sonradan yapılacağı için önce il sınırları gerekir -> konum dizini bu turda kurulur, nesneler tutulur
idx=osmium.index.create_map("sparse_file_array,"+G+"/_konum.idx"); ANAHTAR=sorted({a for _,_,k in K if k for a in k})
ara=open(G+"/_nesne.txt","w",encoding="utf-8"); sn=0
for o in osmium.FileProcessor(P,E.NODE|E.WAY).with_locations(idx).with_filter(osmium.filter.KeyFilter(*ANAHTAR)):
    t={k:v for k,v in o.tags}; u=uyan(t)
    if not u: continue
    ad={k:t[k] for k in ("name","name:tr") if k in t}
    if o.is_node():
        u=[k for k in u if k not in CIZGI]; c=[(round(o.location.lon,5),round(o.location.lat,5))]; kap=False
    else:
        c=[(round(n.location.lon,6),round(n.location.lat,6)) for n in o.nodes if n.location.valid()]; kap=len(c)==len(o.nodes) and o.is_closed() and len(c)>3
        if len(c)<2: continue
    if u: ara.write(json.dumps([ad,u,c,kap],ensure_ascii=False,separators=(",",":"))+"\n"); sn+=1
ara.close(); yaz("nesne",sn,os.path.getsize(G+"/_nesne.txt")//2**20,"MB")
yol={}
for w in osmium.FileProcessor(P,E.WAY).with_filter(osmium.filter.IdFilter(gerek)):
    c=[]
    for q in w.nodes:
        try: l=idx.get(q.ref); c.append((round(l.lon,6),round(l.lat,6)))
        except KeyError: pass
    if len(c)>1: yol[w.id]=np.array(c,dtype="float64")
del idx,q,l; yaz("ilişki yolu",len(yol))
def alan(w):
    d=[LineString(yol[i]) for i,ic in w if i in yol and not ic]; e=[LineString(yol[i]) for i,ic in w if i in yol and ic]
    if not d: return None
    g=unary_union(list(polygonize(unary_union(d))))
    if e and not g.is_empty: g=g.difference(unary_union(list(polygonize(unary_union(e)))))
    return None if g.is_empty else g
IL={}
for t,w in rel:
    iso=t.get("ISO3166-2","")
    if t.get("admin_level")=="4" and iso.startswith("TR-"):
        g=alan(w)
        if g is not None: IL[iso[3:]]=(t.get("name"),g)
yaz("il",len(IL)); assert len(IL)==81,sorted(IL)
PL=sorted(IL); agac=STRtree([IL[p][1] for p in PL])
def iller(noktalar):
    r=set()
    for x,y in noktalar: r.update(int(i) for i in agac.query(Point(x,y),predicate="within"))
    return [PL[i] for i in r]
for say,satir in enumerate(open(G+"/_nesne.txt",encoding="utf-8")):
    ad,u,c,kap=json.loads(satir); il=iller([c[0]] if len(c)==1 or (kap and len(u)==1 and u[0] not in GENIS) else [c[0],c[len(c)//2],c[-1]])
    if not il: continue
    for k in u:
        if len(c)==1: g=Point(c[0])
        elif k in CIZGI or (k=="baraj" and not kap): g=LineString(c)
        elif kap: g=Polygon(c); g=g if g.is_valid else g.buffer(0)
        else: continue
        ekle(k,ad,g,il)
    if say%500000==0: yaz("işlenen",say)
os.remove(G+"/_nesne.txt")
for t,w in rel:
    lv=t.get("admin_level") if t.get("boundary")=="administrative" else None
    if lv=="4": continue
    g=alan(w)
    if g is None: continue
    p=g.representative_point(); u=[{"6":"ilce_siniri"}.get(lv,"mahalle_siniri")] if lv else [k for k in uyan(t) if k not in CIZGI]
    b=[(p.x,p.y)]
    if not lv:
        for q in (g.geoms if g.geom_type=="MultiPolygon" else [g]): b.append(q.exterior.coords[0])
    il=iller(b)
    if il:
        for k in u: ekle(k,t,g,il)
bosalt(); yaz("yazılıyor"); shutil.rmtree(O,ignore_errors=True); AD={k:a for k,a,_ in K}; iljson=[]
for p in PL:
    os.makedirs(f"{O}/{p}"); kat=[]
    for k,a,_ in K:
        y=f"{G}/{p}_{k}.txt"
        if not os.path.exists(y): continue
        v=open(y,encoding="utf-8").read().rstrip("\n").split("\n"); b=('{"type":"FeatureCollection","features":['+",\n".join(v)+"]}").encode(); os.remove(y)
        with gzip.open(f"{O}/{p}/{k}.geojson.gz","wb",6) as f: f.write(b)
        kat.append({"id":k,"ad":a,"sayi":len(v),"kb":len(b)//1024,"kaynak":"OpenStreetMap","tarih":"12.11.2026","sayfa":"https://www.openstreetmap.org/copyright","not":""})
    json.dump(kat,open(f"{O}/{p}/katalog.json","w",encoding="utf-8"),ensure_ascii=False); x=IL[p][1].bounds; iljson.append({"plaka":p,"ad":IL[p][0],"kutu":[round(q,4) for q in x],"katman":len(kat)})
json.dump(iljson,open(f"{O}/iller.json","w",encoding="utf-8"),ensure_ascii=False,indent=0); shutil.rmtree(G,ignore_errors=True); yaz("BİTTİ",sum(sayac.values()),"kayıt")
