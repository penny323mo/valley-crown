#!/usr/bin/env python3
"""Compose exact private R66 six candidate. No browser, export, push, deployment."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,tempfile,subprocess
from PIL import Image
HERE=Path(__file__).resolve().parent
R63=Path('/tmp/vc-r63-prep/six-stage-gameplay')
sys.path.insert(0,str(R63))
import scope_r63
BASE=R63/'stage'
ARCH=HERE.parent/'architecture-materials'
LAND=HERE.parent/'six-landscape-composition'
STAGE=HERE/'stage'
ROUTE='frontier-six-r66-landscape-architecture-pilot.html'
BOOT='boot_verified_parallel_r66_landscape_architecture.mjs'
HOST='compatibility-parallel-host-r66-landscape-architecture.mjs'
SCENE='compatibility-parallel-scene-r66-architecture.mjs'
RECEIPT='parallel-landscape-architecture-stage-receipt-r66.json'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  while b:=r.read(1024*1024):h.update(b)
 return h.hexdigest()
def row(f):return {'sha256':sha(f),'bytes':f.stat().st_size}
def exact_replace(s,old,new):
 assert s.count(old)==1,(old,s.count(old))
 return s.replace(old,new)
def inventory(root):
 return {str(f.relative_to(root)):row(f) for f in sorted(root.rglob('*')) if f.is_file() and not f.is_symlink()}
def stage():
 assert not STAGE.exists(),STAGE
 parent=scope_r63.exact_stage(BASE,BASE/scope_r63.STAGE_RECEIPT,scope_r63.STAGE_SHA)
 for d in (ARCH,LAND):subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=d,check=True)
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t)
  subprocess.run(['python',str(LAND/'compose.py'),str(BASE/'runtime/compatibility-parallel-scene-r63-progressive.mjs'),str(tmp/'land')],check=True)
  assert sha(tmp/'land/compatibility-parallel-scene-r66-landscape.mjs')==sha(LAND/'runtime/compatibility-parallel-scene-r66-landscape.mjs')=='5f8236797b1067d87ee750bf25668ad4eec7c598770b5e0e1b3c2ddf46868e8a'
  assert sha(tmp/'land/parallel-landscape-r66.mjs')==sha(LAND/'runtime/parallel-landscape-r66.mjs')=='49af2b43dba6dfb94f2a492bd8b1c8d0f138b87374a86c21a331ac5d7dde5f52'
  subprocess.run(['python',str(ARCH/'compose_six.py'),str(tmp/'land/compatibility-parallel-scene-r66-landscape.mjs'),str(tmp/SCENE)],check=True)
  assert sha(tmp/SCENE)==sha(ARCH/'runtime'/SCENE)=='322bc66b9dad8ff4b7657a91b5c51e40a0ab2d432be64d0e42fb7abe931459a0'
  inherited=inventory(BASE)
  shutil.copytree(BASE,STAGE,copy_function=os.link)
  for n,info in inherited.items():
   assert (BASE/n).stat().st_ino==(STAGE/n).stat().st_ino,n
  out=STAGE/'runtime'
  def copy(src,dest):
   assert not dest.exists()
   shutil.copy2(src,dest);assert row(src)==row(dest)
  copy(tmp/SCENE,out/SCENE)
  copy(tmp/'land/parallel-landscape-r66.mjs',out/'parallel-landscape-r66.mjs')
  copy(ARCH/'runtime/architecture-pbr-r66.mjs',out/'architecture-pbr-r66.mjs')
  copy(ARCH/'runtime/architecture-pins-r66.mjs',out/'architecture-pins-r66.mjs')
  def newfile(dest,s):
   assert not dest.exists();dest.write_text(s)
  newfile(out/HOST,exact_replace((BASE/'runtime/compatibility-parallel-host-r63-progressive.mjs').read_text(),'compatibility-parallel-scene-r63-progressive.mjs',SCENE))
  newfile(out/BOOT,exact_replace((BASE/'runtime/boot_verified_parallel_r63_progressive.mjs').read_text(),'compatibility-parallel-host-r63-progressive.mjs',HOST))
  newfile(STAGE/ROUTE,exact_replace((BASE/scope_r63.ROUTE).read_text(),'boot_verified_parallel_r63_progressive.mjs',BOOT))
  # Both genuine 2K diffuse files and four reproducibly derived aux maps only.
  # Full profile metadata remains pinned source code, but no full assets or
  # selectable full preset are installed; renderer hard-codes balanced.
  pins=json.loads((ARCH/'runtime-pins.json').read_text())
  selected={k:pins[k] for k in ('timber:balanced','roof:balanced')}
  artdir=STAGE/'assets/architecture-r66';artdir.mkdir()
  for k,rows in selected.items():
   assert [p['role'] for p in rows]==['diff','normal','arm']
   for p in rows:
    file=Path(p['file']);assert file.parent==Path('architecture-r66')
    src=ARCH/('derived-1k' if p['derived'] else 'official-2k')/file.name
    assert row(src)=={'sha256':p['sha256'],'bytes':p['bytes']}
    with Image.open(src) as im:assert im.format=='JPEG' and im.mode=='RGB' and im.size==tuple(p['dimensions'])
    assert tuple(p['dimensions'])==((2048,2048) if p['role']=='diff' else (1024,1024))
    copy(src,artdir/file.name)
  total=sum(p['bytes'] for rows in selected.values() for p in rows)
  assert total==8057672
  newfile(artdir/'SOURCE-CREDITS.json',json.dumps({'schema':'vc-r66-balanced-architecture-source/1','preset':'balanced','full_profile_installed':False,'scope':'only exact original 2K diffuse and renormalized derived 1K auxiliary, CC0; actual rendered binding unverified','selected':selected,'official_manifest_sha256':sha(ARCH/'official-source-manifest.json'),'runtime_pins_sha256':sha(ARCH/'runtime-pins.json')},sort_keys=True,indent=2)+'\n')
  srcfiles={ROUTE,*('runtime/'+n for n in (BOOT,HOST,SCENE,'architecture-pbr-r66.mjs','architecture-pins-r66.mjs','parallel-landscape-r66.mjs'))}
  edges={}
  for n in sorted(srcfiles):
   f=STAGE/n;s=f.read_text()
   if f.suffix=='.mjs':subprocess.run(['node','--check',str(f)],check=True)
   links=re.findall(r"(?:from\s*|import\s*\()?['\"]([.]{1,2}/[^'\"]+?\.mjs)['\"]",s)
   for link in links:
    target=(f.parent/link).resolve();assert target.is_relative_to(STAGE) and target.is_file(),(n,link)
   edges[n]=sorted(set(links))
  # A local stage manifest changes, but immutable signed R46 native manifest
  # and content-addressed PCK remain exactly byte-identical.
  cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',(STAGE/ROUTE).read_text())[0])
  assert cfg['mainPack']==parent['pack']['path'] and cfg['fileSizes'][cfg['mainPack']]==parent['pack']['bytes'] and cfg['executable']=='frontier-parallel-r46'
  assert row(STAGE/parent['pack']['path'])=={'bytes':parent['pack']['bytes'],'sha256':parent['pack']['sha256']}
  assert sha(STAGE/'parallel-pilot-manifest-r46.json')==parent['manifest_sha256']
  assert (BASE/parent['pack']['path']).stat().st_ino==(STAGE/parent['pack']['path']).stat().st_ino
  actual=inventory(STAGE)
  additions={n:v for n,v in actual.items() if n not in inherited}
  assert all(actual[n]==v for n,v in inherited.items())
  assert set(additions)==srcfiles|{'assets/architecture-r66/'+Path(p['file']).name for rows in selected.values() for p in rows}|{'assets/architecture-r66/SOURCE-CREDITS.json'}
  m=HERE/'stage-manifest-r66.json'
  newfile(m,json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
  receipt={'schema':'vc-r66-private-six-landscape-architecture-stage/1','private':True,'public':False,'browser':False,'export':False,'push':False,'deployment':False,'route':ROUTE,'prior_stage_sha256':scope_r63.STAGE_SHA,'stage_manifest_sha256':sha(m),'native_manifest_sha256':parent['manifest_sha256'],'native_pack':parent['pack'],'native_pack_hardlinked':True,'native_authority_unchanged':True,'progressive_fallback_unchanged':True,'inherited_files':len(inherited),'inherited_hardlink_verified':True,'added':additions,'source_only_syntax_checked':True,'source_compositions_byte_exact':True,'relative_local_import_edges':edges,'architecture_preset':'balanced','architecture_full_profile_installed':False,'architecture_transfer_bytes':total,'actual_binding_unverified':True,'architecture_source_ledger_sha256':sha(ARCH/'runtime-pins.json'),'landscape_source_ledger_sha256':sha(LAND/'SHA256SUMS')}
  newfile(STAGE/RECEIPT,json.dumps(receipt,sort_keys=True,indent=2)+'\n')
  print('R66 exact stage receipt SHA',sha(STAGE/RECEIPT),'manifest',sha(m),'inherited',len(inherited),'additions',len(additions),'new texture bytes',total)
if __name__=='__main__':stage()
