from pathlib import Path
import json,hashlib,struct,itertools,math
import numpy as np
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(path,h):
 p=W/path;assert sha(p)==h;return json.loads(p.read_text())
r=load('vc-r271-native-original-masonry-browser-proof/receipt.json','5277fc55b28aa841cc0d3346f1bfee68aaaf7132214ddaadb2c67967f7924c73')
prior=load('vc-r197-native-high-output-opening-browser-proof/receipt.json','0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d')
# Actual R271 and R197 screenshots pinned in same rendering resolution.
for p,h in [('vc-r271-native-original-masonry-browser-proof/actual-r269-native-original-masonry-opening-1280x720.png','aa8f44add1e89e2a3530c696de0af79a67eea7def969ea33b841d25e7fd4db31'),('vc-r197-native-high-output-opening-browser-proof/actual-r197-native-mature-opening-1280x720.png','d347056eaaf8f9cc584735be2a8bb2e38afc46b0e8b62fb659cf4ff859943716')]:assert sha(W/p)==h
p=W/'vc-r270-integrated-private-source/project/art/landscape/authentic-berry-shrub.glb'
b=p.read_bytes();assert sha(p)=='c25bee09daf2fc5750118519026ae720fa4c1dfa9e06bb96ece86d8ef176ba76'
n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n])
positions=[d['accessors'][q['attributes']['POSITION']] for m in d['meshes'] for q in m['primitives']]
assert [d['accessors'][q['indices']]['count']//3 for m in d['meshes'] for q in m['primitives']]==[264,120]
bounds=np.array([np.min([x['min'] for x in positions],axis=0),np.max([x['max'] for x in positions],axis=0)])
def corners(a):return np.array([a[0]+(a[1]-a[0])*v for v in itertools.product([0,1],repeat=3)])
def projection(view,w):
 basis=np.array(view['basis']);pos=np.array(view['position']);rect=view['logical_rect'];scale=rect[3]/view['orthographic_size']
 c=(w-pos)@basis.T
 x=rect[0]+rect[2]/2+c[:,0]*scale;y=rect[1]+rect[3]/2-c[:,1]*scale;z=-c[:,2]
 return {'logical_rect_aabb':[float(x.min()),float(y.min()),float(np.ptp(x)),float(np.ptp(y))],'camera_depth_range':[float(z.min()),float(z.max())],'near':view['near'],'far':view['far']}
frames={}
for label,q in [('r271_pre',r['opening_capture_pre']),('r271_post',r['opening_capture_post']),('r197_pre',prior['opening_capture_pre']),('r197_post',prior['opening_capture_post'])]:
 env=q['title']['native_environment'];v=q['readback']['native']['view'];stocks={s['id']:s for s in q['readback']['native']['stocks']}
 groves=[]
 for g in env['actual_current_groves']:
  a=np.array(g['actual_native_grove_aabb']);box=np.array([a[:3],a[:3]+a[3:]])
  groves.append({'id':g['id'],'actual_cpu_aabb':g['actual_native_grove_aabb'],'actual_native_projected_height':g['actual_native_projected_height_logical_px'],'projection_calculated_from_actual_bounds_and_camera':projection(v,corners(box)+np.array(stocks[g['id']]['world']))})
 u=q['title']['native_current_meadow_understory'];shrub=[]
 for c in u['actual_current_cluster_centers']:
  # Conservative scene-source bound with R207 scale ceilings (not per-row
  # measured actual transforms); R197 prior scale was even smaller. 
  theta=((c[0]*3+c[1]*7)%17)*.37
  rot=np.array([[math.cos(theta),0,math.sin(theta)],[0,1,0],[-math.sin(theta),0,math.cos(theta)]])
  w=(corners(bounds)*np.array([.81,.87,.81]))@rot.T+np.array([c[0]*.85,.014,c[1]*.85])
  shrub.append({'cell':c,'conservative_projection_from_native_cell_and_source_aabb':projection(v,w)})
 frames[label]={'actual_tick':q['title']['tick'],'camera':v,'actual_current_medium_count':len(env['r200_medium_authored_woodland']['actual_current_medium_rows']) if 'r200_medium_authored_woodland' in env else 0,'actual_near_groves':groves,'actual_understory_visible_count':u['actual_current_cluster_count'],'prior_photo_groves':env['actual_prior_native_photo_groves'],'understory_conservative_projection_max_wh':[max(x['conservative_projection_from_native_cell_and_source_aabb']['logical_rect_aabb'][2] for x in shrub),max(x['conservative_projection_from_native_cell_and_source_aabb']['logical_rect_aabb'][3] for x in shrub)],'understory_conservative_depth_range':[min(x['conservative_projection_from_native_cell_and_source_aabb']['camera_depth_range'][0] for x in shrub),max(x['conservative_projection_from_native_cell_and_source_aabb']['camera_depth_range'][1] for x in shrub)],'understory_per_cell':shrub}
assert frames['r271_pre']['actual_current_medium_count']==frames['r271_post']['actual_current_medium_count']==0
assert [x['actual_cpu_aabb'] for x in frames['r271_post']['actual_near_groves']]==[x['actual_cpu_aabb'] for x in frames['r197_post']['actual_near_groves']]
assert frames['r271_pre']['camera']==frames['r271_post']['camera']
report={'schema':'vc-r272-real-foliage-obstruction-source-diagnosis/1','r271_broken_raster_sha256':'aa8f44add1e89e2a3530c696de0af79a67eea7def969ea33b841d25e7fd4db31','r197_prior_visually_normal_raster_sha256':'d347056eaaf8f9cc584735be2a8bb2e38afc46b0e8b62fb659cf4ff859943716','r271_actual_receipt_sha256':'5277fc55b28aa841cc0d3346f1bfee68aaaf7132214ddaadb2c67967f7924c73','r197_actual_receipt_sha256':'0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d','observations':'Broken genuine screenshot has elongated foliage across much of screen. Both captures have ordinary same stock R149 near authored geometry AABBs and camera depth, while R200 medium is absent. R207 currently uses variable partial MultiMesh counts 18/21 vs earlier 24/24 and nonuniform instance scale. Actual offending GPU draw not identified; candidate removes suspect partial instancing path and keeps genuine native tree resource rendering unchanged.','actual_offending_gpu_draw_proven':False,'bounds_are_projection_calculation_not_pixel_measurement':True,'source_shrub_authored_aabb':bounds.tolist(),'frames':frames}
(D/'diagnostic-receipt.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(sha(D/'diagnostic-receipt.json'))
for k in frames:
 print(k,frames[k]['actual_understory_visible_count'],frames[k]['understory_conservative_projection_max_wh'],frames[k]['understory_conservative_depth_range'])
