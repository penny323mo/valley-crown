from pathlib import Path
import hashlib,json,struct,sys,math
D=Path(sys.argv[1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_bytes())
q=J(D/'scene-manifest.json');assert q['schema']=='vc-renderer-vertical-slice-v1'
r=J(D/'receipt.json');assert r['arm']=='new' and r['n']==4 and r['seat']==0 and not r['failures']
assert r['captures'][0]['label']=='normal' and H(D/'normal.png')==r['captures'][0]['sha256'] and H(D/'close.png')==r['captures'][1]['sha256']
assert r['facts']['paid']['cost']==[0,70,0] and r['facts']['paid']['pos']=='(64, 10)'
h=q['home'];s=q['stress'];assert h['file']==s['file']=='home.glb' and h['sha256']==s['sha256']==H(D/'home.glb') and h['bytes']==s['bytes']==(D/'home.glb').stat().st_size<=20*1024**2
raw=(D/'home.glb').read_bytes();magic,ver,size=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and ver==2 and size==len(raw)
off=12;chunks={}
while off<len(raw):
 n,typ=struct.unpack_from('<I4s',raw,off);off+=8;assert typ not in chunks and off+n<=len(raw);chunks[typ]=raw[off:off+n];off+=n
assert set(chunks)=={b'JSON',b'BIN\x00'}
doc=json.loads(chunks[b'JSON'].decode());assert all('uri' not in b for b in doc.get('buffers',[])) and all('uri' not in x for x in doc.get('images',[]))
assert doc.get('skins',[])==[] and doc.get('animations',[])==[]
nodes={x['name']:x for x in doc['nodes'] if 'mesh' in x};assert len(nodes)==len([x for x in doc['nodes'] if 'mesh' in x])
wardrobe=q['wardrobe_surfaces'];assert wardrobe
materials=doc['materials'];assert any(m.get('name','').startswith('R165c_wardrobe_') for m in materials)
for mat in materials:
 if mat.get('name','').startswith('R165c_wardrobe_'):
  assert mat.get('alphaMode','OPAQUE')=='OPAQUE' and mat.get('doubleSided') is True
for row in wardrobe.values():
 assert sum(row['family_counts'])>0 and len(row['vertex_alpha_sha256'])==64 and .73<=row['roughness']<=.95 and 0<=row['metallic']<=.39
source={x['name']:x for x in h['source_rows']};assert set(nodes)==set(source) and len(nodes)==h['mesh_count']
def count(node):
 mesh=doc['meshes'][node['mesh']];n=0
 for p in mesh['primitives']:
  assert p.get('mode',4)==4
  if materials[p['material']].get('name','').startswith('R165c_wardrobe_'):
   color=doc['accessors'][p['attributes']['COLOR_0']]
   assert color['type']=='VEC4' and color['count']==doc['accessors'][p['attributes']['POSITION']]['count']
  a=doc['accessors'][p.get('indices',p['attributes']['POSITION'])];assert a['count']%3==0;n+=a['count']//3
 return n
tri={name:count(node) for name,node in nodes.items()};assert all(tri[k]==source[k]['triangles'] for k in source) and sum(tri.values())==h['triangles']
for x in s['extra_instances']:
 assert x['source_node'] in nodes and len(x['offset'])==3 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in x['offset'])
assert sum(tri[x['source_node']] for x in s['extra_instances'])+h['triangles']==s['triangles']<=1500000
assert len(s['extra_instances'])+h['mesh_count']==s['mesh_count']<=1800
assert (s['extra_units'],s['extra_groves'],s['extra_halls'])==(72,12,6)
stats=J(D/'godot-render-stats.json')
for name in ('home','stress'):
 a=stats[name];assert H(D/('godot-'+name+'.png'))==a['sha'] and len(a['cpu_wall_frame_ms'])==len(a['draws'])==len(a['primitives'])==36 and a['gpu_timestamp_ms'] is None and a['gpu_memory_bytes'] is None
 assert min(a['draws'])>0 and min(a['primitives'])>0
print(json.dumps({'actual_shared_glb_sha':h['sha256'],'actual_source_node_count':len(nodes),'same_geometry_triangle_total':h['triangles'],'stress_instances_count':len(s['extra_instances']),'stress_triangle_total':s['triangles'],'source_receipt_sha':H(D/'receipt.json'),'scene_manifest_sha':H(D/'scene-manifest.json'),'actual_original_png_hashes':[H(D/'normal.png'),H(D/'close.png')],'actual_normalized_godot_png_hashes':[H(D/'godot-home.png'),H(D/'godot-stress.png')],'no_external_assets':True,'private_only':True},indent=2))
