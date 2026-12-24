extends "res://frontier_grand_controls.gd"
## New V6-only Market presentation; exact base GrandControls unchanged.
## Intended only for fully-qualified exact V6 view with ordinary command grid.
const DoctrineModel=preload("res://frontier_compact_doctrine_match.gd")
const PURCHASE=["grand_charter_economy","grand_charter_military"]
var _doctrine_pending_seen:=""
func _v6()->bool:
	return view!=null and view.sim.get_script()==DoctrineModel and view.sim.doctrine_enabled()

func _set_slot(i:int,action:String,label:String,enabled:bool=true,icon:String=""):
	# Two existing GrandAction buttons change role with selection. Price
	# children exist only while showing actual doctrine purchase options;
	# do not leave stale cost or disabled state on ordinary trade/farm/hire.
	var b:Button=buttons[i]
	var want:=_v6() and action in PURCHASE and compact_grid_mode
	var old_key:String=b.get_meta("v6_doctrine_price","")
	if old_key!="" and (not want or old_key!=action):
		view.command_prices.erase(old_key)
		var price:=b.get_node_or_null("CommandPrice")
		if price!=null:
			b.remove_child(price);price.queue_free()
		b.remove_meta("v6_doctrine_price")
		b.remove_meta("compact_grid_style")
	super._set_slot(i,action,label,enabled,icon)
	if want and not b.has_meta("v6_doctrine_price"):
		view.bind_command_price(b,action,Model.CHARTER_COST)
		b.set_meta("v6_doctrine_price",action)
		view.compact_grid_tile(b,true)
	if want:view.refresh_command_prices(view.sim.bank(view.seat))

func refresh_charter():
	if not _v6():super.refresh_charter();return
	var g=view.sim;var st:Dictionary=g.charter_own_state(view.seat);var p:Dictionary=g.players[view.seat]
	if st.choice!="":
		_set_slot(0,"grand_charter_done","農政｜10糧" if st.choice=="economy" else "軍備｜-20%",false,"farm" if st.choice=="economy" else "armour")
		_set_slot(1,"grand_charter_done","已完成\n不可重選",false,"charter")
		buttons[0].tooltip_text="農田每趟10糧，其他資源不變。" if st.choice=="economy" else "新招募時間減少20%；原有隊列、價格不變。"
		buttons[1].tooltip_text="永久章程已完成，原市集被摧毀也保留。"
	elif st.pending!="":
		_set_slot(0,"grand_charter_wait",("農政" if st.pending=="economy" else "軍備")+"\n%d秒"%ceili(st.left*Model.DT),false,"charter")
		_set_slot(1,"grand_charter_wait","已付款\n不能交易",false)
		buttons[0].tooltip_text="實際研究倒數；完成前未有效果。"
		buttons[1].tooltip_text="市集被摧毀會取消研究，已付款不退款。"
	else:
		var ready:bool=g.charter_available(view.seat,view.selected_facility) and _afford(Model.CHARTER_COST)
		# One-line compact tile label below real farm/armour portrait; fee
		# appears in actual same-hitbox resource icons beneath it.
		_set_slot(0,"grand_charter_economy","農政 10糧",ready,"farm")
		_set_slot(1,"grand_charter_military","軍備 -20%",ready,"armour")
		var lock:="需時代III，" if p.age<3 else ("先完成交易，" if not g.charter_available(view.seat,view.selected_facility) else ("資源不足，" if not _afford(Model.CHARTER_COST) else ""))
		buttons[0].tooltip_text=lock+"50糧30木20鐵；20秒；農田每趟由8變10糧。"
		buttons[1].tooltip_text=lock+"50糧30木20鐵；20秒；新兵訓練時間減20%，價格不變。"

func refresh():
	if not _v6():super.refresh();return
	var before:=_doctrine_pending_seen
	super.refresh()
	var st:Dictionary=view.sim.charter_own_state(view.seat)
	_doctrine_pending_seen=st.pending
	# One actual state transition notification even after selecting a
	# different unit/facility; never expose any other seat's doctrine.
	if before!="" and st.pending=="":
		view.status="章程研發完成。" if st.choice==before else "市集已失去，章程取消，不退款。"

func issue(action:String)->bool:
	if not _v6():return super.issue(action)
	if action=="grand_charter_tab":
		if not super.issue(action):return false
		if charter_mode:
			var st:Dictionary=view.sim.charter_own_state(view.seat)
			if st.choice!="":view.status="已選永久章程，不可重選；交易仍可使用。"
			elif view.sim.players[view.seat].age<3:view.status="時代III解鎖；農政每趟10糧，軍備新兵時間減20%。"
			else:view.status="只選一項；20秒。農政8變10糧，軍備新兵時間減20%。"
		return true
	if action in PURCHASE:
		# Preserve existing selected visible own Market checks and ordinary
		# authoritative begin_charter payment. No alternate command API.
		if not super.issue(action):return false
		_doctrine_pending_seen=view.sim.charter_own_state(view.seat).pending
		return true
	return super.issue(action)
