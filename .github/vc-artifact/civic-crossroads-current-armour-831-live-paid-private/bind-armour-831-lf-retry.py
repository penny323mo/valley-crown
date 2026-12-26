import pathlib,sys,json,hashlib,zipfile,io,shutil
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
R=lambda b:{'bytes':len(b),'sha256':H(b)}
BASE="a732bde5ec3c565d38181db9acb3a5424ed57c15cc57f42f72b3b7687ea9672d"
PCK={'bytes':57967492,'sha256':'2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'}
EXPECTED={
 'vc-launch.js':{'bytes':77717,'sha256':'fd3e89ae973e685661a824f325da763ea611e282e4f43b34f2bbbca089b86b0f'},
 'runtime/hosted-integrate.mjs':{'bytes':10986,'sha256':'09f42ec35059e525ce4e1ab7458ce0f3b07fd22b39aa9a6f741911d2d2662100'},
 'assets/verified-assets.json':{'bytes':41713,'sha256':'ad9c1e7616e5267b9be4c1812ed9fcb5174837e2d3a4de4578288fe080d4115b'},
 'assets/current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json':{'bytes':1403,'sha256':'99f93c754148750554b75c16beccc8f150c67c863ceb608ac2b744a1d3c9d7ca'},
 'vc-static-config.js':{'bytes':31276,'sha256':'e5e5a21b40528c4e93fb7bf2af5709ed42fdde2bbe976c274b283acda0473172'},
 'index.html':{'bytes':6107,'sha256':'b481818a26d6751c3969ee7ff7d2e1ec179886931d3e6e7dd0dc40b756c50c0b'},
 'runtime/dynamic-battle-scene.mjs':{'bytes':46902,'sha256':'ea3ed94b5d4310cefbe58817baee3ca2a1e689304bed9a5df611e4cb519b3199'},
 'runtime/current-live-armour-authority.mjs':{'bytes':4353,'sha256':'af939b3b15670b9bc33bdf2330a19ddbc60b0df7fc6aec708f0dfa0c14fdd538'}}
def zip_exact(p,bytes_,sha):
 b=p.read_bytes();assert R(b)=={'bytes':bytes_,'sha256':sha};z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
def verify_native(reference,proof):
 with zip_exact(reference,67485192,'bc543c07b08ae8c45a9c424e099d8ca300b9097630578807bd4754535f11413c') as z:
  a=z.read('reference/reference-audit.json');p=z.read('pack-audit.json');c=z.read('cache-application.json');i=z.read('reference/reference.zip')
  assert H(a)=='5987f1a753d542f549b709e9f778cd6e14948ddf21b77858fb61abf44ed4c2f7' and H(p)=='02aac578baece455767fbfd8b4f04b249b920f86cbff2ef4a866f5aac040bf20' and H(c)=='dd048fea1b5dda9d7b41274d5042240f1ecc6f8c9760fad999fe70eaba4bf885' and H(i)=='10e1bb86a3a0be1907397d9f2e969d0509a06afb6111c66a337842397bc07423'
  a,p=map(json.loads,[a,p]);assert a['entry_count']==1761 and p['changed_old_non_scene']==['frontier_v21_crossroads_webgpu_bridge.gdc'] and p['exact_other_old_entries']==1760 and p['old_uid_raw_records_exact'] and p['all_prior_46_scene_raw_exact'] and p['all_22_notice_bytes_unchanged'] and p['uid_count']==849 and not a['publish']
  assert a['source_manifest_sha256']=='7ab398ce52478cb5687b7bacb271fe32b453c28013abba78603a58ef24a15aa4'
 with zipfile.ZipFile(io.BytesIO(i)) as z:
  assert z.testzip() is None and len(z.namelist())==60;pack=z.read('index.pck');assert R(pack)==PCK and H(z.read('index.wasm'))=='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'
 with zip_exact(proof,183718,'018a5c25065215d56e96bab4847ddfaf4ea6dd8f6fd82b64bf11e04afc0ad2de') as z:
  ex=[n for n in z.namelist() if n.endswith('.exit')];assert len(ex)==289 and all(z.read(n).strip()==b'0' for n in ex)
  assert not any(any(q in z.read(n).decode(errors='replace') for q in ['SCRIPT ERROR','ERROR:','SHADER ERROR','Parse Error'])for n in z.namelist() if n.endswith('.log'))
  b=z.read('armour-compiled/actual/receipt.json');assert H(b)=='cb393ea421711d0c8dedcb9c921609c2ba9785c18bcce0886188d4640ed75333';r=json.loads(b);assert r['checks']==65 and not r['failures'] and r['actual_probe_deposit_observer_disconnected'] and r['actual_fixture_orderly_shutdown']
  c=z.read('armour-compiled/compiled-independent.json');assert H(c)=='7c554e97d03aac7bba79d066039432bdc4ea64adb2d5ecbb85d56783bd187aab' and json.loads(c)['actual_original_compiled_bridge_used']
  a=z.read('actual-ridge-compiled-replay/actual-replay-independent-audit.json');assert H(a)=='466f889d3e2d597d2289bb727e3b7406d43b0223c9a3230b809c01caa15df0e4' and json.loads(a)['actual_total_checks']==1833
 return pack
