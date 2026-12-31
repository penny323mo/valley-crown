#!/usr/bin/env python3
"""Freeze small exact R361 entry-stable transport source; no chunks or PCK written."""
from pathlib import Path
import hashlib,base64,json,sys,subprocess
D=Path(__file__).resolve().parent;W=D.parent
BASE=W/'vc-r359-r354-chunk-cache-source-prep'
PLAN=W/'vc-r366-r361-entry-stable-cache-prep'
CUR=Path('/tmp/vc-r361-native-adoption-stage')
CUR_STAGE='357919b5c850d796c921866d48ad75535a785a0d95fc0c753a429cbb759d79f6'
CUR_MANIFEST='b4a5ca9cde05998c0aef213b0899a53944baa343fbb962d043fc4615f5b6b4ea'
CUR_PACK='9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5'
PLAN_RECEIPT='323786f1528629ceaa44715216de3916424c8413b5bb2f0ca9b4613eb856c040'
PLAN_STREAM='181a1c1737065ada5bda694359d7b8e4aebe46cff8b8eb700acbfa6d834cc31f'
PLAN_SHA='e3df6c62cb2ed2d86df9b5fe3aeb819455c21d03cfedbcb98d9bbb53821afa7e'
HELPER_SHA='bc651a76d5e7864984608ea0e8962ec737f4ec74b2dd853698fb9b47c91fdfa6'
ASSEMBLER_SHA='3979e4f10e7b92643f0fa5f64e29d5d48f1f93397387d1312c70c5ef44564059'
LATEST_SHA='6bb65ece4f40d9d9291401fbe43b73edf70c3c3c09a86621718d31b3147a7e36'
def need(v,m):
 if not v:raise RuntimeError('HOLD: '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def get(p):return json.loads(p.read_text())
def bjson(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def put(path,x):
 p=D/path;p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists(),'fresh '+str(p))
 p.write_bytes(x if isinstance(x,bytes) else bjson(x))
def patch(s,a,b):
 need(s.count(a)==1,'exact one source patch '+a[:70])
 return s.replace(a,b,1)
def sri(s):return 'sha256-'+base64.b64encode(bytes.fromhex(s)).decode()
def inputs():
 need(sha(CUR/'stage-receipt.json')==CUR_STAGE and sha(CUR/'native-only-manifest.json')==CUR_MANIFEST,'exact R361 adopted stage')
 need(sha(PLAN/'receipt.json')==PLAN_RECEIPT and sha(PLAN/'actual-entry-stable-stream-reconstruction.json')==PLAN_STREAM and sha(PLAN/'r361-entry-stable-plan.json')==PLAN_SHA,'exact measured entry-stable plan chain')
 need(sha(BASE/'chunk-assembly.mjs')==HELPER_SHA and sha(BASE/'assemble_local_release.py')==ASSEMBLER_SHA,'exact existing helper and assembler')
 s=get(CUR/'stage-receipt.json');m=get(CUR/'native-only-manifest.json')
 need(s['private'] and not s['public'] and m['private'] and not m['public'] and s['transport_variant']==m['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and s['pack_sha256']==m['pack']['sha256']==CUR_PACK,'native private identity')
 for n,r in s['files'].items():need(not(CUR/n).is_symlink() and row(CUR/n)==r,'exact stage file '+n)
 c=get(PLAN/'r361-entry-stable-plan.json')
 need(c['schema']=='vc-native-pck-entry-stable-chunks/1' and c['whole_sha256']==CUR_PACK and c['whole_bytes']==m['pack']['bytes'] and len(c['chunks'])==128,'exact plan')
 return s,m,c
def helper():
 t=(BASE/'chunk-assembly.mjs').read_text()
 t=patch(t,"const CHUNK_SCHEMA='vc-native-pck-anchor-chunks/1';","const CHUNK_SCHEMAS=new Set(['vc-native-pck-anchor-chunks/1','vc-native-pck-entry-stable-chunks/1']);\nconst CHUNK_CONCURRENCY=2;")
 t=patch(t,'c.schema===CHUNK_SCHEMA','CHUNK_SCHEMAS.has(c.schema)')
 t=patch(t,'async function fetchChunkInto(row,target,deadline,onProgress){','async function fetchChunkInto(row,target,deadline,packSignal,onDelta){')
 t=patch(t,'const u=chunkLocal(row.path),ac=new AbortController();','const u=chunkLocal(row.path),ac=new AbortController();\n ck(!packSignal.aborted,\'pack already aborted\');')
 t=patch(t,'let reader=null,received=0;',"""let reader=null,received=0;
 const abortPack=()=>ac.abort();
 packSignal.addEventListener('abort',abortPack,{once:true});
 if(packSignal.aborted)ac.abort();""")
 t=patch(t,'// No retry, Range request, parallel fetch, or service worker.','// No retry, Range request, fallback version or service worker.\n  // At most two disjoint streams share the one engine-bound buffer.')
 t=patch(t,'onProgress?.(row.offset+received,target.byteLength);','onDelta(value.byteLength);')
 t=patch(t,"ck(!ac.signal.aborted&&performance.now()<deadline,'actual chunk deadline after verification');","ck(!ac.signal.aborted&&!packSignal.aborted&&performance.now()<deadline,'actual chunk deadline after verification');")
 t=patch(t,'clearTimeout(timer);','clearTimeout(timer);\n  packSignal.removeEventListener(\'abort\',abortPack);')
 t=patch(t,'for(const row of c.chunks)await fetchChunkInto(row,target,deadline,onProgress);',"""const controller=new AbortController();
 let next=0,received=0,firstError=null;
 const onDelta=n=>{received+=n;ck(received<=p.bytes,'bounded aggregate stream bytes');onProgress?.(received,p.bytes);};
 async function worker(){
  try{
   while(!controller.signal.aborted){
    const i=next++;if(i>=c.chunks.length)return;
    await fetchChunkInto(c.chunks[i],target,deadline,controller.signal,onDelta);
   }
  }catch(e){
   if(firstError===null)firstError=e;
   controller.abort();
   throw e;
  }
 }
 const outcomes=await Promise.allSettled(Array.from({length:Math.min(CHUNK_CONCURRENCY,c.chunks.length)},()=>worker()));
 if(firstError!==null)throw firstError;
 ck(!controller.signal.aborted&&outcomes.every(x=>x.status==='fulfilled')&&received===p.bytes,'complete bounded concurrent streams');""")
 return t
def prepare():
 s,m,c=inputs()
 hh=helper();put('chunk-assembly.mjs',hh.encode());put('chunk-plan.json',c)
 boot=(CUR/'runtime/native-only-boot.mjs').read_text()
 boot=patch(boot,'async function bytes(n,p){',hh+'\nasync function bytes(n,p){')
 boot=patch(boot,'let pack=await bytes(p.path,p);',"""let pack=await assembleChunkedPack(m.pack_chunks,p,(cur,total)=>{if(bar){bar.max=total;bar.value=cur;}if(note){note.textContent='R361 · '+Math.floor(cur/total*100)+'%';note.style.display='block';}});""")
 boot=patch(boot,"MANIFEST_SHA='"+CUR_MANIFEST+"'","MANIFEST_SHA=''")
 boot=patch(boot,'MANIFEST_BYTES='+str((CUR/'native-only-manifest.json').stat().st_size),'MANIFEST_BYTES=0')
 m['pack_chunks']=c;m['candidate_chunked_transport']=True;m['candidate_source_only']=True;m['candidate_actual_adopted_source_stage_sha256']=CUR_STAGE;m['candidate_entry_stable_plan_receipt_sha256']=PLAN_RECEIPT
 ph=get(CUR/'passive-host-source.json');prior_h=m['passive_host_source_sha256'];ph['boot_template_sha256']=h(boot.encode());ph['transport_candidate']='r361-entry-stable-bounded-2-source-only';newph=bjson(ph);new_h=h(newph);put('candidate/passive-host-source.json',newph)
 host=(CUR/'runtime/r83-startup-admission.mjs').read_text()
 host=patch(host,"QUALIFIED_RENDER_SOURCE_SHA256='"+prior_h+"'","QUALIFIED_RENDER_SOURCE_SHA256='"+new_h+"'")
 host_bytes=host.encode();put('candidate/runtime/r83-startup-admission.mjs',host_bytes)
 m['passive_host_source_sha256']=new_h;m['files']['runtime/r83-startup-admission.mjs']={'bytes':len(host_bytes),'sha256':h(host_bytes)}
 mf=bjson(m);mfsha=h(mf);need(len(mf)<=131072,'unchanged latest selector manifest cap');put('candidate/native-only-manifest.json',mf)
 boot=patch(boot,"MANIFEST_SHA=''","MANIFEST_SHA='"+mfsha+"'");boot=patch(boot,'MANIFEST_BYTES=0','MANIFEST_BYTES='+str(len(mf)));bb=boot.encode();put('candidate/runtime/native-only-boot.mjs',bb)
 entry=(CUR/s['entry']).read_text()
 entry=patch(entry,sri(s['files']['runtime/native-only-boot.mjs']['sha256']),sri(h(bb)));put('candidate/'+s['entry'],entry.encode())
 unchanged={k:v for k,v in s['files'].items() if k not in {m['pack']['path'],s['entry'],'native-only-manifest.json','passive-host-source.json','runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs'}}
 need(unchanged[m['stem']+'.js']['sha256']=='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3','exact native adopted engine glue')
 put('candidate/release-files-required.json',unchanged)
 latest={'schema':'vc-private-native-latest/1','private':True,'public':False,'version':'R361 private entry-stable chunk candidate','manifest_sha256':mfsha,'manifest_bytes':len(mf),'pack_sha256':CUR_PACK,'release_path':'releases/'+mfsha+'/','entry':s['entry']}
 put('latest-selector.candidate.json',latest)
 latest_source=W/'vc-r329-release-chunk-prep/latest-selector.source.mjs'
 need(sha(latest_source)==LATEST_SHA,'exact compatible existing latest selector')
 put('candidate/latest.mjs',latest_source.read_bytes())
 put('candidate/latest-index.html',('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>霧谷王旗</title><body style="margin:0;background:#13201c;color:#e9d9ae;display:grid;place-items:center;min-height:100dvh;font:16px sans-serif"><p id="latest-status" style="max-width:85vw;overflow-wrap:anywhere">正在確認最新遊戲版本…</p><script type="module" src="latest.mjs" integrity="'+sri(LATEST_SHA)+'" crossorigin="anonymous"></script></body></html>').encode())
 print(json.dumps({'candidate_manifest_sha256':mfsha,'candidate_manifest_bytes':len(mf),'actual_native_stage_sha256':CUR_STAGE,'modified_source_files':5,'retained_stage_files':len(unchanged),'plan_chunks':len(c['chunks'])}))
if __name__=='__main__':prepare()
