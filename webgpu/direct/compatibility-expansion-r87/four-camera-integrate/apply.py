from pathlib import Path
import hashlib,sys,json
base=Path(sys.argv[1]);dst=Path(sys.argv[2]);out=Path(__file__).parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
v='frontier_r51_spacing_view.gd';w='frontier_r83_native_worker_detail.gd'
assert sha(base/v)=='15330c9ee6626dd5b865b3ff057a3b8a1c8eb1438b2eab06b16ec24504bb5a90'
assert sha(base/w)=='721f34a75f9d4739c88c8e57fb04d38b313590f842fd0730737c96c5b262ed9e'
assert sha(dst/v)==sha(base/v) and sha(dst/w)==sha(base/w)
s=(base/v).read_text()
p=Path('/tmp/vc-r86-prep/tactical-camera/frontier_r86_tactical_camera.gd')
assert sha(p)=='407bc9328a6e009029c36c35715289f456187293bbbbeb114ae6e66c19c5870e'
(dst/p.name).write_bytes(p.read_bytes())
s=s.replace('var title_new:Button','const R86TacticalCamera=preload("res://frontier_r86_tactical_camera.gd")\nvar r86_tactical_camera_receipt:Dictionary={}\nvar title_new:Button',1)
a=s.index('func start_lab(');b=s.index('\n# Preserve existing real',a)
part=s[a:b];mark='\tset_process(true)\n\treturn true';assert part.count(mark)==1
part=part.replace(mark,'\t# New fresh camera composition uses current actual own model and HUD.\n\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n'+mark)
s=s[:a]+part+s[b:]
s=s.replace('func _show_lab_menu():\n','func _show_lab_menu():\n\tr86_tactical_camera_receipt.clear()\n',1)
mark='\t\tresult["native_environment"]=r82_native_environment_receipt()'
assert s.count(mark)==1;s=s.replace(mark,mark+'\n\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)')
s+='\n# Existing actual Home native callback; only explicit distant Home asks\n# for tactical framing. Manual pinch, wheel and minimap remain native.\nfunc focus_home():\n\tsuper.focus_home()\n\tif _lab_scope() and not title_active and not transition_pending and not match_paused and not orientation_suspended and pending.is_empty() and touch.positions.is_empty() and camera.size>=31.:\n\t\tvar framed:Dictionary=R86TacticalCamera.apply(self,false)\n\t\tif framed.get("applied",false):r86_tactical_camera_receipt=framed\n'
(dst/v).write_text(s)
assert sha(base/w)==sha(dst/w)
print(json.dumps({'view_input':sha(base/v),'view_output':sha(dst/v),'worker_unchanged':sha(dst/w),'helper_sha':sha(dst/p.name)},indent=2))
