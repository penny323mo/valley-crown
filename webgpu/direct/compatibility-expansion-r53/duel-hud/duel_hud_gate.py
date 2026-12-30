"""Detached validation for a future single private actual R53 browser run.
Only verifies existing observations; never opens browser or performs an action.
Caller must additionally admit a fresh exact stage and exact pack response.
"""
from math import isfinite
PROFILE="vc-r53-duel-native-ops/1"
NATIVE="vc-r47-crossroads-duel-two-readback/1"
MODEL="v17_civic_crossroads_timber_model_2p_v1"
GEOM="v15_civic_crossroads_2p_geometry_v1"
COST=[35,15,0]
BTN={"select_worker":"DuelPickWorker","hire_worker":"DuelHireWorker","open_map":"DuelTacticalMap"}

def demand(ok, why):
    if not ok: raise ValueError(why)

def int_nonneg(x): return type(x) is int and x>=0

def finite_vec(v,n): return isinstance(v,list) and len(v)==n and all(type(x) in (float,int) and isfinite(x) for x in v)

def rect(v): return finite_vec(v,4) and v[2]>0 and v[3]>0

def bank(v): return isinstance(v,list) and len(v)==3 and all(int_nonneg(x) for x in v)

def admit(q,pack,manifest, require_strip=True):
    n=q.get("native") or {}; h=q.get("host") or {}; v=h.get("latest") or {}; d=n.get("duel_hud") or {}; c=q.get("canvas") or {}
    demand(n.get("schema")==NATIVE and n.get("active") is True and n.get("model_bound") is True and n.get("title") is False and n.get("transition") is False and n.get("paused") is False and n.get("save_mode")=="fresh_only_codec_unqualified" and n.get("seats")==n.get("keep_nodes")==2 and n.get("fog_size")==38809, "native exact fresh-only two-seat match")
    demand(h.get("mode")=="native_only" and h.get("canvasOwner")=="Godot" and h.get("attached") is True and h.get("rejected")==0 and h.get("fault") is None and h.get("commandsForwarded")==0 and h.get("saveTransport") is False and h.get("nativeDrawLease") is False and h.get("rendererCreated") is False and h.get("packSha256")==pack and h.get("manifestSha256")==manifest, "exact new verified pack and observational native-only host")
    demand(v.get("active") is True and v.get("profile")=="vc-r47-crossroads-duel-two/1" and v.get("model")==MODEL and v.get("geometry")==GEOM and v.get("actualMapCount")==2 and v.get("exactFogBytes")==38809 and v.get("nativeMutation") is False and v.get("terrainPbrAdmitted") is False and v.get("public") is False and int_nonneg(v.get("session")) and v["session"]>0 and int_nonneg(v.get("sequence")) and int_nonneg(v.get("tick")), "actual current native scene and no external renderer")
    demand(c.get("visible") is True and c.get("native_surface") is True and rect(c.get("rect")) and q.get("canvas_count")==1 and q.get("statusHidden") is True and finite_vec(n.get("viewport"),2) and min(n["viewport"])>0, "current canvas and measured viewport")
    demand(d.get("schema")==PROFILE and d.get("active") is True and d.get("native_only") is True and (not require_strip or d.get("visible") is True) and d.get("owner")==0 and d.get("tick")==n.get("tick") and int_nonneg(d.get("action_seq")) and int_nonneg(d.get("worker_ready")) and int_nonneg(d.get("worker_population")) and int_nonneg(d.get("worker_cap")) and d["worker_population"]<=d["worker_cap"] and d.get("domain_cells")==38025 and int_nonneg(d.get("known_cells")) and 0<d["known_cells"]<=d["domain_cells"] and bank(d.get("bank")), "current native actionable HUD")
    demand(isinstance(d.get("selected"),list) and all(int_nonneg(x) for x in d["selected"]) and len(set(d["selected"]))==len(d["selected"]), "actual own selection")
    demand(isinstance(d.get("actual_selected_workers"),list), "independent current selected worker readback")
    demand(isinstance(q.get("touches"),list) and isinstance(d.get("buttons"),list),"physical input observations")
    return d,v

