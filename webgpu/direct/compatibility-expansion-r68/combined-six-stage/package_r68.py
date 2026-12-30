#!/usr/bin/env python3
from pathlib import Path
import json,re,os,sys,hashlib,shutil,subprocess,tempfile
from PIL import Image
HERE=Path(__file__).resolve().parent
R66=Path('/tmp/vc-r66-prep/six-landscape-architecture-stage')
sys.path.insert(0,str(R66))
import scope_r66 as old
from stage import inventory,sha,row
BASE=R66/'stage'
STAGE=HERE/'stage'
PLASTER=Path('/tmp/vc-r67-prep/architecture-plaster')
HOUSE=Path('/tmp/vc-r67-prep/paid-building-hd')
INPUT=HERE.parent/'six-native-first-input'
ROUTE='frontier-six-r68-combined-native-first-pilot.html'
BOOT='boot_verified_parallel_r68_native_first.mjs'
HOST='compatibility-parallel-host-r68-native-first.mjs'
INTER='compatibility-parallel-interaction-r68-native-first.mjs'
SCENE='compatibility-parallel-scene-r67-paid-plaster.mjs'
ARCH='architecture-pbr-r67-paid-plaster.mjs'
PINS='architecture-plaster-pins-r67.mjs'
RECEIPT='parallel-combined-native-first-stage-receipt-r68.json'
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def package():
 assert not STAGE.exists()
 prior=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA)
 for d in (PLASTER,HOUSE,INPUT):subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=d,check=True)
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t)
  subprocess.run(['python',str(HOUSE/'compose_plaster.py'),str(PLASTER/'compatibility-parallel-scene-r67-architecture.mjs'),str(tmp/'house')],check=True)
  subprocess.run(['python',str(INPUT/'compose.py'),str(BASE/'runtime'),str(tmp/'input'),'--scene',SCENE],check=True)
  for name,pin,source,kind in [(SCENE,'9250329f95baac2567836616aa963534004bb886852ab6d1542fe1b49356b0f2',HOUSE,'house'),(ARCH,'59bd1533162004b0f6920965efe9548a9098bf6b880e52dc985185e635f13f06',HOUSE,'house'),(HOST,'045d027d0347a8fe8a28d446a378cbcf864ff3b817abb2e98313bd8985148a05',INPUT,'input'),(INTER,'7935ddaab0959df4f39058b23a53b8d2e4d4212ad9d5139516012395dc296cb9',INPUT,'input')]:
   assert sha(tmp/kind/name)==sha(source/'runtime'/name)==pin,name
  inherited=inventory(BASE);shutil.copytree(BASE,STAGE,copy_function=os.link)
  assert all((BASE/n).stat().st_ino==(STAGE/n).stat().st_ino for n in inherited)
  def copy(src,dest):
   assert not dest.exists();shutil.copy2(src,dest);assert row(src)==row(dest)
  def new(dest,s):
   assert not dest.exists();dest.write_text(s)
  out=STAGE/'runtime'
  for kind,names in [('house',(SCENE,ARCH)),('input',(HOST,INTER))]:
   for n in names:copy(tmp/kind/n,out/n)
  copy(PLASTER/PINS,out/PINS)
  new(out/BOOT,once((BASE/'runtime/boot_verified_parallel_r66_landscape_architecture.mjs').read_text(),'compatibility-parallel-host-r66-landscape-architecture.mjs',HOST))
  new(STAGE/ROUTE,once((BASE/old.ROUTE).read_text(),'boot_verified_parallel_r66_landscape_architecture.mjs',BOOT))
  pins=json.loads((PLASTER/'runtime-pins.json').read_text())['daub:balanced']
  assert [p['role'] for p in pins]==['diff','normal','arm']
  art=STAGE/'assets/architecture-r67';art.mkdir()
  for p in pins:
   f=Path(p['file']);assert f.parent==Path('architecture-r67')
   src=PLASTER/('derived-1k' if p['derived'] else 'official-2k')/f.name
   assert row(src)=={'sha256':p['sha256'],'bytes':p['bytes']}
   with Image.open(src) as im:assert im.format=='JPEG' and im.mode=='RGB' and im.size==tuple(p['dimensions'])==((2048,2048) if p['role']=='diff' else (1024,1024))
   copy(src,art/f.name)
  transfer=sum(p['bytes'] for p in pins)
  new(art/'SOURCE-CREDITS.json',json.dumps({'schema':'vc-r68-balanced-architecture-plaster-source/1','preset':'balanced','full_profile_installed':False,'selected':{'daub:balanced':pins},'official_manifest_sha256':sha(PLASTER/'official-source-manifest.json'),'runtime_pins_sha256':sha(PLASTER/'runtime-pins.json'),'scope':'original 2K diffuse + derived 1K auxiliary; actual rendered bindings unverified'},sort_keys=True,indent=2)+'\n')
  srcs={ROUTE,*('runtime/'+n for n in (HOST,INTER,SCENE,ARCH,PINS,BOOT))}
  edges={}
  for n in sorted(srcs):
   f=STAGE/n;s=f.read_text()
   if f.suffix=='.mjs':subprocess.run(['node','--check',str(f)],check=True)
   links=re.findall(r"(?:from\s*|import\s*\()?['\"]([.]{1,2}/[^'\"]+?\.mjs)['\"]",s)
   for link in links:
    dest=(f.parent/link).resolve();assert dest.is_relative_to(STAGE) and dest.is_file(),(n,link)
   edges[n]=sorted(set(links))
  cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',(STAGE/ROUTE).read_text())[0])
  assert cfg['mainPack']==prior['pack']['path'] and cfg['fileSizes'][cfg['mainPack']]==prior['pack']['bytes'] and cfg['executable']=='frontier-parallel-r46'
  assert row(STAGE/prior['pack']['path'])=={'bytes':prior['pack']['bytes'],'sha256':prior['pack']['sha256']}
  assert sha(STAGE/'parallel-pilot-manifest-r46.json')==prior['manifest_sha256']
  actual=inventory(STAGE);adds={n:v for n,v in actual.items() if n not in inherited}
  assert all(actual[n]==v for n,v in inherited.items())
  assert set(adds)==srcs|{'assets/architecture-r67/'+Path(p['file']).name for p in pins}|{'assets/architecture-r67/SOURCE-CREDITS.json'}
  m=HERE/'stage-manifest-r68.json';new(m,json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
  r={'schema':'vc-r68-private-six-combined-native-first-stage/1','private':True,'public':False,'browser':False,'export':False,'push':False,'deployment':False,'route':ROUTE,'prior_stage_sha256':old.STAGE_SHA,'stage_manifest_sha256':sha(m),'native_manifest_sha256':prior['manifest_sha256'],'native_pack':prior['pack'],'native_pack_hardlinked':True,'native_authority_unchanged':True,'native_fallback_retained':True,'trusted_preview_open_direct_input':True,'inherited_files':len(inherited),'inherited_hardlink_verified':True,'added':adds,'relative_local_import_edges':edges,'source_only_syntax_checked':True,'source_compositions_byte_exact':True,'architecture_preset':'balanced','architecture_full_profile_installed':False,'new_plaster_transfer_bytes':transfer,'inherited_architecture_transfer_bytes':8057672,'actual_visual_binding_unverified':True,'input_source_ledger_sha256':sha(INPUT/'SHA256SUMS'),'house_source_ledger_sha256':sha(HOUSE/'SHA256SUMS'),'plaster_source_ledger_sha256':sha(PLASTER/'SHA256SUMS')}
  new(STAGE/RECEIPT,json.dumps(r,sort_keys=True,indent=2)+'\n')
  print('R68 receipt',sha(STAGE/RECEIPT),'manifest',sha(m),'inherited',len(inherited),'added',len(adds),'new JPEG bytes',transfer)
if __name__=='__main__':package()
