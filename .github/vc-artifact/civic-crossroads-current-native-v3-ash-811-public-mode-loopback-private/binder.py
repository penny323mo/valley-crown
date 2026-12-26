#!/usr/bin/env python3
"""Dormant: exact 811 -> content-addressed public-mode preflight; no network or deployment."""
from pathlib import Path
import json,hashlib,sys,re,shutil,zipfile
P,M,A,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};C=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
mb=M.read_bytes();m=json.loads(mb);assert H(mb)=='74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873' and m['file_count']==811 and m['payload_bytes']==160028643 and not m['public'] and not m['publish']
pck='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294';assert m['files']['index.pck']['sha256']==pck
assert {x.relative_to(P).as_posix():R(x.read_bytes())for x in P.rglob('*')if x.is_file()}==m['files']
# Root final independent actual admission, NOT generated in this script. Prior 811 physical same-profile and actual core required.
ab=A.read_bytes();a=json.loads(ab)
assert a['schema']=='vc-actual-independent-811-private-playability-admission/1'
assert a['actual_private_manifest_sha256']==H(mb) and a['actual_pck_sha256']==pck and not a['public'] and not a['actual_physical_iphone'] and a['actual_public_mode_preflight_required'] is True
for k in ('actual_fresh_title_new','actual_webgpu_rendered','actual_raw_worker_selection_and_move','actual_single_paid_barracks','actual_four_native_displayed_three_phases','actual_mature_native_three_match','actual_typed_warm_save','actual_same_profile_physical_close_reopen_continue_resume','actual_legacy_slots_unchanged','actual_no_product_injection','actual_no_unexpected_safe_hold'):
 assert a[k] is True,k
