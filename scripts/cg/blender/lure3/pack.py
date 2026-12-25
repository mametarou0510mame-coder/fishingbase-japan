# fd/*.json（three.js から取り出した形）→ fishdata/<id>.npz と画像
import json,numpy as np,shutil,os
from PIL import Image
os.makedirs("fishdata",exist_ok=True); K="/home/user/fishingbase-japan/scripts/cg/vendor/fishkit/fish/"
for i,src in(("buri","buri"),("hiramasa","hiramasa"),("seabass","suzuki")):
    r=json.load(open(f"fd/{i}.json")); u=r["uni"]; A=r["out"][0]["A"]; g=lambda k:np.array(A[k]["d"],np.float32).reshape(-1,A[k]["n"])
    idx=[np.array(r["out"][k]["index"]).reshape(-1,3) for k in(0,2)]
    np.savez_compressed(f"fishdata/{i}.npz",P=g("position"),N=g("normal"),uv=g("uv"),fin=g("_fin"),piv=g("_piv"),jaw=g("jaw"),I=idx[0],I2=idx[1],sc=r["out"][0]["mw"][2],snout=u["uSnout"],len=u["uLen"],lam=u["uLam"],samp=u["uSwimAmp"],env=u["uEnv"],ms=u["uMouthShape"],me=u["uMouthEdge"],mu=u["uMouthUpper"],mu2=u["uMouthUpper2"],poly=u["uMouthUpperPoly"],lip=u["uMouthLip"],close=u["uMouthClose"],hm=u["uHeadMap"],hb=u["uHeadBox"],eye=u["uEye"],bulge=u["uEyeBulge"],g2=u["uGillShape2"])
    Image.open(f"fd/{i}_0_0_map.png").convert("RGBA").save(f"fishdata/{i}.png")
    for t in("head","cover"): Image.open(K+f"{src}_{t}.webp").convert("RGBA").save(f"fishdata/{i}_{t}.png")
    print(i,Image.open(f"fishdata/{i}_head.png").size,idx[0].shape,idx[1].shape,np.unique(g("_fin")[idx[1].ravel(),0]))
