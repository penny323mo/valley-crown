#!/usr/bin/env python3
"""Actual terminal front studio -> exact current four-player 831 source-only candidate.
Requires actual independent front visual admission; no public, no live HUD claim.
Args: base package, base manifest, exact source folder, studio refs folder, independent-selected-pin.json, out.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,io,shutil,subprocess
P,M,S,REF,IP,O=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes())
assert not O.exists()
raw=M.read_bytes();assert H(raw)=='a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2'
m=json.loads(raw);old=m['files'];assert m['schema']=='vc-private-current-829-armour-831-integrated-candidate/1' and m['file_count']==len(old)==831 and m['private'] and not m['public'] and not m['publish']
assert old['index.pck']=={'bytes':57967492,'sha256':'2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'}
assert {p.relative_to(P).as_posix():R(p.read_bytes())for p in P.rglob('*')if p.is_file()}==old
assert H(IP.read_bytes())=='b7ae13e7b4cfb4adfecda75f4e5848b6d77351b2d3e591563b19bb40f976cc32'
ip=J(IP);assert ip['schema']=='vc-independent-current-two-role-selected-studio-admission/1' and ip['private'] and not ip['public'] and ip['actual_human_card_silhouette_admitted'] and ip['actual_gpu_source_studio_pass'] and not ip['actual_live_hud'] and ip['selection']=={'cavalry-team0':'R1','armour-team0':'R2'}
add={};source_manifests={};source_receipts={};source_images={}
for arm_name in ('R1','R2'):
 vpin=ip['source_bundles'][arm_name];a,r,j=[J(REF/(arm_name+'-'+k+'.json')) for k in ('meta','run','job')];Z=REF/(arm_name+'.zip')
 assert r['id']==j['run_id']==a['workflow_run']['id']==vpin['run_id'] and r['head_sha']==a['workflow_run']['head_sha']==vpin['head_sha'] and r['conclusion']==j['conclusion']=='success' and j['id']==vpin['job_id'] and a['id']==vpin['artifact_id'] and not a['expired'] and a['digest']=='sha256:'+vpin['outer_sha256'] and a['size_in_bytes']==vpin['outer_bytes']
 assert R(Z.read_bytes())=={'bytes':vpin['outer_bytes'],'sha256':vpin['outer_sha256']}
 with zipfile.ZipFile(Z) as z:
  assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
  rr=z.read('actual/receipt.json');mr0=z.read('actual/role-portraits.json');wr=z.read('actual/actual-role-witness.json')
  assert R(rr)==vpin['receipt'] and R(mr0)==vpin['manifest'] and R(wr)==vpin['witness']=={'bytes':5847,'sha256':'69bad40bb7650822d602df3b956b2a49eaaeb244e7fa05d1a00ea189a5116df1'}
  q,p,w=map(json.loads,[rr,mr0,wr]);assert q['schema']=='vc-actual-current-two-role-transparent-studio-private/1' and q['complete'] and not q['errors'] and not q['public'] and not q['gameplay_screenshot'] and not q['actual_browser_live_hud']
  assert p['schema']=='vc-current-two-role-portrait-source/1' and p['private'] and not p['public'] and p['actual_source_render'] and p['actual_backend']=='webgpu' and not p['actual_browser_live_hud'] and not p['gameplay_screenshot'] and p['actual_signed_studio_receipt']==R(rr) and p['actual_role_witness']==R(wr)
  assert w['actual_native_paid_armour'] and w['actual_native_paid_horse'] and w['actual_live_inventory']['same_native_and_displayed'] and w['actual_live_inventory']['native']==w['actual_live_inventory']['shown']
  assert p['actual_mapper_native_rows']==[{'method':'command','action':'horse'},{'method':'grand_slot','action':'grand_armour'}] and set(p['entries'])==set(q['arms'])=={'cavalry-team0','armour-team0'}
  source_manifests[arm_name]=p;source_receipts[arm_name]=R(rr)
  for k in ('cavalry-team0','armour-team0'):
   v=p['entries'][k];a0=q['arms'][k];proof=v['proof'];assert a0['status']=='ACTUAL_ROLE_SOURCE_PORTRAIT_PRIVATE' and not a0['errors'] and proof==a0['proof'] and (proof.get('actual_studio_camera_direction')==[1,.55,1.15] if arm_name=='R2' else 'actual_studio_camera_direction' not in proof) and proof['actual_source_triangles']==(16717 if k.startswith('cavalry') else 6199) and proof['actual_gpu_queue_completed'] and proof['actual_source_materials_preserved'] and proof['actual_source_inventory_mapper'] and not proof['actual_browser_live_hud']
   n=k+'-current-webgpu.png';b=z.read('actual/'+n)
   assert v['file']=='icons/'+n and R(b)=={'bytes':v['bytes'],'sha256':v['sha256']}==vpin['images'][k] and a0['sha256']==v['sha256'] and a0['bytes']==v['bytes'] and b[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(b[16:20],'big')==int.from_bytes(b[20:24],'big')==256
   if ip['selection'][k]==arm_name:
    add['assets/portraits/icons/'+n]=b;source_images[k]=v
p=dict(source_manifests['R2']);p.pop('actual_signed_studio_receipt');p['actual_signed_studio_receipts']=source_receipts;p['actual_studio_selected_role_sources']=ip['selection'];p['actual_studio_selected_source_artifacts']={k:v['artifact_id'] for k,v in ip['source_bundles'].items()};p['entries']=source_images
assert source_manifests['R1']['license_refs']==source_manifests['R2']['license_refs']
mr=(json.dumps(p,sort_keys=True,indent=2)+'\n').encode();add['assets/portraits/role-portraits.json']=mr
for k,h in [('role-portrait-map.mjs','56fa5e60a58fea2f3b6e741ed574717266642f9b622118c12faf60cef3bff424'),('verified-command-portraits-roles.mjs','a8bc6721aa39e3657bad2af7fa7d8726cae4e79a58e979d14e47a102b4c101a6')]:
 b=(S/k).read_bytes();assert H(b)==h;add['runtime/'+k]=b
assert len(add)==5 and not set(add)&set(old)
# Existing seven source portraits plus stable remain exact byte-identical.
assert old['runtime/verified-command-portraits-stable.mjs']['sha256']=='a44cadbd29bd2f99384210afb1882292c492de3611f0b94a22c14a41505a93b7'
assert old['assets/portraits/command-portraits.json']['sha256']=='6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff'
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
changed={}
k='runtime/hosted-integrate.mjs';s=(P/k).read_text();assert H(s.encode())=='09f42ec35059e525ce4e1ab7458ce0f3b07fd22b39aa9a6f741911d2d2662100'
s=rep(s,'portraitManifestPin=null,','portraitManifestPin=null,rolePortraitManifestPin=null,')
s=rep(s,'verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});','verifiedPortraits=rolePortraitManifestPin?await (await import("./verified-command-portraits-roles.mjs")).loadVerifiedCommandPortraitsWithRoles({assetBase:portraitBase,manifestPin:portraitManifestPin,rolePortraitManifestPin}):await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});')
changed[k]=s.encode()
k='vc-launch.js';s=(P/k).read_text();assert H(s.encode())=='fd3e89ae973e685661a824f325da763ea611e282e4f43b34f2bbbca089b86b0f'
s=rep(s,'if(cfg.private_actual_native_ridge_art_opt_in===true)Object.defineProperty(host,','if(cfg.private_actual_current_role_portraits_opt_in!==undefined&&typeof cfg.private_actual_current_role_portraits_opt_in!=="boolean")throw Error("Invalid actual role portraits opt-in");\nif(cfg.private_actual_current_role_portraits_opt_in===true&&(cfg.private_actual_current_armour_source_opt_in!==true||cfg.public!==false||cfg.backend!=="webgpu"||cfg.pck_sha256!=="2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8"))throw Error("HOLD exact native admitted role portraits scope");\nif(cfg.private_actual_native_ridge_art_opt_in===true)Object.defineProperty(host,')
s=rep(s,'portraitManifestPin:{file:"command-portraits.json",bytes:cfg.assets["portraits/command-portraits.json"].bytes,sha256:cfg.assets["portraits/command-portraits.json"].sha256},','portraitManifestPin:{file:"command-portraits.json",bytes:cfg.assets["portraits/command-portraits.json"].bytes,sha256:cfg.assets["portraits/command-portraits.json"].sha256},rolePortraitManifestPin:cfg.private_actual_current_role_portraits_opt_in===true?{file:"role-portraits.json",...cfg.assets["portraits/role-portraits.json"]}:null,')
changed[k]=s.encode()
assets={k[7:]:R(b) for k,b in add.items() if k.startswith('assets/')}
k='assets/verified-assets.json';s=(P/k).read_text();assert H(s.encode())=='ad9c1e7616e5267b9be4c1812ed9fcb5174837e2d3a4de4578288fe080d4115b';v=json.loads(s);assert not set(assets)&set(v['files'])
v['files'].update(assets);v.update({'actual_current_two_role_portrait_source_manifest_sha256':H(mr),'actual_current_two_role_portrait_studio_scope':'actual transparent signed source studio only; live HUD pending','actual_current_two_role_portrait_studio_artifacts':{k:v['artifact_id']for k,v in ip['source_bundles'].items()},'actual_current_two_role_portrait_studio_receipts':source_receipts})
changed[k]=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
k='vc-static-config.js';s=(P/k).read_text();assert H(s.encode())=='e5e5a21b40528c4e93fb7bf2af5709ed42fdde2bbe976c274b283acda0473172';i=s.index('const q=')+8;end=s.index(';for(const');cfg=json.loads(s[i:end]);assert s[i:end]==json.dumps(cfg,separators=(',',':'),ensure_ascii=False) and cfg['private_actual_current_armour_source_opt_in'] and not cfg['public'] and not set(assets)&set(cfg['assets'])
cfg['assets'].update(assets);cfg['assets']['verified-assets.json']=R(changed['assets/verified-assets.json']);cfg['private_actual_current_role_portraits_opt_in']=True
changed[k]=(s[:i]+json.dumps(cfg,separators=(',',':'),ensure_ascii=False)+s[end:]).encode()
for k,b in {**add,**changed}.items():
 if k.endswith(('.js','.mjs')):
  p=subprocess.run(['node','--check','--input-type='+('module' if k.endswith('.mjs') else 'commonjs')],input=b,capture_output=True);assert p.returncode==0,(k,p.stderr)
new=dict(old);new.update({k:R(b)for k,b in {**add,**changed}.items()})
assert len(new)==836 and set(new)-set(old)==set(add) and {k for k in old if old[k]!=new[k]}==set(changed)
assert all(new[k]==v for k,v in old.items() if k.startswith('assets/portraits/'))
manifest={'schema':'vc-private-current-831-role-portraits-836-integration/1','private':True,'public':False,'publish':False,'base_manifest_sha256':H(raw),'actual_role_studio_source_qualified':True,'actual_role_studio_artifacts':{k:v['artifact_id']for k,v in ip['source_bundles'].items()},'actual_role_studio_receipts':source_receipts,'actual_role_studio_manifest_sha256':H(mr),'actual_role_studio_independent_pin_sha256':H(IP.read_bytes()),'actual_current_hud_raw_pending':True,'actual_no_role_combat_claim':True,'actual_cold_pending_separate':True,'actual_source_art_only':True,'file_count':len(new),'payload_bytes':sum(v['bytes']for v in new.values()),'changed':{k:{'before':old[k],'after':new[k]}for k in changed},'added':{k:new[k]for k in add},'files':new}
O.mkdir();dst=O/'package';shutil.copytree(P,dst)
for k,b in {**add,**changed}.items():p=dst/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
assert {p.relative_to(dst).as_posix():R(p.read_bytes())for p in dst.rglob('*')if p.is_file()}==new
(O/'manifest.json').write_bytes((json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode())
print('exact 836 source-only candidate',H((O/'manifest.json').read_bytes()),manifest['payload_bytes'])
