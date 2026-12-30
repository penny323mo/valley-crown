#!/usr/bin/env python3
"""Small static/seam fixture audit. Does not run Godot or a game."""
import copy, hashlib, json, math, re
from pathlib import Path
from duel_hud_gate import admit,target,verify_action
here=Path(__file__).resolve().parent
base=Path("/tmp/vc-r38-work/native/project")
route=Path("/tmp/vc-r47-prep/two-player-map")
proof=route/"actual-native-route-qualification.json"
checks={}
def chk(k,v):
    checks[k]=bool(v)
    if not v: raise AssertionError(k)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=(here/"frontier_r53_duel_orders.gd").read_text()
v=(here/"frontier_r47_duel_view.gd").read_text()
orig=(route/"frontier_r47_duel_view.gd").read_text()
match=(base/"frontier_team_match.gd").read_text()
p=json.loads(proof.read_text())
chk("exact_r47_route",sha(route/"frontier_r47_duel_view.gd")=="d2a3bc676e2f9c01aaf16d8dfbf1615f4d5406e5a7f74065eddf9425079f6458")
chk("prior_22_actual_native_for_unmodified_route_only",p["pass"] and p["checks"]==22 and p["failures"]==[] and p["opening"]["geometry"]=="v15_civic_crossroads_2p_geometry_v1" and p["opening"]["model"]=="v17_civic_crossroads_timber_model_2p_v1" and p["source_sha256"]["frontier_r47_duel_view.gd"]==sha(route/"frontier_r47_duel_view.gd"))
chk("existing_paid_model_cost_and_queue","const WORKER_COST=[35,15,0]" in match and "const WORKER_TICKS=120" in match and "func hire_worker(seat:int)->bool:" in match and "or not _pay(seat,WORKER_COST):return false" in match and "p.worker_ready=ticks+WORKER_TICKS" in match)
chk("exact_scene_gate_unchanged","const VIEW_PATH=\"res://frontier_r47_duel_view.gd\"" in (route/"frontier_r47_duel_scope.gd").read_text() and "DuelScope.active_view(self)" in v)
chk("native_mount_after_real_bound_controller",v.index("_mount_duel_orders() # optional")>v.index('last_start["bound_controller"]') and v.index("_mount_duel_orders() # optional")<v.index('set_process(true)\n\treturn true') and "header.get_parent() as Control" in v)
chk("old_storage_and_renderer_verbatim",v[v.index("func set_match_paused"):]==orig[orig.index("func set_match_paused"):])
chk("native_only_no_js_action_api",s.count("JavaScriptBridge.eval(")==1 and "JavaScriptBridge.eval(CssMetrics.DOM_SAMPLE,true)" in s and "get_window()" in s and "result[\"duel_hud\"]" in v and v.count('JavaScriptBridge.eval("window.ValleyCrownDuelReadback=')==1 and all(k not in s for k in ["localStorage","sessionStorage","FileAccess","dispatch(", "fetch(", "Input.parse_input_event","call_deferred(\"command"]))
chk("native_authoritative_recruit_once",s.count("g.hire_worker(owner)")==1 and all(k in s for k in ["g.bank(owner)","g.worker_population(owner)","p.worker_ready<=0","g.worker_cap(seat)","NativeMatch.WORKER_COST","g._visible(seat,p.keep)","view.grand_controls.hire_snapshot"]))
chk("native_dialog_and_input_scope",all(k in s for k in ["view.pending.is_empty()","not view.rally_mode","construction_retreat_actor<0","not view.orientation_suspended","not view.match_paused","not view.match_menu_open()","not view.expanded_map_open()","view.sim._can_order(view.seat)","bound_model_id"]))
chk("current_owned_worker_selection",all(k in s for k in ["view.sim.players[view.seat].worker_ids","view.sim._actor(view.seat,id,true)","view.visible_now(a.pos)","view.sim._visible(view.seat,a.pos)","n.is_visible_in_tree()","camera.unproject_position(p)","view.selected=chosen","view.selected_group.clear()","view.picked_units().duplicate()"]))
chk("native_actual_map_and_fog_count",s.count("view.open_expanded_map()")==1 and "view.sight_then.count(128)" in s and "dirty_sight.revision" in s and "(2*g.map.radius-1)*(2*g.map.radius-1)" in s and "view.sight_now" not in s)
chk("no_synthetic_model_mutation",all(x not in s for x in ["sim.people[","sim.stock[","_pay(","_spawn(","advance_one(","sim.order_move(","sim.gather(","sim.train(","sim.build(",".pan("]))
chk("actual_input_guard_pressed",s.count(".pressed.connect(")==1 and "b.pressed.connect(_request.bind(i,b))" in s and "_commit.call_deferred(i,b,bound_model_id)" in s and "b.disabled" in s and "model_id!=bound_model_id" in s and "not _layout()" in s)
chk("physical_css_buttons_not_native_pixels_assumption","CssMetrics.validate_sample(sc,bounds,window.size" in s and "minf(b.size.x*sc.x,b.size.y*sc.y)<44." in s and "not get_global_rect().encloses(b.get_global_rect())" in s and "get_global_rect().intersects(cards[j].get_global_rect())" in s)
chk("no_fake_game_or_export_calls",all(k not in s for k in ["OS.execute(","OS.create_process(","load_from_file(","Image.save_png","Screenshot"]))

