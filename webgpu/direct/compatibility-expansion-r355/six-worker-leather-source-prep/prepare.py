"""Read-only actual R354 role/asset audit and isolated one-file source candidate."""
from pathlib import Path
import hashlib,json,struct,difflib,io,re
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r354-integrated-private-source';P=B/'project'
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def put(name,v): (D/name).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
pins={
'art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin':'b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8',
'art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin':'3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98',
'art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin':'8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83',
'art/native-r83-workers/vinish-farmer-detail-body.glb':'7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca',
'frontier_r224_worker_leather.gdshader':'f1a25dd88b66f95bc7d30a1a8ac84512dbc5fa45f606596e75fed1027010ebc3',
'frontier_r224_native_worker_leather.gd':'e586b8befae18cb33d3b8c27aefaf512fd8216694f64681bce64c053a7e561aa'}
need(all(sha(P/k)==v for k,v in pins.items()),'actual source guard mismatch')
maps={k:{'sha256':v,'encoded_size':list(Image.open(P/k).size),'bytes':(P/k).stat().st_size} for k,v in pins.items() if k.endswith('.bin')}
need(all(v['encoded_size']==[2048,2048] for v in maps.values()),'original map dimensions')
x=(P/'art/native-r83-workers/vinish-farmer-detail-body.glb').read_bytes();n,t=struct.unpack_from('<II',x,12);j=json.loads(x[20:20+n]);b=x[28+n:];need(t==0x4e4f534a and struct.unpack_from('<I',x,24+n)[0]==0x004e4942,'GLB exact chunks')
def acc(a):
 q=j['accessors'][a];v=j['bufferViews'][q['bufferView']];t={5121:'B',5123:'H',5125:'I',5126:'f'}[q['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[q['type']];fmt='<'+t*c;sz=struct.calcsize(fmt);at=v.get('byteOffset',0)+q.get('byteOffset',0)
 return [struct.unpack_from(fmt,b,at+i*v.get('byteStride',sz)) for i in range(q['count'])]
roles=[]
for mesh in j['meshes']:
 for pr in mesh['primitives']:
  m=j['materials'][pr['material']];a=pr['attributes'];ix=[q[0] for q in acc(pr['indices'])];u=acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None
  deg=None
  if u:
   deg=0
   for i in range(0,len(ix),3):
    A,Bb,C=[u[ii] for ii in ix[i:i+3]]
    deg+=abs((Bb[0]-A[0])*(C[1]-A[1])-(Bb[1]-A[1])*(C[0]-A[0]))*.5<=1.e-10
  roles.append({'name':m['name'],'triangles':len(ix)//3,'uv_vertices':len(u) if u else 0,'uv_degenerate_triangles':deg,'native_skin_attributes':('JOINTS_0' in a and 'WEIGHTS_0' in a),'source_material':m})
r=[r for r in roles if r['name']=='Leather_Brown'];need(len(r)==1 and r[0]['triangles']==1128 and r[0]['uv_degenerate_triangles']==8 and r[0]['native_skin_attributes'],'genuine leather donor role')
orig_images={}
for role in ('face_g','hair','hair_normal','leather','leather_normal'):
 p=P/f'art/native-r83-workers/vinish-farmer-detail-body_{role}.jpg';orig_images[role]={'size':list(Image.open(p).size),'sha256':sha(p)}
# No arbitrary generic face or hair PBR material. Source has actual unique color face UV and hair cards.
assets=[]
for p in sorted((P/'art').rglob('*')):
 if p.is_file() and re.search(r'(skin|face|hair)',p.name,re.I) and not p.suffix in ('.import','.uid'):
  try:
   with Image.open(p) as im: assets.append({'path':str(p.relative_to(P)),'pixels':list(im.size),'sha256':sha(p)})
  except Exception:pass
need(not any(min(a['pixels'])>=2048 and ('face' in a['path'].lower() or 'hair' in a['path'].lower()) for a in assets),'review discovered full original face/hair')
f='frontier_r316_six_worker_wool.gd';before=(P/f).read_text();s=before
old='''  if _r316_current(v,id,true).is_empty():
   _restore(bound[id]);bound.erase(id)'''
new='''  var current:=_r316_current(v,id,true)
  if current.is_empty():
   _restore(bound[id]);bound.erase(id)
  elif current.height<R224WorkerLeather.MIN_PROJECTED:
   r224_worker_leather.restore(bound[id])'''
need(s.count(old)==1,'exact early retire hook');s=s.replace(old,new)
old=''' r325_stage="current_worker_art_ready"
 r316_ready=true;r316_next_tick=v.sim.ticks+13'''
new=''' r325_stage="current_worker_art_ready"
 r316_ready=true
 # Wool has completed; load at most one additional genuine leather map
 # or bind one currently owned visible authored body per process-frame.
 if _r355_current_leather_step(chosen):return
 r316_next_tick=v.sim.ticks+13

func _r355_current_leather_step(chosen:Array)->bool:
 var leather=r224_worker_leather
 if not leather.owns_role():return false
 var eligible:Array=[]
 for a:Dictionary in chosen:
  if not bound.has(a.id) or a.height<R224WorkerLeather.MIN_PROJECTED:continue
  var row:Dictionary=bound[a.id]
  if a.body==row.body and _r115_current_body(row,row.body):eligible.append(a)
 if eligible.is_empty():return false
 # The six view derives directly from V15, not R51. Do not invoke the
 # inherited four-worker step, which dereferences a four-only provider.
 # This controller is reset per native model, sharing one exact texture
 # set over at most three current workers (no per-worker GPU copy).
 leather.cache_mode="standalone_exact_six_worker"
 for pin:Dictionary in R224WorkerLeather.PINS:
  if leather.textures.has(pin.key):
   if not leather._same_texture(leather.textures[pin.key],pin):
    leather._hold(self,"six exact leather cached source identity held");return false
   continue
  if not leather._load(pin):leather._hold(self,"six exact original leather 2K load held "+pin.key)
  return true
 var slot:int=body_material_slots.find(R224WorkerLeather.ROLE)
 if not leather._prepare(self,slot):
  leather._hold(self,"six actual authored leather role/UV closure held");return false
 for a:Dictionary in eligible:
  var row:Dictionary=bound[a.id]
  if not leather.current(self,row,a.height).is_empty():continue
  var body:MeshInstance3D=row.body
  if body.get_active_material(slot)!=leather.source_material:
   leather._hold(self,"six actual original leather slot identity held");return false
  row["r224_leather"]={"slot":slot,"material":leather.material,"original_override":body.get_surface_override_material(slot)}
  body.set_surface_override_material(slot,leather.material)
  if leather.current(self,row,a.height).is_empty():
   leather.restore(row);leather._hold(self,"six native leather assignment held")
  return true
 return false'''
need(s.count(old)==1,'exact ready hook');s=s.replace(old,new)
old='"actual_logical_projected_height":current.height,"roles":roles'
new='"actual_logical_projected_height":current.height,"roles":roles,"r355_actual_current_original_leather":r224_worker_leather.current(self,row,current.height)'
need(s.count(old)==1,'exact receipt row hook');s=s.replace(old,new)
old='"full_body_hd_claim":false,"actual_raster_verified"'
new='"r355_exact_original_leather_enabled":r224_worker_leather.enabled(),"r355_exact_original_leather_uploaded":r224_worker_leather.textures.size(),"r355_exact_original_leather_error":r224_worker_leather.error,"full_body_hd_claim":false,"actual_raster_verified"'
need(s.count(old)==1,'exact receipt top hook');s=s.replace(old,new)
(D/f).write_text(s)
(D/'source.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),s.splitlines(True),fromfile='a/'+f,tofile='b/'+f)))
put('receipt.json',{'schema':'vc-r355-six-worker-original-leather-source-candidate/1','exact_r354_actual_import':sha(B/'actual-import-receipt.json'),'exact_r354_actual_source_ledger':sha(B/'actual-source-files.json'),'prior_r224_source_receipt':sha(W/'vc-r224-native-worker-original-leather-2k-prep/receipt.json'),'guard_pins':pins,'authentic_original_maps':maps,'old_original_worker_maps':orig_images,'actual_original_donor_roles':roles,'source_delta':{f:{'before':sha(P/f),'after':sha(D/f)}},'patch_sha256':sha(D/'source.patch'),'actual_local_candidate_face_hair_inventory':assets,'face_hair_hold':'no suitable original 2K unique authored UV-aligned face/hair; no leather on skin, no generic hair diffuse on atlas; acquire author-original 2K+ channels or compatible professionally rigged role mesh with verified topology+animation and rights','scope':'private six, current owned visible authored native worker above 18 logical px, max 3 same body/rig/bind/animation/tools, one texture set; R224 genuine original photographic 2K PBR grain only, retains authored 256 color and normal seams; not whole body HD or replaced original atlas','no_new_binary':True,'new_uid':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_public':False})
print(sha(D/'receipt.json'))
