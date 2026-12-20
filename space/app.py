"""Haritada anlamla ara: Hugging Face sürümü. Sayfa web/index.html, arama kod/arama.py. Yazılan metin kaydedilmez."""
import os
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED","False")
import spaces
import sys,re,zipfile
from gradio import Server
from fastapi.responses import FileResponse,JSONResponse,Response
B=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(B,"kod")); IL=os.path.join(B,"veri","il")
if not os.path.isdir(IL):
    with zipfile.ZipFile(os.path.join(B,"veri","il.zip")) as z: z.extractall(IL)
import arama
try: MODEL=arama.model_yukle(token=os.environ.get("HF_TOKEN"))
except Exception as e:   # anahtar yoksa ya da modele izin verilmemişse sayfa yine açılır
    MODEL=None; print("Model yüklenemedi:",type(e).__name__,flush=True)
@spaces.GPU(duration=15)
def kodla(metinler,tur): return arama.kodla(MODEL,metinler,tur)
A=arama.Arama(kod=kodla)   # sabit metinlerin vektörleri veri/gomme.npz'den gelir, açılışta GPU istenmez
YOK={"hata":"Arama modeli henüz açılmadı. Biraz sonra yeniden dene."}
app=Server(title="Haritada anlamla ara",docs_url=None,redoc_url=None)
@app.api(name="ara",concurrency_limit=4)
def ara(q:str,il:str)->dict:
    q=" ".join(str(q).split())[:200]
    if len(q)<2 or il not in A.kat: return {"hata":"En az iki harf yaz."}
    return A.ara(q,il) if MODEL is not None else YOK
@app.api(name="basvuru",concurrency_limit=4)
def basvuru(metin:str,yakin:list)->dict:
    t=" ".join(str(metin).split())[:500]
    if len(t)<5: return {"hata":"Birkaç sözcükle yaz."}
    try: d=[{"id":str(x["id"])[:20],"metin":str(x["metin"])[:500]} for x in (yakin or [])[:50]]
    except Exception: return {"hata":"Kayıtlar okunamadı."}
    return A.basvuru(t,d) if MODEL is not None else YOK
@app.get("/")
def sayfa(): return FileResponse(os.path.join(B,"web","index.html"),media_type="text/html; charset=utf-8")
@app.get("/iller")
def iller(): return JSONResponse(A.iller)
@app.get("/veri/{il}/{ad}")
def veri(il:str,ad:str):
    y=os.path.join(IL,il,ad+".geojson.gz")
    if not(re.fullmatch(r"\d\d",il) and re.fullmatch(r"[a-z0-9_]+",ad) and os.path.isfile(y)): return JSONResponse({"hata":"yok"},404)
    return Response(open(y,"rb").read(),media_type="application/json",headers={"Content-Encoding":"gzip","Cache-Control":"public, max-age=3600"})
if __name__=="__main__": app.launch(run_history=False)
