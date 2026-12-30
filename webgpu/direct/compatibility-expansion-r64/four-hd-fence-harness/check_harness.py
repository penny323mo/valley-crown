#!/usr/bin/env python3
"""Immutable stage rehash plus synthetic pure gate fixture; no browser."""
from copy import deepcopy
from scope_gate import *
import scope_gate
from smoke_four import trusted_pair,exact_transfers,stage_handler
from http.server import ThreadingHTTPServer
from http.client import HTTPConnection
import threading
p=Path('/tmp/vc-r64-prep/four-hd-fence-stage/candidate')
stage=exact_stage(p,STAGE_SHA)
checks={}
def check(key,val):
 checks[key]=bool(val)
 assert val,key
check('R61 actual failed receipt preserved',sha('/tmp/vc-r61-four-hd-gameplay-smoke/receipt.json')=='6edc283e69f385d07dcbcfc40cdce0c826a8caff3e951bef8f32e64621468e21')
check('R60 actual failed receipt preserved',sha('/tmp/vc-r60-four-hd-gameplay-smoke/receipt.json')=='61b07fa5e740c5ac766aeb716e31fae6be45d9bfe8757ef26c3ada0a14dc2044')
check('exact actual stage 1050 files',len(stage['files'])==1050)
check('exact full stage and real exported pack',stage['manifest_sha256']==MANIFEST_SHA and stage['manifest']['pack']['sha256']==PACK)
try:exact_stage(p,'0'*64);check('bad pin rejected',False)
except ValueError:check('bad pin rejected',True)
audit=json.loads((p/'r58-asset-url-closure.json').read_text())
rows=stage['files']
# Actual HTTP transport, no browser/game/renderer; all observed paths replayed against same Handler.
server=ThreadingHTTPServer(('127.0.0.1',0),stage_handler(p,rows))
threading.Thread(target=server.serve_forever,daemon=True).start()
def http(raw,method='GET'):
 conn=HTTPConnection('127.0.0.1',server.server_port,timeout=10)
 try:
  conn.request(method,raw);res=conn.getresponse();return res.status,res.getheader('Content-Length'),res.read()
 finally:conn.close()
try:
 for old in audit['actual_404s']:
  raw=old['actual_old_404'];k=old['path'];row=old['row']
  check('actual allowlist '+k,manifest_url(raw,rows)==k)
  status,length,data=http(raw)
  check('actual GET exact bytes '+k,status==200 and length==str(row['bytes']) and hashlib.sha256(data).hexdigest()==row['sha256'])
  status,length,data=http(raw,'HEAD')
  check('actual HEAD exact bytes '+k,status==200 and length==str(row['bytes']) and data==b'')
  bads=['/'+k+'?vc_asset_sha256='+'0'*64,'/'+k+'?arbitrary=1','/'+k+'?vc_asset_sha256='+row['sha256']+'&extra=1','/'+k+'?','//'+k,'/./'+k,'/%2e/'+k,'/'+k+'#fragment']
  check('all URL alias negatives '+k,all(manifest_url(b,rows) is None and http(b)[0]==404 and http(b,'HEAD')[0]==404 for b in bads))
finally:server.shutdown();server.server_close()
c={'connected':True,'hidden':False,'display':'block','visibility':'visible','pointerEvents':'none','rect':[0,0,1168,540],'backing':[584,270]}
a={'id':1,'kind':'worker','seat':0,'cell':[0,0],'world':[0,0,0],'cell_world':[0,0,0],'mode':'idle','has_cargo':False,'selected':False}
stock={'id':7,'kind':1,'owner':0,'cell':[12,0],'world':[10.2,0,0],'left':80}
keep={'id':0,'cell':[-15,0],'world':[-12.75,0,0]}
v={'logical_rect':[0,0,1168,540],'position':[0,12,15],'basis':[[1,0,0],[0,.70710678,-.70710678],[0,.70710678,.70710678]],'orthographic_size':26,'keep_aspect':1,'near':.1,'far':400}
native={'active':True,'schema':WIRE,'lineage':51,'session':1,'tick':8,'sequence':2,'paused':False,'input_allowed':True,'spacing_authority':{'profile':PROFILE,'model':MODEL,'geometry':GEOMETRY,'native_model_identity':NATIVE_MODEL,'count':4,'coordinate_space':'square_xy','native_direct_scene':True,'native_canvas_required':True,'host_native_draw_lease':False,'save_mode':MODE},'r53_render_authority':{'schema':'vc-r53-current-spacing-art/1','base_scope':PROFILE,'model':MODEL,'geometry':GEOMETRY,'native_canvas_required':True,'native_draw_lease':False,'native_simulation_mutation':False,'public':False,'actual_terrain_eligible':True},'view':v,'actors':[a],'stocks':[stock],'keeps':[keep],'sites':[],'flags':[],'hud':{'selected':[],'facility':-1,'pending':'','rally':False,'lifecycle_state':'battle','world_input_exclusions':[],'lifecycle_commands':[]}}
e={'actual_backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','session':1,'sequence':2,'tick':8,'missing':[],'draws':20,'actors':[{'id':1,'kind':'worker','position':[0,0,0]}],'staticRows':[{'id':'stock:7','kind':'actual-tevy-current-woods'}],'actualR28bGraphicsQuality':{'nativeLogicalCameraAndInputUnchanged':True,'actualFramebuffer':[584,270],'softwareConfirmed':True,'effectivePixelRatio':.5},'actualR32RasterBudget':{'actualFramebuffer':[584,270],'softwareConfirmed':True}}
def proof(kind,roles):
 rows=[next(x for x in scope_gate.HD_ROWS.values() if x['role']==role) for role in roles]
 return {'profile':'vc-r54-real-cc0-photo-hd/1','mode':'full-2k','preset':'full','kind':kind,'actualRuntimeDecoded':True,'actualExactByteIdentity':True,'actualSourceDimensionsVerified':True,'higherResolutionMapSourceNotUpscaled':True,'actualHardwareSamplingNotMeasured':True,'sourceRows':rows,'actualImageDimensions':[[2048,2048]]*len(roles),'sourceTransferBytes':sum(x['bytes'] for x in rows)}
