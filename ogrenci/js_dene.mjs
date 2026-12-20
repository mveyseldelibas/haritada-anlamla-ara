// JavaScript hesabını Python çıktısıyla karşılaştırır: node ogrenci/js_dene.mjs
import fs from "fs"; import { yukle } from "../web/ogrenci.js";
const j = JSON.parse(fs.readFileSync("web/ogrenci/model.json", "utf8")), b = fs.readFileSync("web/ogrenci/model.bin");
const kodla = yukle(j, b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
for (const r of JSON.parse(fs.readFileSync("ogrenci/model/ornek.json", "utf8"))) {
  const t0 = performance.now(), v = kodla(r.ids), ms = performance.now() - t0;
  const fark = Math.max(...r.v.map((x, i) => Math.abs(x - v[i])));
  console.log(r.metin, "belirteç", r.ids.length, "en büyük fark", fark.toExponential(2), "süre", ms.toFixed(0), "ms");
}
