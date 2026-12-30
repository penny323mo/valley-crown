from pathlib import Path
import hashlib,json
D=Path(__file__).parent;S=Path('/tmp/vc-r106-prep/native-texture-sampling');ROOT=Path('/workspace/scratch/539b1a9434de');P=ROOT/'vc-r105-four-civic-gameplay-private-source/project';R=ROOT/'vc-r106-prep/high-resolution-material-audit';N='frontier_r102_private_civic_precinct.gd';O=D/'overlay'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(p,h):assert sha(p)==h,(str(p),sha(p));return p.read_text()
rs=json.loads(exact(S/'source-receipt.json','2235cf231ce2ef246d2430f4f7d5b85c8f74e84e0d3902ed4069b670f9c93810'))
rr=json.loads(exact(R/'roof-overlay.json','9a10da0182b83608094c40aff7082f55a79151e7285af5bf2f5f997f6a9a48de'))
source=json.loads(exact(R/'wood012-source-receipt.json','7aa261975a1df042eacf1fbbf583498b21c373ac98a9ab9e803dddd2ae40303d'))
assert sha(R/'materialize_wood012.py')=='47fd07120c1e5e22a5be5005f2776c6c1edd32f94669fd03e4e8821a8886f784'
assert sha(R/'WoodSiding012_2K-JPG.zip')==source['archive_sha256']=='225b16078c8f0682b15d720abf7164463115da3ad7f7bbf67fcf02bd31c94cef'
assert rr['base_sha256']==rs['patches'][N]['old_sha256']
b=exact(P/N,rr['base_sha256']);sample=exact(S/'overlay'/N,rs['patches'][N]['new_sha256']);roof=exact(R/'frontier_r102_private_civic_precinct.wood012.gd',rr['output_sha256'])
def apply(text):
 for row in rr['changes']:
  assert text.count(row['old'])==1,('exact roof patch anchor',row['old'][:120]);text=text.replace(row['old'],row['new'],1)
 return text
assert apply(b)==roof,'exact roof overlay changes must reproduce actual supplied helper'
merged=apply(sample)
assert all(merged.count(k)==1 for k in ['var sampling_rows:Array[Dictionary]=[]','var native_sampler_rows:Array[Dictionary]=[]','"actual_unmapped_sampler_current"','vc-r106-private-native-civic-full-shingle-pbr/1','var aux_size:int=2048 if band=="shingle" else 1024'])
assert all(f'"{k}"' in merged and p['sha'] in merged for k,p in rr['assets'].items())
# New exact raw asset folder must be included for dynamic FileAccess. Preserve old source files and credits.
E='export_presets.cfg';ex=exact(P/E,'b0a4cd89211d38b38503e5b1ce0137e3b5f2f69ce27d21a9f006fe0694abfac1');a='include_filter="';assert ex.count(a)==1
ex=ex.replace(a,a+'art/native-r106-shingle/*.bin,art/native-r106-shingle/*.json,art/native-r106-shingle/*.md,',1)
assert not O.exists();O.mkdir()
(O/N).write_text(merged);(O/E).write_text(ex)
for n,rec in rs['patches'].items():
 if n==N:continue
 (O/n).write_bytes((S/'overlay'/n).read_bytes());assert sha(O/n)==rec['new_sha256']
patches={n:{'old_sha256':sha(P/n),'new_sha256':sha(O/n)} for n in [*rs['patches'],E]}
q={'schema':'vc-r107-civic-sampling-roof-exact-source-compose/1','sampling_source_receipt_sha256':sha(S/'source-receipt.json'),'roof_overlay_sha256':sha(R/'roof-overlay.json'),'roof_source_receipt_sha256':sha(R/'wood012-source-receipt.json'),'roof_helper_sha256':rr['output_sha256'],'exact_roof_overlay_reproduced_source_helper':True,'merged_helper_sha256':sha(O/N),'patches':patches,'roof_raw_assets_pins':rr['assets'],'materialize_script_sha256':sha(R/'materialize_wood012.py'),'source_zip_sha256':source['archive_sha256'],'new_asset_materialization_required':True,'materialize_command':str(R/'materialize_wood012.py')+' --out <fresh-candidate-project>/art/native-r106-shingle','source_art_scope':'true authored procedural CC0 source 2K roof color, matching NormalGL and exact ARM (AO,Rough,0), not scan claim','actual_compile_runtime_raster':False,'public':False}
(D/'source-compose-receipt.json').write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print('helper',sha(O/N),'receipt',sha(D/'source-compose-receipt.json'),'export',sha(O/E))
