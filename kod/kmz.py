"""KMZ okuyucu: yer adı, öznitelik tablosu ve geometri. Dış bağlantı izlenmez."""
import zipfile,re,html
import xml.etree.ElementTree as ET
from shapely.geometry import Point,LineString,Polygon,MultiLineString,MultiPolygon
L=lambda e:e.tag.split('}')[-1]
def _k(e):
    t=next((c.text for c in e.iter() if L(c)=="coordinates"),"") or ""; return [tuple(map(float,p.split(",")[:2])) for p in t.split()]
def oku(yol):
    z=zipfile.ZipFile(yol); i=next(i for i in z.infolist() if i.filename.lower().endswith(".kml")); assert i.file_size<60e6
    s=z.read(i); assert b"<!DOCTYPE" not in s and b"<!ENTITY" not in s
    for p in ET.fromstring(s).iter():
        if L(p)!="Placemark": continue
        a=next((c.text or "" for c in p if L(c)=="description"),"")
        h=[html.unescape(re.sub(r"<[^>]+>","",x)).strip() for x in re.findall(r"(?s)<td[^>]*>(.*?)</td>",a)]
        if len(h)%2: h=h[1:]
        v=dict(zip(h[::2],h[1::2])); pt=[_k(e) for e in p.iter() if L(e)=="Point"]; ln=[_k(e) for e in p.iter() if L(e)=="LineString"]; pg=[]
        for e in p.iter():
            if L(e)=="Polygon":
                d=[_k(c) for c in e if L(c)=="outerBoundaryIs"]; ic=[_k(c) for c in e if L(c)=="innerBoundaryIs"]
                if d and len(d[0])>3: pg.append(Polygon(d[0],[q for q in ic if len(q)>3]).buffer(0))
        g=Point(pt[0]) if pt and pt[0] else None
        ln=[q for q in ln if len(q)>1]
        if ln: g=LineString(ln[0]) if len(ln)==1 else MultiLineString(ln)
        if pg: g=pg[0] if len(pg)==1 else MultiPolygon([b for a in pg for b in (a.geoms if a.geom_type=="MultiPolygon" else [a])])
        if g is not None: yield v,g
