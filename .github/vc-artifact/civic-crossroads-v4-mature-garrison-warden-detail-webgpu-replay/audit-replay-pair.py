from pathlib import Path
import hashlib,json,sys
import struct,zlib

def decode_png(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;ID=[];W=H=C=0
 while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0];k=b[i+4:i+8];d=b[i+8:i+8+n];assert zlib.crc32(k+d)&0xffffffff==struct.unpack('>I',b[i+8+n:i+12+n])[0];i+=12+n
  if k==b'IHDR':
   W,H,depth,color,co,fi,inl=struct.unpack('>IIBBBBB',d);assert (W,H)==(844,390) and depth==8 and color in [2,6] and co==fi==inl==0;C=3 if color==2 else 4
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
 assert z['schema']=='vc-private-native-v4-paid-barracks-close-warden-structural-webgpu-visual/1' and z['arm']==x and z['actual_renderer_pass'] and z['actual_native_replay_only'] and not z['live_gameplay'] and not z['playable'] and not z['public'] and not z['actual_native_raw_browser_touch'] and not z['errors']
 assert z['actual']['evidence']['actualRiverwoodNativeReplay'] is True and z['actual']['evidence']['actualRiverwoodLive'] is False and z['actual']['evidence']['actual_backend']=='webgpu' and z['actual']['device']['actual_gpu_queue_completed'] and not z['actual']['device']['device_lost'] and not z['actual']['device']['uncaptured_errors']
 assert z['actual_final_health']['d']['actual_gpu_queue_completed'] and not z['actual_final_health']['h']['lost'] and not z['actual_final_health']['h']['uncaptured']
 for f,p in z['runtime'].items():
  q=M/('replay-'+x)/f;assert H(q)==p['sha256'] and q.stat().st_size==p['bytes']
 shot=z['screenshots'][0];p=O/x/shot['file'];assert shot['actual_original_png'] and shot['actual_pixels']['nonblank'] and H(p)==shot['sha256'] and p.stat().st_size==shot['bytes']
for k in ['packet','audit','tick','sequence','session','view','barracks_row','local_barracks_roi']:assert a[k]==b[k]
am,bm=a['runtime'],b['runtime'];assert set(am)==set(bm) and {k for k in am if am[k]!=bm[k]}=={'mature-garrison-geometry.mjs','mature-garrison-frontage.mjs'}
x,y=(z['actual']['evidence'] for z in (a,b))
for k in ['terrain','actors','staticRows','currentWoodsArt','currentFogVeil','currentTufts','currentRiverwoodWaterRelief','tevy']:assert x[k]==y[k],k
assert x['currentTerrainArt']['status']==y['currentTerrainArt']['status']=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN'
hx,hy=(next(h for h in e['actualCurrentBarracks']['rendered'] if h['id']=='site:4') for e in (x,y))
assert hx['triangles']==1330 and hy['triangles']==2402 and hx['actual_full_triangle_sat'] and hy['actual_full_triangle_sat'] and hx['actual_current_occupied_cells']==hy['actual_current_occupied_cells']==21
assert hx['actual_source_sha']==hy['actual_source_sha'] and hx['world']==hy['world']==a['barracks_row']['pose']['world'] and hx['yaw']==hy['yaw']==a['barracks_row']['pose']['yaw']
assert [q for q in x['actualCurrentBarracks']['rendered'] if q['id']!='site:4']==[q for q in y['actualCurrentBarracks']['rendered'] if q['id']!='site:4']
assert x['currentArchitectureContact']['noncurrent_changed']==y['currentArchitectureContact']['noncurrent_changed']==0
old=hx['actual_paid_barracks_mass']['actual_original_mature_garrison'];new=hy['actual_paid_barracks_mass']['actual_original_mature_garrison']
assert old['actual_distinct_draw_materials']==6 and new['actual_distinct_draw_materials']==8 and not old.get('actual_structural_detail')
assert new['actual_structural_detail']['actual_rafter_tails']==12 and new['actual_structural_detail']['actual_segmented_ridge_caps']==8 and new['actual_structural_detail']['actual_folded_cloth_signs']==2 and new['actual_structural_detail']['actual_tower_finials']==2
assert new['actual_materials']['ashlar']['original_stone_map_shared'] and new['actual_materials']['ashlar']['original_normal_map_shared'] and not new['actual_materials']['wardenCloth']['copied_heraldry']
assert x['draws']<=y['draws']<=x['draws']+4

l,t,rr,bb=a['local_barracks_roi'];p=[decode_png(O/z/r[z]['screenshots'][0]['file']) for z in ('old','new')];assert len(p[0])==len(p[1])==390
full=local=0;total=(rr-l)*(bb-t)
for y0,(u,v) in enumerate(zip(*p)):
 assert len(u)==len(v)==844*3
 for x0 in range(844):
  i0=x0*3;changed=max(abs(u[i0+j]-v[i0+j]) for j in range(3))>12;full+=changed
  if t<=y0<bb and l<=x0<rr:local+=changed
assert total>2000 and local>1000 and local/total>.06 and local/full>=.90
out={'schema':'vc-independent-actual-native-v4-paid-barracks-close-warden-structural-webgpu-pair/1','actual_private_pair_pass':True,'public':False,'playable':False,'live_gameplay':False,'actual_raw_browser_touch':False,'native_packet':a['packet'],'native_audit':a['audit'],'actual_same_native_camera':a['view'],'actual_same_tick':a['tick'],'actual_same_sequence':a['sequence'],'actual_native_paid_barracks_current_cells':21,'actual_before_triangles':1330,'actual_after_triangles':2402,'actual_before_draws':x['draws'],'actual_after_draws':y['draws'],'actual_candidate_original_authored_geometry':hy['actual_paid_barracks_mass']['actual_original_mature_garrison'],'actual_barracks_roi_bounds_ltrb':a['local_barracks_roi'],'actual_barracks_roi_pixels_changed_gt12':local,'actual_barracks_roi_changed_fraction':local/total,'actual_full_frame_pixels_changed_gt12':full,'actual_original_images':{z:r[z]['screenshots'][0] for z in r},'actual_receipt_sha256':{z:H(O/z/'receipt.json') for z in r},'root_visual_admission_required':True}
(O/'independent-actual-pair.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
