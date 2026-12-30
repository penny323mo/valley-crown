"""Fetch a fixed, allowlisted set of official CC0 original JPEGs, not inferred or generated mipmaps. Bounded reads and exact dimensions. No retry."""
from pathlib import Path
import urllib.request, hashlib, json, io, sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
OUT=Path(__file__).parent/'official-2k'; OUT.mkdir(exist_ok=True)
items=[('fort_wall_diff','Models','modular_fort_01','modular_fort_01_wall_diff_2k.jpg','Rico Cilliers'),('fort_wall_normal','Models','modular_fort_01','modular_fort_01_wall_nor_gl_2k.jpg','Rico Cilliers'),('fort_wall_arm','Models','modular_fort_01','modular_fort_01_wall_arm_2k.jpg','Rico Cilliers'),('meadow_diff','Textures','leafy_grass','leafy_grass_diff_2k.jpg','Charlotte Baglioni'),('meadow_normal','Textures','leafy_grass','leafy_grass_nor_gl_2k.jpg','Charlotte Baglioni'),('earth_diff','Textures','grass_path_2','grass_path_2_diff_2k.jpg','Rob Tuytel'),('earth_normal','Textures','grass_path_2','grass_path_2_nor_gl_2k.jpg','Rob Tuytel')]
limit=12_000_000
assert len(items)*limit<=84_000_000

def get(row):
 kind,typ,slug,name,author=row; url=f'https://dl.polyhaven.org/file/ph-assets/{typ}/jpg/2k/{slug}/{name}'
 with urllib.request.urlopen(url,timeout=30) as r:
  assert r.status==200 and r.geturl()==url and r.headers.get_content_type()=='image/jpeg'
  if r.headers.get('Content-Length'):assert int(r.headers['Content-Length'])<=limit
  b=r.read(limit+1);assert 0<len(b)<=limit
  if r.headers.get('Content-Length'):assert len(b)==int(r.headers['Content-Length'])
 im=Image.open(io.BytesIO(b));im.load();assert im.format=='JPEG' and im.size==(2048,2048) and im.mode=='RGB'
 p=OUT/name
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 return {'role':kind,'source_asset':slug,'creator':author,'official_asset':f'https://polyhaven.com/a/{slug}','license':'CC0 1.0','license_url':'https://polyhaven.com/license','original_url':url,'local_file':str(p.relative_to(OUT.parent)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'dimensions':list(im.size),'mode':im.mode,'derived':False}
with ThreadPoolExecutor(max_workers=3) as pool:
 result=list(pool.map(get,items))
assert sum(i['bytes'] for i in result)<80_000_000
(OUT.parent/'official-source-manifest.json').write_text(json.dumps({'scope':'Official original 2K JPEGs direct HTTPS; real bytes, no generated/upscaled image; no runtime rendering','assets':result,'total_bytes':sum(i['bytes'] for i in result)},indent=2)+'\n')
print(json.dumps(result,indent=2))
