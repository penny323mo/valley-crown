#!/usr/bin/env python3
"""Source-only composition of exact R67 four-person native art; no Godot invocation."""
from pathlib import Path
import hashlib,json,os,tempfile,sys,difflib,shutil
P=Path(__file__).resolve().parent
VIEW='frontier_r51_spacing_view.gd';PRESETS='export_presets.cfg';NEW='frontier_r70_native_four_hd.gd'
PINS={VIEW:'edde9268d8bf680b12237dd08e00fc3a5f7f1eca490a4fe66ff79b5637d551ac',PRESETS:'c4d53a65b57f02d628efbf67194be2b4b835628cd74428bca4e17ce1362152c9','frontier_v15_civic_crossroads_product_terrain.gd':'4c9fec03390e15736adb4b60ed403641303ef9da4a38361a94fc952c937f47e1','frontier_v14_civic_product_ground.gdshader':'bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc','frontier_v19_timber_gate_forecourt_ground.gdshader':'3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978','frontier_realm_stone_forecourt.gd':'dacbbc2878998a64133ee268c059021964dec3cdfb11490530d87bc40f36511d','frontier_recovery_real_keep.gd':'195d1962d54961a3f83c66ea019eb3563f0fc35f0d1aee7c70ed47d584227763'}
PINS.update({'art/civic/meadow_photo.jpg': '2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2', 'art/civic/track_photo.jpg': 'cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08', 'art/civic/MEADOW-PHOTO-PROVENANCE.json': '9f5150840a7ef544c197f0125aa890f68169461eecac4981e3382472fd0dfde3', 'art/strongholds/forecourt/wall_diff_512.res': 'ac6a3ddb8fb5a8be3521df7471a68bd4fa1ac31ad7a4cc17ff18377d3857fe5b', 'art/strongholds/forecourt/wall_nor_gl_512.res': 'e39c9ba18afcb426d7f6b5857aedc1a6f7fb249519ccf2ef4f20a7668c45604a', 'art/strongholds/forecourt/wall_arm_512.res': '636a3b0372b1b561573b2329325cf55a65070184f2f0713a4615a79af6a986c4', 'art/strongholds/forecourt/SOURCE-CREDITS.md': '56bb14717cbf34299fe66b53b758b05f2621da3d9241e52342287bb3cf8c1f24', 'art/strongholds/stone-keep-compound.glb': 'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c', 'frontier_r51_spacing_scope.gd': '8d1a03dff1775f63b88a4b0d78220a637b26af132e41adc753cb41c3aa8b75ec', 'frontier_r53_spacing_district_contact.gd': 'de86eccc600e1180f71e006a0917ac6e82a8e74484400d37507c10b1ff285190', 'frontier_r53_spacing_gate_forecourt.gd': '051762f1ba07e934eece50489df5a242d724a5fb703ffac7b7165bbf6316c26e', 'frontier_r61_native_presentation_bridge.gd': '0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa', 'frontier_r66_command_art_hud.gd': 'e0d31730837711884fb4962136428478ced781f88d54ce89c66d33e72be407d2', 'frontier_r67_committed_infantry_motion.gd': '9c3c007643d2cb92dff93e83631367a3063b71311047493e970f2df4fe96010b', 'frontier_r67_native_immersive_title.gd': '73e8a194b7da9541a6ecebe3420fb85fc5e7dc9111ce62dd2ca3c8fa8cd88e23', 'frontier_team_view.gd': 'e85ca39cdc6df323a5f4a3184d7b2bac2fa8c144a3963d49fa8a28b201220046', 'frontier_team_match.gd': '18b060960b238c6b30c3be3dbd8e2f663dbf620b7ecdfb97ff8148fb99a12874', 'frontier_r51_spacing_slot_fence.gd': 'c691c70c32615fd6fb8a9aa07e6879df1aa0681934edc768e4b872fe4d0de1c1', 'frontier_r51_spacing_ai.gd': '9e8e15dc0b29b371f2f4fd8a8374b0c76f59fc12e5177706c7aed927b423059b'})
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def patch_view(s):
 s=replace(s,'const R67Title=preload("res://frontier_r67_native_immersive_title.gd")','const R67Title=preload("res://frontier_r67_native_immersive_title.gd")\nconst R70NativeHD=preload("res://frontier_r70_native_four_hd.gd")\nvar r70_native_hd=R70NativeHD.new()')
 s=replace(s,'\tworld.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))','\tworld.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))\n\tr70_native_hd.bind_ground(self)')
 # Existing native update after real bot and scope acquired. Subsequent
 # view refresh retries only until own keep is genuinely currently visible;
 # any failed exact-source attempt is terminal, not repeated.
 s=replace(s,'func _r53_release_landscape():','func refresh(delta:float):\n\tsuper.refresh(delta)\n\tif not r70_native_hd.keep_attempted and SpacingScope.active_view(self):r70_native_hd.bind_own_keep(self)\n\nfunc r70_native_hd_receipt()->Dictionary:return r70_native_hd.receipt(self)\n\nfunc _r53_release_landscape():')
 s=replace(s,'\tproduct_landscape=null;r53_landscape_attempted=false\n\nfunc r53_refresh_actual_landscape()', '\tproduct_landscape=null;r53_landscape_attempted=false\n\tr70_native_hd.reset()\n\nfunc r53_refresh_actual_landscape()')
 return s
