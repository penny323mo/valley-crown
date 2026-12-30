#!/usr/bin/env python3
"""Exact R120 → source-only passive native observer overlay; no runtime or export."""
from pathlib import Path
import argparse,hashlib,json,os,shutil
BASE=Path('/workspace/scratch/539b1a9434de/vc-r120-four-fixed-worker-native-scope-private-source')
WEB=BASE.parent/'vc-r120-paid-market-web'
PRIOR=Path('/tmp/vc-r120-prep')
PIN={
 'source-receipt.json':'fe54713b3b1c7e7f1af2f16bd5cf3ca08b7e9dcb0620bec83592982d6ecc73bb',
 'actual-import-receipt.json':'fc633e6a6ea43bda363ee2ce0ef7b94ecf403145d0c34a7f198ffdc46a1cf75e',
 'actual-native-receipt.json':'b8d8559b66b3e746a8192a1fce89316ac7da867a25910319573d8eba73bf2558',
 'actual-source-files.json':'5f88ca4343baf95504a674d7e87c2ee3c9705d4068e86b116e44ecd4c47bfc9f',
 'actual-import-files.json':'4aa22f415c191051b2928e56bd60ed04e8c934f283640b661c185b256fc26628',
 'actual-full-files.json':'5c4c46c66a186b623577979758796d3e560612364a545cd6603877445f3075f9'}
PRE={
 'native-only-readback-budget':'0e2ef99cbfbdf01a4784d8996a9498b79af3d9466b4cfad600a5c43bc5910fcb',
 'passive-fog-budget':'59f73ef4a7951991791ea8d1372e18114ce90103135df9f24b48ed54fe87698c',
 'immutable-metadata-budget':'0b18f124f96342db4eb585faf5b3df2735b0ba04d319b5ab74a0d28438f68b6a'}
WEB_PIN={'host.template.mjs':'926bc86366a4335261fa6961b9d4f4a53b2313d3cf111551e9ce1476c308be54','native-only-boot.template.mjs':'5fd78cec375627c9b67f9353ccf950062d1677c9c6acb744d47d658f4a564191'}
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dig(b):return hashlib.sha256(b).hexdigest()
def checked(path,expected):
 assert path.is_file() and not path.is_symlink(),f'required regular file: {path}'
 assert sha(path)==expected,f'changed exact input: {path}'
 return path
def scan(root):
 assert root.is_dir() and not root.is_symlink()
 files={}
 for x in sorted(root.rglob('*')):
  assert not x.is_symlink(),f'unexpected symlink: {x}'
  if x.is_file():files[x.relative_to(root).as_posix()]=sha(x)
 return files
