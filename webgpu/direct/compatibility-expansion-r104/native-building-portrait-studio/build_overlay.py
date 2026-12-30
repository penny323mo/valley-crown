from pathlib import Path
from PIL import Image
import hashlib,json
D=Path(__file__).resolve().parent; P=D.parent/'vc-r102-four-lush-continuous-private-source/project'
O=D/'overlay'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=P/'frontier_team_view.gd';s=source.read_text();a='\t\tvar portrait_path:="res://ui/portraits/%s.png"%kind'
assert s.count(a)==1
s=s.replace(a,'''		# Source-rendered building action portraits, exact native four-player
		# branch only. Actual pre-existing button/price/selection remain.
		if get_script()!=null and get_script().resource_path=="res://frontier_r51_spacing_view.gd" and sim!=null and sim.players.size()==4 and seat==0 and int(get("lab_count"))==4 and kind in ["barracks","stable","house"]:
			var building_path:="res://ui/portraits/r104/%s.png"%kind
			if ResourceLoader.exists(building_path,"Texture2D"):
				var cache_key:="r104:"+kind
				if not portrait_textures.has(cache_key):portrait_textures[cache_key]=load(building_path) as Texture2D
				var detail:=portrait_textures[cache_key] as Texture2D
				if detail!=null and detail.get_size()==Vector2(512.,512.):return detail
'''+a)
new=O/'frontier_team_view.gd';new.write_text(s)
p=P/'export_presets.cfg';s=p.read_text();assert s.count('ui/portraits/r93/SOURCE-CREDITS.md,')==1
s=s.replace('ui/portraits/r93/SOURCE-CREDITS.md,','ui/portraits/r93/SOURCE-CREDITS.md,ui/portraits/r104/SOURCE-CREDITS.md,ui/portraits/r104/SOURCE-RECEIPT.json,')
preset=O/'export_presets.cfg';preset.write_text(s)
raw=json.loads((D/'render-receipt.json').read_text());bar=json.loads((D/'barracks-refined/receipt.json').read_text())
art={'barracks':bar,'stable':raw['stable'],'house':raw['house']};rows={}
for kind,row in art.items():
 f=O/'ui/portraits/r104'/f'{kind}.png';im=Image.open(f);assert im.mode=='RGBA' and im.size==(512,512) and sha(f)==row['output_sha256']
 alpha=im.getchannel('A');bounds=alpha.getbbox();assert bounds and bounds[0]>0 and bounds[1]>0 and bounds[2]<512 and bounds[3]<512
 rows[kind]={'sha256':sha(f),'pixels':[512,512],'alpha_bounds':list(bounds),'byte_size':f.stat().st_size,'actual_asset_render':row}
receipt=O/'ui/portraits/r104/SOURCE-RECEIPT.json';receipt.write_text(json.dumps({'schema':'vc-r104-native-building-icon-source/1','actual_studio_render':True,'actual_gameplay_raster':False,'builder_sha256':sha(D/'render_buildings.py'),'refined_builder_sha256':sha(D/'render_barracks_refined.py'),'raw_render_log_sha256':sha(D/'render.log'),'raw_refined_render_log_sha256':sha(D/'barracks-refined/render.log'),'icons':rows},indent=2)+'\n')
r={'schema':'vc-r104-native-building-icon-source-overlay/1','base_receipt_sha256':sha(P.parent/'source-receipt.json'),'files_changed':{str(new.relative_to(O)):{'before':sha(source),'after':sha(new)},str(preset.relative_to(O)):{'before':sha(p),'after':sha(preset)}},'source_new':{str(x.relative_to(O)):sha(x) for x in (O/'ui/portraits/r104').iterdir()},'actual_asset_render':True,'actual_native_import':False,'actual_gameplay_raster':False,'actual_user_input_or_signal_change':False}
(D/'overlay-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
