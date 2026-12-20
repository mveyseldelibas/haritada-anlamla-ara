// Bilge-embedding-1B tarayıcıda, ekran kartında (WebGPU). Bilge ile geliştirilmiştir (https://bilge.gov.tr/license).
// Ağırlıklar 8 bit (satır başına ölçek, bilge_web/disari.py). Matris çarpımları ekran kartında, geri kalanı (norm, RoPE,
// dikkat, SiLU, ortalama havuzlama) işlemcide yapılır; sorgu kısa olduğu için (≤64 belirteç) bunlar hafiftir.
// Model: Llama, ÇİFT YÖNLÜ dikkat (maske yok), llama3 RoPE, yönerge dahil ortalama havuzlama, L2 normalleştirme.

const TM = 64; // en çok belirteç
export const EN_COK = TM;
const ONBELLEK = "bilge8-v1";

const CARPIM = /* wgsl */ `
const TM: u32 = ${TM}u;
@group(0) @binding(0) var<storage, read> W: array<u32>;       // 8 bit ağırlık, dörder dörder paketli
@group(0) @binding(1) var<storage, read> S: array<f32>;       // satır ölçekleri
@group(0) @binding(2) var<storage, read> X: array<f32>;       // T x I girdi
@group(0) @binding(3) var<storage, read_write> Y: array<f32>; // T x O çıktı
@group(0) @binding(4) var<uniform> P: vec4<u32>;              // O, I, T
var<workgroup> pay: array<f32, 64>;
@compute @workgroup_size(64)
fn main(@builtin(workgroup_id) wg: vec3<u32>, @builtin(local_invocation_id) li: vec3<u32>) {
  let r = wg.x; let O = P.x; let I = P.y; let T = P.z; let iw = I / 4u;
  var a: array<f32, TM>;
  for (var k = li.x; k < iw; k += 64u) {
    let p = i32(W[r * iw + k]);
    let b0 = f32((p << 24u) >> 24u); let b1 = f32((p << 16u) >> 24u);
    let b2 = f32((p << 8u) >> 24u);  let b3 = f32(p >> 24u);
    for (var t = 0u; t < T; t++) {
      let x = t * I + k * 4u;
      a[t] += b0 * X[x] + b1 * X[x + 1u] + b2 * X[x + 2u] + b3 * X[x + 3u];
    }
  }
  for (var t = 0u; t < T; t++) {
    pay[li.x] = a[t]; workgroupBarrier();
    for (var s = 32u; s > 0u; s = s >> 1u) { if (li.x < s) { pay[li.x] += pay[li.x + s]; } workgroupBarrier(); }
    if (li.x == 0u) { Y[t * O + r] = pay[0] * S[r]; }
    workgroupBarrier();
  }
}`;

