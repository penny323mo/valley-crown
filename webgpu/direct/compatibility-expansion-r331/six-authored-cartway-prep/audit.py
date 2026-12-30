from pathlib import Path
import json,math,hashlib,re,difflib,tempfile,subprocess,shutil,collections
from PIL import Image
import numpy as np
B=Path('vc-r329-integrated-private-source');P=B/'project';O=Path('vc-r331-six-authored-cartway-prep');C=O/'project';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert sha(B/'actual-import-receipt.json')=='37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00'
src=P/'candidate-layout-balanced-r218.json';assert sha(src)=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf';d=json.loads(src.read_text())
U=.85;W=674;origin=168.5
add=lambda a,b:(a[0]+b[0],a[1]+b[1]);sub=lambda a,b:(a[0]-b[0],a[1]-b[1]);dist=lambda p:max(abs(p[0]),abs(p[1]),abs(sum(p)))
def area(c,r):return [add(c,(x,y)) for y in range(-r,r+1) for x in range(-r,r+1) if dist((x,y))<=r]
def refl(p,s):return p if s<3 else (-p[0],p[0]+p[1])
def world(p):return ((p[0]+.5*p[1])*U,math.sqrt(3)*.5*p[1]*U)
def godot_round(x):return math.floor(x+.5) if x>=0 else math.ceil(x-.5)
def cell(p):
 r=p[1]/U/(math.sqrt(3)*.5);q=p[0]/U-r*.5;s=-q-r
 z=[godot_round(x) for x in [q,r,s]];delta=[abs(a-b) for a,b in zip(z,[q,r,s])]
 if delta[0]>delta[1] and delta[0]>delta[2]:z[0]=-z[1]-z[2]
 elif delta[1]>delta[2]:z[1]=-z[0]-z[2]
 return tuple(z[:2])
blocked=set(map(tuple,d['terrain_ridge_cells']));district=[];stocks=[];artery=set();primary=[]
for i,seat in enumerate(d['seats']):
 k=tuple(seat['keep']);homes={add(k,refl(tuple(c),i)) for c in d['home_local_polygon_cells']};district.append(homes)
 blocked|={add(k,refl(tuple(c),i)) for c in d['keep_local_cells']};ss=[]
 for row in d['local_stocks']:
  c=add(k,refl(tuple(row['cell']),i));blocked.update(area(c,row['radius']));ss.append((c,row['radius']))
 stocks.append(ss)
 for r in seat['routes']:
  pts=list(map(tuple,r));primary.append(pts)
  for p in pts:artery.update(area(p,1))
