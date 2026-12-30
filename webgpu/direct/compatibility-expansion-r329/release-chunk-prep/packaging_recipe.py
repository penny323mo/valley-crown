#!/usr/bin/env python3
"""Private source-only R329 chunked transport candidate; no network or deployment.
Default plan computes exact chunk receipts without writing large chunks.
Future explicit materialize command writes only verified local immutable chunks.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,tempfile,base64,subprocess
D=Path(__file__).resolve().parent;W=D.parent
PACK=Path('/tmp/vc-r329-native-export-artifacts/output/frontier-r329-native-playable-private.pck')
STAGE=Path('/tmp/vc-r329-native-original-stage');PREP=W/'vc-r329-split-private-six-web-prep'
PACK_SHA='4dd3884007ce5d820bf6c0545cad502fbd6fc85a323d7027f0b04e3398317d55'
STAGE_SHA='9ebea7db69418bd766fcc8694ecd70b1916942ca87865e266c1b4cd0efd4af60'
ENGINE_SHA='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981'
BOOT_SHA='9f21bf83d414926bf6028bd61b161be407985fe151c00fb153929d1ae4dfcdcc'
ENTRY='frontier-four-r329-native-playable-private.html';JS='frontier-r329-native-playable-private.js'
CHUNK=64*1024**2;BLOCK=1024**2
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def plan_chunks(path):
 need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=512*1024**2,'exact bounded prior local pack')
 whole=hashlib.sha256();rows=[];offset=0;size=path.stat().st_size
 with path.open('rb') as f:
  while offset<size:
   count=min(CHUNK,size-offset);left=count;ch=hashlib.sha256()
   while left:
    data=f.read(min(BLOCK,left));need(bool(data),'truncated prior pack');whole.update(data);ch.update(data);left-=len(data)
   x=ch.hexdigest();rows.append({'index':len(rows),'offset':offset,'bytes':count,'sha256':x,'path':'packs/sha256/'+x+'.bin'});offset+=count
  need(not f.read(1),'actual prior pack length exact')
 need(whole.hexdigest()==PACK_SHA,'exact whole prior R329 PCK')
 return {'schema':'vc-native-pck-chunks/1','chunk_bytes':CHUNK,'whole_sha256':whole.hexdigest(),'whole_bytes':size,'chunk_path_prefix':'packs/sha256/','chunks':rows}
def make_plan():
 need(sha(STAGE/'stage-receipt.json')==STAGE_SHA and sha(STAGE/JS)==ENGINE_SHA and sha(PREP/'native-only-boot.template.mjs')==BOOT_SHA,'exact actual prior private stage, engine and boot template')
 old=get(STAGE/'stage-receipt.json');m=get(STAGE/'native-only-manifest.json')
 need(old['pack_sha256']==PACK_SHA and old['manifest_sha256']==sha(STAGE/'native-only-manifest.json') and m['pack']['sha256']==PACK_SHA and m['pack']['bytes']==PACK.stat().st_size and m['private'] and not m['public'],'exact prior stage manifest scope')
 c=plan_chunks(PACK);dump(D/'chunk-plan.json',c)
 # Independently audit engine behavior before optionally adding exact PCK-only adoption.
 engine=(STAGE/JS).read_text()
 before='FS.writeFile(path,new Uint8Array(buffer))'
 need(engine.count(before)==1 and 'buffer:pathOrBuffer' not in engine and 'buffer: pathOrBuffer' in engine and 'buffer = new Uint8Array(pathOrBuffer)' in engine and 'me.rtenv[\'copyToFS\'](file.path, file.buffer)' in engine,'actual engine preloader retains ArrayBuffer object and FS copy boundary')
 need('writeFile(path,data,opts={})' in engine and 'FS.write(stream,data,0,data.byteLength,undefined,opts.canOwn)' in engine and 'if(buffer.buffer===HEAP8.buffer){canOwn=false}' in engine and 'node.contents=buffer.subarray(offset,offset+length)' in engine and 'node.contents=buffer.slice(offset,offset+length)' in engine,'actual engine MEMFS canOwn implementation and old full-copy fallback')
 synthetic=m['pack']['path'];need(re.fullmatch(r'frontier-r329-native-playable-private-[0-9a-f]{64}\.pck',synthetic) and PACK_SHA in synthetic,'exact synthetic PCK native filesystem path')
 # Optional source candidate ONLY: exact PCK path/length/ArrayBuffer, fail
 # closed on mismatch; all other FS writes retain the original statement.
 after='if(path==='+json.dumps(synthetic)+'){if(!(buffer instanceof ArrayBuffer)||buffer.byteLength!=='+str(c['whole_bytes'])+')throw Error("exact private PCK adoption extent held");const view=new Uint8Array(buffer);if(view.buffer===HEAP8.buffer)throw Error("private PCK must not alias WASM heap");FS.writeFile(path,view,{canOwn:true});const adopted=FS.lookupPath(path).node;if(!adopted.contents||adopted.contents.buffer!==buffer||adopted.contents.byteOffset!==0||adopted.usedBytes!==view.byteLength)throw Error("private PCK same-buffer adoption held");Object.defineProperty(globalThis,"ValleyCrownR329PrivateChunkAdoption",{value:Object.freeze({sameBuffer:true,bytes:view.byteLength,path:path}),writable:false,configurable:false})}else{'+before+'}'
 patched=engine.replace(before,after);need(patched.count(after)==1 and patched.replace(after,before)==engine,'exact reversible engine PCK-only optional replacement')
 pengine=D/'candidate'/JS;pengine.write_text(patched)
 dump(D/'optional-engine-adoption-patch.json',{'schema':'vc-r329-private-chunk-adoption-source-only/1','exact_prior_engine_sha256':ENGINE_SHA,'candidate_engine_sha256':sha(pengine),'before_exact_substring':before,'after_exact_substring':after,'exact_reversible':True,'actual_runtime_adoption_verified':False,'actual_engine_preloader_retains_array_buffer':True,'actual_original_memfs_default_copy_expected':True,'candidate_only_exact_synthetic_pack_path':synthetic,'candidate_exact_pack_bytes':c['whole_bytes'],'candidate_canOwn_only_when_nonWASM_arraybuffer':True,'candidate_actual_FS_node_identity_assertion':True})
 template=(PREP/'native-only-boot.template.mjs').read_text();inject=(D/'chunk-assembly.source.mjs').read_text()
 anchor="async function bytes(n,p){"
 need(template.count(anchor)==1 and template.count('let pack=await bytes(p.path,p);')==1,'exact native boot patch anchors')
 # Insert pure chunk helper before original local bytes() function. No
 # new module imports, engine command authority or renderer logic.
 template=template.replace(anchor,inject+'\n'+anchor)
 template=template.replace('let pack=await bytes(p.path,p);','''if(note){note.textContent='R329 · SHA-256 '+p.sha256;note.style.display='block';note.style.overflowWrap='anywhere';}
  let pack=await assembleChunkedPack(m.pack_chunks,p,(cur,total)=>{if(bar){bar.max=total;bar.value=cur;}if(note)note.textContent='R329 · SHA-256 '+p.sha256+' · '+Math.floor(cur/total*100)+'%';});''')
 # Per-release immutable metadata currently original private only. Pin
 # current release manifest exact bytes in boot, then SRI in entry.
 bt=D/'chunked-native-boot.template.mjs';bt.write_text(template)
 hostsource={'host_template_sha256':sha(PREP/'host.template.mjs'),'attest_module_sha256':sha(PREP/'r65-frame-attest.mjs'),'boot_template_sha256':sha(bt),'scope':'native packet readback only; no render/lease/commands; private chunk candidate'}
 ph=D/'candidate/passive-host-source.json';dump(ph,hostsource);hsrc=sha(ph)
 host=(PREP/'host.template.mjs').read_text()
 for key,val in [('QUALIFIED_PACK_SHA256',PACK_SHA),('QUALIFIED_ROUTE_PROOF_SHA256',m['native_art_proof_sha256']),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=key+"=''";need(host.count(marker)==1,'exact host pin anchor');host=host.replace(marker,key+"='"+val+"'")
 hostpath=D/'candidate/runtime/r83-startup-admission.mjs';hostpath.write_text(host)
 for n in ['r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs','r161-canvas-budget.mjs']:
  shutil.copy2(STAGE/'runtime'/n,D/'candidate/runtime'/n)
 m['passive_host_source_sha256']=hsrc;m['files']['runtime/r83-startup-admission.mjs']=row(hostpath);m['pack_chunks']=c;m['candidate_chunked_transport']=True;m['candidate_optional_memfs_adoption_engine_sha256']=sha(pengine);m['candidate_original_engine_sha256']=ENGINE_SHA
 manifest=D/'candidate/native-only-manifest.json';dump(manifest,m);msha=sha(manifest)
 boot=D/'candidate/runtime/native-only-boot.mjs'
 boot.write_text(template.replace("MANIFEST_SHA=''","MANIFEST_SHA='"+msha+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(manifest.stat().st_size)))
 entry=(STAGE/ENTRY).read_text()
 # Original engine route preserved by default; optional exact private
 # adoption variant is explicitly separate and never installed in stage.
 old_integrity=sri(STAGE/'runtime/native-only-boot.mjs');need(entry.count(old_integrity)==1,'exact original boot SRI')
 original_engine_entry=entry.replace(old_integrity,sri(boot))
 ep=D/'candidate'/ENTRY;ep.write_text(original_engine_entry)
 adoption_entry=D/'candidate/optional-adoption-entry.html';engine_integrity=sri(STAGE/JS);need(original_engine_entry.count(engine_integrity)==1,'exact original engine SRI')
 adoption_entry.write_text(original_engine_entry.replace(engine_integrity,sri(pengine)))
 # The optional adoption engine file is a candidate, NOT default. Keep
 # original filename/content in default candidate entry when materializing.
 patched_path=D/'candidate/optional-adoption-engine.js';pengine.rename(patched_path)
 shutil.copy2(STAGE/JS,pengine)
 # Rewrite optional entry script src only to the candidate-specific
 # filename while cfg executable remains original stem for exact WASM.
 text=adoption_entry.read_text();need(text.count('src="'+JS+'"')==1,'exact engine script src')
 adoption_entry.write_text(text.replace('src="'+JS+'"','src="optional-adoption-engine.js"'))
 # latest selector initially points only to default immutable entry;
 # optional adoption remains separate for future private runtime proof.
 latest={'schema':'vc-private-native-latest/1','private':True,'public':False,'version':'R329 private chunk candidate','manifest_sha256':msha,'manifest_bytes':manifest.stat().st_size,'pack_sha256':PACK_SHA,'release_path':'releases/'+msha+'/','entry':ENTRY}
 dump(D/'latest-selector.candidate.json',latest)
 latest_src=D/'candidate/latest.mjs';shutil.copy2(D/'latest-selector.source.mjs',latest_src)
 (D/'candidate/latest-index.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>霧谷王旗</title><body style="margin:0;background:#13201c;color:#e9d9ae;display:grid;place-items:center;min-height:100dvh;font:16px sans-serif"><p id="latest-status" style="max-width:85vw;overflow-wrap:anywhere">正在確認最新遊戲版本…</p><script type="module" src="latest.mjs" integrity="'+sri(latest_src)+'" crossorigin="anonymous"></script></body></html>')
 for js in [latest_src,boot,patched_path,pengine]:need(subprocess.run(['node','--check',str(js)],capture_output=True).returncode==0,'source-only JS syntax '+js.name)
 files={p.relative_to(D).as_posix():row(p) for p in D.rglob('*') if p.is_file() and p.name not in ['receipt.json'] and not p.name.endswith('.pyc')}
 receipt={'schema':'vc-r329-private-chunked-release-readiness-source-only/1','actual_original_pack_sha256':PACK_SHA,'actual_original_pack_bytes':c['whole_bytes'],'actual_original_stage_receipt_sha256':STAGE_SHA,'actual_original_engine_sha256':ENGINE_SHA,'actual_original_boot_template_sha256':BOOT_SHA,'actual_chunk_hashes_readonly_computed':True,'actual_chunk_files_generated':False,'actual_chunk_plan_sha256':sha(D/'chunk-plan.json'),'candidate_manifest_sha256':msha,'candidate_release_path':latest['release_path'],'candidate_entry_sha256':sha(ep),'candidate_boot_sha256':sha(boot),'candidate_latest_selector_sha256':sha(D/'latest-selector.candidate.json'),'candidate_optional_adoption_engine_sha256':sha(patched_path),'candidate_optional_adoption_entry_sha256':sha(adoption_entry),'candidate_default_engine_unchanged':sha(pengine)==ENGINE_SHA,'candidate_optional_adoption_actual_runtime_verified':False,'actual_original_engine_memfs_implicit_full_copy_expected':True,'candidate_one_explicit_full_pck_allocation':True,'candidate_webcrypto_internal_copy_unverified':True,'actual_browser_cache_reuse_unverified':True,'actual_initial_cache_miss_pack_transfer_bytes':c['whole_bytes'],'actual_wasm_and_other_transfer_additional':True,'actual_original_wasm_bytes':m['wasm']['bytes'],'actual_original_pack_plus_wasm_payload_bytes':c['whole_bytes']+m['wasm']['bytes'],'actual_original_stage_total_file_bytes':sum(x['bytes'] for x in old['files'].values()),'official_github_limits_verified_by_parent':{'individual_git_file_limit_MiB':100,'published_pages_site_limit_GB':1,'soft_monthly_pages_bandwidth_GB':100,'git_lfs_supported_with_pages':False,'official_docs':['https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository','https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits','https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage']},'candidate_latest_no_store_unique_mutable_selector_query':True,'candidate_hash_addressed_chunks_stable_urls':True,'actual_github_pages_origin_cache_behavior_unverified':True,'actual_current_pages_bandwidth_and_storage_unverified':True,'actual_export':False,'actual_stage':False,'actual_browser':False,'actual_public_deploy':False,'public':False,'private':True,'files':files}
 dump(D/'receipt.json',receipt);print(sha(D/'receipt.json'))
def materialize(plan_sha,out):
 # Future explicit authorized local operation only. This command was NOT
 # invoked in the source-only preparation. No network/push/deploy ever.
 q=D/'chunk-plan.json';need(sha(q)==plan_sha,'exact approved local chunk plan hash')
 plan=get(q);need(plan==plan_chunks(PACK),'fresh exact original and plan')
 out=out.resolve();need(out.is_relative_to(W) and out!=W,'explicit scratch-only output')
 need(out.exists() and out.is_dir(),'explicit existing output directory')
 target=out/'packs/sha256';target.mkdir(parents=True,exist_ok=True)
 need(target.resolve()==target and not target.is_symlink(),'no symlink chunk store')
 remaining=0
 for r in plan['chunks']:
  dst=out/r['path'];need(not dst.is_symlink(),'no chunk symlink')
  if dst.exists():need(dst.stat().st_size==r['bytes'] and sha(dst)==r['sha256'],'existing immutable chunk mismatched; no overwrite')
  else:remaining+=r['bytes']
 need(shutil.disk_usage(out).free>=remaining+64*1024**2,'fresh local chunk generation disk headroom')
 with PACK.open('rb') as src:
  for r in plan['chunks']:
   src.seek(r['offset']);dst=out/r['path']
   if dst.exists():continue
   fd,temp=tempfile.mkstemp(prefix='.verified-',dir=target)
   try:
    left=r['bytes'];digest=hashlib.sha256()
    with os.fdopen(fd,'wb') as f:
     while left:
      data=src.read(min(left,BLOCK));need(bool(data),'truncated source chunk');f.write(data);digest.update(data);left-=len(data)
    need(digest.hexdigest()==r['sha256'] and Path(temp).stat().st_size==r['bytes'],'exact chunk output')
    os.link(temp,dst);need(sha(dst)==r['sha256'],'exact immutable chunk committed')
   finally:
    if Path(temp).exists():Path(temp).unlink()
 need(all(row(out/r['path'])=={'bytes':r['bytes'],'sha256':r['sha256']} for r in plan['chunks']),'all actual local chunks exact')
 print('LOCAL_CHUNKS_VERIFIED_ONLY',plan_sha)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 sub.add_parser('plan');q=sub.add_parser('materialize');q.add_argument('exact_plan_sha');q.add_argument('local_output',type=Path)
 a=p.parse_args()
 if a.action=='plan':make_plan()
 else:materialize(a.exact_plan_sha,a.local_output)
