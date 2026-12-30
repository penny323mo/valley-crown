"""Future single native real paid horse bind witness, not run by this lane."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
P=W/'vc-r234-native-paid-horse-proof-prep/proof_r234_paid_authored_horse.gd'
s=P.read_text();assert hashlib.sha256(P.read_bytes()).hexdigest()=='fa65b61284cd877f97d2b1cb38a455fa2d3893377e0acd848685dbeb1a57f652'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((W/'vc-r262-integrated-four-loaded-compact-ibl-prep/expected-source-files.json').read_text())
m=re.search(r'^const PINS=(\{.*\})$',s,re.M);pins=json.loads(m[1])
for k in pins:pins[k]=prior[k]
pins['frontier_r219_native_horse_detail.gd']=sha(D/'frontier_r219_native_horse_detail.gd')
pins['frontier_r259_native_tack_pbr.gd']=sha(D/'frontier_r259_native_tack_pbr.gd')
pins['frontier_r259_native_tack_pbr.gdshader']=sha(D/'frontier_r259_native_tack_pbr.gdshader')
pins['art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb']=sha(D/'native-r267-horse-tack-shared-coat.glb')
s=s[:m.start(1)]+json.dumps(pins,separators=(',',':'))+s[m.end(1):]
def rep(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b)
s=s.replace('vc-r234-native-real-paid-horse-art/1','vc-r267-native-real-paid-horse-tack-art/1').replace('R234_NATIVE_REAL_PAID_HORSE_ART','R267_NATIVE_REAL_PAID_HORSE_TACK_ART').replace('exact R229 source','exact R262/R267 source')
rep('and "--r219-native-authored-horse-pilot" in OS.get_cmdline_user_args(),"explicit private exact horse source"','and ["--r219-native-authored-horse-pilot","--r259-native-horse-tack-pilot","--r193-worker-wool-pilot","--r224-worker-leather-2k-pilot"].all(func(x):return x in OS.get_cmdline_user_args()),"explicit private original horse + exact tack + existing worker material caches"')
rep(' evidence["opening_bank"]=g.bank(0)\n',''' evidence["opening_bank"]=g.bank(0)
 # Natural near-home workers only, ordinary native ticks/refresh. No direct
 # texture-provider loading, worker injection, grants, or material assignment.
 var helper=v.r219_horse_detail
 var owner=v.r83_worker_detail
 for i:int in range(180):
  if owner.model_id==g.get_instance_id() and helper.tack.providers_ready(owner):break
  g.advance_ticks(1);await process_frame;v.refresh(0.)
 if not check(owner.model_id==g.get_instance_id() and helper.tack.providers_ready(owner),"actual current native workers naturally loaded both exact existing 2K source caches"):finish();return
 var shared:Array=[]
 for p in [owner.r193_worker_wool,owner.r224_worker_leather]:
  for role:String in ["color","normal","rough"]:shared.append(p.textures[role])
 evidence["actual_natural_worker_cache_ready_tick"]=g.ticks
''')
rep(' var helper=v.r219_horse_detail\n if not check(current(g,id)',' if not check(current(g,id)')
rep(' if not check(read.actual_native_raw_source_verified',''' if not check(read.has("native_tack_r267_private") and read.native_tack_r267_private.tack_pack_active_exact_raw and read.native_tack_r267_private.current_bound_rows.size()==1 and read.native_tack_r267_private.current_bound_rows[0].id==id and helper.tack.current(row,owner),"actual current candidate chart bound to exact shared materials"):finish();return
 var cache_index:=0
 for p in [owner.r193_worker_wool,owner.r224_worker_leather]:
  for role:String in ["color","normal","rough"]:
   if not check(p.textures[role]==shared[cache_index],"exact same original live worker texture object "+role):finish();return
   cache_index+=1
 evidence["actual_compact_tack"]=read.native_tack_r267_private
 if not check(read.actual_native_raw_source_verified''')
rep(' and helper.bound[id].anim==anim,"actual paid horse naturally moved; same selection/rider and real source Walk clip"',' and helper.bound[id].anim==anim and helper.tack.current(helper.bound[id],owner),"actual paid horse naturally moved; same selection/rider, current tack and real source Walk clip"')
(D/'proof_r267_paid_native_tack.gd').write_text(s)
print(sha(D/'proof_r267_paid_native_tack.gd'))
