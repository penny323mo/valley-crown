#!/usr/bin/env python3
"""Prepare exact source-only R44 ground preview candidate, not a native export."""
import argparse, hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "frontier_team_match.gd":"805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f",
    "frontier_compact_satellite_match.gd":"53fb55dc8bb6cc3c045f8c8352588646c30cdd0f5a818a704137c496e54d86e4",
    "frontier_compact_storehouse_match.gd":"a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90",
    "frontier_v17_civic_crossroads_timber_match.gd":"0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691",
    "frontier_v35_civic_crossroads_food_access_match.gd":"7151c1aa9cb56ab54aac88f18f0d98133063ee06ce3459913ceb6ca644845e09",
    "frontier_v21_crossroads_webgpu_bridge.gd":"6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b",
    "frontier_r39_six_render_bridge.gd":"55f17801928bf59f90c64f608647385baf2814e2d79afdbd9c3a56854b6cd9b7",
    "frontier_team_view.gd":"3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3",
}
BRIDGE="frontier_v21_crossroads_webgpu_bridge.gd"
MODULE="frontier_r44_current_ground_preview.gd"
def digest(data): return hashlib.sha256(data).hexdigest()
def patch(text):
    def replace(old,new):
        nonlocal text
        assert text.count(old)==1,repr(old)
        text=text.replace(old,new,1)
    replace('const HOST="ValleyCrownRenderBridge"\n',
            'const GroundPreviewV1=preload("res://frontier_r44_current_ground_preview.gd")\nconst GROUND_PREVIEW_PROFILE:="r44-current-ground-preview-v1"\nconst GROUND_PREVIEW_MIN_MS:=1250\nconst HOST="ValleyCrownRenderBridge"\n')
    replace('var qa_r229_barracks_preview:=false\n',
            'var qa_r229_barracks_preview:=false\n# Separate explicit native read-only scope; default off.\nvar qa_r44_ground_preview:=false\nvar ground_preview_last_ms:=-100000\n')
    replace('last_model_id=id;epoch+=1;last_request_id=0;seq=0\n',
            'last_model_id=id;epoch+=1;last_request_id=0;seq=0\n\t\tground_preview_last_ms=-100000\n')
    replace('func dispatch(raw:String)->Dictionary:\n',
            '''# Current-sample advisory, not paid acceptance; no model fields change.
func _ground_preview_current_reply(g,q:Dictionary,sid:int,request_id:int)->Dictionary:
	var enabled:bool=(qa_native and qa_r44_ground_preview) or (host!=null and str(host.ground_preview_profile)==GROUND_PREVIEW_PROFILE)
	if not enabled:return _reply(false,"unknown_action",request_id)
	var kind:String=String(q.get("kind",""))
	var sampled:=seq
	var result:Dictionary
	# No speculative geometry and no evaluating stale/cancelled input context.
	if kind not in ["housing","barracks"] or not GroundPreviewV1.supported(g.sim) or not g.placement_ui_active() or str(g.pending)!=kind or g.rally_mode or g.construction_retreat_actor>=0:
		result=GroundPreviewV1._result("unsupported","interaction_scope")
	elif not _integer(q.get("view_sequence")) or int(q.view_sequence)!=sampled:
		result=GroundPreviewV1._result("unknown","stale_sample")
	elif not _xy(q.get("at")):
		result=GroundPreviewV1._result("unsupported","point_scope")
	elif not _world_point(g,Vector2(q.at[0],q.at[1])):
		result=GroundPreviewV1._result("unsupported","point_scope")
	elif g.picked_units().size()!=1:
		result=GroundPreviewV1._result("unsupported","actor_scope")
	elif Time.get_ticks_msec()-ground_preview_last_ms<GROUND_PREVIEW_MIN_MS:
		result=GroundPreviewV1._result("unknown","rate_limited")
	else:
		var cell:Vector2i=g.cell_at(g.ground_on_screen(Vector2(q.at[0],q.at[1])))
		result=GroundPreviewV1.capture(g.sim,g.seat,int(g.picked_units()[0]),kind,cell,func(c):return _visible(g,c))
		# At least one interval after query completion; never trigger retries.
		ground_preview_last_ms=Time.get_ticks_msec()
	var reply:=_reply(true,"read_only_current_ground_preview",request_id)
	result.merge({"session":sid,"kind":kind,"sample_sequence":sampled,"tick":int(g.sim.ticks)})
	reply["placement_preview_current_v1"]=result
	return reply

func dispatch(raw:String)->Dictionary:
''')
    replace('\tif t=="placement_preview":\n',
            '\tif t=="placement_preview_current_v1":return _ground_preview_current_reply(g,q,sid,request_id)\n\tif t=="placement_preview":\n')
    return text

def apply(source:Path,out:Path):
    source=source.resolve();out=out.resolve()
    assert source!=out and out not in source.parents and source not in out.parents,"output must be separate"
    assert not out.exists() or not any(out.iterdir()),"output must be empty"
    for p,sha in PINS.items():
        assert digest((source/p).read_bytes())==sha,f"unexpected source: {p}"
    assert not (source/MODULE).exists(),"unexpected existing R44 module"
    out.mkdir(parents=True,exist_ok=True)
    candidate=patch((source/BRIDGE).read_text()).encode()
    module=(HERE/MODULE).read_bytes()
    (out/BRIDGE).write_bytes(candidate)
    (out/MODULE).write_bytes(module)
    result={"schema":"r44-ground-preview-source-stage/1","source_pins":PINS,
            "outputs":{BRIDGE:digest(candidate),MODULE:digest(module)},
            "legacy_model_bytes_unchanged":True,"exported":False,"browser_run":False,"native_run":False}
    print(json.dumps(result,indent=2))
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path);a=p.parse_args();apply(a.source,a.output)
