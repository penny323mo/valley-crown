from pathlib import Path
import hashlib,json,difflib
W=Path.cwd(); base=W/'vc-r342-integrated-private-source/project'
out=W/'vc-r345-save-availability-ui-prep'
files={}
def sha(b):return hashlib.sha256(b).hexdigest()
def once(s,o,n):
 assert s.count(o)==1,(o,s.count(o))
 return s.replace(o,n)
name='frontier_r158_native_title_modes.gd';orig=(base/name).read_text();s=orig
s=once(s,'func _r306_mount_cards(t):','''# This label reports the existing capability, never implies a slot exists.
func _r345_save_indicator(count:int)->String:
	if count!=4:return "不儲存"
	var t=_title()
	if is_instance_valid(t) and t.r148_feature():return "核驗續玩"
	return "手動存檔"

func _r345_idle_status(count:int)->String:
	if count!=4:return "本局不設存檔 · 返回主選單即結束"
	var t=_title()
	if is_instance_valid(t) and t.r148_feature():return "暫停時手動存檔 · 核驗後續玩"
	return "暫停時手動存檔 · 暫未開放續玩"

func _r345_is_idle(text:String)->bool:
	return text in ["新戰局 · 不沿用舊存檔","本局不設存檔 · 返回主選單即結束","暫停時手動存檔 · 核驗後續玩","暫停時手動存檔 · 暫未開放續玩"]

func _r306_mount_cards(t):''')
s=once(s,'var save:String="手動存檔" if count==4 else "不儲存"','var save:String=_r345_save_indicator(count)')
s=once(s,'labels[3].text=(("手動存檔" if count==4 else "不儲存")+" · "+("已選" if count==chosen else "可開始")) if rows.has(count) else "未開放"','labels[3].text=(_r345_save_indicator(count)+" · "+("已選" if count==chosen else "可開始")) if rows.has(count) else "未開放"')
s=once(s,'chosen=n\n\t_update_copy()','chosen=n\n\t_update_copy()\n\t_title().lab_status.text=_r345_idle_status(n)')
s=once(s,'t.mode_meta.text=("%d 格 · %d 名電腦 · "%[rows[chosen].width,chosen-1])+("手動存檔" if chosen==4 else "不儲存")','t.mode_meta.text=("%d 格 · %d 名電腦 · "%[rows[chosen].width,chosen-1])+_r345_save_indicator(chosen)')
s=once(s,'t.records_button.text="四人存檔紀錄"\n\tt.records_button.tooltip_text="四人戰局手動存檔紀錄；續玩須經核驗" if t.r148_feature() else "四人戰局手動存檔紀錄；續玩未開放"','''# Four-player records remain independently reachable for any selected mode.
	t.records_button.text="四人續玩紀錄" if t.r148_feature() else "四人存檔紀錄"
	t.records_button.tooltip_text="只限四人本機紀錄；先選取並核驗，恢復後仍會暫停" if t.r148_feature() else "只限四人本機紀錄；暫未開放續玩"
	if _r345_is_idle(t.lab_status.text):t.lab_status.text=_r345_idle_status(chosen)''')
s=once(s,'elif t.lab_status.text=="其他戰場選擇需較大畫面。":t.lab_status.text="新戰局 · 不沿用舊存檔"','elif t.lab_status.text=="其他戰場選擇需較大畫面。":t.lab_status.text=_r345_idle_status(chosen)')
files[name]=(orig,s)
name='frontier_r118_spacing_records_title.gd';orig=(base/name).read_text();s=orig
assert s.count('r148_continue_button.text="核驗後繼續"')==2
s=s.replace('r148_continue_button.text="核驗後繼續"','r148_continue_button.text="先選擇存檔核驗"')
s=once(s,'records_status.text="正在核對並恢復已選戰局，原有存檔不會被改動。"','records_status.text="正在核對並恢復四人戰局；恢復後仍會暫停，原存檔不會被改動。"')
s=once(s,'heading.text="本機存檔紀錄" if r148_feature() else "本機存檔紀錄｜暫未開放續玩"','heading.text="四人本機存檔" if r148_feature() else "四人本機存檔｜暫未開放續玩"')
s=once(s,'records_status.text="讀取本版本本機存檔…"','records_status.text="讀取本版本四人本機存檔…"')
s=once(s,'if not slots.ok:records_status.text="未能讀取本機紀錄";return\n\tif slots.ids.is_empty():records_status.text="暫無本版本存檔。戰局暫停時可手動新增。";return\n\trecords_status.text=("共有 %d 個本版本紀錄（最多8個）。先核驗，再繼續戰局。"%slots.ids.size()) if r148_feature() else ("共有 %d 個本版本紀錄（最多8個）。點選可核驗，暫不能續玩。"%slots.ids.size())','''if not slots.ok:records_status.text="未能讀取四人本機紀錄。未有修改任何存檔。";return
	if slots.ids.is_empty():
		records_status.text="暫無本版本四人存檔。進入四人戰局後，暫停時可手動新增。"
		if is_instance_valid(r148_continue_button):r148_continue_button.text="暫無四人存檔"
		return
	records_status.text=("共有 %d 個四人本機紀錄（最多8個）。核驗後可恢復，恢復時戰局仍暫停。"%slots.ids.size()) if r148_feature() else ("共有 %d 個四人本機紀錄（最多8個）。點選可核驗，暫不能續玩。"%slots.ids.size())''')
s=once(s,'records_status.text="已核驗此存檔。撳繼續才會恢復戰局。"','records_status.text="已核驗此四人存檔。撳繼續後會先恢復至暫停畫面，再撳繼續才會開始計時。"')
files[name]=(orig,s)
# All existing authority calls and control wiring remain byte-identical.
guarded=['.pressed.connect(','.read_verified(','.list_ids(','.r148_request_continue(','.request_lab_new(','.request_mode(']
ledger={}
for k,(old,new) in files.items():
 for g in guarded:
  assert [x.strip() for x in old.splitlines() if g in x]==[x.strip() for x in new.splitlines() if g in x],g
 (out/k).write_text(new)
 patch=''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k))
 (out/(k+'.patch')).write_text(patch)
 ledger[k]={'base_sha256':sha(old.encode()),'candidate_sha256':sha(new.encode()),'patch_sha256':sha(patch.encode()),'bytes':len(new.encode())}
srcjson=W/'vc-r342-integrated-private-source/actual-source-files.json'; r342source=json.loads(srcjson.read_text())
for k,v in ledger.items():assert r342source[k]==v['base_sha256']
evidence={}
for k in ['frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_fronts_pause.gd','frontier_r51_spacing_view.gd','frontier_r118_four_manual_slot.gd','frontier_r121_native_match_router.gd']:
 evidence[k]=sha((base/k).read_bytes());assert evidence[k]==r342source[k]
r={'schema':'vc-r345-save-availability-ui-source/1','base_import_receipt':sha((base.parent/'actual-import-receipt.json').read_bytes()),'base_source_ledger':sha(srcjson.read_bytes()),'exact_candidate_files':ledger,'read_only_authority_evidence':evidence,'already_truthful_six_pause':True,'six_player_save_enabled':False,'four_private_continue_gate_unchanged':True,'four_records_action_still_independent':True,'actual_storage_read_or_write_invoked':False,'actual_runtime':False,'actual_screenshot':False,'actual_parser':False,'scope':'source copy only, no new controls/slots/authority/geometry/admission; preserve existing no-save and verified-only continue gate'}
p=out/'source-receipt.json';p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(p.read_bytes()))
