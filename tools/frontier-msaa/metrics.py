"""Matched raster A/B and frame scheduling, not GPU timestamps."""
import json
import math
from pathlib import Path
import statistics as st
import sys
from PIL import Image
folder=Path(sys.argv[1])
meta=json.loads((folder/"timings.json").read_text())
assert not meta.get("headless"), "Headless is not raster or performance evidence"
assert set(meta["rounds"])=={"off1","aa1","aa2","off2"}
def pct(a,p):
    a=sorted(a)
    return round(a[math.ceil(len(a)*p)-1],3)
for key,rec in meta["rounds"].items():
    v=rec["ms"]
    assert len(v)==84 and min(v)>0 and max(v)<10000
    assert rec["requested_mode"]==(1 if key.startswith("aa") else 0)
    print(key,"p50/p95/ms",round(st.median(v),3),pct(v,.95),"long >33.3",sum(x>33.3 for x in v))
on=meta["rounds"]["aa1"]["ms"]+meta["rounds"]["aa2"]["ms"]
off=meta["rounds"]["off1"]["ms"]+meta["rounds"]["off2"]["ms"]
print("OFF -> requested 2x medians:",round(st.median(off),3),"->",round(st.median(on),3))
print("OFF -> requested 2x p95:",pct(off,.95),"->",pct(on,.95))
print("adapter:",meta.get("adapter"),"api:",meta.get("api"))
if "web" in meta:
    values=meta["web"]["samples"]
    print("actual WebGL attachments",sorted(set((s["requested"],s["actual"]) for s in values)))
    print("Browser pacing/SwiftShader is not phone/GPU evidence.")
    assert any(s["actual"]>=2 and s["requested"]==2 for s in values)
def luma(im,x,y):
    r,g,b=im.getpixel((x,y))
    return .2126*r+.7152*g+.0722*b
files=[Image.open(folder/f"{k}.png").convert("RGB") for k in ("off1","off2","aa1","aa2")]
assert all(q.size==(844,390) for q in files)
for name,bounds in {"lookout-roof":(217,122,257,150),
                    "market-south-eave":(278,109,358,154),
                    "guard-hall-roof":(328,190,423,227)}.items():
    x0,y0,x1,y1=bounds
    changes=[]
    edges=[]
    for y in range(y0,y1):
        for x in range(x0,x1):
            aa,ab,ba,bb=[luma(s,x,y) for s in files]
            q0=(aa+ab)*0.5
            q1=(ba+bb)*0.5
            drift=max(abs(aa-ab),abs(ba-bb))
            changes.append((abs(q1-q0),drift))
            g0=max(abs(aa-luma(files[0],x+1,y)),abs(aa-luma(files[0],x,y+1)))
            if g0>=18:edges.append((abs(q1-q0),drift))
    print(name,"high-gradient reference pixels",len(edges),"changed >4 Y and at least 2 above repeat drift",
          sum(d>4 and d>r+2 for d,r in edges),
          "all pixels repeat-drift median",round(st.median(r for d,r in changes),3))
print("Pixel difference alone is not quality. Inspect original PNGs. Stationary fixture excludes shimmer in motion.")