def verify_detached(path):
 with zip_exact(path,1351144,'2d6389e0c5b7a88d63981277b1b5fbe5886f12c1a2e9472b77eab48b53778cb3') as z:
  b=z.read('integrated-727-source-art-single-windows/actual/receipt.json');assert H(b)=='664f91eec4bdf56c547547aaf5cd264085245c915683da86d0bd2f4678bb2723';j=json.loads(b);a,c=j['arms']['baseline'],j['arms']['candidate']
  assert j['complete'] and not j['errors'] and not j['denied'] and a['sha']==c['sha']=='82debb96a30ab67d333437c95ec4ef26ebd5d040b2ea98a0674bd4786525caad' and a['actualNative']==c['actualNative']
  assert a['raw']['status']=='HOLD_UNSUPPORTED_VISIBLE_ASSETS' and [x['id'] for x in a['raw']['missing']]==['a:37','a:39'] and c['raw']['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and not c['raw']['missing']
  assert c['device']['actual_backend']=='webgpu' and c['device']['actual_gpu_queue_completed'] and not c['device']['device_lost'] and not c['device']['uncaptured_errors']
  q=j['checks'][0];assert q['actualExactNativeAndOtherSources'] and q['actualSignificantOutsideConservativeRoleShadow']==0 and [(x['id'],x['significant'])for x in q['actualRoleROIs']]==[(37,683),(39,636)]
def plan(base_manifest,overlay_rows):
 assert H(base_manifest)==BASE;j=json.loads(base_manifest);assert j['file_count']==829 and not j['public'] and not j['publish']
 old=j['files'];new=old|overlay_rows|{'index.pck':PCK}
 changed={k:{'prior':old[k],'candidate':new[k]}for k in new if k in old and old[k]!=new[k]};added={k:new[k] for k in new if k not in old}
 assert set(changed)=={'index.pck','index.html','vc-launch.js','vc-static-config.js','runtime/hosted-integrate.mjs','runtime/dynamic-battle-scene.mjs','assets/verified-assets.json'} and set(added)=={'runtime/current-live-armour-authority.mjs','assets/current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json'} and len(new)==831
 return {'schema':'vc-private-current-829-armour-831-integrated-candidate/1','base_manifest_sha256':BASE,'actual_new_native_official_pck':PCK,'actual_native_official_reference_artifact':17941966018,'actual_native_official_proof_artifact':17941781435,'actual_current_detached_artifact':17941163221,'actual_private_current_armour_source_opt_in':True,'actual_native_current_two_faction_role_source_qualified':True,'actual_current_two_faction_detached_webgpu_qualified':True,'actual_live_paid_render_pending':True,'actual_attack_pending':True,'private':True,'public':False,'publish':False,'file_count':len(new),'payload_bytes':sum(v['bytes']for v in new.values()),'changed':changed,'added':added,'files':new}
def payload(base,manifest,overlay,reference,proof,detached,out):
 assert not out.exists();raw=manifest.read_bytes();assert H(raw)==BASE;j=json.loads(raw);actual={p.relative_to(base).as_posix():R(p.read_bytes())for p in base.rglob('*')if p.is_file()};assert actual==j['files']
 entries={p.relative_to(overlay).as_posix():p.read_bytes()for p in overlay.rglob('*')if p.is_file()};assert set(entries)==set(EXPECTED)
 for k,b in entries.items():
  q=EXPECTED[k];assert H(b)==q['sha256']and (not q['bytes']or len(b)==q['bytes'])
 pack=verify_native(reference,proof);verify_detached(detached)
 candidate=plan(raw,{k:R(b)for k,b in entries.items()});out.mkdir();dst=out/'package';shutil.copytree(base,dst)
 for k,b in entries.items():
  x=dst/k;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 (dst/'index.pck').write_bytes(pack)
 assert {p.relative_to(dst).as_posix():R(p.read_bytes())for p in dst.rglob('*')if p.is_file()}==candidate['files']
 (out/'candidate-manifest.json').write_bytes((json.dumps(candidate,sort_keys=True,indent=2)+'\n').encode('utf-8'))
 assert candidate['payload_bytes']==160741538 and H((out/'candidate-manifest.json').read_bytes())=='a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2'
 print('ACTUAL exact private current 831 candidate',H((out/'candidate-manifest.json').read_bytes()),candidate['payload_bytes'])
if __name__=='__main__':payload(*(Path(x)for x in sys.argv[1:]))
