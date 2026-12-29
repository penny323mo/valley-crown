#!/usr/bin/env python3
"""Additive private R32 route, exact prior R31 closure and actual native export required."""
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
BASE='f8bf81474c083efd82a589e43749a89b4cf8e8122b151f1cb5ca0439a6469d89'
OLD='3f245f13a5e0fa7530b8b5924828d136c39cde83421ad3d51607852c3395c14c'
OLD_PACK='recovery-r30-3f245f13a5e0fa75.pck'
PROOF='current-native-deployment-r32/QUALIFICATION.json'
TARGET='frontier_team_match.gdc'
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def file_rec(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'exact source {a[:100]}: {s.count(a)}')
 return s.replace(a,b,1)
def load(p):
 spec=importlib.util.spec_from_file_location('r32_'+p.parent.name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def apply(base,dest,pack,proof_path,mods):
 b=Path(base);d=Path(dest);src=b/'package';p=d/'package';pack=Path(pack);proof_path=Path(proof_path)
 raw=(b/'manifest.json').read_bytes();assert rec(raw)['sha256']==BASE
 manifest=json.loads(raw);files=manifest['files'];assert set(files)=={f.relative_to(src).as_posix() for f in src.rglob('*') if f.is_file()}
 for path,r in files.items():
  if file_rec(src/path)!=r:raise ValueError('base closure mismatch '+path)
 assert files[OLD_PACK]['sha256']==OLD
 rr=file_rec(pack);pr=file_rec(proof_path);proof=json.loads(proof_path.read_bytes())
 assert proof['schema']=='vc-r32-local-qualified-native-occupancy-pack/1' and proof['previous']==files[OLD_PACK] and proof['previous_pack_sha_exact'] is True and proof['pack']==rr
 assert proof['changed']==[TARGET] and proof['entry_count']==1761 and proof['unchanged_payloads']==1760 and proof['source_rows']==1768 and proof['source_changed']==1 and proof['uid_raw_exact'] is True and proof['all_notice_raw_exact'] is True and proof['all_generated_scene_raw_exact'] is True and proof['web_browser_verified'] is False and proof['public'] is False
 pack_name='deployment-r32-'+rr['sha256'][:16]+'.pck';adds={}
 def transform(s,kind):
  for m in mods:
   f=getattr(m,'transform_'+kind,None)
   if f:s=f(s)
  return s
 def clone(old,new,kind,repls=(),extra=None):
  s=(src/old).read_text()
  for a,v in repls:s=once(s,a,v)
  if extra:s=extra(s)
  adds[new]=transform(s,kind).encode()
 def config(s):
  start='(()=>{const q=';end=';for(const p of Object.values(q.assets))';assert s.startswith(start) and s.count(end)==1
  i=s.index(end);q=json.loads(s[len(start):i]);assert q['pck_sha256']==OLD and q['actual_native_recovery_pck_file']==OLD_PACK and q['public'] is False
  # Keep R30 proof as a separate historical pin; the new exact pack gets its own evidence.
  q.update(pck_sha256=rr['sha256'],actual_native_recovery_pck_file=pack_name,r30_recovery_pck_sha256=OLD,actual_native_deployment_pack_proof_sha256=pr['sha256']);q['assets'][PROOF]=pr
  return start+json.dumps(q,ensure_ascii=False,separators=(',',':'))+s[i:]
 def host(s):
  assert s.count(OLD)==1 and s.count(OLD_PACK)==1
  s=s.replace(OLD,rr['sha256']).replace(OLD_PACK,pack_name)
  return once(s,'cfg.actual_native_recovery_pack_proof_sha256===','cfg.r30_recovery_pck_sha256==="'+OLD+'"&&cfg.actual_native_deployment_pack_proof_sha256==="'+pr['sha256']+'"&&cfg.actual_native_recovery_pack_proof_sha256===')
 def launch(s):
  # Exact previous evidence must match R30, not pretend the historical proof attests R32.
  s=once(s,'rp.pack.sha256!==cfg.pck_sha256','rp.pack.sha256!==cfg.r30_recovery_pck_sha256')
  assert s.count(OLD)==4,s.count(OLD);s=s.replace(OLD,rr['sha256'])
  gate=f'''\n const dep=await exactJSON("{PROOF}"),dp=dep.json;
 if(dep.sha256!=="{pr['sha256']}"||cfg.actual_native_deployment_pack_proof_sha256!==dep.sha256||dp.schema!=="vc-r32-local-qualified-native-occupancy-pack/1"||dp.previous.sha256!==cfg.r30_recovery_pck_sha256||dp.previous_pack_sha_exact!==true||dp.pack.sha256!==cfg.pck_sha256||dp.pack.bytes!=={rr['bytes']}||dp.entry_count!==1761||dp.unchanged_payloads!==1760||dp.source_rows!==1768||dp.source_changed!==1||dp.uid_raw_exact!==true||dp.all_notice_raw_exact!==true||dp.all_generated_scene_raw_exact!==true||JSON.stringify(dp.changed)!=='["{TARGET}"]'||dp.web_browser_verified!==false||dp.public!==false)throw Error("HOLD exact R32 deployment pack lineage");\n'''
  return once(s,' const countUnion=await exactJSON("current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json");',gate+' const countUnion=await exactJSON("current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json");')
 clone('vc-static-config-r31.js','vc-static-config-r32.js','config',extra=config)
 clone('compatibility-expansion-r31.html','compatibility-expansion-r32.html','html',[
 ('vc-static-config-r31.js','vc-static-config-r32.js'),('vc-compatibility-r31-host.js','vc-compatibility-r32-host.js'),('vc-compat-expansion-r31-launch.js','vc-compat-expansion-r32-launch.js'),(json.dumps(OLD_PACK)+':57983476',json.dumps(pack_name)+':'+str(rr['bytes'])),('mainPack:'+json.dumps(OLD_PACK),'mainPack:'+json.dumps(pack_name))])
 clone('vc-compatibility-r31-host.js','vc-compatibility-r32-host.js','host',[
 ('compatibility-expansion-r31.html','compatibility-expansion-r32.html'),('vc-compatibility-r31-host.js','vc-compatibility-r32-host.js'),('vc-r31-host-qualification/1','vc-r32-host-qualification/1')],host)
 clone('vc-compat-expansion-r31-launch.js','vc-compat-expansion-r32-launch.js','launch',[
 ('compatibility-expansion-r31-integrate.mjs','compatibility-expansion-r32-integrate.mjs'),('R29_BUILD="r31"','R29_BUILD="r32"')],launch)
 clone('runtime/compatibility-expansion-r31-integrate.mjs','runtime/compatibility-expansion-r32-integrate.mjs','integrate',[
 ('./compatibility-expansion-r31-scene.mjs','./compatibility-expansion-r32-scene.mjs'),('./compatibility-expansion-r31-console.mjs','./compatibility-expansion-r32-console.mjs')])
 clone('runtime/compatibility-expansion-r31-scene.mjs','runtime/compatibility-expansion-r32-scene.mjs','scene')
 clone('runtime/compatibility-expansion-r31-console.mjs','runtime/compatibility-expansion-r32-console.mjs','console')
 for m in mods:
  for n,bs in getattr(m,'overlay',lambda p:{})(src).items():
   if n in adds or n in files:raise ValueError('overlay conflicts '+n)
   adds[n]=bs
 adds['assets/'+PROOF]=proof_path.read_bytes();assert not set(adds)&set(files) and pack_name not in files
 d.mkdir(parents=True,exist_ok=False);p.mkdir()
 for path in files:
  o=p/path;o.parent.mkdir(parents=True,exist_ok=True);os.link(src/path,o)
 for path,bs in adds.items():
  o=p/path;o.parent.mkdir(parents=True,exist_ok=True);o.write_bytes(bs);files[path]=rec(bs)
 os.link(pack,p/pack_name);files[pack_name]=rr
 manifest.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v32-deployment',expansion_r32_provenance={'base_manifest_sha256':BASE,'additions':sorted([*adds,pack_name]),'prior_routes_exact':True,'prior_native_pack_exact':True,'current_native_pack':rr,'native_pack_proof':pr,'modules':[m.__name__ for m in mods],'scope':'4P Timber; exact private native candidate, no public host admission'})
 manifest['payload_bytes']=sum(x['bytes'] for x in files.values());manifest['file_count']=len(files)
 mf=d/'manifest.json';mf.write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':file_rec(mf),'added':{n:files[n] for n in sorted([*adds,pack_name])}},indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base');a.add_argument('dest');a.add_argument('pack');a.add_argument('proof');a.add_argument('modules',nargs='+');v=a.parse_args();apply(v.base,v.dest,v.pack,v.proof,[load(Path(p)) for p in v.modules])
