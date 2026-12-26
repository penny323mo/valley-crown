#!/usr/bin/env python3
"""Private strict actual GLB/manifest proof. Does not launch renderer or convert art."""
import hashlib,json,math,struct,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]);m=json.loads((p/'scene.json').read_text());r=json.loads((p/'receipt.json').read_text());assert (p/'actual.exit').read_text().strip()=='0' and not r['failures']; assert m['schema']=='vc-actual-world-visible-frame-v1'; assert m['requires_current_fog_port'] and m['unsupported_shader_materials_are_not_visual_admission'];assert m['tick']==10 and m['viewport']==[844,390] and m['camera']['size']==29.0;assert r['captures'][1]['label']=='world';assert r['captures'][1]['session_sha']==m['actual_model_sha'] and r['captures'][1]['current_sight']==m['current_sight_sha'] and r['captures'][1]['actor_visual_sha']==m['actor_visual_sha']
H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert H(p/'scene.json')==r['facts']['actual_world_export']['scene_manifest_sha256']
for x in r['captures']:assert H(p/(x['label']+'.png'))==x['sha256']
raw=(p/m['scene_file']).read_bytes();assert len(raw)==m['scene_bytes']<=40*1024*1024 and hashlib.sha256(raw).hexdigest()==m['scene_sha256']==r['facts']['actual_world_export']['scene_glb_sha256'];assert raw[:4]==b'glTF' and struct.unpack_from('<II',raw,4)==(2,len(raw));off=12;chunks={}
while off<len(raw):
 size,kind=struct.unpack_from('<II',raw,off);off+=8;assert off+size<=len(raw) and kind not in chunks;chunks[kind]=raw[off:off+size];off+=size
