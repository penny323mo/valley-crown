from pathlib import Path
import hashlib,json,sys
import struct,zlib

def decode_png(p,scale=2):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;ID=[];W=H=C=0
 while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0];k=b[i+4:i+8];d=b[i+8:i+8+n];assert zlib.crc32(k+d)&0xffffffff==struct.unpack('>I',b[i+8+n:i+12+n])[0];i+=12+n
  if k==b'IHDR':
   W,H,depth,color,co,fi,inl=struct.unpack('>IIBBBBB',d);assert (W,H)==(844*scale,390*scale) and depth==8 and color in [2,6] and co==fi==inl==0;C=3 if color==2 else 4
  elif k==b'IDAT':ID.append(d)
  elif k==b'IEND':break
 q=zlib.decompress(b''.join(ID));stride=W*C;assert len(q)==H*(stride+1);out=[];prev=bytearray(stride)
 for y in range(H):
  f=q[y*(stride+1)];row=bytearray(q[y*(stride+1)+1:(y+1)*(stride+1)]);assert f<=4
  for x in range(stride):
   a=row[x-C] if x>=C else 0;bb=prev[x];c=prev[x-C] if x>=C else 0
   if f==1:v=a
   elif f==2:v=bb
   elif f==3:v=(a+bb)//2
   elif f==4:
    v0=a+bb-c;pa,pb,pc=abs(v0-a),abs(v0-bb),abs(v0-c);v=a if pa<=pb and pa<=pc else bb if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.append(bytes(row) if C==3 else b''.join(row[x:x+3] for x in range(0,stride,C)));prev=row
 return out
M,O=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={x:J(O/x/'receipt.json') for x in ('old','new')};a,b=r.values()
for x,z in r.items():
 assert z['schema']=='vc-private-native-v4-paid-spear-wide29-full-garment-dpr2-webgpu-visual/1' and z['arm']==x and z['actual_renderer_pass'] and z['actual_native_replay_only'] and not z['live_gameplay'] and not z['playable'] and not z['public'] and not z['actual_native_raw_browser_touch'] and not z['errors']
 assert z['actual']['evidence']['actualRiverwoodNativeReplay'] is True and z['actual']['evidence']['actualRiverwoodLive'] is False and z['actual']['evidence']['actual_backend']=='webgpu' and z['actual']['device']['actual_gpu_queue_completed'] and not z['actual']['device']['device_lost'] and not z['actual']['device']['uncaptured_errors']
 assert z['actual_final_health']['d']['actual_gpu_queue_completed'] and not z['actual_final_health']['h']['lost'] and not z['actual_final_health']['h']['uncaptured']
 for f,p in z['runtime'].items():
  q=M/('replay-'+x)/f;assert H(q)==p['sha256'] and q.stat().st_size==p['bytes']
 assert z['actual']['canvas']=={'backing':[2336,1080],'css':[844,390],'devicePixelRatio':2} and len(z['screenshots'])==2
 for shot,scale in zip(z['screenshots'],['device','css']):
  p=O/x/shot['file'];assert shot['actual_capture_scale']==scale and shot['actual_original_png'] and shot['actual_pixels']['nonblank'] and H(p)==shot['sha256'] and p.stat().st_size==shot['bytes']

for k in ['packet','audit','tick','sequence','session','view','native_actor','private_role_materialization']:assert a[k]==b[k]
assert a['runtime']==b['runtime']
x,y=(z['actual']['evidence'] for z in (a,b))
for k in ['terrain','staticRows','currentWoodsArt','currentFogVeil','currentTufts','currentRiverwoodWaterRelief','tevy','actualCurrentBarracks','currentArchitectureContact']:assert x[k]==y[k],k
assert x['currentTerrainArt']['status']==y['currentTerrainArt']['status']=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN'
def without_candidate_role(r):
 q=json.loads(json.dumps(r))
 for z in q:
  z['pose'].pop('private_actual_warden_pose',None)
 return q
assert without_candidate_role(x['actors'])==without_candidate_role(y['actors'])
aid=a['native_actor']['id'];old,new=(next(q for q in e['actors'] if q['id']==aid) for e in (x,y));o,n=(q['pose']['private_actual_warden_pose'] for q in (old,new))
assert old['kind']==new['kind']=='spear' and old['team']==new['team']==0 and aid!=8
assert o['source_sha256']=='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293' and n['source_sha256']=='5cef888219e05610f67e5ef029d81d6fbc5f4f5e39b17b844173ac5f9e969477'
assert o['helmet_triangles']==316 and n['helmet_triangles']==600 and o['native_exact_phase_applied'] and n['native_exact_phase_applied'] and o['actual_garment_triangles']==288 and n['actual_garment_triangles']==700 and not o['actual_full_skin_garment'] and n['actual_full_skin_garment'] and n['actual_garment_joint_count']==25
for k in ['head_world_matrix','spine_world_matrix','feet_world_matrices','shield_world_bounds','phase']:assert o[k]==n[k],k
assert abs(o['phase']-a['native_actor']['visual']['phase'])<1e-6
assert o['helmet_world_bounds']!=n['helmet_world_bounds'] and o['actual_garment_world_bounds']!=n['actual_garment_world_bounds'] and x['draws']==y['draws']
proof=a['private_role_materialization'];assert proof['only_exact_role_row_changed'] and proof['actual_sampled_clip_fit_pass'] and proof['actual_sampled_clip_fit_sha256']=='db99c473184c9fc80d42c8abe0dc080376887628629ba37b4a172158841be5cb' and not proof['public']
for arm,expected in [('old',proof['original_catalog']),('new',proof['candidate_catalog'])]:
 z=r[arm];actual=[q for q in z['served'] if q['name']=='assembled-catalog.json'];assert len(actual)==1 and {'bytes':actual[0]['bytes'],'sha256':actual[0]['sha256']}==expected
