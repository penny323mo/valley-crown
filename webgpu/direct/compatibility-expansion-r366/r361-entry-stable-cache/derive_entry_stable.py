#!/usr/bin/env python3
"""Exact private R354/R361 entry-aligned content chunk experiment; no binary output."""
from pathlib import Path
import sys, json, hashlib, importlib.util
D=Path(__file__).resolve().parent; W=D.parent
P=W/'vc-r366-r361-chunk-cache-source-prep'
P_SHA='1a3a3a7bc7518a725eaa1572549e2cceb2f6b0723d9bc922edb2fc7ae3b56424'
STREAM_SHA='ce3de607292f668926cef228faf3827a52d84fa10f735519c7bd5fd0da32b635'
DERIVE_SHA='1b581b2f9747db637505d01d57c1320b75ac074c04e27c7f40fc34634039f58c'
THRESHOLD=1024**2
SCHEMA='vc-native-pck-entry-stable-chunks/1'
def need(v,m):
 if not v:raise RuntimeError('HOLD: '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def write(n,o):
 f=D/n;need(not f.exists(),'fresh '+n);f.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def entry_plan(p,pack,expected):
 need(sha(p.INSPECT)==p.INSPECT_SHA,'exact standalone PCK parser pin')
 sys.path.insert(0,str(p.INSPECT.parent))
 from inspect_spacing_pck import Pack
 q=Pack(pack);entries=sorted((r['offset'],n,r['bytes']) for n,r in q.entries.items())
 head=q.header['base'];end=q.header['directory_offset'];size=q.size
 need(entries[0][0]==head,'exact first entry')
 starts=[r[0] for r in entries];need(starts==sorted(set(starts)) and all(n>0 for _,_,n in entries),'unambiguous actual offsets and positive lengths')
 need(all(entries[i-1][0]+entries[i-1][2]<=entries[i][0] for i in range(1,len(entries))) and entries[-1][0]+entries[-1][2]<=end,'nonoverlapping entry payload')
 # Stable cuts BEFORE and AFTER every large real resource. The complete
 # native inter-entry padding is included in the preceding extent,
 # not inferred or synthesized. The independent start of the next
 # entry means insertion/reordering cannot shift a large payload cut.
 # Smaller actual entries retain hash(name) anchors. Future excessive
 # unsplit gaps fail closed instead of generating a position-based cut.
 cut={0,head,end,size}
 forced_names=[]
 for i,(at,name,n) in enumerate(entries):
  if n>=THRESHOLD:
   cut.update((at,entries[i+1][0] if i+1<len(entries) else end))
   forced_names.append(name)
 small_count=0;prev=head
 for at,name,n in entries:
  if at in cut:
   prev=at;continue
  if at-prev>=p.MIN and hashlib.sha256(name.encode('utf-8')).digest()[0]<8:
   cut.add(at);prev=at;small_count+=1
 cuts=sorted(cut)
 need(len(cuts)<=1025 and all(0<b-a<=p.MAX for a,b in zip(cuts,cuts[1:])),'1024 extent cap and 32 MiB actual max; no fixed forced split needed')
 plan=p.plan_extents(pack,expected,cuts,SCHEMA)
 return plan,{'actual_native_entries':len(entries),'large_entry_threshold_bytes':THRESHOLD,'large_entries':len(forced_names),'small_name_anchors':small_count,'max_actual_extent_bytes':max(b-a for a,b in zip(cuts,cuts[1:])),'fixed_offset_split_count':0,'actual_directory_offset':end,'native_header_bytes':head}
def main():
 need(sha(P/'receipt.json')==P_SHA and sha(P/'actual-stream-reconstruction-receipt.json')==STREAM_SHA and sha(P/'derive.py')==DERIVE_SHA,'exact prior read-only proof')
 sys.dont_write_bytecode=True
 spec=importlib.util.spec_from_file_location('original_r361_proof',P/'derive.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
 p=r.load_prior_method()
 old_receipt,oldm,oldpath=r.stage(r.OLD_STAGE,r.OLD_RECEIPT,r.OLD_MANIFEST,r.OLD_PACK)
 cur_receipt,curm,curpath=r.stage(r.CUR_STAGE,r.CUR_RECEIPT,r.CUR_MANIFEST,r.CUR_PACK)
 old,oldmeta=entry_plan(p,oldpath,r.OLD_PACK)
 cur,curmeta=entry_plan(p,curpath,r.CUR_PACK)
 comparison=p.reuse(old,cur)
 previous=load(P/'actual-stream-reconstruction-receipt.json')
 need(comparison['potential_warm_new_pack_bytes']<previous['actual_novel_bytes_from_current_pack'],'strict transfer improvement versus proven prior method')
 old_by={(x['sha256'],x['bytes']):x for x in old['chunks']}
 whole=hashlib.sha256();offset=shared=novel=0;events=[]
 with oldpath.open('rb') as po,curpath.open('rb') as pn,curpath.open('rb') as expected:
  for x in cur['chunks']:
   need(x['offset']==offset,'complete contiguous destination')
   prior=old_by.get((x['sha256'],x['bytes']))
   src,sr=(po,prior) if prior else (pn,x)
   src.seek(sr['offset']);remaining=x['bytes'];dig=hashlib.sha256()
   while remaining:
    n=min(remaining,p.BLOCK);data=src.read(n);actual=expected.read(n)
    need(len(data)==n and actual==data,'actual source bytestream equality')
    dig.update(data);whole.update(data);remaining-=n
   need(dig.hexdigest()==x['sha256'],'actual extent SHA')
   if prior:shared+=x['bytes']
   else:novel+=x['bytes']
   events.append({'index':x['index'],'destination_offset':offset,'source':'R354 same proposed scheme' if prior else 'R361 novel','source_offset':sr['offset'],'bytes':x['bytes'],'sha256':dig.hexdigest(),'actual_byte_equal':True})
   offset+=x['bytes']
  need(not expected.read(1),'complete actual R361 EOF')
 need(whole.hexdigest()==r.CUR_PACK and offset==cur['whole_bytes'] and shared==comparison['shared_bytes'] and novel==comparison['potential_warm_new_pack_bytes'] and shared+novel==offset,'same complete actual R361 PCK')
 # Explicit migration caveat: old proven scheme used different hash
 # boundaries and was never published; existing old-plan keys are
 # not assumed compatible. Compute content-object intersection as
 # an informative exact bound, not a deployed migration policy.
 old_existing=load(P/'prior-r354-chunk-plan.json')
 legacy_by={(x['sha256'],x['bytes']) for x in old_existing['chunks']}
 old_compatible=sum(x['bytes'] for x in cur['chunks'] if (x['sha256'],x['bytes']) in legacy_by)
 unique={(x['sha256'],x['bytes']) for m in (old,cur) for x in m['chunks']}
 write('prior-r354-entry-stable-plan.json',old);write('r361-entry-stable-plan.json',cur)
 old_warm=previous['actual_novel_bytes_from_current_pack']
 proof={'schema':'vc-r366-r361-entry-stable-reconstruction/1','exact_base_readonly_proof_sha256':P_SHA,'exact_base_stream_proof_sha256':STREAM_SHA,'actual_old_pack_sha256':r.OLD_PACK,'actual_current_pack_sha256':r.CUR_PACK,'actual_old_stage_sha256':r.OLD_RECEIPT,'actual_current_stage_sha256':r.CUR_RECEIPT,'actual_old_plan_sha256':sha(D/'prior-r354-entry-stable-plan.json'),'actual_current_plan_sha256':sha(D/'r361-entry-stable-plan.json'),'old_metadata':oldmeta,'current_metadata':curmeta,'actual_old_extent_count':len(old['chunks']),'actual_current_extent_count':len(cur['chunks']),'actual_reconstructed_sha256':whole.hexdigest(),'actual_reconstructed_bytes':offset,'actual_old_reused_bytes':shared,'actual_novel_bytes':novel,'actual_full_byte_match':True,'actual_extent_sources':events,'proposed_same_scheme_warm_compare':comparison,'previous_anchor_warm_bytes':old_warm,'reduction_from_previous_anchor_warm_bytes':old_warm-novel,'reduction_from_previous_anchor_warm_fraction':(old_warm-novel)/old_warm,'exact_legacy_R354_plan_keys_reusable_bytes':old_compatible,'legacy_exact_object_intersection_implied_novel_bytes':offset-old_compatible,'two_version_theoretical_unique_object_count':len(unique),'two_version_theoretical_unique_bytes':sum(x[1] for x in unique),'two_version_complete_pack_bytes':old['whole_bytes']+cur['whole_bytes'],'cold_pack_bytes':cur['whole_bytes'],'wasm_bytes':curm['wasm']['bytes'],'actual_binary_chunks_written':False,'actual_duplicate_pck_written':False,'actual_transport_implementation':False,'actual_browser':False,'actual_phone':False,'actual_network':False,'actual_host_billing':False,'actual_public':False,'actual_ci':False}
 write('actual-entry-stable-stream-reconstruction.json',proof)
 write('receipt.json',{'schema':'vc-r366-r361-entry-stable-readonly-source/1','actual_raw_byte_proof':True,'source_only':True,'actual_current_stage_sha256':r.CUR_RECEIPT,'actual_old_stage_sha256':r.OLD_RECEIPT,'exact_prior_proof_sha256':P_SHA,'actual_stream_sha256':sha(D/'actual-entry-stable-stream-reconstruction.json'),'actual_plan_sha256':sha(D/'r361-entry-stable-plan.json'),'actual_old_plan_sha256':sha(D/'prior-r354-entry-stable-plan.json'),'source_recipe_sha256':sha(D/'derive_entry_stable.py'),'same_scheme_hypothetical_warm_bytes':novel,'previous_scheme_hypothetical_warm_bytes':old_warm,'legacy_exact_compatible_bytes':old_compatible,'actual_binary_chunks_written':False,'actual_host_cache':False,'actual_phone':False,'actual_public':False})
 print(json.dumps({k:v for k,v in proof.items() if k!='actual_extent_sources'},indent=2,sort_keys=True))
if __name__=='__main__':main()
