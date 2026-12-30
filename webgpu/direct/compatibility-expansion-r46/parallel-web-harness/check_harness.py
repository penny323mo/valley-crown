"""Detached gate-only fixture. No Chromium or native game execution."""
from copy import deepcopy
from pathlib import Path
from scope_gate import *
P=EXACT_PACK_SHA
h={'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'pack':P,'active':True,'nativeAttached':True,'acceptedPackets':5,'authority':{'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'saveMode':MODE,'actualMapCount':6,'exactFogBytes':113569,'currentOnlyEntities':True,'unknownGeometry':False,'sourceArtNotInvented':True,'knownCells':120,'currentCells':110,'nativeCurrentRoadCells':8,'nativeKnownHighlandCells':4,'nativeCurrentHighlandCells':2},'nativeRows':{'actors':27,'keeps':3,'stocks':30},'exactMasks':33,'session':1,'sequence':80,'tick':20,'previewOpen':True}
h['renderer']={'actualFrame':True,'backend':'webgl2','actualMapCount':6,'actualNativeGeometry':GEOMETRY,'actualNativeModel':MODEL,'unknownGeometry':False,'nativeMutation':False,'nativeDrawLease':False,'readOnly':True,'playable':False,'session':1,'sequence':80,'tick':20,'actualKnownCells':120,'actualCurrentCells':110,'actualTerrainTriangles':720,'actualNativeCurrentRoadCells':8,'actualNativeKnownBlockedHighlandCells':4,'actualNativeCurrentBlockedHighlandCells':2,'actualCamera':{'orthographic_size':31},'rendered':[{'id':'keep:0','assetSha':'a','actualWorld':[1,0,1],'actualYaw':0,'centerOnScreen':True,'fullRigidPieceBounds':True},{'id':'stock:0','assetSha':'b','actualWorld':[0,0,0],'actualYaw':0,'stockFit':{'ok':True}}],'diagnostics':{'assetPool':{'active':0,'queued':0}},'actualR41SixArt':{'ground':{'actualR46ParallelGround':{'knownBlockedHighlandVertices':28,'currentBlockedHighlandVertices':14,'currentReservedRoadVertices':56,'nativeHeightInvented':False,'addedGeometry':0,'addedDrawCalls':0,'addedSamplers':0}}}}
d={'presentation':h,'native':{'schema':'vc-r46-parallel-fronts-six-readback/1','title':False,'active':True,'transition':False,'model_bound':True,'seats':6,'keep_nodes':6,'fog_size':113569,'save_mode':MODE,'tick':20,'mount':{x:True for x in ['entry','controller','rebuild','bound_controller','view_scope','pause_mount','no_legacy_save_button']}},'touches':[{'id':'canvas','trusted':True,'type':'touch'},{'id':'vc-r46-parallel-preview','trusted':True,'type':'touch'}],'elements':{'canvas':{'connected':True,'hidden':False,'visibility':'visible','width':844,'height':390}}}
def changed(path,value):
 x=deepcopy(d);q=x
 for k in path[:-1]:q=q[k]
 q[path[-1]]=value
 return x
checks={'native_good':native_gate(d,P),'visual_good':frame_gate(d,P),'exact_bracket':bracket(d,d,P)['pass'] and bracket(d,d,P)['exact_same_snapshot'],
 'wrong_pack':not native_gate(changed(['presentation','pack'],'0'*64),P),
 'old_geometry':not native_gate(changed(['presentation','geometry'],'old'),P),
 'fake_title_touch':not native_gate(changed(['touches',0,'trusted'],False),P),
 'stale_renderer':not frame_gate(changed(['presentation','renderer','sequence'],79),P),
 'no_actual_model':not frame_gate(changed(['presentation','renderer','actualNativeModel'],'old'),P),
 'unknown_geometry':not frame_gate(changed(['presentation','renderer','unknownGeometry'],True),P),
 'asset_still_loading':not frame_gate(changed(['presentation','renderer','diagnostics','assetPool','active'],1),P),
 'false_road_count':not frame_gate(changed(['presentation','renderer','actualNativeCurrentRoadCells'],9),P),
 'bad_highland_grade':not frame_gate(changed(['presentation','renderer','actualR41SixArt','ground','actualR46ParallelGround','currentBlockedHighlandVertices'],21),P),
 'no_fake_preview_touch':not frame_gate(changed(['touches',1,'trusted'],False),P),
 'no_drift_camera':not bracket(d,changed(['presentation','renderer','actualCamera','orthographic_size'],27),P)['pass'],
 'no_drift_asset':not bracket(d,changed(['presentation','renderer','rendered',0,'assetSha'],'c'),P)['pass']}
next_=changed(['presentation','sequence'],81);next_['presentation']['renderer']['sequence']=81
checks['different_tick_bracket_labeled_not_exact']=bracket(d,next_,P)['pass'] and not bracket(d,next_,P)['exact_same_snapshot']
print(json.dumps({'scope':'detached synthetic gate fixture, no actual browser/native state','checks':checks,'pass':all(checks.values())},indent=2))
assert all(checks.values())