def union(key):return [min(a[key][0],b[key][0]),min(a[key][1],b[key][1]),max(a[key][2],b[key][2]),max(a[key][3],b[key][3])]
gear=union('local_gear_roi');head=union('local_helmet_roi');whole=union('local_whole_role_roi')
assert a['view']['orthographic_size']==29
allroles={z['id']:z['pose'] for z in a['actual']['allWardenRoles']};otherroles={z['id']:z['pose'] for z in b['actual']['allWardenRoles']}
assert set(allroles)==set(otherroles)=={8,40,45}
for aid0,oldpose in allroles.items():
 newpose=otherroles[aid0];assert oldpose['actual_garment_triangles']==288 and newpose['actual_garment_triangles']==700 and newpose['actual_garment_joint_count']==25
 for k in ['head_world_matrix','spine_world_matrix','feet_world_matrices','shield_world_bounds','phase']:assert oldpose[k]==newpose[k],(aid0,k)
boxes=[]
for aid0 in sorted(allroles):
 p,q=[next(z['rect'] for z in r[arm]['actual_all_warden_role_rois'] if z['id']==aid0) for arm in ('old','new')]
 box=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3])]
 assert all(isinstance(n,int) for n in box);boxes.append(box)

def metrics(scale,index):
 p=[decode_png(O/z/r[z]['screenshots'][index]['file'],scale) for z in ('old','new')]
 assert len(p[0])==len(p[1])==390*scale
 regions={k:[int(v*scale/2) for v in box] for k,box in [('gear',gear),('helmet',head),('whole',whole)]}
 result={'full':0,'gear':0,'helmet':0,'whole':0,'all_actual_warden_roles':0};roleboxes=[[int(v*scale/2) for v in box] for box in boxes]
 for y0,(u,v) in enumerate(zip(*p)):
  assert len(u)==len(v)==844*scale*3
  for x0 in range(844*scale):
   i=x0*3;changed=max(abs(u[i+j]-v[i+j])for j in range(3))>12;result['full']+=changed
   if any(l<=x0<rr and t<=y0<bb for l,t,rr,bb in roleboxes):result['all_actual_warden_roles']+=changed
   for k,(l,t,rr,bb) in regions.items():
    if l<=x0<rr and t<=y0<bb:result[k]+=changed
 return result
device=metrics(2,0);css=metrics(1,1)
assert device['gear']>=65 and css['gear']>=18 and device['full']>=device['gear'] and css['full']>=css['gear'] and device['all_actual_warden_roles']/device['full']>=.65 and css['all_actual_warden_roles']/css['full']>=.65
out={'schema':'vc-independent-actual-native-v4-paid-spear-wide29-full-garment-dpr2-webgpu-pair/1','actual_private_pair_pass':True,'public':False,'playable':False,'live_gameplay':False,'actual_raw_browser_touch':False,'native_packet':a['packet'],'native_audit':a['audit'],'actual_same_native_camera':a['view'],'actual_same_tick':a['tick'],'actual_same_sequence':a['sequence'],'actual_new_paid_spear_id':aid,'actual_native_exact_idle_phase':o['phase'],'actual_before_helmet_triangles':316,'actual_after_helmet_triangles':600,'actual_before_garment_triangles':288,'actual_after_garment_triangles':700,'actual_full_skinned_garment_25_joints':True,'actual_original_five_clip_sampled_fit_sha256':proof['actual_sampled_clip_fit_sha256'],'actual_real_device_pixel_ratio':2,'actual_backing':[2336,1080],'actual_device_original_size':[1688,780],'actual_css_original_size':[844,390],'actual_before_draws':x['draws'],'actual_after_draws':y['draws'],'actual_head_world_matrix':o['head_world_matrix'],'actual_spine_world_matrix':o['spine_world_matrix'],'actual_foot_world_matrices':o['feet_world_matrices'],'actual_local_helmet_roi_ltrb':head,'actual_local_gear_roi_ltrb':gear,'actual_whole_role_roi_ltrb':whole,'actual_all_warden_role_projected_roi_ltrb':boxes,'actual_current_warden_role_ids':[8,40,45],'actual_real_device_changed_pixels_gt12':device,'actual_real_css_changed_pixels_gt12':css,'actual_original_images':{z:r[z]['screenshots'] for z in r},'actual_receipt_sha256':{z:H(O/z/'receipt.json') for z in r},'root_visual_admission_required':True}
(O/'independent-actual-pair.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
