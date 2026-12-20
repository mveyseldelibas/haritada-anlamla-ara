"""Veri seti başlığını gösterim ve arama için sadeleştirir (yıl, il adı gibi ayırt etmeyen sözcükler aramadan çıkar)."""
import re
def k(s): return s.replace("I","ı").replace("İ","i").lower()
def temizle(b,il):
    ad=" ".join(b.split()); ad=k(ad) if sum(c.isupper() for c in ad)>len(ad)*.5 else ad; ad=ad[:1].replace("i","İ").replace("ı","I").upper()+ad[1:]
    oz=re.sub(r"\b(19|20)\d\d\b|[-(),%‰]|\byıll?arı?\b|\byılı(nda(ki)?|na)?\b|\barası(nda)?\b|\bitibariyle\b|\b"+il+r"\b|\bili?(nin|nde(ki)?|ne)?\b|\bveri(si| seti| setleri|leri)?\b"," ",k(ad)); oz=" ".join(oz.split())
    return {"ad":ad,"oz":oz if len(oz)>3 else k(ad),"yil":max([int(q) for q in re.findall(r"\b20\d\d\b",ad)],default=0)}
