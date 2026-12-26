# Source-only prototype manifest from exact observed current own paid stage arrays.
# Usage: python generator.py EXACT_WAREHOUSE_ARTIFACT_ZIP EXISTING_FOUR_TYPE_MANIFEST OUTPUT_JSON
from pathlib import Path
import sys,json,zipfile,io,hashlib,base64,struct
Z,P,O=map(Path,sys.argv[1:]);assert not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda j:(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
b=Z.read_bytes();assert len(b)==228258 and H(b)=='6d16c40cd28d59242dd60eb33bac89e3c9c50569a10b3393f0320621fba8b539'
z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
r=z.read('native/receipt.json');rh=H(r);assert rh=='0dc7565f88f573ae427608cb7825590131da13ab416238e780e3d3b59a81c300'
j=json.loads(r);assert len(j['stage_rows'])==6 and j['checks']==95 and j['actual_storage_unchanged'] and j['failures']==[]
rows=[]
for v in j['stage_rows']:
 if v['done'] or v['role']!='own':continue
 raw=z.read('native/'+v['file']);assert H(raw)==v['sha256'];x=json.loads(raw)
 assert x['actual_full_current'] and x['site_wire']['footprint']==x['actual_occupied_cells'] and x['actual_mesh_class']=='null' and x['actual_native_construction_child']
 cell=x['site_wire']['cell'];mask=sorted([[a-cell[0],b-cell[1]]for a,b in x['actual_occupied_cells']]);layers=[];words=[]
 for n in x['actual_visible_geometry_nodes']:
  assert n['mesh_class']=='ArrayMesh' and n['shadow_casting_setting']==0 and n['actual_geometry_complete'] and n['render_visible_mesh'] and len(n['surfaces'])==1 and n['global_transform']['basis']==[[1,0,0],[0,1,0],[0,0,1]]
  surf=n['surfaces'][0];name=n['name'];m=surf['material'];assert name in ['WeatheredOccupiedEarth','StakesAndCarpentry','DressedStoneStock']
  if name=='WeatheredOccupiedEarth':
   mat={'family':'soil','source_texture':m['shader_parameters']['earth_albedo']['path'],'shader_sha256':m['shader_code_sha256'],'halted':False};assert m['shader_parameters']['halted']==False
  else:mat={'family':'boards' if name=='StakesAndCarpentry' else 'ashlar','source_texture':m['albedo_texture']['path'],'srgb':m['albedo_color'],'roughness':m['roughness'],'metallic_specular':m['metallic_specular']}
  slots=[]
  for t in surf['array_slots']:
   q=base64.b64decode(t['variant_base64']);k=t['slot'];tag,count=struct.unpack_from('<II',q);arity={0:3,1:3,2:1,4:2,12:1}[k]
   assert tag=={0:36,1:36,2:32,4:35,12:30}[k] and len(q)==8+count*arity*4
   s=q[8:];slots.append({'slot':k,'arity':arity,'count':count,'encoding':'u32le' if k==12 else 'f32le','bytes':len(s),'sha256':H(s),'b64':base64.b64encode(s).decode()});words.append(name+':'+str(k)+':'+H(s))
  layers.append({'name':name,'triangles':n['triangles'],'shadow':False,'material':mat,'slots':slots})
 v2={'kind':x['kind'],'mask_offsets':mask,'source_stage_row_sha256':v['sha256'],'source_geometry_sha256':H('|'.join(words).encode()),'source_triangles':sum(l['triangles']for l in layers),'layers':layers}
 rows.append(v2)
assert [q['kind'] for q in rows]==['storehouse'] and rows[0]['source_triangles']==460 and len(rows[0]['mask_offsets'])==25 and rows[0]['source_stage_row_sha256']=='dac90779711adcc6e472699d9f468333d33edfee63eb02b17394844103fd0d4a'
p=P.read_bytes();assert len(p)==289904 and H(p)=='f945d67e110f8c48f75471abf80b7d5529cdaa3ed5a52c8da875281851226634'
manifest=json.loads(p)
assert [q['kind'] for q in manifest['rows']]==['housing','barracks','stable','market']
manifest['warehouse_artifact_id']=17924919097
manifest['warehouse_artifact_sha256']=H(b)
manifest['warehouse_receipt_sha256']=rh
manifest['rows']+=rows
raw=dump(manifest)
print(len(raw),H(raw),rows[0]['source_geometry_sha256'])
assert len(raw)==368205 and H(raw)=='2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80' and rows[0]['source_geometry_sha256']=='b334225df077064cc11008b9b079331a3e82af3d954b589dbf6710e2549c430e'
O.write_bytes(raw)
