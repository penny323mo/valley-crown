"""Bounded official Poly Haven 2K architecture maps, never generated/upscaled."""
import json,hashlib,urllib.request,io
from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).parent; OUT=ROOT/'official-2k'; OUT.mkdir(exist_ok=True)
SLUGS={'timber':'medieval_wood','roof':'roof_slates_02'}
FIELDS={'diff':'diff','normal':'nor_gl','arm':'arm'}
LIMIT=9_000_000
def get(row):
 band,slug,role,field=row
 filename=f'{slug}_{field}_2k.jpg'
 url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{slug}/{filename}'
 with urllib.request.urlopen(url,timeout=35) as r:
  assert r.status==200 and r.geturl()==url and r.headers.get_content_type()=='image/jpeg'
  b=r.read(LIMIT+1)
  assert 0<len(b)<=LIMIT and (not r.headers.get('Content-Length') or len(b)==int(r.headers['Content-Length']))
 im=Image.open(io.BytesIO(b)); im.load()
 assert im.size==(2048,2048) and im.format=='JPEG' and im.mode=='RGB'
 p=OUT/filename
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 return dict(band=band,role=role,source_asset=slug,source_url=url,asset_page=f'https://polyhaven.com/a/{slug}',license='CC0 1.0',license_url='https://polyhaven.com/license',file=f'architecture-r66/{filename}',dimensions=list(im.size),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),derived=False)
with ThreadPoolExecutor(max_workers=3) as pool:
 rows=list(pool.map(get,[(band,slug,role,field) for band,slug in SLUGS.items() for role,field in FIELDS.items()]))
manifest={'scope':'Official direct original 2K JPEGs; no generated or upscaled imagery; stage/source only until actual runtime binds and screenshot is captured','assets':rows,'total_bytes':sum(x['bytes'] for x in rows)}
(ROOT/'official-source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
