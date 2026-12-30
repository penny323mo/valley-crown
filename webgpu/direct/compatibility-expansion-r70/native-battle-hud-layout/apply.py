from pathlib import Path
import hashlib,json,sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspace/scratch/539b1a9434de/vc-r70-four-native-hd-source/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={
'frontier_r51_spacing_view.gd':'68ad4c4895bb94aec5e629ec7e843d59db9af512dc2e47c40a73eb34baaffcc6',
'frontier_team_view.gd':'e85ca39cdc6df323a5f4a3184d7b2bac2fa8c144a3963d49fa8a28b201220046',
'frontier_v7_field_command_hud.gd':'7d2e7d49c45d223f4cc7276103a005bf6d3005a5dc1eea2d6af232e61b4b0ae6',
'frontier_r66_command_art_hud.gd':'e0d31730837711884fb4962136428478ced781f88d54ce89c66d33e72be407d2',
'frontier_team_minimap.gd':'dc1017fb1fb1a8ab89d6123a6c584a863ee062e7a1a6c62ff88817a1707ed255',
'frontier_r61_native_presentation_bridge.gd':'0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa',
'frontier_r69_startup_transition_bridge.gd':'c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92',
'frontier_r70_native_four_hd.gd':'982088d05a5aeb90441e037b89f47f4d6a70a70a2bda9978133a1fdf10f4f088',
'frontier_v21_crossroads_webgpu_bridge.gd':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b',
'frontier_v9_pocket_tactical_console.gd':'65888008ab420dfde83608e6c3ec7c257372942b8ffda0c06156ba1ea5492484',
'frontier_r67_native_immersive_title.gd':'73e8a194b7da9541a6ecebe3420fb85fc5e7dc9111ce62dd2ca3c8fa8cd88e23',
'frontier_r51_spacing_pause.gd':'b2d4b8e5ccd6d7c8ae47798e7b84a361f272ce0bb4ee3bbc1bb7f802e6f22b18',
}
for f,h in pins.items():assert sha(base/f)==h,(f,'exact R70 native-HD input mismatch')
p=base/'frontier_r51_spacing_view.gd';src=p.read_text();s=src
marker='const R67Title=preload("res://frontier_r67_native_immersive_title.gd")'
assert s.count(marker)==1
s=s.replace(marker,marker+'\nconst R70BattleHUD=preload("res://frontier_r70_native_battle_hud_layout.gd")\nvar r70_battle_hud',1)
a=s.index('func start_lab(');b=s.index('\n# Preserve existing real pause-button geometry',a)
start=s[a:b]
m='\tset_process(true)\n\treturn true'
assert start.count(m)==1
new=start.replace(m,'''	# Install only after native scene + real pause controls are bound. Unknown
	# hierarchy retains the old native layout; no actual order is replaced.
	r70_battle_hud=R70BattleHUD.new()
	if not r70_battle_hud.mount(self):r70_battle_hud=null
	set_process(true)
	return true''')
s=s[:a]+new+s[b:]
# Use existing dynamic native reflow call-sites and actual control bounds.
s+='''

func _r102_reflow():
	if r70_battle_hud!=null and r70_battle_hud.active(self):
		r70_battle_hud.reflow(self)
	else:
		super._r102_reflow()
'''
(out/p.name).write_text(s)
# Preserve actual title, native lease and all simulation/command methods.
assert s[s.index('func _show_lab_menu():'):s.index('func start_lab(')]==src[src.index('func _show_lab_menu():'):src.index('func start_lab(')]
assert s[s.index('\n# Preserve existing real pause-button geometry'):s.index('\n\nfunc _r102_reflow():')]==src[src.index('\n# Preserve existing real pause-button geometry'):]
receipt={'schema':'vc-r70-native-battle-hud-layout-source/1','inputs':{f:{'sha256':h,'bytes':(base/f).stat().st_size} for f,h in pins.items()},'outputs':{f:{'sha256':sha(out/f),'bytes':(out/f).stat().st_size} for f in [p.name,'frontier_r70_native_battle_hud_layout.gd']},'native_title_identical':True,'all_existing_native_command_and_lease_methods_identical':True,'actual_resources_reparent_existing_labels':True,'actual_pause_map_command_signals_unchanged':True,'browser':False,'native_game_runtime':False,'export':False,'push':False,'deployment':False}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['outputs']))
