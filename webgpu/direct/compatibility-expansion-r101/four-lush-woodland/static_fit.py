#!/usr/bin/env python3
"""Static authored GLB vertex bounds only, no game rendering or native proof."""
import numpy as np,struct,json,itertools,math,hashlib
from pathlib import Path
B=Path('/workspace/scratch/539b1a9434de/vc-r100-four-visual-forward-fix-source/project/art/native-r96-forest')
D=Path(__file__).resolve().parent
R=Path('/workspace/scratch/539b1a9434de/vc-r100-native-only-browser-proof/receipt.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
bounds={};source={}
for role,f,pin in [('beech','tevy-european-beech-lod2-standard.glb','3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f'),('spruce','tevy-norway-spruce-lod1-standard.glb','2db9348a0eedf550fe8ed60bda8eeb54f40a048a13cff61ae682fed63fb2fbcd')]:
 raw=(B/f).read_bytes();assert sha(raw)==pin;n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bb=raw[20+n+8:];pts=[];tri=0
 for node in g['nodes']:
  assert 'rotation' not in node and 'matrix' not in node and 'children' not in node
  if 'mesh' not in node:continue
  for p in g['meshes'][node['mesh']]['primitives']:
   a=g['accessors'][p['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']];assert a['componentType']==5126 and a['type']=='VEC3'
   q=np.ndarray((a['count'],3),dtype='<f4',buffer=bb,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4));q=q*np.array(node.get('scale',[1]*3))+np.array(node.get('translation',[0]*3));pts.append(q)
   tri+=g['accessors'][p['indices']]['count']//3
 q=np.concatenate(pts);bounds[role]=(q.min(0),q.max(0));source[role]={'sha256':pin,'triangles':tri,'raw_vertex_bounds':[q.min(0).tolist(),q.max(0).tolist()]}
rec=json.loads(R.read_text())
stock=rec['screenshot_pre_q']['readback']['native']['stock_art_current']['rows']
actual_masks=[]
for id in [1,4]:
 r=next(x for x in stock if x['id']==id)
 delta={tuple(np.array(c)-r['cell']) for c in r['cells']}
 assert delta==set(itertools.product(range(-2,3),repeat=2))
 actual_masks.append({'id':id,'actual_current_owner':r['owner'],'actual_current_cells':len(delta),'actual_native_cell':r['cell']})
# Match exact current view source constants.
roots=[(-.54,-.50),(.50,-.51),(.51,.52),(-.49,.53),(0.,-.06)]
heights=[.92,.80,.86,.73,1.0];widths=[1.06,1.13,1.06,1.15,.99];names=['beech']*4+['spruce']
gs=(D/'frontier_r82_native_environment.gd').read_text()
assert 'Vector2(-.54,-.50),Vector2(.50,-.51),Vector2(.51,.52),Vector2(-.49,.53),Vector2(.00,-.06)' in gs
assert 'var heights:Array[float]=[.92,.80,.86,.73,1.0]' in gs and 'var widths:Array[float]=[1.06,1.13,1.06,1.15,.99]' in gs
rows=[]
for key in range(4):
 for h in [1.5,3.35]:
  mins=[];maxs=[]
  for k,name in enumerate(names):
   lo,hi=bounds[name];center=(lo+hi)/2;center[1]=lo[1];scale=h*heights[k]/(hi[1]-lo[1]);xy=np.array(roots[k]);xy=np.array([[math.cos(key*.61),-math.sin(key*.61)],[math.sin(key*.61),math.cos(key*.61)]])@xy
   angle=key*1.17+k*2.39996;rot=np.array([[math.cos(angle),0,math.sin(angle)],[0,1,0],[-math.sin(angle),0,math.cos(angle)]])
   pts=np.array(list(itertools.product(*zip(lo,hi))))-center;pts*=np.array([scale*widths[k],scale,scale*widths[k]]);pts=pts@rot.T+[xy[0],0,xy[1]]
   mins.append(pts.min(0));maxs.append(pts.max(0))
  lo=np.min(mins,0);hi=np.max(maxs,0)
  assert np.max(np.abs(np.array([lo[[0,2]],hi[[0,2]]])))+.001<2.125
  rows.append({'key':key,'height_conservative_upper':h,'all_donor_aabb_corners_min':lo.tolist(),'all_donor_aabb_corners_max':hi.tolist(),'static_actual_prior_square_extent_with_margin_fit':True})
assert source['beech']['triangles']*4+source['spruce']['triangles']==37114
result={'schema':'vc-r101-source-static-donor-fit/1','source':source,'actual_prior_receipt_sha256':sha(R.read_bytes()),'actual_prior_masks':actual_masks,'stock_square_side_m':4.25,'source_aabb_static_variants':rows,'new_triangles':37114,'old_triangles':31440,'source_material_groups':6,'old_material_groups':9,'actual_engine_import':False,'actual_raster':False,'game_runtime':False,'native_authority_fit_still_required':True}
(D/'static-fit.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2)[:2200])