def patch_preset(s):
 # .bin prevents importer replacing raw JPEG/PNG with ctex; exact raw
 # PCK payload checked by future native qualification. Preserve all filters.
 l=[x for x in s.splitlines() if x.startswith('include_filter=')]
 assert len(l)==1 and l[0].endswith('"')
 return replace(s,l[0],l[0][:-1]+',art/native-r70-hd/*.bin,art/native-r70-hd/SOURCE-CREDITS.json"')
def main(root,mode):
 root=Path(root).resolve()
 for n,h in PINS.items():
  p=root/n;assert p.is_file() and not p.is_symlink() and sha(p)==h, f'HOLD exact R67 source {n}'
 for n in (NEW,'art/native-r70-hd'):
  assert not (root/n).exists(),f'HOLD target already has new source {n}'
 new={VIEW:patch_view((root/VIEW).read_text()).encode(),PRESETS:patch_preset((root/PRESETS).read_text()).encode(),NEW:(P/NEW).read_bytes()}
 manifest=json.loads((P/'asset-manifest.json').read_text());assets={}
 for row in manifest['rows']:
  p=Path(row['source_absolute']);assert p.is_file() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
  assert row['native_path'] not in assets
  assets[row['native_path']]=p
 # Credits are portable; omit internal executor paths.
 public_rows=[{k:v for k,v in row.items() if k not in ['source_absolute','local_file']} for row in manifest['rows']]
 new['art/native-r70-hd/SOURCE-CREDITS.json']=(json.dumps({'schema':manifest['schema'],'rows':public_rows},indent=2)+'\n').encode()
 out={n:{'old_sha256':PINS.get(n),'new_sha256':digest(b),'bytes':len(b)} for n,b in new.items()}
 out.update({n:{'old_sha256':None,'new_sha256':sha(p),'bytes':p.stat().st_size} for n,p in assets.items()})
 if mode=='diff':
  for n in [VIEW,PRESETS]:
   (P/(n+'.patch')).write_text(''.join(difflib.unified_diff((root/n).read_text().splitlines(True),new[n].decode().splitlines(True),fromfile='a/'+n,tofile='b/'+n)))
 elif mode=='apply':
  # One exact raw copy per native role; no duplicate .jpg/.png importer copies.
  def write(path,b):
   path.parent.mkdir(parents=True,exist_ok=True)
   with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as t:t.write(b);tmp=t.name
   os.chmod(tmp,0o644);os.replace(tmp,path)
  for n,b in new.items():write(root/n,b)
  for n,p in assets.items():
   path=root/n;path.parent.mkdir(parents=True,exist_ok=True)
   try:os.link(p,path)
   except OSError:shutil.copy2(p,path)
   assert sha(path)==out[n]['new_sha256']
 print(json.dumps({'schema':'vc-r70-native-four-hd-source-only/1','exact_parent_pins':PINS,'changes':out,'raw_assets':len(assets),'raw_unique_bytes':sum(p.stat().st_size for p in assets.values()),'actual_game':False,'actual_native_binding':False,'browser':False,'export':False,'public':False},indent=2))
if __name__=='__main__':
 if len(sys.argv)!=3 or sys.argv[2] not in ('diff','apply'):raise SystemExit('Usage: compose.py <fresh exact R67 native source project> diff|apply')
 main(sys.argv[1],sys.argv[2])