export async function bilgeYukle(kok, bildir = () => {}, { onbellek = true } = {}) {
  if (!navigator.gpu) throw Error("Bu tarayıcıda WebGPU yok");
  const J = await (await fetch(kok + "bilge.json")).json();
  const adp = await navigator.gpu.requestAdapter({ powerPreference: "high-performance" });
  if (!adp) throw Error("WebGPU bağdaştırıcısı bulunamadı");
  const dev = await adp.requestDevice(); let kayip = null;
  dev.lost.then(i => { kayip = "ekran kartı bağlantısı koptu (" + (i.message || i.reason) + ")"; });
  const H = J.gizli, F = J.ara, NH = J.bas, NKV = J.kv_bas, HD = J.bas_boy, KVD = NKV * HD, EPS = J.eps;
  const U = GPUBufferUsage;
  const depo = onbellek ? await caches.open(ONBELLEK).catch(() => null) : null;
  async function al(ad) {
    const url = kok + ad;
    let r = depo && (await depo.match(url));
    if (!r) {
      r = await fetch(url); if (!r.ok) throw Error(ad + " " + r.status);
      if (depo) { try { await depo.put(url, r.clone()); } catch { /* yer yoksa önbelleksiz sürer */ } }
    }
    return r.arrayBuffer();
  }
  const genel = new Float32Array(await al("genel.bin")); const SON = genel.subarray(0, H), INV = genel.subarray(H, H + HD / 2);
  const GO = new Float32Array(await al("gomme_olcek.bin"));

  const pipe = dev.createComputePipeline({ layout: "auto", compute: { module: dev.createShaderModule({ code: CARPIM }), entryPoint: "main" } });
  const X = dev.createBuffer({ size: TM * F * 4, usage: U.STORAGE | U.COPY_DST });
  const ROL = { "self_attn.q_proj": [H, H], "self_attn.k_proj": [KVD, H], "self_attn.v_proj": [KVD, H], "self_attn.o_proj": [H, H],
    "mlp.gate_proj": [F, H], "mlp.up_proj": [F, H], "mlp.down_proj": [H, F] };
  const R = {};
  for (const [ad, [O, I]] of Object.entries(ROL)) {
    R[ad] = { O, I, Y: dev.createBuffer({ size: TM * O * 4, usage: U.STORAGE | U.COPY_SRC }), P: dev.createBuffer({ size: 16, usage: U.UNIFORM | U.COPY_DST }) };
  }
  const ST = dev.createBuffer({ size: 2 * TM * F * 4, usage: U.MAP_READ | U.COPY_DST });

  const K = [];
  for (let L = 0; L < J.katman; L++) {
    bildir({ katman: L, toplam: J.katman });
    const d = J.katmanlar[L], ab = await al(`k${String(L).padStart(2, "0")}.bin`), k = {};
    for (const ad of Object.keys(ROL)) {
      const { sekil: [O, I], o, so } = d[ad];
      const w = dev.createBuffer({ size: O * I, usage: U.STORAGE | U.COPY_DST }); dev.queue.writeBuffer(w, 0, ab, o, O * I);
      const s = dev.createBuffer({ size: O * 4, usage: U.STORAGE | U.COPY_DST }); dev.queue.writeBuffer(s, 0, ab, so, O * 4);
      k[ad] = { ...R[ad], bg: dev.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [
        { binding: 0, resource: { buffer: w } }, { binding: 1, resource: { buffer: s } }, { binding: 2, resource: { buffer: X } },
        { binding: 3, resource: { buffer: R[ad].Y } }, { binding: 4, resource: { buffer: R[ad].P } }] }) };
    }
    k.n1 = new Float32Array(ab.slice(d.input_layernorm.o, d.input_layernorm.o + H * 4));
    k.n2 = new Float32Array(ab.slice(d.post_attention_layernorm.o, d.post_attention_layernorm.o + H * 4));
    K.push(k); await dev.queue.onSubmittedWorkDone();
  }
  bildir({ katman: J.katman, toplam: J.katman });

  // ekran kartında bir ya da birkaç çarpım, sonuçlar tek okumayla geri gelir
  async function carp(liste, x) {
    dev.queue.writeBuffer(X, 0, x);
    const e = dev.createCommandEncoder();
    for (const m of liste) { const p = e.beginComputePass(); p.setPipeline(pipe); p.setBindGroup(0, m.bg); p.dispatchWorkgroups(m.O); p.end(); }
    const T = x.length / liste[0].I, yer = []; let o = 0;
    for (const m of liste) { const n = T * m.O * 4; e.copyBufferToBuffer(m.Y, 0, ST, o, n); yer.push([o, n]); o += n; }
    dev.queue.submit([e.finish()]);
    await ST.mapAsync(GPUMapMode.READ, 0, o); const kopya = ST.getMappedRange(0, o).slice(0); ST.unmap();
    return yer.map(([a, n]) => new Float32Array(kopya, a, n / 4));
  }

  // sözcük tablosu: yalnız gereken satırlar, HTTP Range ile. Yönlendirme (ör. Hugging Face → CDN) bir kez çözülür,
  // okunan satırlar tarayıcı önbelleğinde saklanır; yönlendirilen adres süreli olabileceği için hata olursa yeniden çözülür.
  const satir = new Map(), GOMME = kok + "gomme.bin"; let gAdres = null;
  const parca = async (i, adres) => {
    const r = await fetch(adres, { headers: { Range: `bytes=${i * H}-${i * H + H - 1}` } });
    if (r.status !== 206) throw Error("sunucu Range desteklemiyor (" + r.status + ")");
    if (!gAdres && r.redirected) gAdres = r.url;
    return new Int8Array(await r.arrayBuffer());
  };
  async function satirlar(ids) {
    const eksik = [...new Set(ids)].filter(i => !satir.has(i));
    if (!eksik.length) return;
    if (!gAdres && eksik.length > 1) { await satirlar([eksik[0]]); return satirlar(eksik); }
    await Promise.all(eksik.map(async i => {
      const ad = kok + "satir/" + i; let q;
      const o = depo && (await depo.match(ad));
      if (o) q = new Int8Array(await o.arrayBuffer());
      else {
        try { q = await parca(i, gAdres || GOMME); } catch { gAdres = null; q = await parca(i, GOMME); }
        if (depo) depo.put(ad, new Response(q.slice().buffer)).catch(() => {});
      }
      const v = new Float32Array(H), s = GO[i];
      for (let j = 0; j < H; j++) v[j] = q[j] * s;
      satir.set(i, v);
    }));
  }
  const rms = (x, T, w) => {
    const y = new Float32Array(x.length);
    for (let t = 0; t < T; t++) {
      const o = t * H; let s = 0; for (let j = 0; j < H; j++) s += x[o + j] * x[o + j];
      const r = 1 / Math.sqrt(s / H + EPS); for (let j = 0; j < H; j++) y[o + j] = w[j] * (x[o + j] * r);
    }
    return y;
  };
  const yarim = HD / 2, sc = J.rope_olcek;
  const dondur = (a, nb, T) => {
    for (let t = 0; t < T; t++) for (let f = 0; f < yarim; f++) {
      const c = Math.cos(t * INV[f]) * sc, s = Math.sin(t * INV[f]) * sc;
      for (let h = 0; h < nb; h++) {
        const b = t * nb * HD + h * HD, x1 = a[b + f], x2 = a[b + f + yarim];
        a[b + f] = x1 * c - x2 * s; a[b + f + yarim] = x2 * c + x1 * s;
      }
    }
  };
  const dikkat = (q, k, v, T) => {
    const y = new Float32Array(T * H), p = new Float64Array(T), olc = 1 / Math.sqrt(HD), tek = NH / NKV;
    for (let h = 0; h < NH; h++) {
      const kh = Math.floor(h / tek);
      for (let i = 0; i < T; i++) {
        const qo = i * H + h * HD; let m = -Infinity;
        for (let j = 0; j < T; j++) { const ko = j * KVD + kh * HD; let s = 0; for (let d = 0; d < HD; d++) s += q[qo + d] * k[ko + d]; p[j] = s * olc; if (p[j] > m) m = p[j]; }
        let z = 0; for (let j = 0; j < T; j++) { p[j] = Math.exp(p[j] - m); z += p[j]; }
        for (let d = 0; d < HD; d++) { let s = 0; for (let j = 0; j < T; j++) s += p[j] * v[j * KVD + kh * HD + d]; y[qo + d] = s / z; }
      }
    }
    return y;
  };

  async function kodla(ids) {
    if (kayip) throw Error(kayip);
    const T = Math.min(ids.length, TM); ids = ids.slice(0, T);
    for (const r of Object.values(R)) dev.queue.writeBuffer(r.P, 0, new Uint32Array([r.O, r.I, T, 0]));
    await satirlar(ids);
    let x = new Float32Array(T * H); ids.forEach((id, t) => x.set(satir.get(id), t * H));
    for (const k of K) {
      const [q, kk, v] = await carp([k["self_attn.q_proj"], k["self_attn.k_proj"], k["self_attn.v_proj"]], rms(x, T, k.n1));
      dondur(q, NH, T); dondur(kk, NKV, T);
      const [o] = await carp([k["self_attn.o_proj"]], dikkat(q, kk, v, T));
      for (let i = 0; i < x.length; i++) x[i] += o[i];
      const [g, u] = await carp([k["mlp.gate_proj"], k["mlp.up_proj"]], rms(x, T, k.n2));
      for (let i = 0; i < g.length; i++) g[i] = (g[i] / (1 + Math.exp(-g[i]))) * u[i];
      const [d] = await carp([k["mlp.down_proj"]], g);
      for (let i = 0; i < x.length; i++) x[i] += d[i];
    }
    const z = rms(x, T, SON), e = new Float32Array(H);
    for (let t = 0; t < T; t++) for (let j = 0; j < H; j++) e[j] += z[t * H + j] / T;
    let n = 0; for (let j = 0; j < H; j++) n += e[j] * e[j]; n = Math.sqrt(n) || 1;
    for (let j = 0; j < H; j++) e[j] /= n;
    return e;
  }
  kodla.kayip = () => kayip;
  kodla.hazirla = satirlar; // sık kullanılan belirteçleri (yönergeler) önceden çekmek için
  return kodla;
}
