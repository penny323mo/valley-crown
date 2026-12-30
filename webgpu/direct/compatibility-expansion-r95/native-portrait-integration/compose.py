#!/usr/bin/env python3
"""R95 exact portrait overlay into an already-created independent R94 copy. No copy/import/runtime itself."""
import argparse,hashlib,json,pathlib,shutil
D=pathlib.Path(__file__).resolve().parent;W=D.parent
BASE=W/'vc-r94-four-art-clarity-source'
OVERLAY=W/'vc-r93-native-command-portrait-quality-studio'
BASE_SHA='2ccdcdc189c5f360ff0f1bf3cb19edb90e3382f0c9e9a408f6a4c9f455a4d1c9'
OVERLAY_SHA='87e633a7ff3a1d0f0546cc81bc7e1663e11cd63ace8b77628fb8bd3c23cea580'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def scan(p):return {x.relative_to(p).as_posix():h(x) for x in sorted(p.rglob('*')) if x.is_file()}
def sub(rows,n):return {k:v for k,v in rows.items() if n=='full' or n=='source' and not k.startswith('.godot/') or n=='import' and k.startswith('.godot/imported/')}
def write(p,obj):
 assert not p.exists(),p
 p.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n');return h(p)
def source_audit():
 assert h(BASE/'source-receipt.json')==BASE_SHA and h(OVERLAY/'source-receipt.json')==OVERLAY_SHA
 b=json.loads((BASE/'source-receipt.json').read_text());o=json.loads((OVERLAY/'source-receipt.json').read_text())
 r=scan(BASE/'project')
 for n in ['source','import','full']:
  f=BASE/f'{n}-files.json';assert b[n]==[len(sub(r,n)),h(f)] and json.loads(f.read_text())==sub(r,n)
 assert all(r.get(k)==v for k,v in o['exact_base'].items())
 assert scan(OVERLAY/'overlay')==o['output'] and o['actual_studio_asset_render_exit']==0
 assert h(OVERLAY/'render-receipt.json')==o['studio_render_receipt_sha256']
 assert h(OVERLAY/'source-dimension-audit.json')==o['source_audit_sha256']
 assert o['active_candidate_roles']==['villager','archer'] and not o['actual_native_runtime']
 return r,o
def preset(p):
 s=p.read_text();a='include_filter="';b='proof_r62_native_lease.gd.uid"'
 assert s.count(a)==1 and s.count(b)==1
 return s.replace(a,a+'ui/portraits/r93/SOURCE-CREDITS.md,').replace(b,'proof_r62_native_lease.gd.uid,proof_r95_portrait_bindings.gd,proof_r95_portrait_bindings.gd.uid"')
def planned():
 r,o=source_audit();p=preset(BASE/'project/export_presets.cfg')
 delta=o['output']|{'export_presets.cfg':bsha(p.encode())}
 return r,o,p,delta
def manifests(out,rows):
 result={}
 for n in ['source','import','full']:
  s=sub(rows,n);f=out/f'{n}-files.json';result[n]=[len(s),write(f,s)]
 return result
def apply(target):
 target=target.resolve();assert target!=BASE and BASE not in target.parents and target.is_relative_to(W) and target.is_dir()
 p=target/'project';r,o,preset_text,delta=planned()
 assert scan(p)==r,'target must be independent exact R94 full copied project; this script does not create it'
 for n in r:
  x=p/n;y=BASE/'project'/n;assert (x.stat().st_dev,x.stat().st_ino)!=(y.stat().st_dev,y.stat().st_ino),'target inherited hardlink '+n
 for n,v in o['output'].items():
  src=OVERLAY/'overlay'/n;dst=p/n;dst.parent.mkdir(parents=True,exist_ok=True)
  assert (n not in r and not dst.exists()) or (n in o['exact_base'] and h(dst)==o['exact_base'][n])
  if dst.exists():
   # Never mutate an inherited hard link to a frozen project.
   assert (dst.stat().st_dev,dst.stat().st_ino)!=( (BASE/'project'/n).stat().st_dev,(BASE/'project'/n).stat().st_ino )
  shutil.copy2(src,dst);assert h(dst)==v
 f=p/'export_presets.cfg';assert (f.stat().st_dev,f.stat().st_ino)!=((BASE/'project/export_presets.cfg').stat().st_dev,(BASE/'project/export_presets.cfg').stat().st_ino);f.write_text(preset_text)
 actual=scan(p);assert actual==r|delta and scan(BASE/'project')==r
 out=target/'r95-pre-import';out.mkdir(exist_ok=False)
 receipt={'schema':'vc-r95-portrait-overlay-pre-import-source/1','actual_r94_base_receipt_sha256':BASE_SHA,'actual_studio_overlay_sha256':OVERLAY_SHA,'delta':delta,'base_unchanged':True,'actual_native_runtime':False,'actual_import':False,'fixture_excluded':True,**manifests(out,actual)}
 print(write(out/'source-receipt.json',receipt))
