import hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image
base=Path(__file__).resolve().parent
dst=Path(sys.argv[1]) if len(sys.argv)>1 and not sys.argv[1].startswith("--") else base/"payload"
src=json.loads((base/"landscape_sources.json").read_text())
if "--with-rocks" not in sys.argv:src={k:v for k,v in src.items() if k.startswith("pine") or k=="forest.jpg"}
def fetch(pair):
 name, entry=pair
 target=dst/name; target.parent.mkdir(parents=True,exist_ok=True)
 data=target.read_bytes() if target.exists() else b''
 if len(data)!=entry['size'] or hashlib.md5(data).hexdigest()!=entry['md5']:
  with urlopen(Request(entry['url'],headers={'User-Agent':'Valley-Crown-Asset-Build/1.0'}),timeout=15) as f:
   data=f.read(entry['size']+1)
 if len(data)!=entry['size'] or hashlib.md5(data).hexdigest()!=entry['md5']:raise ValueError("Unexpected source bytes for "+name)
 target.write_bytes(data)
with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(fetch,src.items()))
with Image.open(dst/"pine_rgb.jpg") as rgb, Image.open(dst/"pine_alpha.jpg") as alpha:
 rgba=rgb.convert("RGBA");rgba.putalpha(alpha.convert("L"))
 rgba=rgba.crop((25,31,234,458));rgba.thumbnail((256,512),Image.Resampling.LANCZOS);rgba.save(dst/"pine_atlas.png",optimize=True)
(dst/"pine_rgb.jpg").unlink();(dst/"pine_alpha.jpg").unlink()
for n in ("pine_bark.jpg", "forest.jpg"):
 t=dst/n
 with Image.open(t) as im:
  im.thumbnail((512,512),Image.Resampling.LANCZOS);im.save(t,quality=87,optimize=True)
for t in (dst/"textures").glob("*.jpg"):
 with Image.open(t) as im:
  im.thumbnail((512,512),Image.Resampling.LANCZOS);im.save(t,quality=87,optimize=True)
print("Verified",len(src),"official pinned asset files")
