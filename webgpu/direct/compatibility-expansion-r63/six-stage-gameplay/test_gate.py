import copy,unittest
from gameplay_gate import exact_ack,movement
class GateTests(unittest.TestCase):
 def setUp(self):
  self.a={'session':'fixture','sequence':7,'tick':5,'camera':{},'actorId':6,'logical':[200,100],'point':[200,100],'world':[0,0,0],'target':[4,0,0],'cell':[1,2]}
  ex={'kind':'context-ground','actors':[6],'cell':[1,2]}
  req={'session':'fixture','sequence':8,'tick':6,'camera':{},'type':'world_tap_px','id':2,'expected':ex,'at':[200,100],'projection':{'session':'fixture','sequence':8,'tick':6}}
  ack={'session':'fixture','sequence':9,'tick':7,'camera':{},'request_id':2,'accepted':True,'expected':ex,'selected':[6]}
  t={'native':req['projection'],'projection':req['projection'],'pointerId':1,'gestureSerial':2,'enabled':True,'predicate':'exact-current','cameraMatches':True,'projectionFrame':True,'inputAllowed':True,'canvasVisible':True,'nativePaused':False,'nativePending':False,'nativeRally':False,'packetAgeMs':100,'client':[200,100]}
  self.i={'lastRequest':req,'lastReply':ack,'sent':2,'accepted':2,'rejected':0,'unknown':0,'pending':None,'pointerTrace':[dict(t,event='pointerdown'),dict(t,event='pointerup')]}
 def test_ack_positive(self):self.assertTrue(exact_ack(self.i,self.a,'context-ground',1))
 def test_ack_negative(self):
  for key,v in [('request_id',1),('accepted',False),('selected',[7]),('sequence',8),('tick',4)]:
   q=copy.deepcopy(self.i);q['lastReply'][key]=v;self.assertFalse(exact_ack(q,self.a,'context-ground',1),key)
  for key,v in [('predicate','packet-expired'),('packetAgeMs',701),('cameraMatches',False),('client',[201,110])]:
   q=copy.deepcopy(self.i);q['pointerTrace'][-1][key]=v;self.assertFalse(exact_ack(q,self.a,'context-ground',1),key)
  q=copy.deepcopy(self.i);q['lastRequest']['expected']['cell']=[2,2];self.assertFalse(exact_ack(q,self.a,'context-ground',1))
 def test_movement_requires_arrival_and_approach(self):
  def p(seq,x):return {'actorId':6,'session':'fixture','sequence':seq,'tick':seq,'camera':{},'world':[x,0,0],'actualNativePose':True}
  ack=self.i['lastReply']
  self.assertFalse(movement(self.a,ack,[])['pass'])
  self.assertFalse(movement(self.a,ack,[p(10,4)])['pass'])
  self.assertFalse(movement(self.a,ack,[p(10,.8),p(11,1.3)])['pass'])
  self.assertTrue(movement(self.a,ack,[p(10,.8),p(11,3.6)])['pass'])
  self.assertFalse(movement(self.a,ack,[dict(p(10,.8),actorId=7),p(11,4)])['pass'])
  self.assertFalse(movement(self.a,ack,[p(8,.8),p(11,4)])['pass'])
if __name__=='__main__':unittest.main()
