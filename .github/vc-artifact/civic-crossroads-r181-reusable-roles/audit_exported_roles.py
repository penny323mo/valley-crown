import json,hashlib,struct,sys
from pathlib import Path
assert len(sys.argv)==2
D=Path(sys.argv[1]);r=json.loads((D/'role-export-receipt.json').read_text())
assert r['status']=='ACTUAL_ROLE_EXPORT_PENDING_INDEPENDENT_GLB_VALIDATION' and not r['failures'] and r['no_live_world_geometry'] and len(r['rows'])==6 and not r['public']
out=[]
for row in r['rows']:
 p=D/row['file'];b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
 n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a
 g=json.loads(b[20:20+n]);assert g['skins'] and g.get('animations')
 animations={a['name']:a for a in g['animations']};required=['Idle','Walk','Run','build','repair','carry_walk','gather_food','gather_wood'] if row['role']=='worker' else ['idle','walk','attack']
 for clip in required:
  assert clip in animations and animations[clip].get('channels') and animations[clip].get('samplers'),(row['role'],clip)
  assert any(ch['target']['path'] in ('rotation','translation','scale') for ch in animations[clip]['channels'])
 assert not [a['uri'] for a in [*g.get('images',[]),*g.get('buffers',[])] if 'uri'in a and not a['uri'].startswith('data:')]
 assert any('JOINTS_0' in p['attributes'] and 'WEIGHTS_0' in p['attributes'] for m in g['meshes'] for p in m['primitives'])
 assert not g.get('cameras') and not g.get('extensions',{}).get('KHR_lights_punctual')
 family=[m for m in g.get('materials',[]) if 'VC_ACTUAL_GEAR_FAMILY_NORMALIZED' in m.get('name','')]
 if row['source_geometry']['family_surfaces']:
  assert family,(row['file'],'actual family material marker absent')
  indices={i for i,m in enumerate(g.get('materials',[])) if m in family}
  for mesh in g['meshes']:
   for prim in mesh['primitives']:
    if prim.get('material') in indices:assert g['accessors'][prim['attributes']['COLOR_0']]['type']=='VEC4'
 out.append({**row,'animations':list(animations),'skins':len(g['skins']),'exact_required_clip_channels_present':True,'actual_family_RGBA_accessor_present':True if family else None,'external_dependencies':[],'whole_world_geometry':False,'actual_material_equivalence':False})
(D/'reusable-role-catalog-actual-audit.json').write_text(json.dumps({'status':'ACTUAL_REUSABLE_ROLE_SKINS_CLIPS_EXPORT_VERIFIED','roles':out,'public':False,'runtime_animation_visual_still_pending':True},indent=2)+'\n')
