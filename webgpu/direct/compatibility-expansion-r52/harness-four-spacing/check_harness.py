#!/usr/bin/env python3
"""Exact actual stage read-only checks and synthetic evidence-gate tests.
No playwright/browser/Godot invocation."""
import base64,copy,json,math,ast
from pathlib import Path
from scope_gate import *
from smoke_spacing_native import initial_title,expected_transfers,trusted_pair,passive_aim_exact,sri
stage=Path('/tmp/spacing-r52-dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00')
c=exact_stage(stage)
checks=[]
def check(name,ok):
 assert ok,name;checks.append(name)
check('exact actual stage pack and manifest',c['pack']['sha256']==PACK and c['pack']['bytes']==58297416 and c['manifest_sha256']==MANIFEST)
check('actual exact source stage evidence no browser claim',not c['browser_qualified'] and len(c['verified_at_stage'])==11)
N=257*257;cur=bytearray(N);seen=bytearray(N);known=bytearray(N)
def idx(x,y):return (y+128)*257+x+128
for i in range(N):
 if max(abs(i%257-128),abs(i//257-128))>=128:known[i]=255
for x,y in [(0,0),(8,0),(-8,0),(10,10),(-10,10),(1,0)]:cur[idx(x,y)]=1;seen[idx(x,y)]=1;known[idx(x,y)]=1
b64=lambda b:base64.b64encode(b).decode()
v={'logical_rect':[0,0,844,390],'position':[0,30,0],'basis':[[1,0,0],[0,0,-1],[0,1,0]],'orthographic_size':31,'keep_aspect':1,'near':.1,'far':100}
host={'enabled':True,'protocol':WIRE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'nativeCanvasRequired':True}
canvas={'connected':True,'hidden':False,'visibility':'visible','display':'block','rect':[0,0,844,390],'width':844,'height':390,'hit_center':True}
def actor(id,x,y,mode='idle',seat=0):
 return {'id':id,'seat':seat,'kind':'worker','cell':[x,y],'cell_world':[x*.85,0,y*.85],'world':[x*.85,0,y*.85],'mode':mode,'has_cargo':False}
p={'schema':WIRE,'active':True,'lineage':51,'session':1,'sequence':10,'tick':11,'seat':0,'winner':-1,'input_allowed':True,'paused':False,'view':v,'spacing_authority':{'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'native_model_identity':NATIVE_MODEL,'count':4,'coordinate_space':'square_xy','native_direct_scene':True,'native_canvas_required':True,'host_native_draw_lease':False,'save_mode':MODE},'terrain':{'width':257,'radius':128,'hex':False,'cell_m':.85,'current_b64':b64(cur),'explored_b64':b64(seen),'known_terrain_b64':b64(known)},'actors':[actor(1,0,0),actor(2,8,0,'gather'),actor(3,-8,0,'gather')],'sites':[],'keeps':[{'id':0,'cell':[10,10],'world':[8.5,0,8.5]}],'stocks':[{'id':1,'cell':[-10,10],'world':[-8.5,0,8.5]}],'flags':[],'hud':{'selected':[],'facility':-1,'pending':'','rally':False,'lifecycle_state':'battle','lifecycle_commands':[],'world_input_exclusions':[]}}
q={'native':{'schema':READBACK,'title':False,'transition':False,'active':True,'model_bound':True,'seats':4,'keep_nodes':4,'fog_size':N,'save_mode':MODE,'tick':12,'viewport':[844,390]},'packet':p,'canvas':canvas,'visible_canvases':1,'host':host,'old_host':False,'status_visible':False,'service_worker':False,'secure':True}
check('synthetic exact current native gate',current_gate(q))
def mutate(fn):
 z=copy.deepcopy(q);fn(z);return z
check('stale native tick rejected',not current_gate(mutate(lambda z:z['native'].update(tick=30))))
check('old renderer presence denied',not current_gate(mutate(lambda z:z.update(old_host=True))))
check('extra visible canvas denied',not current_gate(mutate(lambda z:z.update(visible_canvases=2))))
check('hidden actor rejected',not current_gate(mutate(lambda z:z['packet']['actors'].append(actor(4,20,20)))))
check('fake logical world center rejected',not current_gate(mutate(lambda z:z['packet']['actors'][0].update(cell_world=[1,0,0]))))
check('native cell overlap found despite distinct visual transforms',bool(overlap_sample(mutate(lambda z:z['packet']['actors'][1].update(cell=[0,0],cell_world=[0,0,0]))['packet'])['same_seat_overlaps']))
check('cross-seat overlap not mislabeled own overlap',not overlap_sample(mutate(lambda z:z['packet']['actors'][1].update(seat=1,cell=[0,0],cell_world=[0,0,0]))['packet'])['same_seat_overlaps'])
prior=mutate(lambda z:(z['packet'].update(sequence=9,tick=8),z['native'].update(tick=9)))
aim=aim_candidate(prior,q)
check('independent actual camera projection synthetic stationary worker',aim is not None and aim['id']==1 and distance(aim['point'],[422,195])<.001)
check('moving/gather actor not optionally tapped',aim_candidate(prior,mutate(lambda z:z['packet']['actors'][0].update(mode='gather'))) is None)
check('ambiguous native position not optionally tapped',aim_candidate(prior,mutate(lambda z:z['packet']['actors'][1].update(cell=[1,0],cell_world=[.85,0,0],world=[.85,0,0]))) is None)
check('HUD exclusion prevents optional tap',aim_candidate(prior,mutate(lambda z:z['packet']['hud'].update(world_input_exclusions=[[400,170,50,50]]))) is None)
events=[{'event':t,'target':'canvas','trusted':True,'pointerType':'touch','x':422,'y':195,'session':1,'sequence':10,'tick':11,'camera':camera_key(p),'actors':copy.deepcopy(p['actors']),'selected':[]} for t in ('pointerdown','pointerup')]
check('trusted pointer pair and independent delivered projection gate',trusted_pair(events,0,aim['point']) and passive_aim_exact(events,aim))
bad=copy.deepcopy(events);bad[1]['actors'][1].update(cell=[0,0],cell_world=[0,0,0],world=[0,0,0])
check('delivered same native cell blocks selection claim',not passive_aim_exact(bad,aim))
bad=copy.deepcopy(events);bad[0]['sequence']=8
check('delivered stale snapshot rejected',not passive_aim_exact(bad,aim))
check('same current screenshot bracket',bracket(q,mutate(lambda z:(z['packet'].update(tick=15,sequence=11),z['native'].update(tick=15)))))
check('late screenshot bracket HOLD',not bracket(q,mutate(lambda z:(z['packet'].update(tick=25,sequence=11),z['native'].update(tick=25)))))
check('camera moved screenshot bracket HOLD',not bracket(q,mutate(lambda z:z['packet']['view'].update(orthographic_size=20))))
origin='http://127.0.0.1:1234'
transfers=[c['pack']['path'],c['wasm']['path'],c['engine_js']['path'],'boot-host-verified-spacing-r52.mjs','spacing-r52-manifest.json']
rr={'requests':[{'url':origin+'/'+n,'method':'GET'} for n in transfers],'responses':[{'url':origin+'/'+n,'status':200,'content_length':str(c['verified_at_stage'][n]['bytes'])} for n in transfers],'nonlocal_requests':[]}
check('synthetic one exact pack/WASM/JS/boot manifest transfer',expected_transfers(rr,c,origin))
bad=copy.deepcopy(rr);bad['requests'].append({'url':origin+'/'+c['pack']['path'],'method':'GET'})
check('duplicate pack fetch rejected',not expected_transfers(bad,c,origin))
bad=copy.deepcopy(rr);bad['requests'].append({'url':origin+'/old.pck','method':'GET'})
check('old pack fetch rejected',not expected_transfers(bad,c,origin))
title={'native':{'schema':READBACK,'title':True,'active':False,'transition':False,'save_mode':MODE,'viewport':[844,390],'buttons':[{'name':'NewSpacingFour','enabled':True,'rect':[300,170,200,80],'clip':[300,170,200,80]}]},'host':host,'canvas':canvas,'visible_canvases':1,'old_host':False,'secure':True,'service_worker':False,'status_visible':False,'config':{'mainPack':c['pack']['path'],'fileSizes':{c['pack']['path']:c['pack']['bytes'],c['wasm']['path']:c['wasm']['bytes']},'persistentPaths':[],'experimentalVK':False},'engine_script':{'src':origin+'/'+c['engine_js']['path'],'integrity':c['engine_js']['sri']},'boot_script':{'src':origin+'/boot-host-verified-spacing-r52.mjs','integrity':sri(c['verified_at_stage']['boot-host-verified-spacing-r52.mjs']['sha256'])}}
check('exact new fresh native title touch geometry',initial_title(title,c,origin)['point']==[400,210])
bad=copy.deepcopy(title);bad['native']['buttons'][0]['clip']=[300,170,100,80]
check('partially clipped Start refused',initial_title(bad,c,origin) is None)
source=(Path(__file__).parent/'smoke_spacing_native.py').read_text()
check('only native Start and optional unique trusted touch calls',source.count('page.touchscreen.tap(')==2 and 'sendCurrent(' not in source and 'dispatchEvent(' not in source)
check('one actual screenshot only; no repeated capture',source.count('page.screenshot(')==1)
check('Playwright imported only in explicit future main', 'def main():\n # Import browser only' in source and ast.parse(source) is not None)
print(json.dumps({'checks':len(checks),'assertions':checks,'actual_stage_bytes_verified':True,'pack':c['pack'],'stage_receipt_sha256':c['stage_receipt_sha256'],'synthetic_gate_fixture':True,'actual_browser':False,'actual_native_run':False,'actual_screenshot':False},indent=2))
