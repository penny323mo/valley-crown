from pathlib import Path
import hashlib,json,argparse,subprocess
p=argparse.ArgumentParser();p.add_argument('--roof-helper',type=Path,required=True);p.add_argument('--roof-helper-sha',required=True);p.add_argument('--roof-source-receipt',type=Path,required=True);p.add_argument('--roof-receipt-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
D=Path('/tmp/vc-r106-prep/native-texture-sampling');P=Path('/workspace/scratch/539b1a9434de/vc-r105-four-civic-gameplay-private-source/project');N='frontier_r102_private_civic_precinct.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'source-receipt.json')=='2235cf231ce2ef246d2430f4f7d5b85c8f74e84e0d3902ed4069b670f9c93810'
r=json.loads((D/'source-receipt.json').read_text());assert sha(P/N)==r['patches'][N]['old_sha256'];assert sha(D/'overlay'/N)==r['patches'][N]['new_sha256'];assert sha(a.roof_helper)==a.roof_helper_sha and sha(a.roof_source_receipt)==a.roof_receipt_sha
# Exact source-only three-way textual merge, no writes to source/roof overlay.
merge=subprocess.run(['git','merge-file','-p','--diff3',str(D/'overlay'/N),str(P/N),str(a.roof_helper)],capture_output=True)
assert merge.returncode==0,('actual text merge conflict; manual source integration required',merge.stderr.decode())
assert not any(x in merge.stdout for x in [b'<<<<<<<',b'|||||||',b'>>>>>>>'])
s=merge.stdout.decode();assert all(s.count(k)==1 for k in ['var sampling_rows:Array[Dictionary]=[]','var native_sampler_rows:Array[Dictionary]=[]','"actual_unmapped_sampler_current"'])
# Roof helper must genuinely add source pin and matching sample bindings, not
# merely remove the HOLD. This static guard does not qualify actual textures.
assert 'shingle_normal' in s and 'shingle_arm' in s
assert not a.out.exists();a.out.mkdir();(a.out/N).write_bytes(merge.stdout)
q={'schema':'vc-r107-civic-sampler-roof-source-compose/1','base_helper_sha256':sha(P/N),'sampling_source_receipt_sha256':sha(D/'source-receipt.json'),'sampling_helper_sha256':sha(D/'overlay'/N),'roof_helper_sha256':sha(a.roof_helper),'roof_source_receipt_sha256':sha(a.roof_source_receipt),'merged_helper_sha256':sha(a.out/N),'actual_source_text_merge_exit':merge.returncode,'actual_import_runtime_or_raster':False,'public':False,'scope':'exact text helper only; separate verified roof asset pins and remaining six sampling files still required'}
(a.out/'source-compose-receipt.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(a.out/'source-compose-receipt.json'))
