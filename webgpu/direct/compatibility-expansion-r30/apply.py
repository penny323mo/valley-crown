#!/usr/bin/env python3
"""Build one private, additive R30 route from exact R29 package and independently qualified recovery PCK.
Old routes and old index.pck remain byte-identical. No mutation of source/base, no publication."""
from pathlib import Path
import argparse, hashlib, json, os, importlib, re
BASE='a49f37e7d48e46e6e607b9aac1e4b2b5485677eb78d3085d5f297f494da42fb1'
OLD='0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344'
PROOF='current-native-recovery-r30/QUALIFICATION.json'
TARGETS=sorted(['frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'])
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def file_record(p):
 h=hashlib.sha256(); n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b: break
   h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a[:120]+' count '+str(s.count(a)))
 return s.replace(a,b,1)
def transform(s,kind,modules):
 for mod in modules:
  f=getattr(mod,'transform_'+kind,None)
  if f:s=f(s)
 return s
def config(s,r,pack_name,receipt):
 start='(()=>{const q='; end=';for(const p of Object.values(q.assets))'
 if not s.startswith(start) or s.count(end)!=1:raise ValueError('static config layout')
 i=s.index(end);q=json.loads(s[len(start):i]);assert q['pck_sha256']==OLD and q['public'] is False
 q.update(pck_sha256=r['sha256'],prior_pck_sha256=OLD,private_actual_native_recovery_resume_opt_in=True,actual_native_recovery_pck_file=pack_name,actual_native_recovery_pack_proof_sha256=receipt['sha256'])
 q['assets'][PROOF]=receipt
 return start+json.dumps(q,ensure_ascii=False,separators=(',',':'))+s[i:]
def bind_launch(s,r,receipt):
 # Prior proof is strictly tied to prior, not silently repinned.
 s=once(s,'countUnion.json.actual_pck.sha256!==cfg.pck_sha256','countUnion.json.actual_pck.sha256!==cfg.prior_pck_sha256')
 assert s.count(OLD)==4, s.count(OLD)
 s=s.replace(OLD,r['sha256'])
 proofload=f'''
 const rec=await exactJSON("{PROOF}"),rp=rec.json;
 if(rec.sha256!=="{receipt['sha256']}"||cfg.actual_native_recovery_pack_proof_sha256!==rec.sha256||rp.schema!=="vc-r30-local-qualified-native-recovery-pack/1"||rp.previous.sha256!==cfg.prior_pck_sha256||rp.pack.sha256!==cfg.pck_sha256||rp.pack.bytes!=={r['bytes']}||rp.entry_count!==1761||rp.unchanged_payloads!==1759||rp.uid_raw_exact!==true||rp.all_notice_raw_exact!==true||rp.all_generated_scene_raw_exact!==true||rp.source_rows!==1768||rp.source_changed!==2||JSON.stringify(rp.changed)!=={json.dumps(json.dumps(TARGETS,separators=(',',':')))}||rp.web_browser_verified!==false||rp.public!==false)throw Error("HOLD exact R30 recovery pack lineage");
'''
 s=once(s,' const countUnion=await exactJSON("current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json");',proofload+' const countUnion=await exactJSON("current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json");')
 return s
