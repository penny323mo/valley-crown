#!/usr/bin/env python3
"""Bind exact R366 private adopted stage to R367 loader, source-only.
No chunks, duplicate pack, active latest.json, site tree, remote or publishing.
'prepare' creates candidate text sources exclusively; 'verify' only reads.
"""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,base64
P=Path(__file__).resolve().parent; W=P.parent
R=W/'vc-r374-r366-entry-stable-release-prep'
H=W/'vc-r367-entry-stable-loader-prep'
C=Path('/tmp/vc-r366-native-adoption-stage')
OLD=Path('/tmp/vc-r361-native-adoption-stage')
PRIOR=W/'vc-r366-r361-entry-stable-cache-prep'
S='9a981e0e7f5f252ff7e4f84c6e17368d6fed0ffbbcabf861f228e76a9efc10b2'
M='8e9455b97ae3b149d4248ebfb693a5129f41b3b17811b435ee0e334f1931cd2d'
PACK='0660afd54c50a7a99081821f1bd5669b63834af573fc61b9f9c23364d0851cc9'
E='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2'
RS='16683f45399b41dd3992ad243bab3470f197f66b9f84e4008fd3da31c6546c31'
RP='2735a8e13fc2796953faa01d4b24ee316f35078ab62ff17414029a85aad5d86c'
CP='844d6c773ecf43022068ebd30a6d89c84f76e37aa6b87aa3673a9c2c149f23e7'
OP='e3df6c62cb2ed2d86df9b5fe3aeb819455c21d03cfedbcb98d9bbb53821afa7e'
OLD_S='357919b5c850d796c921866d48ad75535a785a0d95fc0c753a429cbb759d79f6'
OLD_P='9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5'
OLD_M='b4a5ca9cde05998c0aef213b0899a53944baa343fbb962d043fc4615f5b6b4ea'
HR='2597b712bb430a7516d21ed42a0312e65a66702c17b85d3470b06439ed188bdd'
HELP='ae7b85656fb845eaa018fd9949a32d9a600a68422b5ca32a27d90979cc2d415e'
LATEST='6bb65ece4f40d9d9291401fbe43b73edf70c3c3c09a86621718d31b3147a7e36'
INDEX='fe908749a4863d202e3893854ae154d9a6919cd02a350b92ea06d3edd095b097'
GLUE='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'
def need(v,m):
 if not v:raise RuntimeError('HOLD: '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def j(p):return json.loads(p.read_text())
def bj(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(s):return 'sha256-'+base64.b64encode(bytes.fromhex(s)).decode()
def patch(s,a,b):
 need(s.count(a)==1,'exact single replacement '+a[:90]);return s.replace(a,b,1)
def pin(p,s):
 need(p.is_file() and not p.is_symlink() and sha(p)==s,'exact original input '+str(p))
def load():
 for p,s in [(C/'stage-receipt.json',S),(C/'native-only-manifest.json',M),(OLD/'stage-receipt.json',OLD_S),(OLD/'native-only-manifest.json',OLD_M),(W/'vc-r366-split-native-only-export/export-receipt.json',E),(R/'receipt.json',RS),(R/'actual-reconstruction.json',RP),(R/'r366-entry-stable-plan.json',CP),(PRIOR/'r361-entry-stable-plan.json',OP),(H/'receipt.json',HR),(H/'chunk-assembly.mjs',HELP),(H/'candidate/latest.mjs',LATEST),(H/'candidate/latest-index.html',INDEX)]:
  pin(p,s)
 rec=j(C/'stage-receipt.json');m=j(C/'native-only-manifest.json');oldrec=j(OLD/'stage-receipt.json');om=j(OLD/'native-only-manifest.json')
 proof=j(R/'actual-reconstruction.json');r=j(R/'receipt.json');c=j(R/'r366-entry-stable-plan.json');prior=j(PRIOR/'r361-entry-stable-plan.json')
 need(rec['private'] and not rec['public'] and m['private'] and not m['public'] and rec['transport_variant']==m['transport_variant']=='r179-exclusive-verified-mainpack-adoption','exact private adoption')
 need(rec['actual_export_sha256']==proof['actual_new_export_sha256']==E and rec['pack_sha256']==m['pack']['sha256']==proof['actual_reconstructed_sha256']==PACK and proof['actual_new_stage_sha256']==S and proof['actual_new_manifest_sha256']==M and proof['actual_old_stage_sha256']==OLD_S and proof['prior_plan_sha256']==OP and proof['actual_full_byte_match'],'actual proof exact native lineage')
 need(r['actual_plan_sha256']==CP and r['actual_proof_sha256']==RP and r['actual_new_pack_sha256']==PACK and r['actual_new_export_sha256']==E and not r['public'] and not r['actual_network'],'actual plan receipt')
 need(not proof['actual_binary_chunks_written'] and not proof['actual_duplicate_pck_written'] and not proof['actual_host_cache'] and not proof['actual_host_billing'],'read-only evidence only')
 need(oldrec['pack_sha256']==om['pack']['sha256']==OLD_P and om['pack']['bytes']==prior['whole_bytes'] and prior['whole_sha256']==OLD_P,'exact prior transport')
 for n,v in rec['files'].items():need(not(C/n).is_symlink() and row(C/n)==v,'actual original stage file '+n)
 need(c['schema']==prior['schema']=='vc-native-pck-entry-stable-chunks/1' and c['whole_sha256']==PACK and c['whole_bytes']==m['pack']['bytes']==283176184 and len(c['chunks'])==len(prior['chunks'])==128 and c['max_chunk_bytes']==32*1024**2,'exact bounded plan')
 need(m['engine_glue']['sha256']==GLUE and m['wasm']['bytes']==37700666,'engine and WASM preserved')
 return rec,m,oldrec,om,proof,c,prior
def stream_check(rec,m,oldrec,om,proof,c,prior):
 # Reconstruct into hash state; independently compare every delivered extent
 # to destination actual bytes, never writing transport binaries or full PCK.
 baseline={(v['sha256'],v['bytes']):v for v in prior['chunks']}
 off=reused=new=0;whole=hashlib.sha256();counts=Counter()
 with (C/m['pack']['path']).open('rb') as current,(OLD/om['pack']['path']).open('rb') as before,(C/m['pack']['path']).open('rb') as expected:
  for i,v in enumerate(c['chunks']):
   need(v['index']==i and v['offset']==off and 0<v['bytes']<=32*1024**2 and v['path']=='packs/sha256/'+v['sha256']+'.bin','exact ordered resolved extent')
   matched=baseline.get((v['sha256'],v['bytes']))
   source,record,label=(before,matched,'R361') if matched else (current,v,'R366')
   event=proof['actual_extent_sources'][i]
   need(event=={'index':i,'destination_offset':off,'source':label,'source_offset':record['offset'],'bytes':v['bytes'],'sha256':v['sha256'],'actual_byte_equal':True},'exact prior actual extent event')
   source.seek(record['offset']);remaining=v['bytes'];dig=hashlib.sha256()
   while remaining:
    n=min(remaining,1024**2);b=source.read(n);e=expected.read(n)
    need(len(b)==n and b==e,'actual source/destination equality');dig.update(b);whole.update(b);remaining-=n
   need(dig.hexdigest()==v['sha256'],'actual reconstructed extent hash')
   off+=v['bytes'];counts[label]+=1
   if matched:reused+=v['bytes']
   else:new+=v['bytes']
  need(expected.read(1)==b'','exact full destination')
 need(off==c['whole_bytes'] and whole.hexdigest()==PACK and reused==proof['actual_reused_bytes']==281171216 and new==proof['actual_novel_bytes']==2004968 and reused+new==off,'actual reconstruction whole SHA and measured reuse')
 return {'actual_independent_byte_reconstruction':True,'actual_reconstructed_bytes':off,'actual_reconstructed_sha256':whole.hexdigest(),'actual_extent_count':sum(counts.values()),'actual_reused_extent_count':counts['R361'],'actual_novel_extent_count':counts['R366'],'actual_reused_bytes':reused,'potential_warm_pack_bytes_only':new,'candidate_first_cold_pack_and_wasm_bytes':off+m['wasm']['bytes'],'actual_network':False,'actual_browser':False,'actual_host_cache':False,'actual_host_billing':False,'actual_chunks_written':False,'actual_duplicate_pack_written':False}
def source_bytes(rec,m,c):
 # Exact R367 helper retained byte-for-byte, no changes to engine's native
 # startup flags, verified WASM, native observation, or ownership.
 helper=(H/'chunk-assembly.mjs').read_bytes()
 boot=(C/'runtime/native-only-boot.mjs').read_text()
 boot=patch(boot,'async function bytes(n,p){',helper.decode()+'\nasync function bytes(n,p){')
 boot=patch(boot,'let pack=await bytes(p.path,p);',"""let pack=await assembleChunkedPack(m.pack_chunks,p,(cur,total)=>{if(bar){bar.max=total;bar.value=cur;}if(note){note.textContent='R366 · '+Math.floor(cur/total*100)+'%';note.style.display='block';}});""")
 boot=patch(boot,"MANIFEST_SHA='"+M+"'","MANIFEST_SHA=''")
 boot=patch(boot,'MANIFEST_BYTES='+str((C/'native-only-manifest.json').stat().st_size),'MANIFEST_BYTES=0')
 prior=m['passive_host_source_sha256'];ph=j(C/'passive-host-source.json')
 ph['boot_template_sha256']=h(boot.encode());ph['transport_candidate']='r366-entry-stable-bounded-2-source-only';phb=bj(ph);phsha=h(phb)
 host=(C/'runtime/r83-startup-admission.mjs').read_text();host=patch(host,"QUALIFIED_RENDER_SOURCE_SHA256='"+prior+"'","QUALIFIED_RENDER_SOURCE_SHA256='"+phsha+"'").encode()
 m['passive_host_source_sha256']=phsha;m['files']['runtime/r83-startup-admission.mjs']={'bytes':len(host),'sha256':h(host)}
 m['pack_chunks']=c;m['candidate_chunked_transport']=True;m['candidate_source_only']=True;m['candidate_actual_adopted_source_stage_sha256']=S;m['candidate_entry_stable_plan_receipt_sha256']=RS;m['candidate_r367_loader_source_receipt_sha256']=HR
 mf=bj(m);mfsha=h(mf);need(len(mf)<=131072,'selector manifest cap')
 boot=patch(boot,"MANIFEST_SHA=''","MANIFEST_SHA='"+mfsha+"'")
 boot=patch(boot,'MANIFEST_BYTES=0','MANIFEST_BYTES='+str(len(mf)));bb=boot.encode()
 entry=(C/rec['entry']).read_text()
 entry=patch(entry,sri(rec['files']['runtime/native-only-boot.mjs']['sha256']),sri(h(bb))).encode()
 modified={rec['entry']:entry,'native-only-manifest.json':mf,'passive-host-source.json':phb,'runtime/native-only-boot.mjs':bb,'runtime/r83-startup-admission.mjs':host}
 unchanged={k:v for k,v in rec['files'].items() if k not in set(modified)|{m['pack']['path']}}
 need(unchanged[m['stem']+'.js']['sha256']==GLUE,'exact exclusive adopted engine')
 need(set(unchanged)|set(modified)==set(rec['files'])-{m['pack']['path']},'all stage files except whole transport PCK')
 latest={'schema':'vc-private-native-latest/1','private':True,'public':False,'version':'R366 private entry-stable chunk candidate','manifest_sha256':mfsha,'manifest_bytes':len(mf),'pack_sha256':PACK,'release_path':'releases/'+mfsha+'/','entry':rec['entry']}
 files={'candidate/'+k:v for k,v in modified.items()}
 files.update({'candidate/release-files-required.json':bj(unchanged),'candidate/latest-index.html':(H/'candidate/latest-index.html').read_bytes(),'candidate/latest.mjs':(H/'candidate/latest.mjs').read_bytes(),'latest-selector.candidate.json':bj(latest),'chunk-plan.json':bj(c),'chunk-assembly.mjs':helper})
 return files,latest
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('mode',choices=['prepare','verify']);args=a.parse_args()
 rec,m,oldrec,om,proof,c,prior=load();evidence=stream_check(rec,m,oldrec,om,proof,c,prior);files,latest=source_bytes(rec,m,c)
 result={**evidence,'schema':'vc-r375-r366-entry-loader-source-only/1','source_only':True,'actual_native_stage_sha256':S,'actual_native_manifest_sha256':M,'actual_native_export_sha256':E,'actual_byte_plan_receipt_sha256':RS,'actual_byte_plan_sha256':CP,'actual_r367_loader_receipt_sha256':HR,'actual_candidate_manifest_sha256':latest['manifest_sha256'],'actual_candidate_manifest_bytes':latest['manifest_bytes'],'source_candidate_files':{k:{'bytes':len(v),'sha256':h(v)} for k,v in files.items()},'actual_new_living_pointer':False,'actual_public':False,'actual_site_tree_created':False,'R15_migration':'R15 did not use the shared hash chunk URLs: the first R366 visit would be cold, not 2 MB. New pack plus WASM 320,876,850 bytes excl JS/art sidecars. Subsequent theoretical 2,004,968-byte R361→R366 difference is PCK data only if same-scheme chunks retained; WASM/JS/metadata and CDN/browser cache policies may cause additional network bytes. Host billing unmeasured.'}
 if args.mode=='prepare':
  files['source-binding.json']=bj(result)
  for path,data in files.items():
   p=P/path;need(not p.exists(),'fresh inactive text candidate '+path);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 else:
  need(j(P/'source-binding.json')==result,'exact previously generated binding')
  for path,data in files.items():need((P/path).read_bytes()==data and not(P/path).is_symlink(),'exact source candidate '+path)
  need(not(P/'latest.json').exists() and not(P/'packs').exists() and not(P/'releases').exists() and not any(x.suffix in ('.pck','.bin','.wasm') for x in P.rglob('*')),'no actual chunks/site/active pointer')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
