#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,shutil,sys
ASSET=Path('/tmp/vc-r76-prep/native-title-refinement')
BASE=Path('/workspace/scratch/539b1a9434de/vc-r77-four-native-live-intent-source/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root):
 return {str(p.relative_to(root)):sha(p) for p in root.rglob('*') if p.is_file()}
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
expected={
'frontier_r67_native_immersive_title.gd':'73e8a194b7da9541a6ecebe3420fb85fc5e7dc9111ce62dd2ca3c8fa8cd88e23',
'frontier_r51_spacing_view.gd':'266db611fa71d852bf76d003a6da98e6e8ddd784213b63a30b67a4d92edf846d',
'frontier_r70_native_four_hd.gd':'982088d05a5aeb90441e037b89f47f4d6a70a70a2bda9978133a1fdf10f4f088'
}
source=json.loads((ASSET/'source-receipt.json').read_text())
title=source['output_title']
assert title['sha256']=='078267ec0dd8010863b4c6f8c4bbe68705e10e22549a3515321018f20d7d9f84'
assets=source['asset_files']
assert assets['art/native-r76-title/tevy-castle-keep-lod1-standard.glb']['sha256']=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'
def verify_inputs(target):
 for name,h in expected.items():assert sha(target/name)==h,(name,'not exact R77 title integration base')
 for name,pin in {title['file']:title,**assets}.items():assert sha(ASSET/name)==pin['sha256'] and (ASSET/name).stat().st_size==pin['bytes'],name
def overlay(target):
 verify_inputs(target)
 for name,pin in assets.items():
  p=target/name
  if p.exists():assert sha(p)==pin['sha256'],(name,'shared title/keep collision')
  else:
   p.parent.mkdir(parents=True,exist_ok=True)
   shutil.copy2(ASSET/name,p)
 shutil.copy2(ASSET/title['file'],target/title['file'])
def main():
 mode=sys.argv[1]
 if mode=='overlay':
  target=Path(sys.argv[2]).resolve()
  assert target!=BASE.resolve() and target.is_dir(),'refuse frozen base'
  overlay(target)
  return
 assert mode=='independent'
 dest=Path(sys.argv[2]).resolve();assert not dest.exists()
 verify_inputs(BASE)
 a=rows(BASE)
 dest.mkdir(parents=True)
 target=dest/'project';shutil.copytree(BASE,target,copy_function=shutil.copy2)
 for name in ('data','cache','config'):(dest/name).mkdir()
 overlay(target)
 b=rows(target)
 changed={k for k in set(a)|set(b) if a.get(k)!=b.get(k)}
 assert changed=={title['file'],*assets},changed
 assert rows(BASE)==a
 assert all((BASE/k).stat().st_ino!=(target/k).stat().st_ino or (BASE/k).stat().st_dev!=(target/k).stat().st_dev for k in set(a)&set(b))
 src=lambda x:{k:v for k,v in x.items() if not any(y.startswith('.') for y in Path(k).parts)}
 imp=lambda x:{k:v for k,v in x.items() if Path(k).parts[:2]==('.godot','imported')}
 assert imp(a)==imp(b)
 receipt={'schema':'vc-r79-title-overlay-on-exact-r77-source/1','r76_refinement_receipt_sha256':sha(ASSET/'source-receipt.json'),'base_exact_source':manifest(src(a)),'candidate_exact_source':manifest(src(b)),'old_imports_unchanged':manifest(imp(a)),'full_delta':{k:{'before':a.get(k),'after':b.get(k)} for k in sorted(changed)},'base_unchanged':True,'independent_no_hardlinks':True,'actual_new_asset_import':False,'actual_native_title_runtime':False,'game_export':False,'deploy':False,'ci':False,'push':False}
 (out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
 (out/'source-files.json').write_text(json.dumps(src(b),sort_keys=True,indent=2)+'\n')
 (out/'import-files.json').write_text(json.dumps(imp(b),sort_keys=True,indent=2)+'\n')
 (out/'combined-path.txt').write_text(str(dest)+'\n')
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
