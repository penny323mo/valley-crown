"""Detached protocol/gate fixture, no browser run. Exercises patched actual
one_interaction function and proof adapter using mock browser command receipts."""
import ast,json,time
from pathlib import Path
s=Path(__file__).with_name('smoke_bridge-r43-touch-candidate.py')
tree=ast.parse(s.read_text()); funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('one_interaction','interaction_proof')]
assert len(funcs)==2
stamp={'session':1,'sequence':12,'tick':50}
trace=[dict(event='pointerdown',pointerId=1,predicate='exact-current',enabled=True,pending=False,cameraMatches=True,inputAllowed=True,packetAgeMs=40,native=stamp,projection=stamp),
dict(event='pointerdown',pointerId=2,predicate='exact-current',enabled=True,pending=False,cameraMatches=True,inputAllowed=True,packetAgeMs=40,native=stamp,projection=stamp),
dict(event='pointerup',pointerId=2,predicate='exact-current',enabled=True,pending=False,cameraMatches=True,inputAllowed=True,packetAgeMs=60,native=stamp,projection=stamp)]
req=dict(stamp,id=9,type='camera',camera={'orthographic_size':40},zoom=.75,projection=stamp,packetAgeMs=60,drawCommittedAt=20,drawBeganAt=15,packetReceivedAt=10)
reply={'request_id':9,'session':1,'sequence':13,'accepted':True,'camera':{'orthographic_size':30}}
out={'presentation':{'interaction':{'lastRequest':req,'lastReply':reply,'pointerTrace':trace,'sent':1,'accepted':1,'nativeDrawLease':False},'renderer':{'sequence':13}},'touches':[{'id':'vc-r41-six-input-mode','trusted':True,'type':'touch'},{'id':'vc-r39-six-render','trusted':True,'type':'touch'},{'id':'vc-r39-six-render','trusted':True,'type':'touch'}]}
class Locator:
 count=lambda self:1
 is_visible=lambda self:True
 is_enabled=lambda self:True
class Session:
 def __init__(self):self.sent=[]
 def send(self,method,params):self.sent.append((method,params));return {}
class Context:
 def __init__(self):self.session=Session()
 def new_cdp_session(self,page):return self.session
class Page:
 def __init__(self):self.context=Context()
 def locator(self,q):return Locator()
 def evaluate(self,q):return [360,180]
page=Page();res={}
def trusted(d,id):return any(q['id']==id and q['trusted'] and q['type']=='touch' for q in d.get('touches',[]))
ns=dict(time=time,res=res,started=time.monotonic(),trusted=trusted,persist=lambda:None,readback=lambda p:out,tap_button=lambda p,s:{'hit':s[1:]})
exec(compile(ast.Module(body=funcs,type_ignores=[]),str(s),'exec'),ns)
assert ns['one_interaction'](page),res
checks={
 'one_command':len(page.context.session.sent)==1 and page.context.session.sent[0][0]=='Input.synthesizePinchGesture',
 'touch_source_and_no_forced_timestamp':page.context.session.sent[0][1]['gestureSourceType']=='touch' and 'timestamp' not in page.context.session.sent[0][1],
 'client_elapsed_recorded':res['interaction_gesture']['cdp_call_elapsed_ms']>=0,
 'strict_actual_gate_preserved':res['interaction_result']['exact_native_camera_ack'],
}
reply['camera']['orthographic_size']=40
checks['no_zoom_change_rejected']=not ns['interaction_proof'](out)['exact_native_camera_ack']
reply['camera']['orthographic_size']=50
checks['wrong_zoom_direction_rejected']=not ns['interaction_proof'](out)['exact_native_camera_ack']
reply['camera']['orthographic_size']=30
trace[-1]['packetAgeMs']=701
checks['stale_up_rejected']=not ns['interaction_proof'](out)['exact_native_camera_ack']
assert all(checks.values()),checks
print(json.dumps({'scope':'detached mocked CDP call and gate, no actual touch/browser/native claim','checks':checks,'passCount':len(checks),'pass':True},indent=2))