assert re.fullmatch('[0-9a-f]{40}',a['actual_source_commit']) and re.fullmatch('[0-9a-f]{40}',a['actual_source_tree']) and re.fullmatch('[0-9a-f]{64}',a['actual_independent_receipt_sha256'])
# Exact existing asset scope retained; source asset provenance is not a claim all gameplay features individually tested.
assert a['actual_existing_source_qualification_preserved'] is True
assert a['actual_limited_trial_scope_approved'] is True and a['actual_scope_route']=={'route_id':'civic-crossroads-timber','count':4,'lineage':3}
assert type(a['actual_warehouse_paid_warm']) is bool and type(a['actual_mounted_live_gameplay']) is bool and type(a['actual_ash_live_gameplay']) is bool
# No artificial feature disable/change: all 811 private source flags preserved through explicit release authorization.
oldcfg=(P/'vc-static-config.js').read_text(encoding='utf-8');s=(P/'vc-launch.js').read_text(encoding='utf-8');dyn=(P/'runtime/dynamic-battle-scene.mjs').read_text(encoding='utf-8')
assert H(s.encode())=='5ee6e626d7238526cf9f5325f0f4abed4558e3945d55e4f320a425cca06af355' and H(dyn.encode())=='e2813d0112d430df23847e4fda6155f028e9a0aea7a892bf467765d929a158ce'
lead='(()=>{const q=';end=oldcfg.index(';for(const p of Object.values(q.assets))');cfg=json.loads(oldcfg[len(lead):end]);assert cfg['public'] is False and cfg['namespace']=='vc-three-v1' and cfg['backend']=='webgpu' and cfg['pck_sha256']==pck
features={k.removeprefix('private_actual_'):v for k,v in cfg.items()if k.startswith('private_actual_')}
assert features=={'mounted_live_opt_in':True,'native_construction_stage_opt_in':False,'native_construction_source_art_opt_in':True,'ash_live_opt_in':True,'native_construction_progress_art_opt_in':True,'completed_storehouse_opt_in':True,'original_warden_hall_opt_in':True}
scope={'id':'crossroads-timber4-v1','modes':[a['actual_scope_route']],'source_features':features,'tested_gameplay':{'single_paid_barracks':True,'same_profile_physical_warm_cold':True,'warehouse_paid_warm':a['actual_warehouse_paid_warm'],'mounted_live_gameplay':a['actual_mounted_live_gameplay'],'ash_live_gameplay':a['actual_ash_live_gameplay']},'actual_private_manifest_sha256':H(mb),'actual_prior_private_admission_sha256':H(ab),'actual_private_receipt_sha256':a['actual_independent_receipt_sha256'],'source_commit':a['actual_source_commit'],'source_tree':a['actual_source_tree'],'pck_sha256':pck,'physical_iphone_qualified':False}
for k in [k for k in cfg if k.startswith('private_actual_')]:del cfg[k]
cfg.update(schema='vc-static-current-qualified-public/1',public=True,actual_static_browser_pending=False,actual_public_mode_preflight_required=True,release_scope=scope)
def one(s,x,y):assert s.count(x)==1,x;return s.replace(x,y,1)
old='if(!cfg||cfg.schema!=="vc-static-current-timber-private-candidate/1"||cfg.backend!=="webgpu"||cfg.namespace!=="vc-three-v1"||cfg.public!==false||cfg.private_actual_native_construction_stage_opt_in!==false||cfg.private_actual_native_construction_source_art_opt_in!==true)throw Error("Invalid exact private static route config");'
assert s.count(old)==1
s=s.replace(old,'/* EXACT_RELEASE_MODE_GUARD */',1)
for name in features:s=s.replace('cfg.private_actual_'+name,'exactFeature('+json.dumps(name)+')')
assert 'cfg.private_actual_' not in s
new='''const exactPublicScope=Object.freeze('''+json.dumps(scope,separators=(',',':'))+''');
const exactPrivateMode=cfg?.schema==="vc-static-current-timber-private-candidate/1"&&cfg.public===false&&!Object.hasOwn(cfg,"release_scope");
const exactPublicMode=cfg?.schema==="vc-static-current-qualified-public/1"&&cfg.public===true&&cfg.actual_static_browser_pending===false&&cfg.actual_public_mode_preflight_required===true&&cfg.pck_sha256===exactPublicScope.pck_sha256&&JSON.stringify(cfg.release_scope)===JSON.stringify(exactPublicScope)&&!Object.keys(cfg).some(k=>k.startsWith("private_actual_"));
const exactFeature=k=>exactPublicMode?cfg.release_scope.source_features[k]:cfg["private_actual_"+k];
if(!cfg||cfg.backend!=="webgpu"||cfg.namespace!=="vc-three-v1"||exactPrivateMode===exactPublicMode||exactFeature("native_construction_stage_opt_in")!==false||exactFeature("native_construction_source_art_opt_in")!==true)throw Error("Invalid exact qualified static route config");'''
s=one(s,'/* EXACT_RELEASE_MODE_GUARD */',new)
# Separate dedicated project path. Content hash is checked in release manifest, not embedded circularly.
s=one(s,'if(base.origin!==location.origin||!base.pathname.endsWith("/"))','if(base.origin!==location.origin||!base.pathname.endsWith("/")||(exactPublicMode&&!/^\\/valley-crown-webgpu\\/webgpu\\/[0-9a-f]{64}\\/$/.test(base.pathname)))')
# Existing exact native asset hashes and receipt provenance checks stay unchanged; only route authorization broadened.
s=one(s,"if(cfg.public!==false||cfg.backend!=='webgpu'||cfg.namespace!=='vc-three-v1')throw Error('HOLD actual private Ash scope');","if(!(exactPrivateMode||exactPublicMode)||cfg.backend!=='webgpu'||cfg.namespace!=='vc-three-v1')throw Error('HOLD actual qualified Ash source scope');")
s=one(s,'return {actualPrivateLiveAshScope:true,sourceCatalogSha256','return {actualPrivateLiveAshScope:exactPrivateMode,actualQualifiedPublicLiveAshScope:exactPublicMode,sourceCatalogSha256')
s=one(s,'||cfg.public!==false||cfg.backend!=="webgpu")return null;','||!(exactPrivateMode||exactPublicMode)||cfg.backend!=="webgpu")return null;')
s=one(s,'return{actualPrivateLiveScope:true,horseBytes','return{actualPrivateLiveScope:exactPrivateMode,actualQualifiedPublicLiveScope:exactPublicMode,horseBytes')
dyn=one(dyn,'privateActualAshSource.actualPrivateLiveAshScope!==true','((privateActualAshSource.actualPrivateLiveAshScope===true)===(privateActualAshSource.actualQualifiedPublicLiveAshScope===true))')
dyn=one(dyn,'privateActualMountedSources.actualPrivateLiveScope!==true','((privateActualMountedSources.actualPrivateLiveScope===true)===(privateActualMountedSources.actualQualifiedPublicLiveScope===true))')
assert 'qualifiedTimber4Only:true' in s and 'allowLegacy:false' in s and 'Object.freeze({read:()=>structuredClone(' in s
tail=oldcfg[end:];tail=one(tail,';for(const p of Object.values(q.assets))',';const deepFreeze=o=>{if(o&&typeof o==="object"&&!Object.isFrozen(o)){for(const v of Object.values(o))deepFreeze(v);Object.freeze(o);}return o;};deepFreeze(q.release_scope);for(const p of Object.values(q.assets))')
delta={'vc-static-config.js':(lead+json.dumps(cfg,separators=(',',':'),ensure_ascii=False)+tail).encode(),'vc-launch.js':s.encode(),'runtime/dynamic-battle-scene.mjs':dyn.encode()}
for k,b in delta.items():__import__('subprocess').run(['node','--input-type=module','--check'] if k.endswith('.mjs') else ['node','--check'],input=b,check=True)
rows=[{'path':k,**(R(delta[k])if k in delta else v)}for k,v in sorted(m['files'].items())]
route=H(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii'))
assert len(rows)==811 and sum(x['bytes']for x in rows)<995000000
Out.mkdir();(Out/'package').mkdir()
for x in rows:
 k=x['path'];d=Out/'package'/k;d.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:d.write_bytes(delta[k])
 else:shutil.copyfile(P/k,d)
 assert R(d.read_bytes())=={n:x[n]for n in ('bytes','sha256')}
# This manifest is prospective public-mode preflight, not the final staging schema/admission.
manifest={'schema':'vc-content-addressed-public-route-files-preflight/1','namespace':'vc-three-v1','actual_private_scope_admitted':True,'public_mode_qualified':False,'public_deployment_pending':True,'native_pck_sha256':pck,'route_map_sha256':route,'file_count':len(rows),'bytes':sum(x['bytes']for x in rows),'files':rows}
(Out/'prospective-public-route-manifest.json').write_bytes(C(manifest))
print('Public-mode preflight only; route map',route, 'files',len(rows),'bytes',manifest['bytes'])