def encode(obj):return (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);ap.add_argument('--materialize-independent-project',type=Path);args=ap.parse_args()
 for n,pin in PIN.items():checked(BASE/n,pin)
 actual_import=json.loads((BASE/'actual-import-receipt.json').read_bytes());actual_native=json.loads((BASE/'actual-native-receipt.json').read_bytes())
 assert actual_import['actual_import_exit']==actual_native['actual_native_exit']==0 and actual_native['actual_project_bytes_unchanged'] is True
 assert actual_import['source_files_sha256']==PIN['actual-source-files.json'] and actual_import['import_files_sha256']==PIN['actual-import-files.json']
 assert actual_native['source_receipt_sha256']==PIN['source-receipt.json'] and actual_native['import_receipt_sha256']==PIN['actual-import-receipt.json']
 sources=json.loads((BASE/'actual-source-files.json').read_bytes());imports=json.loads((BASE/'actual-import-files.json').read_bytes());full=json.loads((BASE/'actual-full-files.json').read_bytes())
 assert len(sources)==2304 and len(imports)==708 and all(full.get(k)==v for k,v in sources.items()) and all(full.get(k)==v for k,v in imports.items())
 actual=scan(BASE/'project');assert actual==full,'actual R120 project full bytes changed'
 rec={x:json.loads(checked(PRIOR/x/'source-receipt.json',p).read_bytes()) for x,p in PRE.items()}
 p0=rec['native-only-readback-budget']['entries'];p1=rec['passive-fog-budget']['entries'];p2=rec['immutable-metadata-budget']['entries']
 patches={}
 for n,row in p2.items():
  assert sources[n]==row['before'];checked(BASE/'project'/n,row['before']);patches[n]=checked(PRIOR/'immutable-metadata-budget'/n,row['after']).read_bytes()
 n='frontier_r53_spacing_artist_bridge.gd'
 assert sources[n]==p0[n]['before'] and p0[n]['after']==p1[n]['before'];checked(BASE/'project'/n,p0[n]['before']);checked(PRIOR/'native-only-readback-budget'/n,p0[n]['after']);patches[n]=checked(PRIOR/'passive-fog-budget'/n,p1[n]['after']).read_bytes()
 n='frontier_r83_startup_transition_bridge.gd'
 assert sources[n]==p0[n]['before'];checked(BASE/'project'/n,p0[n]['before']);patches[n]=checked(PRIOR/'native-only-readback-budget'/n,p0[n]['after']).read_bytes()
 n='host.template.mjs'
 assert WEB_PIN[n]==p0[n]['before'] and p0[n]['after']==p1[n]['before'];checked(WEB/n,WEB_PIN[n]);checked(PRIOR/'native-only-readback-budget'/n,p0[n]['after']);host=checked(PRIOR/'passive-fog-budget'/n,p1[n]['after']).read_bytes()
 n='native-only-boot.template.mjs'
 boot=checked(WEB/n,WEB_PIN[n]).read_bytes()
 anchor=b'{onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}}';new=b'{nativeReadbackOnly:true,onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}}'
 assert boot.count(anchor)==1
 boot=boot.replace(anchor,new)
 # preserve exact R120 UI contract, config, manifest and source identity.
 for x in [b'ValleyCrownR120NativeOnlyReadback',b'ValleyCrownR120NativeScope',b'vc-r120-private-native-only-stage/1',b'r120-native-config',b'thresholdMs:1500']:
  assert x in boot
 assert len(patches)==6
 newsource=sources|{k:dig(v) for k,v in patches.items()}
 out=args.out
 assert not out.exists() and out.resolve()!=BASE.resolve(),'new overlay output required'
 out.mkdir(parents=True)
 (out/'project').mkdir();(out/'web').mkdir()
 for k,b in patches.items():(out/'project'/k).write_bytes(b)
 (out/'web'/'host.template.mjs').write_bytes(host)
 (out/'web'/'native-only-boot.template.mjs').write_bytes(boot)
 (out/'expected-source-files.json').write_bytes(encode(newsource))
 receipt={'schema':'vc-r121-native-only-performance-source-overlay/1','base_source_receipt_sha256':PIN['source-receipt.json'],'base_actual_import_receipt_sha256':PIN['actual-import-receipt.json'],'base_actual_native_receipt_sha256':PIN['actual-native-receipt.json'],'actual_exact_base_full_files_sha256':PIN['actual-full-files.json'],'actual_exact_base_full_files_count':len(full),'actual_exact_base_source_count':len(sources),'actual_exact_base_import_count':len(imports),'actual_exact_base_all_bytes_rehashed':True,'expected_source_files_sha256':sha(out/'expected-source-files.json'),'expected_source_count':len(newsource),'expected_import_files_sha256':PIN['actual-import-files.json'],'native_source_changes':{k:{'before':sources[k],'after':dig(v)} for k,v in patches.items()},'web_template_changes':{'host.template.mjs':{'before':WEB_PIN['host.template.mjs'],'after':dig(host)},'native-only-boot.template.mjs':{'before':WEB_PIN['native-only-boot.template.mjs'],'after':dig(boot)}},'actual_native_import':False,'actual_native_runtime':False,'actual_export':False,'actual_browser':False,'actual_performance_measured':False,'native_current_fog_camera_actor_site_stock_HUD_input_preserved':True,'full_renderer_path_unchanged':True,'actual_R120_scope_contract_preserved':True,'passive_native_readback_profile':'vc-r120-native-only-passive-observer/1','freshness_threshold_ms':1500,'public':False}
 if args.materialize_independent_project:
  dest=args.materialize_independent_project
  assert dest.resolve()!=BASE.resolve() and dest.resolve()!= (BASE/'project').resolve() and scan(dest)==full,'destination must be pre-existing exact independent R120 project copy'
  # Atomic replacement (no in-place hardlink modification). No source tree copy.
  for k,b in patches.items():
   t=dest/k;tmp=t.with_name(t.name+'.r121-overlay-temp');assert not tmp.exists();tmp.write_bytes(b);os.replace(tmp,t)
  expect=full|{k:dig(v) for k,v in patches.items()};assert scan(dest)==expect,'materialized exact project mismatch'
  assert scan(BASE/'project')==full,'base unexpectedly changed'
  receipt['actual_materialized_project']=str(dest.resolve());receipt['actual_materialized_full_files_sha256']=dig(encode(expect))
 (out/'source-overlay-receipt.json').write_bytes(encode(receipt))
 print(sha(out/'source-overlay-receipt.json'),out)
if __name__=='__main__':main()
