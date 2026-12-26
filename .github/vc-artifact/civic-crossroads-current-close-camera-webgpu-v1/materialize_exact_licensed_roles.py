"""Native same source assets, exact original geometry/skin/animation buffer.
Only actual source runtime scale and material override represented in GLTF.
No gameplay snapshot, no old source substitution, no animation for static ram."""
from pathlib import Path
from copy import deepcopy
import struct,hashlib,json,sys
CREDITS='Vinish.Dev CC BY 4.0 https://creativecommons.org/licenses/by/4.0/'
P=Path(__file__).parent;Q=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(parents=True,exist_ok=False)
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();pin=json.loads((P/'actual-existing-role-source-pins.json').read_bytes());rows={x['path']:x for x in pin['paths']}
def raw(path):
 b=(Q/path).read_bytes();r=rows[path];assert len(b)==r['bytes'] and H(b)==r['sha256'] and G(b)==r['git_blob'];return b
def glb(b):
 magic,v,size=struct.unpack_from('<4sII',b);assert magic==b'glTF' and v==2 and size==len(b)
 n,typ=struct.unpack_from('<I4s',b,12);assert typ==b'JSON';j=json.loads(b[20:20+n]);m,t=struct.unpack_from('<I4s',b,20+n);assert t==b'BIN\0' and 28+n+m==len(b)
 return j,b[28+n:28+n+m]
def pack(j,b):
 x=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();x+=b' '*((-len(x))%4);y=b+b'\0'*((-len(b))%4)
 return struct.pack('<4sII',b'glTF',2,28+len(x)+len(y))+struct.pack('<I4s',len(x),b'JSON')+x+struct.pack('<I4s',len(y),b'BIN\0')+y
def triangles(j):return sum(j['accessors'][o['indices']]['count']//3 for m in j['meshes'] for o in m['primitives'])
arm='rebuild/art/frontier_donor/man-at-arms.glb';vict='rebuild/art/frontier_donor/warden-atlas.png';ram='rebuild/art/frontier_donor/covered-ram-game.glb'
arm_orig=raw(arm);ram_orig=raw(ram);warden=raw(vict)
for name in ('rebuild/art/frontier_donor/ASSET-CREDITS.txt','rebuild/art/settlement/SIEGE-WORKSHOP-CREDITS.txt'):
 (O/Path(name).name).write_bytes(raw(name))
results=[]
for kind,orig_path,orig,scale,expected in [('armour',arm,arm_orig,.78,6199),('siege_crew',ram,ram_orig,.145,7304)]:
 a,b=glb(orig);assert triangles(a)==expected and len(a['buffers'])==1 and len(a['scenes'])==1 and a.get('scene',0)==0
 assert (len(a.get('skins',[]))==1 and set(x['name']for x in a['animations'])=={'Idle','Walk','Run','Attack'}) if kind=='armour' else not a.get('skins') and not a.get('animations')
 for team in (0,1):
  j=deepcopy(a);outbin=b;scene=j['scenes'][j.get('scene',0)]
  scene['nodes']=[len(j['nodes'])];j['nodes'].append({'name':'ActualNativeRoleScale','scale':[scale]*3,'children':a['scenes'][a.get('scene',0)]['nodes']})
  if kind=='armour':
   m=j['materials'][0];assert len(j['materials'])==1 and m['name']=='Mobile single PBR atlas';pm=m['pbrMetallicRoughness'];pm['metallicFactor']=.48
   if team==0:
    old_index=pm['baseColorTexture']['index'];source_tex=j['textures'][old_index]
    j['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':len(warden)})
    j['images'].append({'bufferView':len(j['bufferViews'])-1,'mimeType':'image/png','name':'ExactNativeWardenAtlas'})
    newtex=deepcopy(source_tex);newtex['source']=len(j['images'])-1;j['textures'].append(newtex);pm['baseColorTexture']['index']=len(j['textures'])-1
    outbin=b+warden;j['buffers'][0]['byteLength']=len(outbin)
  out=pack(j,outbin);k,newbin=glb(out);assert newbin[:len(b)]==b and triangles(k)==expected
  for field in ['accessors','meshes','skins','animations']:assert k.get(field)==a.get(field),field
  assert k['nodes'][:-1]==a['nodes'] and k['bufferViews'][:len(a['bufferViews'])]==a['bufferViews']
  if kind=='armour':assert k['materials'][0]['pbrMetallicRoughness']['metallicFactor']==.48
  if kind=='siege_crew':assert k['materials']==a['materials'] and k['images']==a['images']
  if kind=='armour' and team==0:
   assert H(newbin[len(b):len(b)+len(warden)])==H(warden)
  file=f'{kind}-team{team}.glb';(O/file).write_bytes(out)
  results.append({'key':f'actor:{kind}:{team}','category':'actor','file':file,'bytes':len(out),'sha256':H(out),'source_sha256':H(orig),'source_git_blob':G(orig),'source_triangles':expected,'triangles':expected,'exact_source_mesh_accessors_skin_animation':True,'source_binary_prefix_exact':True,'native_root_scale':scale,'source_native_material_override':{'metallicFactor':.48,'warden_exact_atlas_sha256':H(warden) if team==0 else None} if kind=='armour' else None,'source_animations':[x['name'] for x in a.get('animations',[])],'source_skin_count':len(a.get('skins',[])),'static_native_role':kind=='siege_crew','license_refs':[CREDITS,'ASSET-CREDITS.txt' if kind=='armour' else 'SIEGE-WORKSHOP-CREDITS.txt'],'actual_native_runtime_mesh_export_pending':True,'actual_reusable_audit':False,'actual_kind_paid_proof_pending':True,'world_geometry':False,'public':False})
manifest={'schema':'vc-extended-licensed-native-role-source-derivatives/1','source_pins_sha256':H((P/'actual-existing-role-source-pins.json').read_bytes()),'roles':results,'scope':'actual exact existing source binary + original native scale, actual source material override. Native scene parity, actor current paid model and renderer admission pending. No cavalry source substitute.','public':False}
(O/'extended-role-source-derivatives.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode('utf-8'));print(H((O/'extended-role-source-derivatives.json').read_bytes()))
