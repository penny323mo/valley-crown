from pathlib import Path
import hashlib,json
B=Path('/workspace/scratch/539b1a9434de')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
config={
 'duel':(B/'vc-r80-duel-web-export-source','frontier_r62_duel_art_view.gd'),
 'four':(B/'vc-r83-four-watchdog-product-source/project','frontier_r51_spacing_view.gd'),
 'six':(B/'vc-r75-six-semantic-native-export-source/project','frontier_r46_parallel_fronts_view.gd')}
receipt={'scope':'source only, no native run/parse/browser/export/push; independent output views not applied to frozen inputs','helper_sha256':sha(out/'frontier_r86_tactical_camera.gd'),'modes':{}}
for key,(root,name) in config.items():
 p=root/name;s=p.read_text()
 marker='var title_new:Button'
 assert s.count(marker)==1
 s=s.replace(marker,'const R86TacticalCamera=preload("res://frontier_r86_tactical_camera.gd")\nvar r86_tactical_camera_receipt:Dictionary={}\n'+marker)
 a=s.index('func start_lab(');b=s.index('\n# Preserve existing real',a)
 part=s[a:b]
 hook='\tset_process(true)\n\treturn true'
 assert part.count(hook)==1
 part=part.replace(hook,'\t# Apply one actual native camera plan before first process tick.\n\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n'+hook)
 s=s[:a]+part+s[b:]
 s=s.replace('func _show_lab_menu():\n','func _show_lab_menu():\n\tr86_tactical_camera_receipt.clear()\n',1)
 s+='\n# Existing native Home button still pans first; zoom only after explicit\n# Home from broad view. Pinch/wheel, map jumps and manual closer zoom stay.\nfunc focus_home():\n\tsuper.focus_home()\n\tif _lab_scope() and not title_active and not transition_pending and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:\n\t\tvar framed:Dictionary=R86TacticalCamera.apply(self,false)\n\t\tif framed.get("applied",false):r86_tactical_camera_receipt=framed\n'
 # Actual native auxiliary readback only if existing dictionary name matches.
 # Not part of world bridge wire/data and no synthetic evidence.
 if key=='four':
  hook2='\t\tresult["native_environment"]=r82_native_environment_receipt()'
  assert s.count(hook2)==1
  s=s.replace(hook2,hook2+'\n\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)')
 target=out/key/name;target.parent.mkdir(exist_ok=True);target.write_text(s)
 receipt['modes'][key]={'source_view':str(p),'input_sha256':sha(p),'output':str(target),'output_sha256':sha(target),'base_team_view_sha256':sha(root/'frontier_team_view.gd'),'existing_home_frame_sha256':sha(root/'frontier_realm_home_frame.gd'),'existing_product_frame_sha256':sha(root/'frontier_v14_civic_product_camera_frame.gd')}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
