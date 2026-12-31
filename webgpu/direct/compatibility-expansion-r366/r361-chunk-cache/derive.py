#!/usr/bin/env python3
"""Read-only exact R354 -> R361 content-addressed PCK extents, no binary output."""
from pathlib import Path
import hashlib, importlib.util, json, re, sys
D=Path(__file__).resolve().parent
W=D.parent
PRIOR=W/'vc-r359-r354-chunk-cache-source-prep'
PRIOR_SCRIPT='3c75910d33b5b70629aa5568fbc441194865fc6f12b2b2049f53224ac579c8db'
PRIOR_RECEIPT='3c5b9f619d4828fb112576d516a5542803019b8d597c0d50889658a0a27e1d47'
PRIOR_STREAM='b6c287c22118fb8bc32a0b2b5fc63989285943ff23241927de47d8764cb6f41b'
PRIOR_PLAN='42bdc882c4c0119f9926523fe97d549f2829fab389dcffd7f44a9672accd4878'
CURRENT_EXPORT='8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655'
OLD_STAGE=Path('/tmp/vc-r354-native-adoption-stage')
CUR_STAGE=Path('/tmp/vc-r361-native-adoption-stage')
OLD_RECEIPT='701f8c9d13a3bce304aaaf6dd89295bc76eb25bb228552c9cc88227e1c9185c7'
OLD_MANIFEST='5ab43f1371f55bc5a8a4699a8f65808e335adf3cb56251946b23a8218f3441a4'
OLD_PACK='9bdd653326a22cb9fd838097e83e576126572ae51fb6cf33a01efe72fd485186'
CUR_RECEIPT='357919b5c850d796c921866d48ad75535a785a0d95fc0c753a429cbb759d79f6'
CUR_MANIFEST='b4a5ca9cde05998c0aef213b0899a53944baa343fbb962d043fc4615f5b6b4ea'
CUR_PACK='9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5'
def need(v,m):
    if not v:raise RuntimeError('HOLD: '+m)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def write(name,obj):
    p=D/name
    need(not p.exists(),'fresh metadata '+str(p))
    p.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def row(p):
    return {'bytes':p.stat().st_size,'sha256':sha(p)}
