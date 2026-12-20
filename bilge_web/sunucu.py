"""Yerel deneme sunucusu: HTTP Range destekli (BİLGE sözcük tablosunun yalnız gereken satırları okunur). Kullanım: python sunucu.py <dizin> [port=8819] [ek_dizin]"""
import http.server, os, re, sys

KOK = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8819


class Isleyici(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=KOK, **k)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")   # yerel deneme: tarayıcı diske yazmasın
        super().end_headers()

    def do_GET(self):
        r = self.headers.get("Range")
        yol = self.translate_path(self.path)
        ek = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("EK_DIZIN")   # yerelde disk dar: büyük dosya başka sürücüde durabilir
        if ek and not os.path.exists(yol) and os.path.exists(os.path.join(ek, os.path.basename(yol))):
            yol = os.path.join(ek, os.path.basename(yol))
            if not r:
                self.send_response(200); self.send_header("Content-Length", str(os.path.getsize(yol))); self.end_headers()
                with open(yol, "rb") as f: self.wfile.write(f.read())
                return
        m = re.match(r"bytes=(\d+)-(\d*)$", r or "")
        if not m or not os.path.isfile(yol):
            return super().do_GET()
        boy = os.path.getsize(yol)
        a = int(m.group(1)); b = min(int(m.group(2)) if m.group(2) else boy - 1, boy - 1)
        if a > b:
            self.send_error(416); return
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(yol))
        self.send_header("Content-Range", f"bytes {a}-{b}/{boy}")
        self.send_header("Content-Length", str(b - a + 1))
        self.end_headers()
        with open(yol, "rb") as f:
            f.seek(a); self.wfile.write(f.read(b - a + 1))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Isleyici).serve_forever()
