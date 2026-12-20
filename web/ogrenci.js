// Tarayıcıda çalışan öğrenci model: BİLGE vektörlerini taklit eden küçük kodlayıcı (12 katman, 384 boyut, 8 bit ağırlık).
// Bilge ile geliştirilmiştir (https://bilge.gov.tr/license): model, Bilge-embedding-1B çıktılarıyla eğitildi.
export function yukle(json, bin) {
  const T = json.t, H = json.gizli, NB = json.bas, D = H / NB, al = {};
  for (const [ad, t] of Object.entries(T)) {
    const n = t.sekil.reduce((a, b) => a * b, 1);
    al[ad] = t.tur === "f32" ? { f: new Float32Array(bin, t.o, n), s: t.sekil }
      : { q: new Int8Array(bin, t.o, n), k: new Float32Array(bin, t.so, t.sekil[0]), s: t.sekil };
  }
  // y[t][o] = b[o] + k[o] * sum_i W[o][i] x[t][i]
  function dogrusal(x, n, ad) {
    const w = al[ad + ".w"], b = al[ad + ".b"].f, [O, I] = w.s, y = new Float32Array(n * O), q = w.q, k = w.k;
    for (let t = 0; t < n; t++) {
      const xo = t * I, yo = t * O;
      for (let o = 0; o < O; o++) {
        let s = 0; const wo = o * I;
        for (let i = 0; i < I; i++) s += q[wo + i] * x[xo + i];
        y[yo + o] = b[o] + k[o] * s;
      }
    }
    return y;
  }
  function katmanNorm(x, n, g, b) {
    for (let t = 0; t < n; t++) {
      const o = t * H; let m = 0, v = 0;
      for (let i = 0; i < H; i++) m += x[o + i];
      m /= H;
      for (let i = 0; i < H; i++) { const d = x[o + i] - m; v += d * d; }
      const r = 1 / Math.sqrt(v / H + 1e-12);
      for (let i = 0; i < H; i++) x[o + i] = (x[o + i] - m) * r * g[i] + b[i];
    }
  }
  // erf: Abramowitz-Stegun 7.1.26 (hata < 1.5e-7)
  function erf(x) {
    const s = x < 0 ? -1 : 1; x = Math.abs(x); const t = 1 / (1 + 0.3275911 * x);
    return s * (1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x));
  }
  return function kodla(ids) {
    const n = Math.min(ids.length, 128), x = new Float32Array(n * H), ke = al.kelime, ko = al.konum.f, tip = al.tip.f;
    for (let t = 0; t < n; t++) {
      const id = ids[t], sc = ke.k[id];
      for (let i = 0; i < H; i++) x[t * H + i] = ke.q[id * H + i] * sc + ko[t * H + i] + tip[i];
    }
    katmanNorm(x, n, al.ln0_g.f, al.ln0_b.f);
    const p = new Float32Array(n), olc = 1 / Math.sqrt(D);
    for (let l = 0; l < json.katman; l++) {
      const Q = dogrusal(x, n, l + ".q"), K = dogrusal(x, n, l + ".k"), V = dogrusal(x, n, l + ".v"), a = new Float32Array(n * H);
      for (let h = 0; h < NB; h++) {
        const ho = h * D;
        for (let t = 0; t < n; t++) {
          let en = -Infinity;
          for (let u = 0; u < n; u++) {
            let s = 0;
            for (let i = 0; i < D; i++) s += Q[t * H + ho + i] * K[u * H + ho + i];
            p[u] = s * olc; if (p[u] > en) en = p[u];
          }
          let top = 0;
          for (let u = 0; u < n; u++) { p[u] = Math.exp(p[u] - en); top += p[u]; }
          for (let u = 0; u < n; u++) {
            const w = p[u] / top;
            for (let i = 0; i < D; i++) a[t * H + ho + i] += w * V[u * H + ho + i];
          }
        }
      }
      const o = dogrusal(a, n, l + ".o");
      for (let i = 0; i < n * H; i++) x[i] += o[i];
      katmanNorm(x, n, al[l + ".ln1_g"].f, al[l + ".ln1_b"].f);
      const g = dogrusal(x, n, l + ".ara");
      for (let i = 0; i < g.length; i++) g[i] = g[i] * 0.5 * (1 + erf(g[i] / Math.SQRT2));
      const c = dogrusal(g, n, l + ".cik");
      for (let i = 0; i < n * H; i++) x[i] += c[i];
      katmanNorm(x, n, al[l + ".ln2_g"].f, al[l + ".ln2_b"].f);
    }
    const ort = new Float32Array(H);
    for (let t = 0; t < n; t++) for (let i = 0; i < H; i++) ort[i] += x[t * H + i] / n;
    const v = dogrusal(ort, 1, "bas");
    let nn = 0; for (const z of v) nn += z * z;
    nn = 1 / Math.sqrt(nn); for (let i = 0; i < v.length; i++) v[i] *= nn;
    return v;
  };
}
// float16 -> float32
export function yarimdan(u16) {
  const f = new Float32Array(u16.length);
  for (let i = 0; i < u16.length; i++) {
    const h = u16[i], s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, m = h & 1023;
    f[i] = e === 0 ? s * m * 2 ** -24 : e === 31 ? (m ? NaN : s * Infinity) : s * (1 + m / 1024) * 2 ** (e - 15);
  }
  return f;
}
