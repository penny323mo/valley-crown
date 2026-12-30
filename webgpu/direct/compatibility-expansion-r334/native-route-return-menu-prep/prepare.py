from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path('vc-r334-native-route-return-menu-prep'); A=Path('vc-r329-integrated-private-source'); P=A/'project/frontier_v9_pocket_console_restore_base.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A/'actual-import-receipt.json')=='37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00'
ledger=json.loads((A/'actual-source-files.json').read_text());assert sha(P)==ledger[P.name]
old=P.read_text();assert '\nfunc open_match_menu(' not in old and '\nfunc command(' not in old and '\nfunc refresh_result(' not in old
# Scoped original actual mode return methods, never a new navigation route.
block='''# R334: the inherited generic map-switch overlay has dead commands in
# all three exact typed product views. Reuse the existing real pause
# and confirmed return flow; never try to open an unsupported map/save.
func _r334_exact_native_product_count()->int:
	if get_script()==null or not is_inside_tree() or get_tree().current_scene!=self or title_active or staff_overview or not _lab_scope() or sim==null or seat!=0:return 0
	var path:String=get_script().resource_path
	var count:int=2 if path=="res://frontier_r62_duel_art_view.gd" else (4 if path=="res://frontier_r51_spacing_view.gd" else (6 if path=="res://frontier_r46_parallel_fronts_view.gd" else 0))
	return count if count>0 and lab_count==count and sim.players.size()==count else 0

func _r334_native_leave_button():
	if _r334_exact_native_product_count()==0 or not is_instance_valid(match_menu_root):return
	var b:=match_menu_root.find_child("RealmMatchMenu",true,false) as Button
	if b==null:return
	# Same short two-character label, original native button and callback.
	# The existing R70/R301 phone safe-area geometry remains unchanged.
	b.text="離開"
	b.tooltip_text="返回主選單（需確認）"

func open_match_menu():
	var count:int=_r334_exact_native_product_count()
	if count==0:super.open_match_menu();return
	if transition_pending or match_paused or orientation_suspended or expanded_map_open() or match_menu_open() or debrief!=null or sim.winner>=0 or not is_instance_valid(pause_ui):return
	var method:String="_request_duel_title" if count==2 else ("_request_spacing_title" if count==4 else "_request_parallel_title")
	if not has_method(method) or not pause_ui.has_method("ask"):return
	# Actual existing pause lifecycle resets gestures; its existing own
	# view handler shows the original explicit no-save / saved-record
	# warning and Cancel/Confirm. No direct route switch or automatic save.
	toggle_match_pause()
	if match_paused:call(method)

func command(action:String):
	# The V9 ancestor's old debrief-title command calls _show_lab_menu
	# directly, bypassing actual 2/6 router return. Exact product debriefs
	# must go through the existing per-view return method instead.
	if action=="debrief_title" and _r334_exact_native_product_count()!=0 and sim.winner>=0 and debrief!=null and not transition_pending:
		return_to_launch_title()
		return
	super.command(action)

func refresh_result():
	super.refresh_result()
	if _r334_exact_native_product_count()==0 or sim.winner<0 or debrief==null or not is_instance_valid(debrief.layer):return
	var again:=debrief.layer.find_child("DebriefRematch",true,false) as Button
	var title:=debrief.layer.find_child("DebriefTitle",true,false) as Button
	# The only real shared next-match entry is the main menu. Do not show
	# a second button which suggests unsupported immediate rematch.
	if again!=null and title!=null:
		again.hide()
		title.text="返回主選單"
'''
marker='\trefresh(0.0)\n\treturn true\n'
assert old.count(marker)==1;new=old.replace(marker,'\t_r334_native_leave_button()\n'+marker)+ '\n'+block
out=D/P.name;out.write_text(new)
for tag,a,b,pre,post in [('forward',old,new,P,out),('inverse',new,old,out,P)]:
 q=D/f'r334-{tag}.patch';q.write_text(''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/rebuild/'+P.name,tofile='b/rebuild/'+P.name)))
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
pins={x:sha(A/'project'/x) for x in ['frontier_team_view.gd','frontier_v9_roster_preview_view.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd','frontier_r62_duel_art_view.gd','frontier_r121_native_match_router.gd','frontier_r301_six_native_hud.gd','frontier_realm_debrief.gd']}
r={'schema':'vc-r334-exact-native-product-return-menu-source-only/1','actual_r329_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'path':'rebuild/'+P.name,'before_sha256':sha(P),'after_sha256':sha(out),'forward_sha256':sha(D/'r334-forward.patch'),'inverse_sha256':sha(D/'r334-inverse.patch'),'exact_forward_inverse':True,'source_defects':['frontier_team_view.gd:3092 generic match menu draws old map-switch buttons and closes overlay; frontier_v9_roster_preview_view.gd:102 rejects typed 2/4/6 switches; open_map at line30 returns false. R51 additionally rejects all grand toggle commands.','frontier_v9_roster_preview_view.gd:107 debrief_title calls standalone _show_lab_menu instead of the exact router return methods in R46/R62; six Web direct restart is explicitly not admitted. R51 rematch also returns hub, so old duplicate rematch label is misleading.'],'scope':'Exact active current-scene 2/4/6 typed native product routes only. Existing two-character top button now 離開, same callback and geometry; opens original pause and exact native leave confirmation without fake map switches. Existing pause retained for ordinary settings/resume. Genuine post-victory debrief title calls existing per-view return_to_launch_title; hide duplicate misleading direct-rematch button, leave real main menu. No direct route or save unlock, no fake UI or user action injection, no command deck/layout/model changes. Native per-route save/no-save confirmation unchanged. Non-exact views unchanged. Source-only, actual raster/2P/4P/6P behavior unverified.','unchanged_source_pins':pins,'new_assets':0,'new_source_sidecars':0,'actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_export':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('R334_SOURCE',sha(D/'receipt.json'),sha(P),sha(out))
