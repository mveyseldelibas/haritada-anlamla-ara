"""Bilge-embedding-1B ağırlıklarını tarayıcı (WebGPU) için 8 bite çevirir. Bilge ile geliştirilmiştir (https://bilge.gov.tr/license).
Matrisler: satır başına simetrik 8 bit, ölçek float32. Normlar float32. Sözcük tablosu ayrı dosya: tarayıcı yalnız gereken satırları HTTP Range ile okur.
Kullanım: python disari.py <Bilge-embedding-1B klasörü> [çıktı]. Çıktı: {kN.bin, gomme.bin, gomme_olcek.bin, genel.bin, bilge.json, tokenizer.json, tokenizer_config.json}"""
import os,sys,json,shutil,numpy as np,torch
from safetensors import safe_open
from transformers import LlamaConfig
from transformers.modeling_rope_utils import ROPE_INIT_FUNCTIONS
S=sys.argv[1]   # Bilge-embedding-1B klasörü (snapshot)
C=sys.argv[2] if len(sys.argv)>2 else "bilge8"; os.makedirs(C,exist_ok=True)
f=safe_open(os.path.join(S,"model.safetensors"),"pt"); al=lambda k:f.get_tensor(k).float()
def q8(W):
    s=W.abs().amax(1,keepdim=True).clamp(min=1e-8)/127; return (W/s).round().clamp(-127,127).to(torch.int8).numpy(), s.squeeze(1).numpy().astype("float32")
cfg=LlamaConfig.from_pretrained(S); inv,olc=ROPE_INIT_FUNCTIONS[cfg.rope_scaling["rope_type"]](cfg,"cpu")
MAT=["self_attn.q_proj","self_attn.k_proj","self_attn.v_proj","self_attn.o_proj","mlp.gate_proj","mlp.up_proj","mlp.down_proj"]
J={"katman":cfg.num_hidden_layers,"gizli":cfg.hidden_size,"bas":cfg.num_attention_heads,"kv_bas":cfg.num_key_value_heads,"bas_boy":cfg.head_dim,"ara":cfg.intermediate_size,
   "eps":cfg.rms_norm_eps,"sozluk":cfg.vocab_size,"rope_olcek":float(olc),"havuz":"ortalama (yönerge dahil)",
   "onek":json.load(open(os.path.join(S,"config_sentence_transformers.json"),encoding="utf-8"))["prompts"],"katmanlar":[]}
for L in range(cfg.num_hidden_layers):
    p="layers.%d."%L; d={}; o=0
    with open(os.path.join(C,"k%02d.bin"%L),"wb") as w:
        for m in MAT:
            q,s=q8(al(p+m+".weight")); d[m]={"sekil":list(q.shape),"o":o,"so":o+q.nbytes}; w.write(q.tobytes()); w.write(s.tobytes()); o+=q.nbytes+s.nbytes
        for n in ("input_layernorm","post_attention_layernorm"):
            v=al(p+n+".weight").numpy().astype("float32"); d[n]={"o":o}; w.write(v.tobytes()); o+=v.nbytes
    d["boy"]=o; J["katmanlar"].append(d); print("katman",L,round(o/1e6,1),"MB",flush=True)
GD=os.environ.get("GOMME_DIZIN",C); os.makedirs(GD,exist_ok=True); sl=f.get_slice("embed_tokens.weight"); n=sl.get_shape()[0]; SS=[]
with open(os.path.join(GD,"gomme.bin"),"wb") as w:   # 144000 satır, parça parça (bellek)
    for a in range(0,n,8192):
        q,s=q8(sl[a:a+8192].float()); w.write(q.tobytes()); SS.append(s)
np.concatenate(SS).tofile(os.path.join(C,"gomme_olcek.bin"))
with open(os.path.join(C,"genel.bin"),"wb") as w: w.write(al("norm.weight").numpy().astype("float32").tobytes()); w.write(inv.numpy().astype("float32").tobytes())
json.dump(J,open(os.path.join(C,"bilge.json"),"w",encoding="utf-8"),ensure_ascii=False)
for n in ("tokenizer.json","tokenizer_config.json","special_tokens_map.json","LICENSE","NOTICE"): shutil.copy(os.path.join(S,n),C)
print("BITTI", round(sum(os.path.getsize(os.path.join(C,x)) for x in os.listdir(C))/1e6),"MB")
