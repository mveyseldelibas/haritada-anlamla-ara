// Tarayıcı sürümünün arama çekirdeği (kod/arama.py'nin JavaScript eşi). Web Worker içinde çalışır; metin bu bilgisayardan çıkmaz.
// Bilge ile geliştirilmiştir (https://bilge.gov.tr/license): sabit metin vektörleri Bilge-embedding-1B ile, sorgu vektörleri ondan öğrenen küçük modelle üretilir.
import { yukle, yarimdan } from "./ogrenci.js";
const TR = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.5.1";
const W = "[\\p{L}\\p{N}_]", KEL = new RegExp(W + "+", "gu"), SINIR = `(?:(?<=${W})(?!${W})|(?<!${W})(?=${W}))`;
const EK = new RegExp(`^['’]?(da|de|ta|te|daki|deki|taki|teki|nın|nin|nun|nün|ın|in|un|ün)?${SINIR}`, "u");
const kucuk = x => x.replaceAll("I", "ı").replaceAll("İ", "i").toLowerCase();
const DON = { "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u" };
const sade = x => [...kucuk(x)].map(c => DON[c] ?? c).join("");
const ascii = s => /^[\x00-\x7f]*$/.test(s), buyuk = c => c !== c.toLowerCase() && c === c.toUpperCase();
let M, A, kodlayici, tok, D, N, KV, KA, TV = {}, BOY = 2048, B8 = null, B8kapali = false; // B8: gerçek BİLGE (WebGPU) açıksa {kodla, tok, onek}
const nokta = (Mx, n, e) => { const r = new Float32Array(n); for (let i = 0; i < n; i++) { let s = 0; const o = i * BOY; for (let j = 0; j < BOY; j++) s += Mx[o + j] * e[j]; r[i] = s; } return r; };
const enb = v => v.reduce((a, b) => Math.max(a, b), -Infinity), sirala = v => [...v.keys()].sort((a, b) => v[b] - v[a]);
async function hazirla(kok) {
  const al = async (y, t) => { const r = await fetch(kok + y); if (!r.ok) throw Error(y + " " + r.status); return t === "b" ? r.arrayBuffer() : r.json(); };
  const [m, mj, mb, sb, tr] = await Promise.all([al("veri/motor.json"), al("ogrenci/model.json"), al("ogrenci/model.bin", "b"), al("ogrenci/sabit.bin", "b"), import(TR)]);
  M = m; A = m.ayar; kodlayici = yukle(mj, mb);
  // kalıcı önbellek (useBrowserCache) güncellenen belirteçleyiciyi eski bırakıyor; dosyayı tarayıcının olağan önbelleği saklar
  tr.env.allowRemoteModels = false; tr.env.allowLocalModels = true; tr.env.useBrowserCache = false; tr.env.localModelPath = kok;
  tok = await tr.AutoTokenizer.from_pretrained("ogrenci");
  const S = yarimdan(new Uint16Array(sb)), b = m.boy; let o = 0; const par = n => { const r = S.subarray(o * BOY, (o + n) * BOY); o += n; return r; };
  D = par(b[0]); N = par(b[1]); const T = par(b[2]); KV = par(b[3]); KA = par(b[4]);
  // il kodları sayı gibi göründüğü için nesne sırasına güvenilmez; sıra motor.json'dan gelir
  let t = 0; for (const p of m.tablo_sira) { const n = m.tablo[p].length; TV[p] = T.subarray(t * BOY, (t + n) * BOY); t += n; }
  M.no = Object.fromEntries(m.adlar.map((a, i) => [a, i])); M.kn = m.ko.map(x => x[0]);
}
const onbellek = new Map();
async function kod(x, tur, kucuk = false) { // kucuk: her zaman öğrenci model (şikâyet sekmesi: eşikler ona göre, 50 metin)
  const b8 = B8 && !B8kapali && !kucuk, a = (b8 ? "b8" : "og") + tur + "\u0000" + x; if (onbellek.has(a)) return onbellek.get(a);
  let v;
  if (b8) {
    try { v = await B8.kodla(B8.tok.encode(B8.onek[tur] + x).slice(0, B8.en)); }
    catch (e) { B8 = null; postMessage({ bilge_kayip: String(e?.message || e) }); return kod(x, tur, true); } // ekran kartı koptu: küçük modele dön
  }
  if (!v) { let ids = tok.encode(M.on[tur] + x); if (ids.length > M.uzunluk) ids = [...ids.slice(0, M.uzunluk - 1), ids[ids.length - 1]]; v = kodlayici(ids); }
  if (onbellek.size > 500) onbellek.clear(); onbellek.set(a, v); return v;
}
// Gerçek BİLGE: Bilge-embedding-1B, 8 bit, ekran kartında (bilge.js). Yoksa ya da açılamazsa öğrenci model sürer.
async function bilgeAc({ adres, bildir }) {
  B8kapali = false; if (B8) return true;
  const [{ bilgeYukle, EN_COK }, tr] = await Promise.all([import(new URL("bilge.js", self.location.href).href), import(TR)]);
  const J = await (await fetch(adres + "bilge.json")).json();
  tr.env.localModelPath = new URL("..", adres).href;
  const t = await tr.AutoTokenizer.from_pretrained(new URL(adres).pathname.split("/").filter(Boolean).pop());
  const k = await bilgeYukle(adres, d => postMessage({ ilerleme: d }));
  await k.hazirla(Object.values(J.onek).flatMap(o => t.encode(o)));
  B8 = { kodla: k, tok: t, onek: J.onek, en: EN_COK }; onbellek.clear(); return true;
}
const duzelt = (q, sz) => q.replace(KEL, w => ascii(w) ? (sz[w.toLowerCase()] ?? w) : w);
function ilBul(q) {
  for (const m of q.matchAll(KEL)) {
    const bas = m.index, son_ = bas + m[0].length, kalan = q.slice(son_), p = M.il_ad[sade(m[0])], son = kalan.match(EK), tir = "'’".includes(kalan.slice(0, 1));
    if (p && (buyuk(m[0][0]) || son && son[1] && tir && kalan)) {
      const k = (q.slice(0, bas) + " " + q.slice(son_ + (son && tir ? son[0].length : 0))).split(/\s+/).filter(Boolean).join(" ");
      if (k.length > 2) return [p, k];
    }
    const b = sade(m[0]).match(/^(.+?)(da|de|ta|te|daki|deki|taki|teki)$/u);
    if (b && M.il_ad[b[1]]) { const k = (q.slice(0, bas) + " " + q.slice(son_)).split(/\s+/).filter(Boolean).join(" "); if (k.length > 2) return [M.il_ad[b[1]], k]; }
  }
  return [null, q];
}
async function ara({ q, il }, n = 3) {
  const yalniz = M.il_ad[sade(q.trim().replace(/^[ ?.!,]+|[ ?.!,]+$/g, ""))];
  if (yalniz) return { istek: q, il: yalniz, yalniz_il: true, bulundu: false, kayit_yok: null, olmayan: null, adaylar: [], tablolar: [] };
  const [yeni, q2] = ilBul(q); il = yeni || il; const e = await kod(duzelt(q2, M.sozluk), "query");
  const p = nokta(D, M.adlar.length, e), o = nokta(N, M.olmayan.length, e), t = TV[il] ? nokta(TV[il], M.tablo[il].length, e) : new Float32Array(0);
  const kat = M.kat[il], k = Object.fromEntries(kat.map(x => [x.ad, x])), ust = enb(p), yok = enb(o), vr = ust >= A.esik && ust >= yok + A.pay;
  const sira = sirala(p).map(i => M.adlar[i]), ad = sira.filter(a => a in k).slice(0, n), en = sira[0];
  const j = t.length && enb(t) > ust ? sirala(t).slice(0, 2).filter(i => t[i] >= A.tablo) : [];
  const bos = vr && !(en in k) && !kat.some(x => x.id === M.idler[en]) ? en : null;
  return { istek: q, il, bulundu: vr && !bos, kayit_yok: bos, olmayan: !vr && yok > ust ? M.olmayan[sirala(o)[0]] : null,
    adaylar: ad.map(a => ({ ...k[a], puan: +p[M.no[a]].toFixed(3) })), tablolar: j.map(i => ({ ad: M.tablo[il][i].ad, sayfa: M.tablo[il][i].sayfa, kapi: M.kapi[il], puan: +t[i].toFixed(3) })) };
}
const zs = v => { const m = v.reduce((a, b) => a + b, 0) / v.length, s = Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / v.length); return v.map(x => (x - m) / s); };
function konu(e) {
  const z = nokta(KV, M.kn.length, e), p = M.konu.map((_, i) => { const v = [...z.filter((_, j) => M.kn[j] === i)].sort((a, b) => b - a).slice(0, A.komsu); return v.reduce((a, b) => a + b, 0) / v.length; });
  const a = zs(p), b = zs([...nokta(KA, M.konu.length, e)]); return a.map((x, i) => (x + b[i]) / 2);
}
const yakinlik = e => Math.max(enb(nokta(KV, M.kn.length, e)), enb(nokta(KA, M.konu.length, e)));
async function basvuru({ metin, yakin }) {
  const d = (yakin || []).slice(0, 50), E = []; for (const x of [metin, ...d.map(x => x.metin)]) E.push(await kod(duzelt(x, M.sozluk2), "sts", true)); const p = konu(E[0]), i = sirala(p).slice(0, 3), b = [];
  d.forEach((x, n) => { const e = E[n + 1]; let z = 0; for (let j = 0; j < BOY; j++) z += E[0][j] * e[j]; const ay = sirala(konu(e))[0] === i[0]; if (z >= (ay ? A.benzer : A.benzer_farkli)) b.push({ id: x.id, puan: +z.toFixed(3) }); });
  return { emin: p[i[0]] - p[i[1]] >= A.konu && yakinlik(E[0]) >= A.konu_ham, konular: i.map(k => ({ id: M.konu[k][0], ad: M.konu[k][1], birim: M.konu[k][2], puan: +p[k].toFixed(3) })), benzer: b.sort((x, y) => y.puan - x.puan) };
}
let hazir;
onmessage = async ({ data: { no, ad, v, kok } }) => {
  try {
    hazir ??= hazirla(kok); await hazir;
    postMessage({ no, y: ad === "hazir" ? true : ad === "ara" ? await ara(v) : ad === "basvuru" ? await basvuru(v) : ad === "kodla" ? [...await kod(v.metin, v.tur)] : ad === "belirtec" ? v.map(x => tok.encode(x)) : ad === "bilge" ? await bilgeAc(v) : ad === "ogrenciye" ? (B8kapali = true) : ad === "kip" ? (B8 && !B8kapali ? "bilge" : "ogrenci") : null });
  } catch (e) { hazir = undefined; postMessage({ no, hata: String(e?.message || e) }); }
};
