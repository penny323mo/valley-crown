#!/usr/bin/env python3
"""R354 only, exact content-stable PCK extents. No network/deploy. `plan` creates small metadata; materialize future explicit local only."""
from pathlib import Path
import argparse, hashlib, json, os, re, sys, tempfile, shutil, base64, subprocess
D=Path(__file__).resolve().parent;W=D.parent
CUR=Path('/tmp/vc-r354-native-adoption-stage');OLD_STAGE=Path('/tmp/vc-r346-native-adoption-stage');OLD=OLD_STAGE/'frontier-r346-native-playable-private-c268a485cd888c894f5e5d6407e3983bcb99c662d66a5d18ee5d1661f5f76e40.pck';OLD_RECEIPT='4d2dfe7432b1a7f618a891190c69a8b1ecf5d1b5ad231b115ad85cec0a450440';OLD_MANIFEST='1e5806010688eba7639e267279858200b528c69a665a7d3ccf15bf59f24a9579';PRIOR_PLAN=W/'vc-r351-r346-chunk-cache-source-prep/chunk-plan.json'
CUR_RECEIPT='701f8c9d13a3bce304aaaf6dd89295bc76eb25bb228552c9cc88227e1c9185c7';CUR_MANIFEST='5ab43f1371f55bc5a8a4699a8f65808e335adf3cb56251946b23a8218f3441a4';CUR_PACK='9bdd653326a22cb9fd838097e83e576126572ae51fb6cf33a01efe72fd485186';OLD_PACK='c268a485cd888c894f5e5d6407e3983bcb99c662d66a5d18ee5d1661f5f76e40'
INSPECT=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py');INSPECT_SHA='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db';SYNTH=W/'vc-r341-synthetic-cache-browser-actual/raw-browser-receipt.json';SYNTH_SHA='e5f5e1dd687717a7013d2458173b1cbbf8c5b3710725e878f188fe715c9a1e26';PREV=W/'vc-r329-release-chunk-prep'
MAX=32*1024**2; MIN=256*1024; BLOCK=1024**2; PREFIX='packs/sha256/';CHUNK_SCHEMA='vc-native-pck-anchor-chunks/1';ENGINE_SHA='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'
def need(ok,msg):
 if not ok:raise RuntimeError('HOLD: '+msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads(p.read_text())
def bjson(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def put(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists(),'fresh metadata '+str(p));p.write_bytes(x if isinstance(x,bytes) else bjson(x))
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(s):return 'sha256-'+base64.b64encode(bytes.fromhex(s)).decode()
def anchor_offsets(pack):
 need(sha(INSPECT)==INSPECT_SHA,'exact existing PCK directory parser');sys.path.insert(0,str(INSPECT.parent));from inspect_spacing_pck import Pack
 p=Pack(pack);data=sorted((v['offset'],name,v['bytes']) for name,v in p.entries.items());header=p.header['base'];end=p.header['directory_offset'];size=p.size
 need(data[0][0]==header and all(data[i-1][0]+data[i-1][2]<=data[i][0] for i in range(1,len(data))) and data[-1][0]+data[-1][2]<=end,'nonoverlap packed directory')
 # Header/directory independently hashed, stable start of content groups determined by resource path hash.
 # At most 32MiB: if a future resource itself crosses bound, split as needed.
 cuts=[0,header];prev=header
 for off,name,n in data:
  if off<=prev:continue
  while off-prev>MAX:prev+=MAX;cuts.append(prev)
  if (off-prev>=MIN and hashlib.sha256(name.encode('utf-8')).digest()[0]<8) or off-prev==MAX:
   cuts.append(off);prev=off
 while end-prev>MAX:prev+=MAX;cuts.append(prev)
 if end>prev:cuts.append(end)
 while size-cuts[-1]>MAX:cuts.append(cuts[-1]+MAX)
 cuts.append(size);need(len(cuts)==len(set(cuts)) and cuts==sorted(cuts) and len(cuts)<=1025,'bounded exact anchor extents')
 return cuts,p.header
def plan_extents(pack,expected,cuts,schema):
 whole=hashlib.sha256();rows=[]
 need(cuts[0]==0 and cuts[-1]==pack.stat().st_size,'complete pack extent')
 with pack.open('rb') as f:
  for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
   need(f.tell()==a and b>a,'exact contiguous extent');dig=hashlib.sha256();remain=b-a
   while remain:
    x=f.read(min(BLOCK,remain));need(bool(x),'actual extent not truncated');whole.update(x);dig.update(x);remain-=len(x)
   d=dig.hexdigest();rows.append({'index':i,'offset':a,'bytes':b-a,'sha256':d,'path':PREFIX+d+'.bin'})
  need(not f.read(1) and whole.hexdigest()==expected,'exact whole verified PCK')
 return {'schema':schema,'whole_sha256':expected,'whole_bytes':cuts[-1],'max_chunk_bytes':MAX,'chunk_path_prefix':PREFIX,'chunks':rows}
def anchored(pack,expected):
 cuts,header=anchor_offsets(pack);return plan_extents(pack,expected,cuts,CHUNK_SCHEMA)
def fixed(pack,expected):
 cuts=list(range(0,pack.stat().st_size,64*1024**2))+[pack.stat().st_size];return plan_extents(pack,expected,cuts,'vc-native-fixed64-comparison-only/1')
def reuse(old,current):
 a={r['sha256']:r['bytes'] for r in old['chunks']};shared=[r for r in current['chunks'] if a.get(r['sha256'])==r['bytes']];n=sum(x['bytes'] for x in shared)
 return {'shared_hash_and_size_count':len(shared),'shared_bytes':n,'current_cold_pack_bytes':current['whole_bytes'],'potential_warm_new_pack_bytes':current['whole_bytes']-n,'shared_fraction':n/current['whole_bytes'],'actual_network_reuse':False}
def patch(t,a,b):
 need(t.count(a)==1,'single exact anchor '+a[:60]);return t.replace(a,b,1)
def inputs():
 need(sha(CUR/'stage-receipt.json')==CUR_RECEIPT and sha(CUR/'native-only-manifest.json')==CUR_MANIFEST,'exact adopted R354 stage and manifest')
 need(sha(SYNTH)==SYNTH_SHA and get(SYNTH)['synthetic_only'] and not get(SYNTH)['actual_game'],'exact separate synthetic cache proof only')
 old=get(CUR/'stage-receipt.json');m=get(CUR/'native-only-manifest.json');need(old['pack_sha256']==CUR_PACK==m['pack']['sha256'] and old['manifest_sha256']==CUR_MANIFEST and old['transport_variant']==m['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and m['engine_glue']['sha256']==ENGINE_SHA and m['private'] and not m['public'],'exact R354 stage identity, private only')
 for n,r in old['files'].items():need(not(CUR/n).is_symlink() and row(CUR/n)==r,'exact stage file '+n)
 return old,m,CUR/m['pack']['path']
def plan():
 old,m,p=inputs();need(sha(OLD_STAGE/'stage-receipt.json')==OLD_RECEIPT and sha(OLD_STAGE/'native-only-manifest.json')==OLD_MANIFEST,'exact previous R346 adopted receipt and manifest');pm=get(OLD_STAGE/'native-only-manifest.json');need(pm['pack']['sha256']==OLD_PACK and OLD==OLD_STAGE/pm['pack']['path'],'exact prior R346 pack identity');c=anchored(p,CUR_PACK);o=anchored(OLD,OLD_PACK);need(sha(PRIOR_PLAN)=='fa73b87ba580f0248bc23a99256924f22c20fe27f1e6efc3f7c2ff93883afe69' and get(PRIOR_PLAN)==o,'reproduced previous independent R346 anchor plan');f=fixed(p,CUR_PACK);fo=fixed(OLD,OLD_PACK)
 need(all(0<x['bytes']<=MAX for x in c['chunks']) and len(c['chunks'])<=1024,'bounded browser chunk plan');put(D/'chunk-plan.json',c);put(D/'prior-r346-chunk-plan.json',o)
 # Patch exact current adopted boot, retaining generation/layout/args/authority and actual same-buffer MEMFS adoption, not optional unproven glue.
 boot=(CUR/'runtime/native-only-boot.mjs').read_text();helper=(D/'chunk-assembly.mjs').read_text();boot=patch(boot,'async function bytes(n,p){',helper+'\nasync function bytes(n,p){');boot=patch(boot,'let pack=await bytes(p.path,p);',"let pack=await assembleChunkedPack(m.pack_chunks,p,(cur,total)=>{if(bar){bar.max=total;bar.value=cur;} if(note){note.textContent='R354 · '+Math.floor(cur/total*100)+'%';note.style.display='block';}});")
 m['pack_chunks']=c;m['candidate_chunked_transport']=True;m['candidate_source_only']=True;m['candidate_actual_adopted_source_stage_sha256']=CUR_RECEIPT
 # Keep passive host metadata coherent with modified boot template. Only pins stripped exactly once for the source template.
 boot=patch(boot,"MANIFEST_SHA='"+CUR_MANIFEST+"'","MANIFEST_SHA=''");boot=patch(boot,'MANIFEST_BYTES='+str((CUR/'native-only-manifest.json').stat().st_size),'MANIFEST_BYTES=0')
 ph=get(CUR/'passive-host-source.json');prior_h=m['passive_host_source_sha256'];ph['boot_template_sha256']=h(boot.encode());ph['transport_candidate']='r354-anchor-chunk-source-only';newph=bjson(ph);new_h=h(newph);put(D/'candidate/passive-host-source.json',newph)
 host=(CUR/'runtime/r83-startup-admission.mjs').read_text();host=patch(host,"QUALIFIED_RENDER_SOURCE_SHA256='"+prior_h+"'","QUALIFIED_RENDER_SOURCE_SHA256='"+new_h+"'");host_bytes=host.encode();put(D/'candidate/runtime/r83-startup-admission.mjs',host_bytes)
 m['passive_host_source_sha256']=new_h;m['files']['runtime/r83-startup-admission.mjs']={'bytes':len(host_bytes),'sha256':h(host_bytes)};mf=bjson(m);mfsha=h(mf);put(D/'candidate/native-only-manifest.json',mf)
 boot=patch(boot,"MANIFEST_SHA=''","MANIFEST_SHA='"+mfsha+"'");boot=patch(boot,'MANIFEST_BYTES=0','MANIFEST_BYTES='+str(len(mf)));bb=boot.encode();put(D/'candidate/runtime/native-only-boot.mjs',bb)
 entry=(CUR/old['entry']).read_text();entry=patch(entry,sri(old['files']['runtime/native-only-boot.mjs']['sha256']),sri(h(bb)));put(D/'candidate'/old['entry'],entry.encode())
 unchanged={k:v for k,v in old['files'].items() if k not in {m['pack']['path'],old['entry'],'native-only-manifest.json','passive-host-source.json','runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs'}}
 need(unchanged[m['stem']+'.js']['sha256']==ENGINE_SHA,'exact original adopted engine retained');put(D/'candidate/release-files-required.json',unchanged)
 # Latest source template remains synthetic-tested scheme; unique mutable pointer and immutable content roots. Exact R329 source unchanged.
 latest={'schema':'vc-private-native-latest/1','private':True,'public':False,'version':'R354 private chunk candidate','manifest_sha256':mfsha,'manifest_bytes':len(mf),'pack_sha256':CUR_PACK,'release_path':'releases/'+mfsha+'/','entry':old['entry']};put(D/'latest-selector.candidate.json',latest)
 for name in ['latest-selector.source.mjs']:
  text=(PREV/name).read_text();put(D/'candidate/latest.mjs',text.encode())
 latestjs=D/'candidate/latest.mjs';put(D/'candidate/latest-index.html',('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>霧谷王旗</title><body style="margin:0;background:#13201c;color:#e9d9ae;display:grid;place-items:center;min-height:100dvh;font:16px sans-serif"><p id="latest-status" style="max-width:85vw;overflow-wrap:anywhere">正在確認最新遊戲版本…</p><script type="module" src="latest.mjs" integrity="'+sri(sha(latestjs))+'" crossorigin="anonymous"></script></body></html>').encode())
 for fpath in D.glob('candidate/**/*.mjs'):need(subprocess.run(['node','--check',str(fpath)],capture_output=True).returncode==0,'JS syntax '+str(fpath))
 r={'schema':'vc-r359-r354-anchor-release-cache-readonly/1','actual_r354_pack_sha256':CUR_PACK,'actual_r346_pack_sha256':OLD_PACK,'actual_r346_stage_sha256':OLD_RECEIPT,'actual_r346_adopted_manifest_sha256':OLD_MANIFEST,'actual_prior_anchor_plan_sha256':sha(PRIOR_PLAN),'actual_prior_anchor_plan_reproduced':True,'actual_r354_stage_sha256':CUR_RECEIPT,'actual_r354_adopted_manifest_sha256':CUR_MANIFEST,'actual_readonly_extent_hashes_verified':True,'actual_materialized_chunks':False,'actual_current_chunks':len(c['chunks']),'actual_prior_chunks':len(o['chunks']),'anchor_comparison':reuse(o,c),'fixed64_comparison':reuse(fo,f),'actual_synthetic_cache_witness_sha256':SYNTH_SHA,'synthetic_witness_not_game':True,'actual_cold_pack_bytes':c['whole_bytes'],'actual_wasm_bytes':m['wasm']['bytes'],'actual_cold_pack_wasm_bytes':c['whole_bytes']+m['wasm']['bytes'],'same_adopted_engine_sha256':ENGINE_SHA,'candidate_manifest_sha256':mfsha,'candidate_local_boot_syntax_pass':True,'exact_plan_sha256':sha(D/'chunk-plan.json'),'actual_browser':False,'actual_phone':False,'actual_public':False,'actual_ci':False,'actual_network_reuse':False,'files':{x.relative_to(D).as_posix():row(x) for x in D.rglob('*') if x.is_file() and '__pycache__' not in str(x) and x.name!='receipt.json'}};put(D/'receipt.json',r);print(json.dumps(r,sort_keys=True))
def materialize(pin,out):
 q=D/'chunk-plan.json';need(sha(q)==pin,'explicit exact local plan pin');old,m,p=inputs();c=get(q);need(c==anchored(p,CUR_PACK),'exact independently recomputed plan')
 out=out.resolve();need(out.is_relative_to(W) and out!=W and out.is_dir(),'explicit existing isolated workspace output only')
 store=out/PREFIX;need(not store.exists() or store.is_dir(),'valid chunk store');store.mkdir(parents=True,exist_ok=True);need(store.resolve()==store,'no symlink store')
 need(all(not(out/x['path']).is_symlink() for x in c['chunks']),'no chunk symlinks')
 for x in c['chunks']:
  dst=out/x['path'];need(not dst.exists() or row(dst)=={'bytes':x['bytes'],'sha256':x['sha256']},'no mismatched immutable output')
 new={x['sha256']:x['bytes'] for x in c['chunks'] if not (out/x['path']).exists()};need(shutil.disk_usage(out).free>=sum(new.values())+64*1024**2,'fresh local materialization disk guard')
 with p.open('rb') as src:
  for x in c['chunks']:
   dst=out/x['path'];
   if dst.exists():continue
   src.seek(x['offset']);fd,tmp=tempfile.mkstemp(dir=store,prefix='.verified-');rem=x['bytes'];dig=hashlib.sha256()
   try:
    with os.fdopen(fd,'wb') as f:
     while rem:
      data=src.read(min(BLOCK,rem));need(bool(data),'exact complete extent');f.write(data);dig.update(data);rem-=len(data)
    need(dig.hexdigest()==x['sha256'],'content SHA before link');os.link(tmp,dst);need(row(dst)=={'bytes':x['bytes'],'sha256':x['sha256']},'content SHA after link')
   finally:Path(tmp).unlink(missing_ok=True)
 need(all(row(out/x['path'])=={'bytes':x['bytes'],'sha256':x['sha256']} for x in c['chunks']),'verify all chunks');print('LOCAL_CHUNKS_ONLY',pin)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='cmd',required=True);sub.add_parser('plan');t=sub.add_parser('materialize');t.add_argument('pin');t.add_argument('out',type=Path);v=a.parse_args();plan() if v.cmd=='plan' else materialize(v.pin,v.out)
