"""Tarayıcıdaki BİLGE motoru (bilge.js) için beklenen sonuçlar: aynı 8 bit ağırlıklarla Python'da üretilen belirteçler ve vektörler.
Çıktı: ../yayin/bilge8/_esitlik.json (yüklemeden önce silinir). Kör ölçüm seti kullanılmaz."""
import os, sys, json, torch
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(B, ".."); sys.path.insert(0, os.path.join(K, "kod"))
import arama

def nicemle(W):
    W = W.float(); s = W.abs().amax(1, keepdim=True).clamp(min=1e-8) / 127
    return (W / s).round().clamp(-127, 127) * s

m = arama.model_yukle().float()   # yükleyici bf16 bırakabiliyor; karşılaştırma tam duyarlıkta
with torch.no_grad():
    for _, mod in m.named_modules():
        if isinstance(mod, (torch.nn.Linear, torch.nn.Embedding)):
            W = mod.weight
            for a in range(0, W.shape[0], 4096): W[a:a + 4096].copy_(nicemle(W[a:a + 4096]))
SORGU = ["kedim hastalandı", "depremde nereye gideceğiz", "İzmir'de denize girilecek yer", "elektrikli arabamı nerede şarj ederim",
         "çocukların oynayabileceği yerler", "en yakın eczane", "cocuk parki", "Ankara’da müze", "x", "Wi-Fi olan kafe",
         "otobüs durağı nerede", "acil durum toplanma alanı", "kütüphane", "spor salonu var mı", "ÇÖPLER ALINMADI!!!"]
STS = ["sokağımdaki lamba yanmıyor", "yolda kocaman çukur var", "parkta salıncak kırık", "komşunun köpeği sürekli havlıyor", "merhaba nasılsınız"]
on = m.prompts; cikti = []
for tur, L in (("query", SORGU), ("sts", STS)):
    V = m.encode(L, prompt_name=tur, normalize_embeddings=True, convert_to_numpy=True)
    for x, v in zip(L, V):
        ids = m.tokenizer(on[tur] + x)["input_ids"]
        cikti.append({"tur": tur, "metin": x, "ids": ids, "v": [round(float(a), 6) for a in v]})
json.dump({"onek": on, "ornek": cikti}, open(os.path.join(K, "yayin", "bilge8", "_esitlik.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("tamam", len(cikti), "belirteç sayıları", [len(c["ids"]) for c in cikti])
