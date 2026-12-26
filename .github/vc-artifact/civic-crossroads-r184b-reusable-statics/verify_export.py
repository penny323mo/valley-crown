#!/usr/bin/env python3
"""Independent actual static candidate asset validation; no release admission."""
import struct,pathlib,json,hashlib,sys,collections
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=pathlib.Path(sys.argv[1]);prior=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
a=read(base/'receipt.json');old=read(prior)
assert not a['failures'] and a['seats']==4 and a['lineage']==3 and a['arm']=='native'
assert old['schema']=='vc-r184-exact-prior-native-fingerprints/1' and old['prior_receipt_sha256']=='812756b0e2c502d9c4a20691c0a1c364994ffc2b35b8bb8a3d1c4c0df05da1d3'
for k in ('raw_menu','marks','tape','extra','own_worker_trace'):
 h=hashlib.sha256(json.dumps(a[k],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
 assert h==old['fields'][k],f'hosted exact prior authority mismatch {k}'
m=read(base/'assets/static-candidate.json');assert m['schema']=='vc-r184-static-source-candidate/1' and not m['public_admission']
assert sum(x['bytes'] for x in m['rows'])==m['total_bytes']<=40*1024*1024
rows=[];seen=set()
for r in m['rows']:
 assert not r['actual_reusable_audit'] and not r['world_geometry'] and r['source_license_pins']
 assert r['key'] not in seen;seen.add(r['key'])
 p=base/'assets'/r['file'];raw=p.read_bytes()
 assert len(raw)==r['bytes'] and sha(p)==r['sha256']
 magic,ver,total=struct.unpack_from('<4sII',raw)
 assert magic==b'glTF' and ver==2 and total==len(raw)
 offset=12;chunks={}
 while offset<len(raw):
  n,typ=struct.unpack_from('<I4s',raw,offset);offset+=8;assert offset+n<=len(raw) and typ not in chunks;chunks[typ]=raw[offset:offset+n];offset+=n
 gltf=json.loads(chunks[b'JSON'])
 assert not gltf.get('skins') and not gltf.get('animations') and not gltf.get('cameras')
 assert len(gltf.get('meshes',[]))>0 and gltf.get('nodes') and gltf.get('scenes')
 assert not any('uri' in b for b in gltf.get('buffers',[]))
 assert not any('uri' in i for i in gltf.get('images',[]))
 tri=0
 for mesh in gltf['meshes']:
  for prim in mesh['primitives']:
   assert prim.get('mode',4)==4
   n=gltf['accessors'][prim['indices']]['count'] if 'indices' in prim else gltf['accessors'][prim['attributes']['POSITION']]['count']
   assert n%3==0 and n>0;tri+=n//3
   ac=gltf['accessors'][prim['attributes']['POSITION']];assert 'min' in ac and 'max' in ac
 assert tri==r['triangles'],(r['key'],tri,r['triangles'])
 # Candidate remains not admitted: credit linkage/material and actual browser
 # visual fidelity need explicit independent per-asset review after export.
 rows.append({'key':r['key'],'sha256':r['sha256'],'bytes':r['bytes'],'triangles':tri,'actual_local_static_glb_geometry_parsed':True,'requires_material_port':r['requires_material_port'],'actual_reusable_audit':False})
j={'schema':'vc-r184-independent-static-source-audit/1','exact_genuine_prior_authority_unchanged':True,'current_source_candidate':sha(base/'assets/static-candidate.json'),'prior_receipt':old['prior_receipt_sha256'],'prior_fingerprint_file':sha(prior),'current_receipt':sha(base/'receipt.json'),'actual_rows':rows,'holds':m['holds'],'actual_catalog_admission':False,'public':False}
out.write_text(json.dumps(j,indent=2)+'\n')
print(json.dumps({'candidate_rows':len(rows),'holds':len(m['holds']),'actual_catalog_admission':False}))