def target(q,action,pack,manifest):
    d,_=admit(q,pack,manifest)
    buttons=[b for b in d["buttons"] if b.get("name")==BTN[action]]
    demand(len(buttons)==1,"actual unique command button")
    b=buttons[0]
    demand(b.get("enabled") is True and rect(b.get("rect")) and b.get("rect")==b.get("clip"),"actual visible enabled unclipped command")
    x,y,w,h=b["rect"]; c=q["canvas"]["rect"]; vp=q["native"]["viewport"]
    sx,sy=c[2]/vp[0],c[3]/vp[1]
    demand(min(w*sx,h*sy)>=44 and x>=0 and y>=0 and x+w<=vp[0]+.01 and y+h<=vp[1]+.01,"minimum 44 CSS px / inside actual native canvas")
    return [c[0]+(x+w/2)*sx,c[1]+(y+h/2)*sy]

def verify_action(before,after,action,pack,manifest,dom_hit):
    """Use before physical target, real trusted event history, and after native
    packet/receipt. dom_hit is a fresh elementFromPoint===canvas observation."""
    demand(dom_hit is True,"actual pointer hit native canvas")
    point=target(before,action,pack,manifest)
    b,v0=admit(before,pack,manifest); a,v1=admit(after,pack,manifest,action!="open_map")
    demand(v0["session"]==v1["session"] and v1["sequence"]>=v0["sequence"] and v1["tick"]>=v0["tick"] and a["tick"]>=b["tick"],"same live progressing native match")
    t=before["touches"]; u=after["touches"]
    demand(len(u)==len(t)+1 and u[:len(t)]==t,"exact one new physical gesture; no retries")
    e=u[-1]
    demand(e.get("trusted") is True and e.get("type")=="touch" and e.get("id")=="canvas" and abs(e.get("x",999)-point[0])<=1 and abs(e.get("y",999)-point[1])<=1,"actual trusted command-center pointer")
    r=a.get("last_action") or {}
    demand(a["action_seq"]==b["action_seq"]+1==r.get("seq") and r.get("owner")==0 and r.get("action")==action and int_nonneg(r.get("tick")) and b["tick"]<=r["tick"]<=a["tick"],"exact native action sequence / current owner")
    if action=="select_worker":
        actor=r.get("actor"); q=a["actual_selected_workers"]
        demand(int_nonneg(actor) and r.get("current_visible") is True and r.get("before_selection")==b["selected"] and r.get("after_selection")==a["selected"]==[actor] and a.get("facility")==-1,"native selection actually changed to explicit worker")
        demand(any(x.get("id")==actor and finite_vec(x.get("cell"),2) for x in q),"independent current visible native actor after selection")
        demand(bank(a.get("bank")),"read-only selection never claimed as an order")
    elif action=="hire_worker":
        p=r.get("bank_before"); z=r.get("bank_after"); ready=r.get("worker_ready")
        demand(bank(p) and bank(z) and r.get("expected_cost")==COST and [p[i]-z[i] for i in range(3)]==COST,"actual synchronous native 35F/15W recruitment debit")
        demand(b["worker_ready"]==0 and int_nonneg(ready) and ready==r["tick"]+120 and a["worker_ready"]==ready and a["tick"]<ready,"independent pending native 120-tick queue, not completion")
        demand(r.get("population")==a["worker_population"] and r.get("selection_before")==b["selected"] and r.get("selection_after")==a["selected"]==b["selected"],"recruitment did not silently clear selection or falsely claim spawn")
    elif action=="open_map":
        demand(b.get("map_open") is False and a.get("map_open") is True and r.get("opened") is True and a.get("buttons")==[] and not a.get("visible"),"real native map modal opened; strip retired")
    else: raise ValueError("unknown action scope")
    return {"action":action,"receipt":r,"same_session":v1["session"],"native_tick_after":a["tick"],"trusted_pointer":e}