ground=proof('ground',['meadow_diff','earth_diff','meadow_normal','earth_normal']); ground.update(actualBoundNativeCurrentTSLTextures=True,unchangedNativeMasksAndUVExpressions=True,retainedExactR47ShoreAndCourtMaps=True)
wall=proof('wall',['fort_wall_diff','fort_wall_normal','fort_wall_arm']);wall.update(actualMapBound=True,sameAuthoritativeGeometry=True,actualDonorUVTransformPreserved=True,actualBoundMaps=['map','normalMap','roughnessMap','metalnessMap','aoMap'])
progressive={'enabled':True,'required':[],'lanes':{x:{'state':'deferred','error':None} for x in ('barracks','construction','storehouse')}}
e.update(currentTerrainArt={'actualR58FourHDGround':ground},tevy={'rendered':[{'id':'keep:0','actual_keep_court':{'actual_original_warden_hall':{'actual_material_provenance':{'stone':{'actualR58FourHDStone':wall}}}}}]},actualProgressivePaidSources=progressive)
current={'actualNativeSession':1,'actualNativeSequence':2,'actualNativeTick':8,'actualNativePacketAgeBandMs':{'gt':None,'lte':100},'actualHostFresh1500ms':True,'admitted':True,'documentHidden':False,'closed':False}
handoff={**current,'proved':True,'submittedSequence':2,'submittedTick':8,'attempt':1,'actualSceneSyncMs':20,'actualGpuCompletionMs':80,'actualHandoffWallMs':110,'actualAfterConsoleSync':current}
baseGate={'actualEnabled':True,'actualFencePending':False,'actualFault':None,'oneInFlight':True,'blockingWait':False,'nativeSimulationMutation':False,'heartbeatFromGate':False,'actualPendingFrame':None,'actualGpuSubmissions':0,'actualCompletedFences':0,'actualZeroWaitPolls':0,'actualPendingDeferrals':0}
beforeGate={'attempt':1,'gatePhase':'before_fresh_packet','actualGateState':'ready','actualGatePollWallMs':0,'actualGateReceipt':baseGate,'actualSoftwareFenceRetired':False}
afterGate={'attempt':1,'gatePhase':'after_gpu','actualGateState':'ready','actualGatePollWallMs':0,'actualGateReceipt':{**baseGate,'actualGpuSubmissions':1,'actualCompletedFences':1,'actualZeroWaitPolls':1,'lastActualFenceCompleteWallMs':100},'actualSoftwareFenceRetired':True}
handoff['actualFenceRetirement']=afterGate
def traceEvent(phase,detail):return {'stage':'first_frame_fresh_native_handoff','phase':phase,'nativeRetained':True,'nativeDrawLease':False,**detail}
trace=[traceEvent('actual_gpu_gate_ready',beforeGate),traceEvent('draw_started',{'attempt':1,**current}),traceEvent('actual_gpu_gate_ready',afterGate),traceEvent('proved',handoff)]
rb={'schema':READ,'state':'overlay-visible','booted':True,'private':True,'public':False,'phonePerformanceVerified':False,'host':{'wire':WIRE,'actualAdmitted':True,'nativeCanvasRequired':True},'nativeFresh':True,'actualFrameAdmitted':True,'native':deepcopy(native),'displayed':deepcopy(native),'renderEvidence':e,'events':[{'kind':'actual-r58-four-hd-three-first-frame','r58HDMode':'full-2k','sourceReady':True,'actualFreshNativeHandoff':handoff,'actualStartupStages':trace,'sequence':2,'tick':8,'groundHD':ground,'actualProgressivePaidSources':progressive,'session':1,'nativeRetained':True,'nativeDrawLease':False,'physicalPhonePresentation':False,'gpu':{'webgl2_context_confirmed':True}}],'replies':[]}
q={'overlayMode':'full-2k','native':{'schema':NATIVE_READ,'active':True,'title':False,'transition':False,'model_bound':True,'seats':4,'keep_nodes':4,'fog_size':66049,'tick':8,'save_mode':MODE},'host':{'protocol':WIRE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'enabled':True,'nativeCanvasRequired':True},'readback':rb,'nativeCanvas':c,'threeCanvas':deepcopy(c),'overlay':{'connected':True,'opacity':'1','pointerEvents':'auto','rect':c['rect']},'old_host':False,'secure':True,'service_worker':False,'status_visible':False}
check('synthetic actual gates valid',native_gate(q) and render_gate(q))
bad=deepcopy(q);bad['overlayMode']='mobile-balanced-2k-diffuse';check('balanced overlay rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['renderEvidence']['currentTerrainArt']['actualR58FourHDGround']['actualImageDimensions'][0]=[1024,1024];check('actual lower decoded dimensions rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['renderEvidence']['tevy']={};check('missing actual Warden structural binding rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['renderEvidence']['actualProgressivePaidSources']['lanes']['construction']['state']='pending';check('unresolved current progressive lane rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualHostFresh1500ms']=False;check('stale handoff rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualAfterConsoleSync']['actualNativeSequence']=3;check('native advanced after GPU rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['attempt']=4;check('fourth handoff draw rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualHandoffWallMs']=45000;check('handoff wall expiry rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualFenceRetirement']['actualGateReceipt']['actualFencePending']=True;check('pending actual fence rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualFenceRetirement']['actualGateReceipt']['actualCompletedFences']=0;check('no actual counter retirement rejected',not render_gate(bad))
bad=deepcopy(q);bad['readback']['events'][0]['actualFreshNativeHandoff']['actualFenceRetirement']['actualSoftwareFenceRetired']=False;check('unproved retirement rejected',not render_gate(bad))
bad=deepcopy(q);bad['old_host']=True;check('old host rejected',not native_gate(bad))
bad=deepcopy(q);bad['readback']['native']['lineage']=3;check('old lineage rejected',not native_gate(bad))
bad=deepcopy(q);bad['readback']['native']['spacing_authority']['host_native_draw_lease']=True;check('old draw lease rejected',not native_gate(bad))
bad=deepcopy(q);bad['readback']['renderEvidence']['missing']=['stock:1'];check('missing source cannot qualify rendered',not render_gate(bad))
bad=deepcopy(q);bad['readback']['renderEvidence']['actualR28bGraphicsQuality']['actualFramebuffer']=[1168,540];check('false HD backing rejected',not render_gate(bad))
bad=deepcopy(q);bad['overlay']['opacity']='0';check('invisible overlay rejected',not render_gate(bad))
old=deepcopy(q)
for x in (old['readback']['native'],old['readback']['displayed'],old['readback']['renderEvidence']):x['tick']=4;x['sequence']=1
old['native']['tick']=4
aim=actor_aim(old,q)
check('stable unique actor fixture',aim is not None and aim['id']==1)
bad=deepcopy(q);bad['readback']['native']['actors'][0]['mode']='gather';check('moving actor skipped',actor_aim(old,bad) is None)
bad=deepcopy(q);bad['readback']['native']['actors'].append({**a,'id':2});check('overlapping actor skipped',actor_aim(old,bad) is None)
sel=deepcopy(q)
for k in ('native','displayed'):
 sel['readback'][k]['hud']['selected']=[1];sel['readback'][k]['actors'][0]['selected']=True
want=stock_aim(sel,aim);check('exact visible owned isolated stock fixture',want is not None and want['stock_id']==7)
bad=deepcopy(sel);bad['readback']['native']['stocks'][0]['owner']=1;check('unowned stock skipped',stock_aim(bad,aim) is None)
check('trusted pointer pair',trusted_pair([{'target':'three','type':x,'pointerType':'touch','trusted':True,'xy':aim['point']} for x in ('pointerdown','pointerup')],aim['point'],'three'))
check('untrusted pointer rejected',not trusted_pair([{'target':'three','type':x,'pointerType':'touch','trusted':False,'xy':aim['point']} for x in ('pointerdown','pointerup')],aim['point'],'three'))
check('stable current raster bracket',bracket(q,sel))
bad=deepcopy(sel);bad['threeCanvas']['backing']=[1168,540];check('changed raster bracket rejected',not bracket(q,bad))
check('actual sampled overlap fixture',not overlap_sample(native)['same_seat_overlaps'])
print(json.dumps({'scope':'real file rehash and detached HTTP transport/synthetic gates only; no browser, actual screenshot, playability or phone proof','pass':True,'passed':len(checks),'checks':checks},indent=2))
