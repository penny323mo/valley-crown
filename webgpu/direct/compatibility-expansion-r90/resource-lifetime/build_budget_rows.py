from pathlib import Path
import json,hashlib,struct
D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-private-stage')
I=json.loads((D/'actual-resource-inventory.json').read_text())
rows={}
for a in I['rows']:
 p=a['path']
 if not p.startswith('assets/'):continue
 pics=[x for x in I['images'] if x['owner']==p]
 row={'path':p.removeprefix('assets/'),'sha256':a['sha256'],'bytes':a['bytes'],'image_slots':len(pics),'decoded_rgba8_bytes':sum(x['rgba8_bytes'] for x in pics),'estimated_mip_bytes':sum(x['rgba8_mips_estimate'] for x in pics),'declared_glb_buffer_bytes':0}
 if a.get('glb'):
  # GLB accessor data estimate uses decoded typed accessor element counts,
  # including animation channels; no actual runtime allocation claim.
  data=(S/p).read_bytes();n,magic=struct.unpack_from('<I4s',data,12);assert magic==b'JSON'
  g=json.loads(data[20:20+n]);component={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4};arity={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT2':4,'MAT3':9,'MAT4':16}
  row['declared_glb_buffer_bytes']=max(a['glb']['buffer_views_declared_bytes'],sum(int(x['count'])*component[x['componentType']]*arity[x['type']] for x in g.get('accessors',[])))
 rows[row['path']]=row
# Add alternative exact existing balanced 1K normal/ARM rows, not fetched by
# R87 full, so explicitly separate source inventory from HTTP evidence.
pins=json.loads((S/'runtime/hd-runtime-pins-r54.mjs').read_text().split('Object.freeze(',1)[1].rsplit(');',1)[0])
for k,v in pins.items():
 for a in v:
  path=a['file'];p=S/'assets'/path
  assert p.stat().st_size==a['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==a['sha256']
  if path not in rows:
   size=a['width']*a['height']*4
   rows[path]={'path':path,'sha256':a['sha256'],'bytes':a['bytes'],'image_slots':1,'decoded_rgba8_bytes':size,'estimated_mip_bytes':round(size*4/3),'declared_glb_buffer_bytes':0,'not_transferred_in_R87_full':True}
obj={'schema':'vc-r90-optional-source-byte-budget-rows/1','source_stage_sha256':I['actual_stage_sha256'],'source_browser_sha256':I['actual_browser_receipt_sha256'],'records':rows,'hd_mode_files':{mode:[r['file'] for k in ('ground','wall') for r in pins[k+':'+tier]] for mode,tier in [('full-2k','full'),('mobile-balanced-2k-diffuse','balanced')]},'scope':'Exact original byte pins, declared/metadata-based estimates, not actual GPU allocation; new unknown paths fail closed until new exact audited budget rows'}
(D/'budget-rows.json').write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
for mode,files in obj['hd_mode_files'].items():
 x=[rows[k] for k in files];print(mode,sum(a['bytes'] for a in x),sum(a['decoded_rgba8_bytes'] for a in x),sum(a['estimated_mip_bytes'] for a in x))
