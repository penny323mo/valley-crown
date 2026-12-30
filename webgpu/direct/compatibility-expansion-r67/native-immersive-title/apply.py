from pathlib import Path
import sys,hashlib,json
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspace/scratch/539b1a9434de/vc-r66-native-product-source/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={
'frontier_r51_spacing_view.gd':'8613635a6a60b1170d3cbe4a8ed8da930db29cd396600756fc1435ce14922604',
'frontier_r61_native_presentation_bridge.gd':'0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa',
'frontier_v9_pocket_tactical_console.gd':'65888008ab420dfde83608e6c3ec7c257372942b8ffda0c06156ba1ea5492484',
'frontier_v9_roster_preview_view.gd':'d42dc0c4fac532244a1ff89a91c0f5a8142511d6bec5f5b432a180257edffdc2',
'frontier_locale.gd':'db085e3b9f7667c7b7c2db5e1d2715cc6f327feb63eb7ba62f66898bb7c35c78',
'art/strongholds/stone-keep-compound.glb':'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c',
'art/civic/meadow_photo.jpg':'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',
'art/strongholds/stone-keep-ensemble-credits.txt':'328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4',
'art/civic/MEADOW-PHOTO-PROVENANCE.json':'9f5150840a7ef544c197f0125aa890f68169461eecac4981e3382472fd0dfde3',
}
for f,h in pins.items():assert sha(base/f)==h,(f,'frozen input mismatch')
p=base/'frontier_r51_spacing_view.gd'
s=p.read_text()
marker='const R53RegionalTerrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")'
assert s.count(marker)==1
s=s.replace(marker,marker+'\nconst R67Title=preload("res://frontier_r67_native_immersive_title.gd")',1)
a=s.index('\tvar bg:=ColorRect.new()',s.index('func _show_lab_menu():'))
b=s.index('\nfunc start_lab(',a)
assert 'title_new.pressed.connect(request_lab_new.bind(4,true))' in s[a:b]
s=s[:a]+'''	# One actual native title only: licensed castle presentation, real New.
	var title_art=R67Title.new()
	var controls:Dictionary=title_art.mount(lab_menu,self,locale)
	title_new=controls.new_button
	lab_status=controls.status
	title_new.pressed.connect(request_lab_new.bind(4,true))
'''+s[b:]
(out/p.name).write_text(s)
# Explicitly confirm all native authority functions after title remain byte-identical.
after='\nfunc start_lab('
assert s[s.index(after):]==p.read_text()[p.read_text().index(after):]
receipt={'schema':'vc-r67-native-immersive-title-source/1','inputs':{f:{'sha256':v,'bytes':(base/f).stat().st_size} for f,v in pins.items()},'outputs':{f:{'sha256':sha(out/f),'bytes':(out/f).stat().st_size} for f in [p.name,'frontier_r67_native_immersive_title.gd']},'start_callback_unchanged':True,'view_after_start_lab_identical':True,'native_lease_model_unchanged':True,'artwork_only_static_viewport':True,'browser':False,'export':False,'push':False,'deployment':False,'title_visual_runtime_proof':False}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['outputs']))
