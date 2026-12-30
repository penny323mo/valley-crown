#!/usr/bin/env python3
"""Derive six foliage swatches deterministically from exact existing CC0 meadow photo."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys
p=Path(sys.argv[1])/"assets/terrain-pbr/meadow_photo.jpg";raw=p.read_bytes()
sha=hashlib.sha256(raw).hexdigest();assert sha=="2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2"
im=Image.open(p).convert("RGB");assert im.size==(512,512)
# Fixed luminance integer ranking, RGB tie-break; median channels by integer quantile group.
px=sorted(im.getdata(),key=lambda v:(23*v[0]+68*v[1]+9*v[2],*v))
bins=(0,10,30,50,70,90,100);rows=[]
for a,b in zip(bins,bins[1:]):
    data=px[len(px)*a//100:len(px)*b//100]
    rgb=[sorted(v[c] for v in data)[len(data)//2] for c in range(3)]
    rows.append(rgb)
print(json.dumps({"source":"assets/terrain-pbr/meadow_photo.jpg","sha256":sha,
  "credits":"Charlotte Baglioni / Poly Haven leafy_grass / CC0-1.0",
  "sample_rule":"integer luminance sorted 0–10,10–30,30–50,50–70,70–90,90–100 percentile bins; per-bin median RGB; artist grade in geometry",
  "rgb":rows},indent=2,ensure_ascii=False))