for nr in d['neutral_stocks']:blocked.update(area(tuple(nr['cell']),nr['radius']))
walk=lambda p:dist(p)<168 and p not in blocked
assert len(primary)==18 and len(artery)==2845 and not blocked&artery
def lineclear(a,b):
 a=world(a);b=world(b);n=max(1,math.ceil(math.dist(a,b)/(.20*U)))
 for i in range(n+1):
  t=i/n;p=cell((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
  if p not in artery or not walk(p):return False
 return True
def smooth(pts):
 out=[pts[0]];cursor=0
 while cursor<len(pts)-1:
  nxt=min(len(pts)-1,cursor+12)
  while nxt>cursor+1 and not lineclear(pts[cursor],pts[nxt]):nxt-=1
  assert lineclear(pts[cursor],pts[nxt]);out.append(pts[nxt]);cursor=nxt
 return out
primary=[smooth(p) for p in primary]
dirs=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
feeders=[]
for i,seat in enumerate(d['seats']):
 ent=tuple(seat['entry']);prev={ent:ent};queue=collections.deque([ent])
 while queue:
  p=queue.popleft()
  for delta in dirs:
   q=add(p,refl(delta,i))
   if q not in district[i] or q in prev or not walk(q):continue
   prev[q]=p;queue.append(q)
 for c,r in stocks[i]:
  candidates=[]
  for q in area(c,r+1):
   if dist(sub(q,c))!=r+1 or q not in district[i] or not walk(q) or q not in prev:continue
   p=q;route=[p]
   while p!=ent:p=prev[p];route.append(p)
   if len(route)>=2:candidates.append(route[::-1])
  if candidates:feeders.append(min(candidates,key=len))
assert len(feeders)==60
def sm(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def quant(x):return max(0,min(255,godot_round(x*255)))
prior=np.zeros((W,W,2),np.uint8);current=np.zeros((W,W,4),np.uint8)
for isprimary,paths in [(True,primary),(False,feeders)]:
 for path in paths:
  for a,b in zip(path,path[1:]):
   a=world(a);b=world(b);h=1.5 if isprimary else .8
   lo=[math.floor(((min(a[j],b[j])-h)/U+origin)*2-.5) for j in range(2)]
   hi=[math.ceil(((max(a[j],b[j])+h)/U+origin)*2-.5) for j in range(2)]
   seg=(b[0]-a[0],b[1]-a[1]);factor=max(.0001,sum(x*x for x in seg))
   for y in range(max(0,lo[1]),min(W-1,hi[1])+1):
    for x in range(max(0,lo[0]),min(W-1,hi[0])+1):
     p=(((x+.5)/2-origin)*U,((y+.5)/2-origin)*U);c=cell(p)
     if not walk(c) or (isprimary and c not in artery):continue
     raw=((p[0]-a[0])*seg[0]+(p[1]-a[1])*seg[1])/factor;along=max(0,min(1,raw));ds=math.dist(p,(a[0]+seg[0]*along,a[1]+seg[1]*along))
     if ds>=h:continue
     cov=1-sm(h*.31,h,ds);base=0 if isprimary else 1
     prior[y,x,base]=max(prior[y,x,base],quant(cov));current[y,x,base]=max(current[y,x,base],quant(cov))
     if isprimary:
      if 0<=raw<=1:current[y,x,2]=max(current[y,x,2],quant((1-sm(.16,.44,abs(ds-.62)))*cov))
     else:current[y,x,3]=max(current[y,x,3],quant((1-sm(.13,.53,ds))*cov))
assert np.array_equal(prior,current[:,:,:2])
assert np.all(current[:,:,2]<=current[:,:,0]) and np.all(current[:,:,3]<=current[:,:,1])
for y,x in np.argwhere(np.any(current[:,:,2:]>0,axis=2)):
 p=(((x+.5)/2-origin)*U,((y+.5)/2-origin)*U);c=cell(p)
 assert walk(c) and (not current[y,x,2] or c in artery)
assets=[]
for file,expected in [
('art/native-r70-hd/leafy_grass_diff_2k.jpg.bin','8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'),
('art/native-r70-hd/grass_path_2_diff_2k.jpg.bin','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'),
('art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin','df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'),
('art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e')]:
 p=P/file;assert sha(p)==expected;im=Image.open(p);im.load();assert im.size==(2048,2048);assets.append({'source':file,'sha256':expected,'decoded_pixels':im.size,'license':'Poly Haven CC0 genuine original'})
# No old route/fog/terrain source or geometry changes except this transparent
# rendering mask and authored material composition; exact forward/reverse.
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text())
delta={};patch=''
for name in sorted(x.name for x in C.iterdir()):
 old=P/name;new=C/name;before=sha(old);after=sha(new);assert before==S[name]==F[name]
 delta[name]={'base_sha256':before,'candidate_sha256':after};S[name]=F[name]=after
 patch+=''.join(difflib.unified_diff(old.read_text().splitlines(keepends=True),new.read_text().splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
(O/'r331.patch').write_text(patch);dump(O/'manifest.json',delta);dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F)
with tempfile.TemporaryDirectory(prefix='r331-check-') as t:
 t=Path(t)
 for n in delta:shutil.copyfile(P/n,t/n)
 for flags,k in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  q=subprocess.run(['patch','-p1','--batch',*flags],cwd=t,input=(O/'r331.patch').read_bytes(),capture_output=True);assert q.returncode==0,q.stdout
  assert all(sha(t/n)==v[k] for n,v in delta.items())
assert all(F[k]==v for k,v in I.items())
# Analytic straight segment profile: actual worn rut at ±.62, no central
# rut, no rounded projected caps. This is source math, not a screenshot.
profile=[]
for distance in [0,.1,.18,.32,.46,.62,.78,.94,1.06,1.5]:
 cov=1-sm(.465,1.5,distance);rut=(1-sm(.16,.44,abs(distance-.62)))*cov
 profile.append({'abs_perpendicular_world_m':distance,'old_primary_bed_coverage':cov,'new_cart_wear':rut})
assert profile[0]['new_cart_wear']==0 and profile[5]['new_cart_wear']>.9 and profile[-1]['new_cart_wear']==0
rec={'schema':'vc-r331-six-authored-cartway-source-only/1','status':'source_only_no_runtime','actual_base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'actual_R303_opening_image_sha256':sha(Path('vc-r303-six-native-hud-woodland-browser-proof/actual-r302-six-opening-1280x720.png')),'actual_R327_receipt_sha256':sha(Path('vc-r327-six-eligible-worker-paid-house-browser-proof/receipt.json')),'actual_R218_manifest_sha256':sha(src),'source_photography':assets,'source_routes_reconstructed_offline':{'primary_count':len(primary),'primary_smooth_segments':sum(len(x)-1 for x in primary),'feeder_count':len(feeders),'feeder_segments':sum(len(x)-1 for x in feeders),'exact_legal_artery_cells':len(artery),'offline_raster_size':[W,W],'old_rg_bytes_sha256':hashlib.sha256(prior.tobytes()).hexdigest(),'candidate_rgba_bytes_sha256':hashlib.sha256(current.tobytes()).hexdigest(),'offline_pixel_counts':[int(np.count_nonzero(current[:,:,i])) for i in range(4)],'old_RG_exact_same_offline':True,'all_new_cart_pixels_inside_existing_walkable_artery':True,'all_new_foot_pixels_inside_existing_walkable':True,'new_masks_never_exceed_original_coverage':True,'not_claimed_exact_Godot_runtime_raster_bytes':True},'physical_profile':profile,'old_mask_gpu_bytes':W*W*2,'candidate_mask_gpu_bytes':W*W*4,'added_source_assets':0,'new_roughness_map_claim':False,'native_fog_query_height_and_gameplay_geometry_changed':False,'source_delta':delta,'patch_sha256':sha(O/'r331.patch'),'source_ledger_sha256':sha(O/'candidate-source-files.json'),'full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_count':len(S),'full_count':len(F),'imports_unchanged':len(I),'forward_inverse_exact':True,'actual_new_raster_verified':False}
dump(O/'receipt.json',rec);print(json.dumps({k:rec[k] for k in ['source_delta','source_routes_reconstructed_offline','patch_sha256','source_ledger_sha256','full_ledger_sha256','source_count','full_count','imports_unchanged']},indent=2))
