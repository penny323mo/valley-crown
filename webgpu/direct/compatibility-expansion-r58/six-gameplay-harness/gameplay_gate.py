"""Evidence gate; rejects ACK alone or invented movement. Test fixtures are not receipts."""
import math
def same_stamp(a,b):return all(a.get(k)==b.get(k) for k in ('session','sequence','tick'))
def exact_ack(i,aim,kind,baseline):
    req=i.get('lastRequest') or {}; reply=i.get('lastReply') or {}; expected=req.get('expected') or {};trace=i.get('pointerTrace') or []
    if not (i.get('sent')==baseline+1 and i.get('accepted')==baseline+1 and i.get('rejected')==0 and i.get('unknown')==0 and not i.get('pending') and req.get('type')=='world_tap_px' and req.get('id')==reply.get('request_id')==baseline+1 and reply.get('accepted') is True and req.get('session')==reply.get('session')==aim.get('session') and req.get('camera')==reply.get('camera')==aim.get('camera') and req.get('sequence',0)>=aim.get('sequence',1) and reply.get('sequence',0)>req.get('sequence',0) and reply.get('tick',-1)>=req.get('tick',0) and expected==reply.get('expected') and expected.get('kind')==kind and reply.get('selected')==[aim.get('actorId')] and same_stamp(req,req.get('projection') or {})):return False
    if kind=='select':
        if expected.get('actor')!=aim['actorId'] or expected.get('actors')!=[] or reply.get('observedOwnSelection') is not True:return False
    elif kind=='context-ground':
        if expected.get('actors')!=[aim['actorId']] or expected.get('cell')!=aim.get('cell'):return False
    else:return False
    if not isinstance(req.get('at'),list) or len(req['at'])!=2 or math.dist(req['at'],aim['logical'])>2:return False
    if len(trace)<2:return False
    d,u=trace[-2:]; 
    if not (d.get('event')=='pointerdown' and u.get('event')=='pointerup' and d.get('pointerId')==u.get('pointerId') and d.get('gestureSerial')==u.get('gestureSerial') and d.get('gestureSerial') is not None):return False
    return all(t.get('predicate')=='exact-current' and t.get('enabled') is True and t.get('cameraMatches') is True and t.get('projectionFrame') is True and t.get('inputAllowed') is True and t.get('canvasVisible') is True and t.get('nativePaused') is False and not t.get('nativePending') and not t.get('nativeRally') and t.get('packetAgeMs',701)<=700 and same_stamp(t.get('native') or {},t.get('projection') or {}) and math.dist(t.get('client',[]),aim['point'])<=2 for t in (d,u))
def movement(aim,ack,rows):
    start=aim['world'];target=aim['target'];d0=math.dist(start,target)
    observations=[]
    for q in rows:
        if q.get('session')!=ack.get('session') or q.get('camera')!=aim['camera'] or q.get('sequence',-1)<=ack.get('sequence',0) or q.get('tick',-1)<ack.get('tick',0) or q.get('actorId')!=aim['actorId'] or q.get('actualNativePose') is not True:continue
        p=q['world'];observations.append({**q,'travel_m':math.dist(start,p),'remaining_m':math.dist(target,p)})
    distinct={q['sequence'] for q in observations}
    arrived=next((q for q in observations if q['travel_m']>=1.5 and q['remaining_m']<=.9 and d0-q['remaining_m']>=1.5),None)
    # A visible native position at target and separate native packet on approach
    # are necessary; do not call a single accepted command full gameplay.
    approach=next((q for q in observations if arrived and q['sequence']<arrived['sequence'] and q['travel_m']>=.45 and q['remaining_m']<d0-.25),None)
    return {'pass':bool(approach and arrived and len(distinct)>=2),'commandStartToTargetM':d0,'approach':approach,'arrival':arrived,'nativeObservations':observations}