def apply(base,dest,pack,pack_proof,modules):
 base=Path(base);dest=Path(dest);pack=Path(pack);pack_proof=Path(pack_proof);src=base/'package';p=dest/'package'
 raw=(base/'manifest.json').read_bytes();m=json.loads(raw);files=m['files']
 assert record(raw)['sha256']==BASE
 assert set(files)=={f.relative_to(src).as_posix() for f in src.rglob('*') if f.is_file()}
 for path,r in files.items():
  if file_record(src/path)!=r: raise ValueError('base closure mismatch '+path)
 rr=file_record(pack);proof=json.loads(pack_proof.read_bytes());pr=file_record(pack_proof)
 assert proof['schema']=='vc-r30-local-qualified-native-recovery-pack/1' and proof['previous']['sha256']==OLD and proof['pack']==rr and proof['changed']==TARGETS
 assert proof['entry_count']==1761 and proof['unchanged_payloads']==1759 and proof['uid_raw_exact'] and proof['all_notice_raw_exact'] and proof['all_generated_scene_raw_exact'] and proof['source_rows']==1768 and proof['source_changed']==2 and proof['web_browser_verified'] is False and proof['public'] is False
 pack_name=f"recovery-r30-{rr['sha256'][:16]}.pck"
 additions={}
 def clone(a,b,fn):additions[b]=fn((src/a).read_text()).encode()
 def html(s):
  s=once(s,'vc-static-config.js','vc-static-config-r30.js')
  s=once(s,'vc-compatibility-r29-host.js','vc-compatibility-r30-host.js')
  s=once(s,'vc-compat-expansion-r29-launch.js','vc-compat-expansion-r30-launch.js')
  s=once(s,'"index.pck":57980276',json.dumps(pack_name)+':'+str(rr['bytes']))
  s=once(s,'engine.startGame({','engine.startGame({\n            mainPack:'+json.dumps(pack_name)+',')
  return transform(s,'html',modules)
 def host(s):
  s=once(once(once(s,'compatibility-expansion-r29.html','compatibility-expansion-r30.html'),'vc-compatibility-r29-host.js','vc-compatibility-r30-host.js'),'vc-r29-host-qualification/1','vc-r30-host-qualification/1')
  s=once(s,'cfg.pck_sha256==="'+OLD+'"','cfg.pck_sha256==="'+rr['sha256']+'"&&cfg.prior_pck_sha256==="'+OLD+'"&&cfg.private_actual_native_recovery_resume_opt_in===true&&cfg.actual_native_recovery_pck_file==="'+pack_name+'"&&cfg.actual_native_recovery_pack_proof_sha256==="'+pr['sha256']+'"')
  return s
 def launch(s):
  s=once(s,'compatibility-expansion-r29-integrate.mjs','compatibility-expansion-r30-integrate.mjs')
  s=once(s,'R29_BUILD="r29"','R29_BUILD="r30"')
  s=bind_launch(s,rr,pr)
  return transform(s,'launch',modules)
 def integrate(s):
  return transform(once(once(s,'./compatibility-expansion-r29-scene.mjs','./compatibility-expansion-r30-scene.mjs'),'./compatibility-expansion-r29-console.mjs','./compatibility-expansion-r30-console.mjs'),'integrate',modules)
 def scene(s):return transform(s,'scene',modules)
 def console(s):return transform(s,'console',modules)
 clone('vc-static-config.js','vc-static-config-r30.js',lambda s:config(s,rr,pack_name,pr))
 clone('compatibility-expansion-r29.html','compatibility-expansion-r30.html',html)
 clone('vc-compatibility-r29-host.js','vc-compatibility-r30-host.js',host)
 clone('vc-compat-expansion-r29-launch.js','vc-compat-expansion-r30-launch.js',launch)
 clone('runtime/compatibility-expansion-r29-integrate.mjs','runtime/compatibility-expansion-r30-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r29-scene.mjs','runtime/compatibility-expansion-r30-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r29-console.mjs','runtime/compatibility-expansion-r30-console.mjs',console)
 for mod in modules:
  for n,b in getattr(mod,'overlay',lambda p:{})(src).items():
   if n in additions:raise ValueError('duplicate overlay '+n)
   additions[n]=b
 verifier='runtime/compatibility-native-recovery-host-r30.mjs'
 if verifier not in additions:additions[verifier]=Path(__file__).with_name('compatibility-native-recovery-host-r30.mjs').read_bytes()
 additions['assets/'+PROOF]=pack_proof.read_bytes()
 assert not set(additions)&set(files)
 dest.mkdir(parents=True,exist_ok=False);p.mkdir()
 for path in files:
  d=p/path;d.parent.mkdir(parents=True,exist_ok=True);os.link(src/path,d)
 for path,b in additions.items():
  d=p/path;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b);files[path]=record(b)
 os.link(pack,p/pack_name);files[pack_name]=rr
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v30-recovery',expansion_r30_provenance={'base_manifest_sha256':BASE,'additions':sorted([*additions,pack_name]),'prior_routes_exact':True,'prior_native_pack_exact':True,'current_native_pack':rr,'native_pack_proof':pr,'scope':'4P Timber; exact source lineage research only; no public host admission; live browser pending'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());m['file_count']=len(files)
 mf=dest/'manifest.json';mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':file_record(mf),'added':{n:files[n] for n in sorted([*additions,pack_name])}},indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base');a.add_argument('dest');a.add_argument('pack');a.add_argument('pack_proof');a.add_argument('--modules',nargs='+',default=['held_render','trace','resume','playability']);a=a.parse_args()
 apply(a.base,a.dest,a.pack,a.pack_proof,[importlib.import_module(m) for m in a.modules])