# Lexical balance (no GDScript parser or engine used); comments/strings elided.
def balance(source):
    tokens=re.sub(r'"(?:\\.|[^"\\])*"','""',source)
    tokens=re.sub(r'#.*','',tokens)
    stack=[]
    for c in tokens:
        if c in "([{": stack.append(c)
        elif c in ")]}":
            if not stack or stack.pop()!="([{ "[")]}".index(c)]:return False
    return not stack
chk("lexically_balanced_candidate",balance(s) and balance(v))

# Independently model the exact layout geometry constants and collision rules;
# does not claim the actual Godot GUI minimums or visibility.
M=8; P=[282,54]; widths=[84,98,84]; gap=4
chk("dimension_source_seam",f"PHYSICAL_SIZE=Vector2({P[0]}.,{P[1]}.)" in s and "const WIDTHS=[84.,98.,84.]" in s and "const GAP=4." in s)
def intersects(a,b):return a[0]<b[0]+b[2] and a[0]+a[2]>b[0] and a[1]<b[1]+b[3] and a[1]+a[3]>b[1]
def layout(w,h,kx,ky,blockers):
    safe=[M/kx,M/ky,w-2*M/kx,h-2*M/ky]; x,y,sw,sh=safe
    if sw*kx<515 or sh*ky<275:return None
    dw,dh=P[0]/kx,P[1]/ky;avail=sw-dw
    if avail<0:return None
    mid=x+avail/2;step=12/kx; slots=[mid]
    for i in range(1,math.ceil(avail/step)+1):
        if mid-i*step>=x:slots.append(mid-i*step)
        if mid+i*step<=x+sw-dw:slots.append(mid+i*step)
    slots.extend([x,x+sw-dw])
    for row in [0,1]:
        yy=y+row*(P[1]+6)/ky
        for xx in slots:
            rr=[xx,yy,dw,dh]; pp=[xx-3/kx,yy-3/ky,dw+6/kx,dh+6/ky]
            if not (xx>=x and yy>=y and xx+dw<=x+sw+1e-9 and yy+dh<=y+sh+1e-9):continue
            if not any(intersects(pp,b) for b in blockers):return rr
    return None
for label,w,h,kx,ky,blockers in [
    ("844x390",1168,540,844/1168,390/540,[[16,10,498,90],[984,10,168,90]]),
    ("landscape_660x320",1168,566,660/1168,320/566,[[16,10,498,80],[984,10,168,80]]),
    ("desktop",1168,540,1,1,[[0,0,490,72],[970,0,198,72]]),
]:
    r=layout(w,h,kx,ky,blockers)
    chk("detached_layout_"+label,r is not None)
    xx,yy,dw,dh=r
    cards=[]; start=gap
    for cw in widths:
        card=[xx+start/kx,yy+gap/ky,cw/kx,(P[1]-gap*2)/ky]
        chk("css44_"+label+"_"+str(start),min(card[2]*kx,card[3]*ky)>=44 and card[0]+card[2]<=xx+dw+1e-8 and card[1]+card[3]<=yy+dh+1e-8 and not any(intersects(card,b) for b in blockers) and not any(intersects(card,b) for b in cards))
        cards.append(card); start+=cw+gap
chk("detached_layout_portrait_holds",layout(390,844,1,1,[]) is None)
chk("detached_layout_obstruction_holds",layout(1168,540,844/1168,390/540,[[0,0,1168,200]]) is None)

