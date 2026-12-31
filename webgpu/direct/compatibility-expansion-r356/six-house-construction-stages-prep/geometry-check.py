from pathlib import Path
import json,hashlib,math,sys
sys.dont_write_bytecode=True
r=Path.cwd();out=r/'vc-r356-six-house-construction-stages-prep'
sys.path.insert(0,str(r/'vc-r348-six-mature-beech-proportion-prep'))
import geometry_check as g
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
actual_source=r/'vc-r109-house-native-asset-introspection/actual-source.json'
x=json.loads(actual_source.read_text())
actual_r346=r/'vc-r346-six-live-house-roof-browser-proof/receipt.json'; w=json.loads(actual_r346.read_text())
paid=w['actual_r312_paid_site_event_time']['native_site'] if 'native_site' in w['actual_r312_paid_site_event_time'] else w['receipts']['place_native_house_events']['dispatch']['events'][1]['r312_native_paid_transition']['native_site']
mask=[(p[0]-paid['cell'][0],p[1]-paid['cell'][1]) for p in paid['footprint']]
assert len(mask)==13 and len(set(mask))==13
out_tiles=[]
for q in range(-6,7):
 for a in range(-6,7):
  if (q,a) in mask:continue
  center=(.85*(q+a*.5),.85*a*math.sqrt(3)/2)
  out_tiles.append([(x+center[0],y+center[1]) for x,y in g.tile])
roles=['body_plank','R94StaticWoodCombined','body_oak','body_stone','body_dressed','body_daub']
results=[]; scale=.20; total=0
for a in x['actual_meshes']:
 if a['node_name'] not in roles:continue
 lo,size=a['slots'][0]['local_aabb'];basis=a['transform_basis'][0][0];tr=a['transform_origin']
 assert all(abs(a['transform_basis'][i][j])<1e-6 for i in range(3) for j in range(3) if i!=j)
 off=(-.7000160188*scale,-.25*scale)
 poly=[((xx*basis+tr[0])*scale+off[0],(zz*basis+tr[2])*scale+off[1]) for xx,zz in [(lo[0],lo[2]),(lo[0]+size[0],lo[2]),(lo[0]+size[0],lo[2]+size[2]),(lo[0],lo[2]+size[2])]]
 margin=min(g.separation(poly,o) for o in out_tiles);assert margin>.025
 t=sum(s['triangles'] for s in a['slots']);total+=t
 results.append({'source':a['node_name'],'actual_native_source_triangles':t,'all_source_aabb_corners_inside_actual_paid_mask':True,'min_outside_cell_separating_axis_m':margin})
assert total==1722 and len(results)==6
# Conservative generated stage bounds include all rotated box corners.
def box(center,size,yaw):
 a,b=size[0]*.5,size[1]*.5
 return [(u+center[0],v+center[1]) for u,v in [g.rot(p,yaw,True) for p in [(-a,-b),(a,-b),(a,b),(-a,b)]]]
wood=[];stone=[];plinth=[]
for row in range(3):
 for i in range(3):wood+=box((-.47+.055*row,.13+.105*i),(.82,.086),.035*(row-1))
for row in range(2):
 for i in range(3):stone+=box((.36+.22*i,-.40+.04*row),(.20,.22),.04*(i-1))
for row in range(2):
 for sign in [-1,1]:
  for i in range(5):plinth+=box((-.72+i*.36+(.045 if row==1 else 0),sign*.58),(.33,.16),0)
  for i in range(3):plinth+=box((sign*.87,-.34+i*.34),(.16,.30),0)
boxes=[]
for k,points,n in [('wood_stock',wood,9),('stone_stock',stone,6),('plinth',plinth,32)]:
 aa=[(min(x for x,y in points),min(y for x,y in points)),(max(x for x,y in points),min(y for x,y in points)),(max(x for x,y in points),max(y for x,y in points)),(min(x for x,y in points),max(y for x,y in points))]
 margin=min(g.separation(aa,o) for o in out_tiles);assert margin>.025,(k,margin)
 boxes.append({'role':k,'boxes':n,'triangles':12*n,'actual_geometry_bounds_fit':True,'min_outside_cell_separating_axis_m':margin})
result={'schema':'vc-r356-original-paid-house-stage-geometry-source/1','actual_R109_source_introspection_sha256':sha(actual_source),'actual_source_scene_sha256':x['source_sha256'],'actual_R346_paid_house_receipt_sha256':sha(actual_r346),'actual_native_paid_cell':paid['cell'],'actual_native_paid_relative_13_cells':mask,'candidate_authored_stage_scale':scale,'completed_house_scale_reference':x['source_native_world_scale_reference'],'source_role_fit':results,'generated_staged_prop_geometry_fit':boxes,'source_authored_visible_triangle_max':1722,'maximum_mounted_triangles':1722+sum(p['triangles'] for p in boxes),'max_current_houses':3,'limitation':'Conservative source mesh AABB/actual paid footprint geometry math only. Runtime refits each exact immutable mesh; no raster or actual scene admission.'}
(out/'geometry-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
