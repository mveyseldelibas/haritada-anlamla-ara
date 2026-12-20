"""Ekran kartı olmadan, 2 iş parçacığıyla istek süresi (ücretsiz 2 çekirdekli sunucunun kaba benzetimi)."""
import time,torch,statistics as st
torch.set_num_threads(2)
from sentence_transformers import SentenceTransformer
for tip in (torch.bfloat16,torch.float32):
    m=SentenceTransformer("BILGEM-AI/Bilge-embedding-1B",device="cpu",trust_remote_code=True,model_kwargs={"torch_dtype":tip})
    m.encode("deneme",prompt_name="query"); s=[]
    for q in ["kedim hastalandı","depremde nereye gideceğiz","elektrikli otomobilimi dolduracağım","su içebileceğim yer"]*2:
        t=time.time(); m.encode(q,prompt_name="query"); s.append(time.time()-t)
    print(tip,"ortanca sn",round(st.median(s),2),"en uzun",round(max(s),2)); del m
