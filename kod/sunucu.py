"""Yerel sunucu (yalnız bu bilgisayar): python kod/sunucu.py [port]. Yazılan metin dışarı gönderilmez ve kaydedilmez."""
import sys,os,json,re
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlsplit,parse_qs
from arama import Arama,KOK
PORT=int(sys.argv[1]) if len(sys.argv)>1 else 8817; A=Arama(); WEB=os.path.abspath(os.path.join(KOK,"web")); IL=os.path.abspath(os.path.join(KOK,"veri","il"))
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=WEB,**k)
    def log_message(s,*a): pass
    def yolla(s,kod,b,tur,sikisik=False):
        s.send_response(kod); s.send_header("Content-Type",tur+"; charset=utf-8"); s.send_header("Content-Length",str(len(b)))
        if sikisik: s.send_header("Content-Encoding","gzip")
        s.end_headers(); s.wfile.write(b)
    def cevap(s,kod,v): s.yolla(kod,json.dumps(v,ensure_ascii=False).encode(),"application/json")
    def yerel(s):
        if (s.headers.get("Host") or "").split(":")[0] in ("localhost","127.0.0.1"): return True
        s.cevap(403,{"hata":"yalnız yerel"})
    def do_GET(s):
        if not s.yerel(): return
        u=urlsplit(s.path); m=re.fullmatch(r"/veri/(\d\d)/([a-z0-9_]+)",u.path)
        if u.path=="/iller": return s.cevap(200,A.iller)
        if m:
            y=os.path.join(IL,m[1],m[2]+".geojson.gz")
            return s.yolla(200,open(y,"rb").read(),"application/json",True) if os.path.isfile(y) else s.cevap(404,{"hata":"yok"})
        if u.path!="/ara": return super().do_GET()
        g=parse_qs(u.query); q=" ".join(g.get("q",[""])[0].split())[:200]; il=g.get("il",["54"])[0]
        if len(q)<2 or il not in A.kat: return s.cevap(400,{"hata":"En az iki harf yaz."})
        s.cevap(200,A.ara(q,il))
    def do_POST(s):
        if not s.yerel(): return
        try:
            n=int(s.headers.get("Content-Length") or 0); assert 0<n<60000 and s.path=="/basvuru" and (s.headers.get("Content-Type") or "").startswith("application/json")
            v=json.loads(s.rfile.read(n)); t=" ".join(str(v["metin"]).split())[:500]; d=[{"id":str(x["id"])[:20],"metin":str(x["metin"])[:500]} for x in v.get("yakin",[])[:50]]; assert len(t)>4
        except Exception: return s.cevap(400,{"hata":"Birkaç sözcükle yaz."})
        s.cevap(200,A.basvuru(t,d))
print("hazır: http://localhost:%d"%PORT,flush=True); ThreadingHTTPServer(("127.0.0.1",PORT),H).serve_forever()
