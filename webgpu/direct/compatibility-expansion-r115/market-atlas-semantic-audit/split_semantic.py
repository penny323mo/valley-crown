"""Offline exact source partition; no texture change, model generation or runtime."""
from pathlib import Path
import json,struct,hashlib,copy
import numpy as np
ROOT=Path(__file__).parent
SOURCE=ROOT.parent.parent/'vc-r114-prep/authored-market/assets'
OUT=ROOT/'semantic-assets'
OUT.mkdir(exist_ok=True)
AUDIT=ROOT/'uv-audit.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(AUDIT.read_bytes())== '71e628f18af6b53ea39f8048209b01d126a94144a388cfb5ba313413a306cbae'
rows=json.loads(AUDIT.read_text())
summary={}
for kind,r in rows.items():
 p=SOURCE/r['source_file'];b=p.read_bytes();assert sha(b)==r['sha256']
 n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);off=20+n+8
 assert struct.unpack_from('<I',b,20+n+4)[0]==0x004e4942
 oldbin=b[off:off+struct.unpack_from('<I',b,20+n)[0]]
 pr=j['meshes'][0]['primitives'][0]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']];cols={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];dtype=np.dtype(t)
  data=np.ndarray((a['count'],cols),dtype=dtype,buffer=b,offset=off+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',cols*dtype.itemsize),dtype.itemsize))
  if a.get('normalized'):return data.astype(np.float64)/np.iinfo(dtype).max
  return data.copy()
 faces=acc(pr['indices']).reshape(-1,3)
 uv=acc(pr['attributes']['TEXCOORD_0'])*1024
 def ids_for(*roles):
  return sorted(i for role in roles for c in r['physical_edge_connected_components'][role] for i in c['source_face_indices'])
 if kind=='bakers':
  groups={'retained_bread_basket_sack':ids_for('bread','basket','sack'),'wood_frame_counter':ids_for('wood_strip_a','wood_strip_b'),'striped_awning':ids_for('striped_awning')}
  allowed=['wood_frame_counter','striped_awning']
  assert {k:len(v) for k,v in groups.items()}=={'retained_bread_basket_sack':3608,'wood_frame_counter':234,'striped_awning':704}
 else:
  UV=uv[faces];ab=UV[:,1]-UV[:,0];ac=UV[:,2]-UV[:,0];det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
  rail=[c for c in r['physical_edge_connected_components']['wood_strip_b'] if any(abs(det[i])<.01 for i in c['source_face_indices'])]
  assert len(rail)==1 and rail[0]['triangles']==40
  held=sorted(rail[0]['source_face_indices'])
  groups={'retained_rail_degenerate_original_uv':held,'wood_frame_counter':sorted(set(ids_for('wood_strip_a','wood_strip_b'))-set(held)),'dyed_merchant_fabric':ids_for('cloth')}
  allowed=['wood_frame_counter','dyed_merchant_fabric']
  assert {k:len(v) for k,v in groups.items()}=={'retained_rail_degenerate_original_uv':40,'wood_frame_counter':212,'dyed_merchant_fabric':4332}
 assert sorted(i for vals in groups.values() for i in vals)==list(range(len(faces)))
 original_nodes=copy.deepcopy(j['nodes']);original_scenes=copy.deepcopy(j['scenes']);original_images=copy.deepcopy(j['images']);original_textures=copy.deepcopy(j['textures'])
 original_views=copy.deepcopy(j['bufferViews']);original_accessors=copy.deepcopy(j['accessors']);old_material=copy.deepcopy(j['materials'][pr['material']])
 blob=bytearray(oldbin)
 def add_buffer(data,target):
  blob.extend(b'\0'*(-len(blob)%4));start=len(blob);blob.extend(data)
  idx=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(data),'target':target});return idx
 # Additional UV2 only; same tangent direction and pixel metric as original
 # UV0: positive isotropic scale. 700 atlas pixels per arbitrary native
 # material tile gives ~1 repeat/world-unit on measured broad wood faces.
 uv2=(uv/700.).astype('<f4')
 uv2bytes=uv2.tobytes();uv_view=add_buffer(uv2bytes,34962)
 uv_idx=len(j['accessors']);j['accessors'].append({'bufferView':uv_view,'componentType':5126,'count':len(uv2),'type':'VEC2'})
 prims=[];receipts={}
 for role,ids in groups.items():
  raw=faces[ids].astype('<u2').tobytes();ind_view=add_buffer(raw,34963);ind_idx=len(j['accessors']);j['accessors'].append({'bufferView':ind_view,'componentType':5123,'count':len(ids)*3,'type':'SCALAR'})
  m=copy.deepcopy(old_material);m['name']='R115_'+role;mat_idx=len(j['materials']);j['materials'].append(m)
  prim=copy.deepcopy(pr);prim['indices']=ind_idx;prim['material']=mat_idx
  if role in allowed:prim['attributes']['TEXCOORD_1']=uv_idx
  prims.append(prim)
  receipts[role]={'source_face_count':len(ids),'source_indices_sha256':sha(raw),'original_source_face_ids_sha256':sha(np.array(ids,dtype='<u4').tobytes()),'original_attributes_unchanged':all(prim['attributes'][k]==v for k,v in pr['attributes'].items()),'new_uv2_source_positive_isotropic':role in allowed,'material_source_original_atlas_unmodified':True}
 j['meshes'][0]['primitives']=prims
 assert j['nodes']==original_nodes and j['scenes']==original_scenes and j['images']==original_images and j['textures']==original_textures
 assert j['bufferViews'][:len(original_views)]==original_views and j['accessors'][:len(original_accessors)]==original_accessors and blob[:len(oldbin)]==oldbin
 blob.extend(b'\0'*(-len(blob)%4));j['buffers'][0]['byteLength']=len(blob)
 rawjson=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();rawjson+=b' '*(-len(rawjson)%4)
 out=struct.pack('<5I',0x46546c67,2,20+len(rawjson)+8+len(blob),len(rawjson),0x4e4f534a)+rawjson+struct.pack('<2I',len(blob),0x004e4942)+blob
 o=OUT/p.name.replace('-standard','-semantic-r115');o.write_bytes(out)
 summary[kind]={'source_file':p.name,'source_sha256':sha(b),'output_file':o.name,'output_sha256':sha(out),'output_bytes':len(out),'source_original_binary_prefix_sha256':sha(oldbin),'source_original_binary_prefix_unchanged':True,'source_nodes_scenes_images_textures_accessors_preserved':True,'all_faces_exact_once':True,'source_total_triangles':len(faces),'added_uv2_sha256':sha(uv2bytes),'uv2_formula':'original decoded atlas pixel coordinates / 700, positive isotropic; original UV0 untouched','role_surfaces':receipts,'textures_changed':False}
(ROOT/'semantic-split-receipt.json').write_text(json.dumps({'schema':'vc-r115-market-semantic-geometry-split/1','source_only':True,'no_material_upgrade_applied':True,'audit_sha256':sha(AUDIT.read_bytes()),'models':summary},indent=2)+'\n')
print(json.dumps(summary,indent=2))