# Synthetic fixtures for browser receipt rejection paths; never actual game input.
pack="future-pack-fixture"; manifest="future-manifest-fixture"
q={"native":{"schema":"vc-r47-crossroads-duel-two-readback/1","active":True,"model_bound":True,"title":False,"transition":False,"paused":False,"save_mode":"fresh_only_codec_unqualified","seats":2,"keep_nodes":2,"fog_size":38809,"tick":10,"viewport":[1168,540],"duel_hud":{"schema":"vc-r53-duel-native-ops/1","active":True,"native_only":True,"visible":True,"owner":0,"tick":10,"buttons":[{"name":name,"enabled":True,"rect":[100+80*i,12,75,64],"clip":[100+80*i,12,75,64]} for i,name in enumerate(["DuelPickWorker","DuelHireWorker","DuelTacticalMap"])],"selected":[],"actual_selected_workers":[],"facility":-1,"bank":[115,110,24],"worker_population":7,"worker_cap":10,"worker_ready":0,"map_open":False,"known_cells":1320,"domain_cells":38025,"last_action":{},"action_seq":0}},"host":{"mode":"native_only","canvasOwner":"Godot","attached":True,"rejected":0,"fault":None,"commandsForwarded":0,"saveTransport":False,"nativeDrawLease":False,"rendererCreated":False,"packSha256":pack,"manifestSha256":manifest,"latest":{"active":True,"profile":"vc-r47-crossroads-duel-two/1","model":"v17_civic_crossroads_timber_model_2p_v1","geometry":"v15_civic_crossroads_2p_geometry_v1","actualMapCount":2,"exactFogBytes":38809,"nativeMutation":False,"terrainPbrAdmitted":False,"public":False,"session":1,"sequence":10,"tick":10}},"canvas":{"visible":True,"native_surface":True,"rect":[0,0,844,390]},"canvas_count":1,"statusHidden":True,"touches":[]}
def update(before,action):
    b=before["native"]["duel_hud"]; x=copy.deepcopy(before); d=x["native"]["duel_hud"]
    now=b["tick"]+2; tick=now-1
    x["native"]["tick"]=d["tick"]=now; x["host"]["latest"]["sequence"]+=2; x["host"]["latest"]["tick"]=now
    pt=target(before,action,pack,manifest)
    x["touches"].append({"id":"canvas","trusted":True,"type":"touch","x":pt[0],"y":pt[1]})
    d["action_seq"]+=1
    d["last_action"]={"seq":d["action_seq"],"action":action,"tick":tick,"owner":0}
    if action=="select_worker":
        d["selected"]=[3]; d["actual_selected_workers"]=[{"id":3,"cell":[60,1],"mode":"idle"}]
        d["last_action"].update({"actor":3,"current_visible":True,"before_selection":b["selected"],"after_selection":[3]})
    elif action=="hire_worker":
        d["bank"]=[80,95,24];d["worker_ready"]=tick+120
        d["last_action"].update({"bank_before":[115,110,24],"bank_after":[80,95,24],"worker_ready":tick+120,"expected_cost":[35,15,0],"selection_before":b["selected"],"selection_after":b["selected"],"population":7})
    else:
        d["visible"]=False;d["buttons"]=[];d["map_open"]=True;d["last_action"].update({"opened":True})
    return x
sel=update(q,"select_worker");hire=update(sel,"hire_worker");m=update(hire,"open_map")
chk("synthetic_native_select_gate",verify_action(q,sel,"select_worker",pack,manifest,True)["action"]=="select_worker")
chk("synthetic_native_paid_gate",verify_action(sel,hire,"hire_worker",pack,manifest,True)["action"]=="hire_worker")
chk("synthetic_native_map_gate",verify_action(hire,m,"open_map",pack,manifest,True)["action"]=="open_map")
def rejects(label,b,a,action,mut):
    x=copy.deepcopy(a);mut(x)
    try:verify_action(b,x,action,pack,manifest,True);ok=False
    except ValueError:ok=True
    chk(label,ok)
rejects("reject_untrusted_touch",q,sel,"select_worker",lambda x:x["touches"][-1].update(trusted=False))
rejects("reject_duplicate_pointer",q,sel,"select_worker",lambda x:x["touches"].append(x["touches"][-1]))
rejects("reject_stale_session",q,sel,"select_worker",lambda x:x["host"]["latest"].update(session=2))
rejects("reject_other_pack",q,sel,"select_worker",lambda x:x["host"].update(packSha256="old"))
rejects("reject_no_independent_current_worker",q,sel,"select_worker",lambda x:x["native"]["duel_hud"].update(actual_selected_workers=[]))
rejects("reject_fake_paid_wrong_cost",sel,hire,"hire_worker",lambda x:x["native"]["duel_hud"]["last_action"].update(bank_after=[80,96,24]))
rejects("reject_inferred_queue",sel,hire,"hire_worker",lambda x:x["native"]["duel_hud"].update(worker_ready=0))
rejects("reject_wrong_selection_on_pay",sel,hire,"hire_worker",lambda x:x["native"]["duel_hud"].update(selected=[]))
rejects("reject_fake_map_open",hire,m,"open_map",lambda x:x["native"]["duel_hud"].update(map_open=False))
out={"schema":"vc-r53-duel-hud-static-audit/1","scope":"source inspection, lexical balance, detached math and synthetic receipt fixtures only; no Godot parse/run, browser, actual screenshot/export/CI/push/deploy","checks":len(checks),"pass":all(checks.values()),"results":checks,"actual_native_prior_sha256":sha(proof),"source_sha256":{p.name:sha(p) for p in [here/"frontier_r47_duel_view.gd",here/"frontier_r53_duel_orders.gd",here/"duel_hud_gate.py"]}}
(here/"static-result.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(out,ensure_ascii=False,indent=2))
