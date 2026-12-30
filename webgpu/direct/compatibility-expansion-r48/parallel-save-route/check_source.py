"""Read-only static source audit. Does not compile GDScript or run browser."""
from pathlib import Path
import json
p=Path(__file__).parent
gd=(p/"frontier_r48_parallel_save_route.gd").read_text()
restore=(p/"frontier_r48_parallel_restore_mount.gd").read_text()
js=(p/"parallel-save-storage-r48.mjs").read_text()
scene=(p/"frontier_r48_parallel_save_route.tscn").read_text()
checks={
"dual qualification pins empty":'const QUALIFICATION_SHA256=""' in gd and 'QUALIFICATION_SHA256 = ""' in js,
"both gates before any JS or child mount":gd.index('if not _qualified():return')<gd.index('get_interface(')<gd.index('view=Scene.instantiate()') and js.index('!HEX.test(QUALIFICATION_SHA256)')<js.index('storage=global.localStorage'),
"exact R46 scene not subclass":gd.startswith("extends Node") and 'preload("res://frontier_r46_parallel_fronts_view.tscn")' in gd and "frontier_r48_parallel_save_route.gd" in scene,
"runtime native parent remains independent":'web_readback_timer.stop()' in gd and 'view.six_render_bridge==null' in restore,
"actual R47 capture/encode required":'View.new().capture(view)' in gd and 'Slot.new().encode_verified(captured.text)' in gd,
"explicit confirmation and current live identity":'confirm.confirmed.connect(_confirm_action)' in gd and 'token.type=="save" and _same_live(token)' in gd and all(x in gd for x in ('"model":view.sim.get_instance_id()','"bot":view.bots.get_instance_id()','"tick":view.sim.ticks')),
"corrupt prior cannot overwrite":'not Slot.new().decode_verified(r.stored).ok' in gd and '"expected":r.sha' in gd,
"cookie/legacy/native files not accessed":all(x not in gd+restore+js for x in ("FileAccess.open(","DirAccess.","document.cookie","localStorage.clear(","removeItem(", "JavaScriptBridge.eval(")),
"exact one slot key":js.count('storage.setItem(KEY, stored)')==1 and 'valley-crown.realm.session.parallel-fronts-6p-private.v1' in js and js.count('localStorage')==1,
"exclusive CAS no uncoordinated fallback":'ifAvailable:true' in js and 'prior.sha !== expected' in js and 'storage.getItem(KEY) !== (prior.empty ? null : prior.stored)' in js,
"after write exact readback":'if (after !== stored) return fail("commit_outcome_unknown")' in js and 'r.get("sha","")==intended' in gd,
"continue rereads same packed digest":'r.sha!=token.expected' in gd and 'RestoreMount.restore_from_transport(view,r.stored)' in gd,
"restore validates exact title before model mutation":restore.index('if not title_scope(view):return false')<restore.index('Resume.decode_transport(')<restore.index('view.sim=r.model') and 'Scope.controller(r.get("model"),r.get("bot"))' in restore,
"post restoration native fog/camera and exact recapture":all(x in restore for x in ('view.sight_now!=r.current','view.sight_then!=r.explored','view.focus.is_equal_approx','camera.size,r.memory.zoom','View.new().capture(view)','check.text.sha256_text()!=r.transport_view_sha256')),
"failure returns only to isolated title":'view._show_lab_menu();return false' in restore and 'view.title_active' in restore,
"no auto-save hooks":gd.count('_call_slot("commit"')==1 and gd.count('save_button.pressed.connect(_request_save)')==1 and 'save_button.visible=_live_paused()' in gd,
}
assert all(checks.values()),[k for k,v in checks.items() if not v]
print(json.dumps({"pass":True,"checks":len(checks),"cases":list(checks),"scope":"static source anchors only; no GDScript execution, browser, filesystem slot or deployment"},indent=2))
