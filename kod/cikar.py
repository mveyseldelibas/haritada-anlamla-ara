"""OSM pbf -> Sakarya katmanları (GeoJSON). Kullanım: python cikar.py <dosya.pbf>. Yalnız ad ve tür alanları tutulur; telefon, e-posta, kişi bilgisi alınmaz."""
import sys,json,time,os,collections,osmium
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,mapping
from shapely.ops import polygonize,unary_union
from shapely.prepared import prep
from katmanlar import K,uyan
P=sys.argv[1]; KUTU=(29.9,40.2,31.1,41.3); OUT=os.path.join(os.path.dirname(__file__),"..","veri","katman_osm"); t0=time.time()
E=osmium.osm
rel=[]; gerek=set(); il=None
for r in osmium.FileProcessor(P,E.RELATION):
    t={k:v for k,v in r.tags}; idari=t.get("boundary")=="administrative" and t.get("admin_level") in ("4","6","8","9","10")
    if not (idari or (t.get("type")=="multipolygon" and uyan(t))): continue
    w=[(m.ref,m.role) for m in r.members if m.type=="w"]; rel.append((r.id,t,w))
    gerek.update(x for x,_ in w)
print("ilişki",len(rel),"yol gereken",len(gerek),round(time.time()-t0)); sys.stdout.flush()
ANAHTAR=sorted({a for _,_,k in K if k for a in k})
idx=osmium.index.create_map("sparse_mem_array"); noktalar=[]; yollar=[]; yol={}
x0,y0,x1,y1=KUTU
fp=osmium.FileProcessor(P,E.NODE|E.WAY).with_locations(idx).with_filter(osmium.filter.KeyFilter(*ANAHTAR))
for o in fp:
    if o.is_node():
        x,y=o.location.lon,o.location.lat
        if x0<x<x1 and y0<y<y1:
            t={k:v for k,v in o.tags}; u=uyan(t)
            if u: noktalar.append((o.id,t,u,x,y))
    else:
        try: f=o.nodes[0].location; x,y=f.lon,f.lat
        except Exception: continue
        if not(x0-.3<x<x1+.3 and y0-.3<y<y1+.3): continue
        t={k:v for k,v in o.tags}; u=uyan(t)
        if not u: continue
        c=[(n.location.lon,n.location.lat) for n in o.nodes if n.location.valid()]
        if len(c)>1: yollar.append((o.id,t,u,c,len(c)==len(o.nodes) and o.is_closed() and len(c)>3))
print("etiketli nokta",len(noktalar),"yol",len(yollar),round(time.time()-t0)); sys.stdout.flush()
for w in osmium.FileProcessor(P,E.WAY).with_filter(osmium.filter.IdFilter(gerek)):
    r=[n.ref for n in w.nodes]
    try: f=idx.get(r[0])
    except KeyError: continue
    if not(x0-1<f.lon<x1+1 and y0-1<f.lat<y1+1): continue
    c=[]
    for q in r:
        try: l=idx.get(q); c.append((l.lon,l.lat))
        except KeyError: pass
    if len(c)>1: yol[w.id]=c
print("ilişki yolu",len(yol),round(time.time()-t0)); sys.stdout.flush()
def alan(w):
    d=[LineString(yol[i]) for i,r in w if i in yol and r!="inner"]; ic=[LineString(yol[i]) for i,r in w if i in yol and r=="inner"]
    if not d: return None
    g=unary_union(list(polygonize(unary_union(d))))
    if ic and not g.is_empty: g=g.difference(unary_union(list(polygonize(unary_union(ic)))))
    return None if g.is_empty else g
R=[(i,t,alan(w)) for i,t,w in rel]; R=[x for x in R if x[2] is not None]
il=[g for i,t,g in R if t.get("admin_level")=="4" and t.get("name")=="Sakarya"]; assert len(il)==1,len(il); il=il[0]; pil=prep(il)
print("il alanı km2 (yaklaşık)",round(il.area*111.3*84.2))
CIZGI={"demiryolu","bisiklet_yolu","yaya_yolu","otoyol","kopru","tunel","akarsu","enerji_hatti"}
F=collections.defaultdict(list)
def ekle(kid,t,g,oid):
    if g is None or g.is_empty or not pil.intersects(g): return
    if g.geom_type!="Point":
        if not il.contains(g): g=g.intersection(il)
        g=g.simplify(0.00003 if kid not in("orman","tarim","akarsu","ilce_siniri","mahalle_siniri") else 0.0001)
        if g.is_empty: return
    ad=t.get("name:tr") or t.get("name") or ""
    F[kid].append({"type":"Feature","properties":{"ad":ad,"osm":oid},"geometry":mapping(g)})
def yuvarla(c): return [yuvarla(x) for x in c] if isinstance(c[0],(list,tuple)) else [round(c[0],5),round(c[1],5)]
for i,t,u,x,y in noktalar:
    for k in u:
        if k not in CIZGI: ekle(k,t,Point(x,y),f"node/{i}")
for i,t,u,c,kapali in yollar:
    for k in u:
        if k in CIZGI: g=LineString(c)
        elif kapali: g=Polygon(c).buffer(0)
        else: continue
        ekle(k,t,g,f"way/{i}")
for i,t,g in R:
    if t.get("boundary")=="administrative":
        k={"6":"ilce_siniri","8":"mahalle_siniri","9":"mahalle_siniri","10":"mahalle_siniri"}.get(t.get("admin_level"))
        if k and il.contains(g.representative_point()): ekle(k,t,g,f"relation/{i}")
    else:
        for k in uyan(t):
            if k not in CIZGI: ekle(k,t,g,f"relation/{i}")
oz=[]
for kid,ad,_ in K:
    f=F.get(kid,[]); yolu=os.path.join(OUT,kid+".geojson")
    if not f:
        if os.path.exists(yolu): os.remove(yolu)
        print("BOŞ",ad); continue
    for x in f: x["geometry"]={"type":x["geometry"]["type"],"coordinates":yuvarla(x["geometry"]["coordinates"])} if "coordinates" in x["geometry"] else x["geometry"]
    json.dump({"type":"FeatureCollection","features":f},open(yolu,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
    oz.append({"id":kid,"ad":ad,"sayi":len(f),"kb":os.path.getsize(yolu)//1024}); print(ad,len(f),oz[-1]["kb"],"KB")
json.dump({"il":"Sakarya","kaynak":os.path.basename(P),"katmanlar":oz},open(os.path.join(OUT,"..","katalog_osm.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("bitti",round(time.time()-t0),"sn")
