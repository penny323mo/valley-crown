#!/usr/bin/env python3
"""Read exact old/current PCK extents and independently rebuild current hash without writing a PCK."""
import json
import hashlib
from pathlib import Path
import plan as p
D=Path(__file__).resolve().parent
RECEIPT='3c5b9f619d4828fb112576d516a5542803019b8d597c0d50889658a0a27e1d47'
def need(v,m): p.need(v,m)
def reconstruct():
 need(p.sha(D/'receipt.json')==RECEIPT,'sealed plan receipt')
 r=p.get(D/'receipt.json')
 for n,row in r['files'].items(): need(p.row(D/n)==row,'exact plan file '+n)
 oldstage=p.get(p.OLD_STAGE/'stage-receipt.json');oldmanifest=p.get(p.OLD_STAGE/'native-only-manifest.json')
 need(p.sha(p.OLD_STAGE/'stage-receipt.json')==p.OLD_RECEIPT and p.sha(p.OLD_STAGE/'native-only-manifest.json')==p.OLD_MANIFEST,'exact R346 receipt')
 for n,row in oldstage['files'].items(): need(p.row(p.OLD_STAGE/n)==row,'exact predecessor stage file '+n)
 curstage,m,cpath=p.inputs();o=p.get(D/'prior-r346-chunk-plan.json');c=p.get(D/'chunk-plan.json')
 need(o==p.get(p.PRIOR_PLAN),'independent exact old plan')
 # Reconstruct one logical stream directly from old pack shared extents and current pack novel extents.
 # Byte for byte compare against the exact current pack while hashing the actual reconstructed stream.
 om={(x['sha256'],x['bytes']):x for x in o['chunks']};whole=hashlib.sha256()
 old_used=0;new_used=0;events=[]
 with p.OLD.open('rb') as old,cpath.open('rb') as new,cpath.open('rb') as expect:
  at=0
  for row in c['chunks']:
   need(row['offset']==at,'contiguous logical assembly')
   candidate=om.get((row['sha256'],row['bytes']))
   src,chosen=(old,candidate) if candidate else (new,row)
   src.seek(chosen['offset']);remain=row['bytes'];dig=hashlib.sha256()
   while remain:
    amount=min(remain,p.BLOCK);actual=src.read(amount);expected=expect.read(amount)
    need(len(actual)==amount and actual==expected,'byte for byte assembled bytes')
    whole.update(actual);dig.update(actual);remain-=len(actual)
   need(dig.hexdigest()==row['sha256'],'actual reconstructed extent digest')
   if candidate:old_used+=row['bytes']
   else:new_used+=row['bytes']
   events.append({'extent_index':row['index'],'destination_offset':row['offset'],'source':'R346 retained' if candidate else 'R354 novel','source_offset':chosen['offset'],'bytes':row['bytes'],'sha256':dig.hexdigest(),'byte_equal':True});at+=row['bytes']
  need(not expect.read(1),'complete current file')
 need(whole.hexdigest()==p.CUR_PACK and old_used+new_used==c['whole_bytes'],'whole assembled stream identity')
 need(old_used==r['anchor_comparison']['shared_bytes'] and new_used==r['anchor_comparison']['potential_warm_new_pack_bytes'],'reused/novel counts match plan')
 # Multiple releases theoretical digest-addressed store. No objects written.
 unique={(x['sha256'],x['bytes']) for z in [o,c] for x in z['chunks']}
 base=sum(z['whole_bytes'] for z in (o,c))
 two=sum(x[1] for x in unique)
 older=p.get(p.W/'vc-r351-r346-chunk-cache-source-prep/prior-r342-chunk-plan.json')
 need(p.sha(p.W/'vc-r351-r346-chunk-cache-source-prep/prior-r342-chunk-plan.json')=='a78582187ed6faea14e7daaa0d027657992933831f31c608434d79e05ef37ceb','prior R342 independently verified metadata')
 unique3={(x['sha256'],x['bytes']) for z in (older,o,c) for x in z['chunks']}
 identical={}
 for n,row in curstage['files'].items():
  oldname=n.replace('r354','r346')
  if not n.endswith('.pck') and oldstage['files'].get(oldname)==row: identical[n]=row
 return {'schema':'vc-r359-r354-local-byte-reconstruction/1','actual_exact_plan_receipt_sha256':RECEIPT,'actual_old_pack_sha256':p.OLD_PACK,'actual_current_pack_sha256':p.CUR_PACK,'actual_reconstructed_stream_sha256':whole.hexdigest(),'actual_all_reconstructed_bytes_match_current':True,'actual_streamed_reconstruction_without_new_pck':True,'actual_shared_bytes_from_old_pack':old_used,'actual_novel_bytes_from_current_pack':new_used,'actual_reconstructed_bytes':at,'actual_extent_sources':events,'actual_two_version_unique_objects':len(unique),'actual_two_version_theoretical_unique_bytes':two,'actual_two_version_whole_bytes':base,'potential_two_version_storage_saving_bytes':base-two,'three_version_metadata_derived_unique_objects':len(unique3),'three_version_metadata_derived_unique_bytes':sum(x[1] for x in unique3),'three_version_metadata_derived_whole_bytes':base+older['whole_bytes'],'identical_non_pack_stage_byte_receipts':identical,'identical_non_pack_stage_bytes':sum(x['bytes'] for x in identical.values()),'actual_object_materialization':False,'actual_host_cache':False,'actual_network':False,'actual_phone':False,'actual_public':False}
if __name__=='__main__':
 q=reconstruct();p.put(D/'actual-stream-reconstruction-receipt.json',q);print(json.dumps({k:v for k,v in q.items() if k not in ('actual_extent_sources','identical_non_pack_stage_byte_receipts')},sort_keys=True))