assert off==len(raw);g=json.loads(chunks[0x4e4f534a]);assert g['asset']['version']=='2.0'
assert not g.get('skins'), 'static export unexpectedly contains unresolved skin'
assert len(g.get('cameras',[]))>0 and len(g.get('extensions',{}).get('KHR_lights_punctual',{}).get('lights',[]))>0
nodes=g['nodes'];by_name={n.get('name'):n for n in nodes};expected={x['name']:x for x in m['nodes']};assert len(expected)==len(m['nodes']) and set(expected)<=set(by_name)
# glTF matrix column-major, or local TRS; source node proxies are direct children of identity root.
def mat(n):
 if 'matrix' in n:return np.array(n['matrix'],dtype=float)
 x,y,z,w=n.get('rotation',[0,0,0,1]);sx,sy,sz=n.get('scale',[1,1,1]);tx,ty,tz=n.get('translation',[0,0,0]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag([sx,sy,sz]);M=np.eye(4);M[:3,:3]=R;M[:3,3]=[tx,ty,tz];return M.flatten(order='F')
mat_byid={x['id']:x for x in m['materials']};assert all(bool(x['requires_shader'])==bool(x.get('shader_source')) for x in m['materials']);mats=g.get('materials',[]);mesh_count=0;tris_total=0;shader_nodes=0;actor_baked=0;max_matrix_error=0.;max_bounds_error=0.;vert_source=0;vert_glb=0;standard_surfaces=0
for name,x in expected.items():
 n=by_name[name];assert 'mesh' in n;mesh_count+=1;err=float(np.max(np.abs(mat(n)-np.array(x['matrix']))));max_matrix_error=max(max_matrix_error,err);assert err<=2e-4,(name,'transform',err)
 ps=g['meshes'][n['mesh']]['primitives'];assert len(ps)==len(x['surface_geometry'])==len(x['material_ids']),(name,'surface count')
 actor_baked+=bool(x['baked_actual_skeleton_pose']);shader_nodes+=bool(x['requires_shader_ids'])
 assert x['requires_shader_ids']==[i for i in x['material_ids'] if i!='null' and mat_byid[i]['requires_shader']],(name,'shader metadata')
 for prim,src,mid in zip(ps,x['surface_geometry'],x['material_ids']):
  assert prim.get('mode',4)==4 and 'POSITION' in prim['attributes'];pos=g['accessors'][prim['attributes']['POSITION']];verts=int(pos['count']);count=g['accessors'][prim['indices']]['count'] if 'indices' in prim else verts;assert count%3==0 and count//3==src['triangles'],(name,'triangle count',count,src['triangles']);tris_total+=count//3;vert_source+=src['vertices'];vert_glb+=verts
  delta=max(float(np.max(np.abs(np.array(pos['min'])-src['position_min']))),float(np.max(np.abs(np.array(pos['max'])-src['position_max']))));max_bounds_error=max(max_bounds_error,delta);assert delta<=2e-4,(name,'actual source geometry bounds',delta)
  for flag,semantic in [('has_normals','NORMAL'),('has_uv','TEXCOORD_0'),('has_colors','COLOR_0')]:
   if src[flag]:assert semantic in prim['attributes'],(name,'lost attribute',semantic)
  assert 'JOINTS_0' not in prim['attributes'] and 'WEIGHTS_0' not in prim['attributes'],(name,'unresolved skin attributes')
  if mid!='null':
   assert 'material' in prim,(name,'material missing');gm=mats[prim['material']];source=mat_byid[mid]
   if source['requires_shader']:assert 'VC_SHADER_UNPORTED_' in gm.get('name','') and mid in gm['name'],(name,'unported shader marker missing',gm.get('name'))
   else:
    standard_surfaces+=1
    props=source.get('pbr_actual',{});pbr=gm.get('pbrMetallicRoughness',{})
    for key in ('albedo_texture','normal_texture'):
        assert props.get(key) is None or isinstance(props.get(key),dict),(name,'invalid serialized material texture',key)
    if isinstance(props.get('albedo_texture'),dict):assert 'baseColorTexture' in pbr,(name,'dropped albedo texture')
    if props.get('normal_enabled') and isinstance(props.get('normal_texture'),dict):assert 'normalTexture' in gm,(name,'dropped normal texture')
assert mesh_count==len(expected) and tris_total==sum(x['triangles'] for x in expected.values()) and actor_baked==m['counts']['baked_actor_meshes'] and actor_baked>0 and standard_surfaces>0 and shader_nodes>0
wood=m['counts']['actual_current_woodland_rows'];ids=m['counts']['actual_current_woodland_stock_ids'];assert len(ids)>=2 and len(ids)==len(set(ids))==len(wood)
assert set(ids)=={x['stock']['id'] for x in wood}
for row in wood:
 own=row['stock'];assert own['fully_current'] is True and own['remaining']>0 and own['kind']==1
 nodes=[x for x in expected.values() if x.get('actual_current_stock',{}).get('id')==own['id']]
 assert nodes and all(x['role']=='woodland' and x['actual_current_stock']==own for x in nodes)
 assert row['mesh_count']==len(nodes) and row['triangles']==sum(x['triangles'] for x in nodes)>0
assert m['shader_texture_bytes']<=6*1024*1024
required={'3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978','bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc','2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4'}
assert {r['shader_sha256'] for r in m['materials'] if r['requires_shader']}==required
assert [r['shader_sha256'] for r in m['materials'] if r['requires_shader'] and (r.get('shader_parameters_actual') or {}).get('water') is True]==['bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc']
assert not m.get('metadata_derivation'), 'must audit actual direct corrected metadata, not earlier held overlay'

for tex in m['shader_textures']:
 f=p/tex['file'];assert f.stat().st_size==tex['bytes'] and H(f)==tex['sha256']
for source in m['materials']:
 if source['requires_shader']:assert H(p/source['shader_source'])==source['shader_sha256']
print(json.dumps({'status':'ACTUAL_GEOMETRY_PBR_EXPORT_PASS_PRIVATE_ONLY','source_manifest_sha256':H(p/'scene.json'),'actual_glb_sha256':H(p/'scene.glb'),'actual_export_nodes':mesh_count,'source_triangles_exact':tris_total,'source_vertices':vert_source,'glb_vertices':vert_glb,'max_transform_error':max_matrix_error,'max_local_position_bounds_error':max_bounds_error,'actual_baked_actor_meshes':actor_baked,'standard_material_surfaces':standard_surfaces,'shader_unported_nodes':shader_nodes,'shader_texture_files':len(m['shader_textures']),'actual_current_woodland_stock_ids':ids,'actual_current_woodland_rows':wood,'requires_current_fog_and_shader_port_before_admission':True,'actual_webgpu_rendered':False},indent=2))