def stage(root,receipt,manifest,pack):
    s=root/'stage-receipt.json';m=root/'native-only-manifest.json'
    need(sha(s)==receipt and sha(m)==manifest,'exact exclusive adopted stage')
    r=load(s);j=load(m)
    need(r['transport_variant']==j['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and r['pack_sha256']==j['pack']['sha256']==pack and r['manifest_sha256']==manifest and r['private'] and not r['public'] and j['private'] and not j['public'],'private exact source identity')
    for name,expected in r['files'].items():
        path=root/name
        need(path.is_file() and not path.is_symlink() and row(path)==expected,'exact stage path '+str(path))
    need(r['files'][j['pack']['path']]=={'bytes':j['pack']['bytes'],'sha256':pack},'actual native PCK file row')
    return r,j,root/j['pack']['path']
def load_prior_method():
    need(sha(PRIOR/'plan.py')==PRIOR_SCRIPT and sha(PRIOR/'receipt.json')==PRIOR_RECEIPT and sha(PRIOR/'actual-stream-reconstruction-receipt.json')==PRIOR_STREAM and sha(PRIOR/'chunk-plan.json')==PRIOR_PLAN,'exact prior method and independently verified R354 plan')
    spec=importlib.util.spec_from_file_location('r354_anchor_method',PRIOR/'plan.py')
    p=importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode=True
    spec.loader.exec_module(p)
    return p
def normalize(n):return re.sub(r'r(?:354|359|361)', 'rREV', n)
def main():
    p=load_prior_method()
    need(sha(W/'vc-r361-split-native-only-export/export-receipt.json')==CURRENT_EXPORT,'exact actual R361 export receipt')
    need(sha(W/'vc-r361-native-adoption-proof/stage-receipt.json')==CUR_RECEIPT and sha(W/'vc-r361-native-adoption-proof/native-only-manifest.json')==CUR_MANIFEST,'durable exact R361 adoption proof')
    orc,om,op=stage(OLD_STAGE,OLD_RECEIPT,OLD_MANIFEST,OLD_PACK)
    crc,cm,cp=stage(CUR_STAGE,CUR_RECEIPT,CUR_MANIFEST,CUR_PACK)
    need(orc['actual_export_sha256']=='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32' and crc['actual_export_sha256']==CURRENT_EXPORT,'actual stage export chain')
    old=p.anchored(op,OLD_PACK)
    need(old==load(PRIOR/'chunk-plan.json'),'reproduce all exact previous R354 anchor extents')
    cur=p.anchored(cp,CUR_PACK)
    need(all(0<r['bytes']<=p.MAX for r in cur['chunks']),'bounded anchored extent lengths')
    old_fixed=p.fixed(op,OLD_PACK);cur_fixed=p.fixed(cp,CUR_PACK)
    anchor=p.reuse(old,cur);fixed=p.reuse(old_fixed,cur_fixed)
    write('prior-r354-chunk-plan.json',old)
    write('chunk-plan.json',cur)
    # Rebuild actual logical current bytes by selecting a source extent in
    # R354 when digest AND length match; for novel bytes use actual R361.
    old_by={(x['sha256'],x['bytes']):x for x in old['chunks']}
    events=[];shared=novel=offset=0;whole=hashlib.sha256()
    with op.open('rb') as po,cp.open('rb') as pn,cp.open('rb') as witness:
        for r in cur['chunks']:
            need(r['offset']==offset,'logical contiguous stream')
            prior=old_by.get((r['sha256'],r['bytes']))
            src,sr=(po,prior) if prior else (pn,r)
            src.seek(sr['offset'])
            remaining=r['bytes'];dig=hashlib.sha256()
            while remaining:
                n=min(p.BLOCK,remaining);data=src.read(n);actual=witness.read(n)
                need(len(data)==n and data==actual,'current stream byte equality')
                whole.update(data);dig.update(data);remaining-=n
            need(dig.hexdigest()==r['sha256'],'actual extent hash')
            if prior:shared+=r['bytes']
            else:novel+=r['bytes']
            events.append({'extent_index':r['index'],'destination_offset':offset,'source':'R354 retained' if prior else 'R361 novel','source_offset':sr['offset'],'bytes':r['bytes'],'sha256':dig.hexdigest(),'byte_equal':True})
            offset+=r['bytes']
        need(not witness.read(1),'whole current file consumed')
    need(whole.hexdigest()==CUR_PACK and offset==cur['whole_bytes'] and shared==anchor['shared_bytes'] and novel==anchor['potential_warm_new_pack_bytes'] and shared+novel==offset,'complete streamed logical current PCK identity')
    unique={(r['sha256'],r['bytes']) for stage_plan in (old,cur) for r in stage_plan['chunks']}
    sum_whole=old['whole_bytes']+cur['whole_bytes']
    uniq_bytes=sum(x[1] for x in unique)
    older_path=PRIOR/'prior-r346-chunk-plan.json'
    old_receipt=load(PRIOR/'receipt.json')
    need(row(older_path)==old_receipt['files']['prior-r346-chunk-plan.json'],'exact prior R346 metadata from sealed predecessor')
    older=load(older_path)
    three={(r['sha256'],r['bytes']) for stage_plan in (older,old,cur) for r in stage_plan['chunks']}
    old_normal={normalize(n):r for n,r in orc['files'].items() if not n.endswith('.pck')}
    norm_current={normalize(n):n for n in crc['files'] if not n.endswith('.pck')}
    need(len(old_normal)==len([n for n in orc['files'] if not n.endswith('.pck')]) and len(norm_current)==len([n for n in crc['files'] if not n.endswith('.pck')]),'unique revision normalized path identities')
    identical={n:crc['files'][n] for norm,n in norm_current.items() if old_normal.get(norm)==crc['files'][n]}
    proof={'schema':'vc-r366-r361-local-byte-reconstruction/1','exact_previous_plan_receipt_sha256':PRIOR_RECEIPT,'exact_previous_stream_receipt_sha256':PRIOR_STREAM,'exact_prior_plan_sha256':PRIOR_PLAN,'actual_prior_plan_independently_reproduced':True,'actual_old_pack_sha256':OLD_PACK,'actual_current_pack_sha256':CUR_PACK,'actual_old_stage_sha256':OLD_RECEIPT,'actual_old_manifest_sha256':OLD_MANIFEST,'actual_current_stage_sha256':CUR_RECEIPT,'actual_current_manifest_sha256':CUR_MANIFEST,'actual_export_sha256':CURRENT_EXPORT,'actual_reconstructed_stream_sha256':whole.hexdigest(),'actual_all_reconstructed_bytes_match_current':True,'actual_streamed_reconstruction_without_new_pck':True,'actual_shared_bytes_from_old_pack':shared,'actual_novel_bytes_from_current_pack':novel,'actual_reconstructed_bytes':offset,'actual_extent_sources':events,'actual_old_chunks':len(old['chunks']),'actual_current_chunks':len(cur['chunks']),'anchor_comparison':anchor,'fixed64_comparison':fixed,'two_version_theoretical_unique_objects':len(unique),'two_version_theoretical_unique_bytes':uniq_bytes,'two_version_whole_bytes':sum_whole,'two_version_potential_storage_reduction_bytes':sum_whole-uniq_bytes,'three_version_metadata_derived_unique_objects':len(three),'three_version_metadata_derived_unique_bytes':sum(x[1] for x in three),'three_version_metadata_derived_whole_bytes':sum_whole+older['whole_bytes'],'identical_non_pack_stage_byte_receipts':identical,'identical_non_pack_stage_bytes':sum(x['bytes'] for x in identical.values()),'cold_pack_bytes':cur['whole_bytes'],'wasm_bytes':cm['wasm']['bytes'],'cold_pack_plus_wasm_bytes':cur['whole_bytes']+cm['wasm']['bytes'],'actual_binary_objects_written':False,'actual_duplicate_pck_written':False,'actual_host_cache':False,'actual_network':False,'actual_phone':False,'actual_public':False,'actual_ci':False}
    write('actual-stream-reconstruction-receipt.json',proof)
    write('receipt.json',{'schema':'vc-r366-r361-anchor-cache-readonly/1','source_only':True,'actual_readonly_reconstruction':True,'actual_host_cache':False,'actual_network':False,'actual_phone':False,'actual_public':False,'actual_ci':False,'actual_prior_plan_sha256':PRIOR_PLAN,'actual_current_plan_sha256':sha(D/'chunk-plan.json'),'actual_stream_reconstruction_sha256':sha(D/'actual-stream-reconstruction-receipt.json'),'actual_r361_export_sha256':CURRENT_EXPORT,'actual_r361_stage_sha256':CUR_RECEIPT,'prior_anchor_method_sha256':PRIOR_SCRIPT,'anchor_comparison':anchor,'fixed64_comparison':fixed,'files':{n:row(D/n) for n in ['derive.py','prior-r354-chunk-plan.json','chunk-plan.json','actual-stream-reconstruction-receipt.json']}})
    print(json.dumps({k:v for k,v in proof.items() if k not in ['actual_extent_sources','identical_non_pack_stage_byte_receipts']},sort_keys=True,indent=2))
if __name__=='__main__':main()