def seal(target):
 p=target/'project';r,o,pr,delta=planned();prior=r|delta
 pre=target/'r95-pre-import/source-receipt.json';assert pre.is_file()
 q=json.loads(pre.read_text());assert q['schema']=='vc-r95-portrait-overlay-pre-import-source/1' and q['actual_r94_base_receipt_sha256']==BASE_SHA and q['delta']==delta
 for n in ['source','import','full']:
  f=pre.parent/f'{n}-files.json';assert q[n]==[len(sub(prior,n)),h(f)] and json.loads(f.read_text())==sub(prior,n)
 now=scan(p);source=sub(now,'source');old=sub(prior,'source');imports=sub(now,'import');oldimports=sub(prior,'import')
 assert all(source.get(k)==v for k,v in old.items()) and all(imports.get(k)==v for k,v in oldimports.items())
 added=set(source)-set(old);neededd={'ui/portraits/r93/archer.png.import','ui/portraits/r93/villager.png.import'}
 assert neededd<=added and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in old for k in added-neededd),'only new PNG import sidecars and genuine existing script UID sidecars expected'
 new=set(imports)-set(oldimports)
 assert len(new)==4 and all(k.startswith(('.godot/imported/archer.png-','.godot/imported/villager.png-')) and k.endswith(('.ctex','.md5')) for k in new)
 # Each real .import remap must identify actual new source path+new
 # cache destination, not an alias to same basename in old 128 folder.
 import re
 for role in ['archer','villager']:
  path=f'ui/portraits/r93/{role}.png.import';text=(p/path).read_text()
  m=re.search(r'^path="res://([^"]+)"$',text,re.M);assert m and m[1] in new and m[1].endswith('.ctex')
  assert f'source_file="res://ui/portraits/r93/{role}.png"' in text
 assert scan(BASE/'project')==r
 out=target/'r95-imported';out.mkdir(exist_ok=False)
 receipt={'schema':'vc-r95-portrait-overlay-imported-source/1','pre_import_receipt_sha256':h(pre),'actual_r94_base_receipt_sha256':BASE_SHA,'actual_studio_overlay_sha256':OVERLAY_SHA,'actual_imported_rows':{k:imports[k] for k in sorted(new)},'generated_existing_script_uid_sidecars':sorted(added-neededd),'inherited_538_imports_exact':True,'native_scene_source_unmodified_except_portraits':True,'actual_import':True,'actual_native_runtime':False,'fixture_excluded':True,'public':False,**manifests(out,now)}
 # Require operator's prior actual Godot import raw exit/log at target.
 log=target/'portrait-import.log';exitfile=target/'portrait-import.exit';assert log.is_file() and exitfile.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text()
 assert not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log.read_text());receipt['actual_import_log_sha256']=h(log)
 print(write(out/'source-receipt.json',receipt))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['audit','apply','seal']);a.add_argument('target',type=pathlib.Path,nargs='?');a=a.parse_args()
 if a.action=='audit':
  r,o,p,d=planned();print('exact R94 source',len(r),'planned source changes',len(d),'preserving 538 prior import rows')
 else:
  assert a.target
  (apply if a.action=='apply' else seal)(a.target)
