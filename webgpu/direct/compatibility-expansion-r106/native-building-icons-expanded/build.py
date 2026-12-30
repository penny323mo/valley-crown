from pathlib import Path
import hashlib,json,shutil
from PIL import Image
D=Path(__file__).resolve().parent
B=D.parent/'vc-r105-four-civic-gameplay-private-source';P=B/'project'
prior=D.parent/'vc-r104-native-building-portrait-studio'
O=D/'overlay';A=O/'ui/portraits/r104'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B/'source-receipt.json')=='842201a80fbe630b7a3a720dad0f67a89cf170547e6b1b822fbd9d370a186a1b'
assert sha(prior/'overlay-receipt.json')=='86c7693b206a62fc2a23eed42cf037adbc2d88c392b0dc34c2220b8370e2d0d9'
r=json.loads((prior/'overlay-receipt.json').read_text())
for kind in ['barracks','stable','house']:
 src=prior/'overlay/ui/portraits/r104'/f'{kind}.png';assert sha(src)==r['source_new'][f'ui/portraits/r104/{kind}.png'];shutil.copyfile(src,A/src.name)
extra=json.loads((D/'asset-studio/render-receipt.json').read_text());assert (D/'asset-studio/render.exit').read_text().strip()=='0'
for kind in ['farm','storehouse']:
 src=D/'asset-studio'/f'{kind}.png';assert sha(src)==extra[kind]['output_sha256'];shutil.copyfile(src,A/src.name)
 for path,h in extra[kind]['source_paths_sha256'].items():
  if path in ['diffuse','normal']:path='art/settlement/realm-furrows-'+path+'.jpg'
  assert sha(P/path)==h
old=json.loads((prior/'overlay/ui/portraits/r104/SOURCE-RECEIPT.json').read_text())
for kind in ['barracks','stable','house']:
 v=old['icons'][kind]['actual_asset_render']
 if 'source' in v:assert sha(P/v['source'])==v['source_sha256']
 for path,h in v.get('source_paths',{}).items():assert sha(P/path)==h
 for row in v.get('actual_source_material_overrides',v.get('source_material_overrides',[])):
  for path,h in zip(row['source_paths'],row['source_sha256']):assert sha(P/path)==h
for kind in ['farm','storehouse']:
 im=Image.open(A/f'{kind}.png');assert im.mode=='RGBA' and im.size==(512,512);bounds=im.getchannel('A').getbbox();assert bounds and all(v>0 for v in bounds[:2]) and all(v<512 for v in bounds[2:])
 old['icons'][kind]={'sha256':sha(A/f'{kind}.png'),'pixels':[512,512],'alpha_bounds':list(bounds),'byte_size':(A/f'{kind}.png').stat().st_size,'actual_asset_render':extra[kind]}
old['schema']='vc-r106-native-expanded-building-icon-source/1';old['extra_builder_sha256']=sha(D/'render_extra.py');old['raw_extra_render_log_sha256']=sha(D/'asset-studio/render.log')
(A/'SOURCE-RECEIPT.json').write_text(json.dumps(old,indent=2)+'\n')
credit=(prior/'overlay/ui/portraits/r104/SOURCE-CREDITS.md').read_text()+'''
R106 additions:
- Granary (paid Storehouse), Vinish.Dev, CC BY4.0 https://vinish.dev/free-3d-models/medieval-village and https://creativecommons.org/licenses/by/4.0/. Exact six-surface native source art/settlement/storehouse.glb, original source geometry/materials and muted Warden roof tint. Original native source credit art/ASSET-CREDITS.md.
- Tevy Wheat Field Patch https://tevy.dev/models/wheat-patch CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/. Exact existing native derived 252-triangle wheat patch, whole authored rows/cards preserved with original alpha MASK .5. Real native 3.90×2.90 soil bed, derived true photographic Poly Haven Farm Furrows by Amal Kumar, CC0 https://polyhaven.com/a/farm_furrows; exact native diffuse/normal source, original native UV and studio tint. Outer occupied headland omitted from icon. Preserve full art/settlement/REALM-DRILLED-WHEAT-CREDITS.txt. This remains actual source-rendered studio artwork, not game screenshots.
'''
(A/'SOURCE-CREDITS.md').write_text(credit)
assert sha(P/'frontier_team_view.gd')==r['files_changed']['frontier_team_view.gd']['before']
s=(prior/'overlay/frontier_team_view.gd').read_text();a='kind in ["barracks","stable","house"]';assert s.count(a)==1
(O/'frontier_team_view.gd').write_text(s.replace(a,'kind in ["barracks","stable","house","farm","storehouse"]'))
p=P/'export_presets.cfg';assert sha(p)=='b0a4cd89211d38b38503e5b1ce0137e3b5f2f69ce27d21a9f006fe0694abfac1'
s=p.read_text();a='ui/portraits/r93/SOURCE-CREDITS.md,';assert s.count(a)==1
(O/'export_presets.cfg').write_text(s.replace(a,a+'ui/portraits/r104/SOURCE-CREDITS.md,ui/portraits/r104/SOURCE-RECEIPT.json,'))
out={'schema':'vc-r106-native-expanded-five-building-icon-overlay/1','base_r105_receipt_sha256':sha(B/'source-receipt.json'),'base_source_inventory_sha256':sha(B/'actual-source-files.json'),'base_import_inventory_sha256':sha(B/'actual-import-files.json'),'files_changed':{n:{'before':sha(P/n),'after':sha(O/n)} for n in ['frontier_team_view.gd','export_presets.cfg']},'new_files':{str(x.relative_to(O)):sha(x) for x in A.iterdir()},'actual_source_studio_asset_renders':True,'actual_native_import':False,'actual_native_binding':False,'actual_gameplay_raster':False}
(D/'overlay-receipt.json').write_text(json.dumps(out,indent=2)+'\n')
