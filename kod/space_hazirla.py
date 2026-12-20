"""Space dosyalarını yayin/space altında toplar. Yükleme yapmaz."""
import os,shutil,zipfile,json
K=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); O=os.path.join(K,"yayin","space"); shutil.rmtree(O,ignore_errors=True)
def kopya(a,b): y=os.path.join(O,b); os.makedirs(os.path.dirname(y),exist_ok=True); shutil.copyfile(os.path.join(K,a),y)
for f in ("app.py","requirements.txt","README.md"): kopya("space/"+f,f)
for f in ("arama.py","olmayan.py","konular.py","ayar.json"): kopya("kod/"+f,"kod/"+f)
for f in ("iller.json","tablolar.json","gomme.npz"): kopya("veri/"+f,"veri/"+f)
s=open(os.path.join(K,"web","index.html"),encoding="utf-8").read()
for a,b in (('const KIP="sunucu"','const KIP="gradio"'),("Yazdığın metin bu bilgisayardan çıkmaz.","Yazdığın metin aramayı yapmak için Hugging Face sunucusuna gider, uygulama onu kaydetmez.")):
    assert s.count(a)==1,a; s=s.replace(a,b)
os.makedirs(O+"/web"); open(O+"/web/index.html","w",encoding="utf-8",newline="\n").write(s)
with zipfile.ZipFile(O+"/veri/il.zip","w",zipfile.ZIP_STORED) as z:   # katmanlar zaten gzip
    for k,_,F in sorted(os.walk(os.path.join(K,"veri","il"))):
        for f in sorted(F): y=os.path.join(k,f); z.write(y,os.path.relpath(y,os.path.join(K,"veri","il")).replace(os.sep,"/"))
for k,_,F in os.walk(O):
    for f in F: y=os.path.join(k,f); print(os.path.relpath(y,O),os.path.getsize(y)//1024,"KB")
