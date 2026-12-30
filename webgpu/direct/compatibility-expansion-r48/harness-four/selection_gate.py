"""Detached readback classifier for one actual R48 trusted initial worker tap.
No action/control/state injection. Actual result requires native ACK or guarded refusal.
"""
import math
from r45_proof import physical_edges,current
PROMPT='單位重疊或畫面已更新 · 請點選分開的村民或框選'
PROFILE='vc-r48-event-time-worker-selection/1'
def overlap_rows(w):
    for side in ('event_frame','shown','live'):
        p=w.get(side) or {}
        near=p.get('near') or []
        if p.get('kind')!='ambiguous':continue
        for i,a in enumerate(near):
            for b in near[:i]:
                if a.get('id')==b.get('id') or a.get('kind')!='worker' or b.get('kind')!='worker' or a.get('seat')!=b.get('seat'):continue
                if not all(isinstance(x.get('distance_css'),(int,float)) and x['distance_css']<=8 for x in (a,b)):continue
                if len(a.get('world',[]))!=3 or len(b.get('world',[]))!=3:continue
                if math.dist(a['world'],b['world'])<=.002:return {'scope':side,'rows':[a,b]}
    return None

def evaluate(target,q):
    n=q.get('native') or {};d=q.get('displayed') or {};sid=target['session'];ident=target['id'];floor=target['floor']
    edges=physical_edges(target,q)
    def out(classification,terminal=False,**kw):
        return {'classification':classification,'terminal':terminal,'trusted_edges':edges,**kw,'physical_display_latency_claim':False}
    if not edges['pass']:return out('awaiting_actual_trusted_edges')
    dn,up=edges['down'],edges['up']
    rows=[x for x in q.get('touchDiagnostic',[]) if x.get('stage') in ('sent','reject') and x.get('pointer_type')=='touch' and isinstance(x.get('event_stamp'),(int,float)) and abs(x['event_stamp']-up.get('eventTimestamp',-100))<.1 and math.dist(x.get('css',[1e6,1e6]),up['point'])<=2]
    if len(rows)!=1:return out('awaiting_unique_actual_diagnostic',diagnostic_count=len(rows))
    x=rows[0];w=x.get('r48Selection') or {}
    if w.get('profile')!=PROFILE or w.get('physical_display_claim') is not False or w.get('native_id_command') is not False:return out('guard_not_exercised',True,diagnostic=x)
    domain_session=(x.get('live') or {}).get('session')
    if domain_session!=sid:return out('actual_session_changed',True,diagnostic=x)
    reqs=[r for r in q.get('requests',[]) if r.get('request_id',0)>floor]
    reps=[r for r in q.get('replies',[]) if r.get('request_id',0)>floor]
    taps=[r for r in reqs if r.get('type')=='tap']
    # A selection may auto-open the native deck after acceptance. Guarded hold has no request at all.
    tap_ids={r.get('request_id') for r in taps}
    bad=[r for r in reps if r.get('request_id') in tap_ids and r.get('accepted') is True and r.get('selected')!=[ident]]
    if bad:return out('wrong_native_selection',True,diagnostic=x,wrong_replies=bad)
    if w.get('hold') is True:
        prompt=next((p for p in q.get('feedback',[]) if p.get('visible') is True and p.get('title')==PROMPT and PROMPT in p.get('text','') and PROMPT in (p.get('aria') or '') and p.get('at',-1)>=up['at']),None)
        if reqs or reps or n.get('selected') not in ([],None) or d.get('selected') not in ([],None):return out('hold_but_native_route_or_selection_changed',True,diagnostic=x,requests=reqs,replies=reps)
        if x.get('stage')!='reject' or not str(x.get('resolver_reason','')).startswith('r48_'):return out('guard_receipt_not_rejection',True,diagnostic=x)
        if not prompt or not current(q) or n.get('session')!=sid or d.get('session')!=sid or n.get('selected')!=[] or d.get('selected')!=[] or n.get('facility')!=-1 or d.get('facility')!=-1 or n.get('tick',-1)<=(x.get('live') or {}).get('tick',1e9) or d.get('tick',-1)<(x.get('shown') or {}).get('tick',1e9):
            return out('awaiting_safe_hold_native_progress_and_visible_prompt',diagnostic=x,prompt=prompt,requests=reqs,replies=reps)
        return out('actual_safe_hold',True,diagnostic=x,prompt=prompt,actual_overlap=overlap_rows(w),requests=reqs,replies=reps,selected_native=n['selected'],selected_displayed=d['selected'],native_tick=n['tick'])
    if x.get('stage')!='sent' or w.get('hold') is not False or w.get('actorId')!=ident:
        return out('guard_unexpected_route',True,diagnostic=x)
    rid=x.get('request_id')
    matching=[r for r in taps if r.get('request_id')==rid and r.get('session')==sid]
    ack=[r for r in reps if r.get('request_id')==rid and r.get('session')==sid]
    if len(taps)>1 or (taps and len(matching)!=1):return out('wrong_or_duplicate_native_tap',True,diagnostic=x,requests=reqs)
    if ack and (len(ack)!=1 or ack[0].get('accepted') is not True or ack[0].get('selected')!=[ident]):return out('native_selection_not_exact',True,diagnostic=x,replies=ack)
    if len(matching)==1 and len(ack)==1 and current(q) and n.get('session')==d.get('session')==sid and n.get('selected')==d.get('selected')==[ident] and n.get('tick',-1)>=ack[0].get('tick',1e9) and d.get('tick',-1)>=ack[0].get('tick',1e9):
        return out('exact_native_selection',True,diagnostic=x,request=matching[0],reply=ack[0],actual_overlap=None,selected_native=n['selected'],selected_displayed=d['selected'])
    return out('awaiting_exact_current_native_selection',diagnostic=x,requests=matching,replies=ack)
