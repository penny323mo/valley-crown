#!/usr/bin/env python3
"""One future real R83 combined native product private browser journey. No retries, no fake GPU /
native commands or evidence injection, no deployment. Chromium SwiftShader."""
import argparse,base64,hashlib,json,math,os,re,struct,tempfile,threading,time
from pathlib import Path
from functools import partial
from urllib.parse import urlsplit
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
STAGE=None
MANIFEST=None
PACK=None
OLD_PACKS={'6a4b6921d4cc62fe5818a2b3c2825360a5764b8d96a420ce4c39f42d47a0f6f0','9f3acf515f29f47120d92aad797c30cbbe8813f717d44c38228b6f44e048f390','228312c098d7d6790a1114984f2a11d4ba7efa214f856f09ec4727fce10b935e','782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250','aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41'}
ENTRY='frontier-four-r86-native-product-private.html'
WIRE='vc-r83-four-watchdog-pulse-transition/1'
HOST='ValleyCrownR83StartupLeaseBridge'
VIEW=(960,540)
ROOT='main[data-actual-r53-spacing-three]'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_stage(root,pin):
 global STAGE,MANIFEST,PACK
 receipt=root/'stage-receipt.json';need(re.fullmatch('[0-9a-f]{64}',pin) and sha(receipt)==pin,'actual supplied exact stage receipt');STAGE=pin
 r=json.loads(receipt.read_text());MANIFEST=r['manifest_sha256'];PACK=r['pack']['sha256'];need(re.fullmatch('[0-9a-f]{64}',PACK) and PACK not in OLD_PACKS,'actual new product pack not older stage');need(r['schema']=='vc-r86-private-native-product-stage-receipt/1' and r['actual_native_hd_hud_proof'] is True and r['private'] and not r['public'] and r['actual_new_export'] and r['actual_post_export_native_route_proof'] and r['actual_gpu_proof_pending'] and not r['browser'] and not r['deployment'] and r['pack']['sha256']==PACK,'honest stage status')
 files=r['stage_files'];need(len(files)==1045 and set(files)|{'stage-receipt.json'}=={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()},'exact stage closure')
 for n,q in files.items():
  p=root/n;need(p.is_file() and not p.is_symlink() and p.stat().st_size==q['bytes'] and sha(p)==q['sha256'],'exact stage file '+n)
 m=root/'r83-startup-manifest.json';need(sha(m)==MANIFEST,'exact manifest')
 m=json.loads(m.read_text());need(m['wire']==WIRE and m['pack']['sha256']==PACK and m['pack']['bytes']==r['pack']['bytes'] and m['actualNativeHDHUDEvidence'] is True and m['nativePresentationLease']=='vc-r61-native-3d-lease/1' and m['nativeStartupTransition']=='vc-r83-pulse-ack-frozen-visible-scene/1','exact new host and pack')
 return r,files,m
def handler(root,files):
 class H(SimpleHTTPRequestHandler):
  def allowed(self):
   raw=self.requestline.split()
   if len(raw)!=3 or raw[1]!=self.path:return False
   u=urlsplit(self.path);k=u.path.removeprefix('/')
   if u.scheme or u.netloc or u.fragment or k not in files or not self.path.startswith('/') or self.path.startswith('//'):return False
   if self.path not in ('/'+k,'/'+k+'?vc_asset_sha256='+files[k]['sha256']):return False
   self.path='/'+k;return True
  def do_GET(self):
   if not self.allowed():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.allowed():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 return partial(H,directory=root)
PASSIVE="""window.__r86WarmObserved=[];setInterval(()=>{const r=window.ValleyCrownR83PrivateReadback?.(),n=r?.native,root=document.querySelector('main[data-actual-r53-spacing-three]'),cv=document.querySelector('#canvas');if(!root||!cv||r?.state!=='opening-three'||!n?.active||n.startup_transition?.state!=='native'||n.presentation_lease?.state!=='native')return;const stages=r.events?.filter(e=>e.stage==='r86_hidden_native_live_warmup')||[];if(stages.at(-1)?.phase!=='started')return;const o=getComputedStyle(root),c=getComputedStyle(cv);const a=window.__r86WarmObserved;if(a.at(-1)?.sequence===n.sequence)return;a.push({sequence:n.sequence,tick:n.tick,nativeInputAllowed:n.input_allowed,nativeCanvasVisible:cv.isConnected&&c.visibility==='visible'&&c.display!=='none',overlayOpacity:o.opacity,overlayPointer:o.pointerEvents,nativeViewport3DEnabled:n.presentation_lease.actual_viewport_disable_3d===false});if(a.length>32)a.shift();},30);window.__r65ObservedTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const el=e.target;window.__r65ObservedTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:el?.id||el?.className||'',life:el?.closest?.('[data-actual-lifecycle-action]')?.dataset?.actualLifecycleAction??null,three:!!el?.closest?.('main[data-actual-r53-spacing-three]')});},{capture:true,passive:true});window.__r83FrozenObserved=[];let __watchFrozen=false,__freezeDone=false;setInterval(()=>{if(__freezeDone)return;const canvas=document.querySelector('#canvas'),overlay=document.querySelector('main[data-actual-r53-spacing-three]');if(!__watchFrozen){const notice=Array.from(document.body?.children??[]).some(e=>e.textContent==='正在切換 3D 畫面 · 暫停操作');if(!notice&&!(canvas?.style.pointerEvents==='none'&&overlay?.style.opacity==='1'))return;__watchFrozen=true;}const r=window.ValleyCrownR83PrivateReadback?.(),n=r?.native,t=n?.startup_transition;if(t?.state==='native'){__freezeDone=true;return;}if(r?.nativeFresh&&t?.state==='preparing'){const a=window.__r83FrozenObserved,last=a.at(-1);if(!last||last.sequence!==n.sequence){const canvas=document.querySelector('#canvas'),style=canvas&&getComputedStyle(canvas);a.push({sequence:n.sequence,tick:n.tick,state:structuredClone(t),nativeCanvas:{connected:!!canvas?.isConnected,visibility:style?.visibility,display:style?.display}});if(a.length>64)a.shift();}}},30);"""
READ="""()=>{const r=window.ValleyCrownR83PrivateReadback?.(),n=window.ValleyCrownSpacingReadback,h=window.ValleyCrownR83StartupLeaseBridge;function rect(e){if(!e)return null;const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {rect:[b.x,b.y,b.width,b.height],opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:e.isConnected,width:e.width,height:e.height};}const root=document.querySelector('main[data-actual-r53-spacing-three]');return {readback:r?{state:r.state,reason:r.reason,booted:r.booted,nativeFresh:r.nativeFresh,actualFrameAdmitted:r.actualFrameAdmitted,native:r.native,displayed:r.displayed,events:r.events?.filter(e=>(['actual-r83-native-lease-first-frame','actual-r65-native-lease-renewed','r65-native-fallback','r53-native-command-observation','r86-actual-gpu-diagnostic'].includes(e.kind)||(e.kind==='r59-progressive-startup-stage'&&['r83_frozen_native_scene','r86_hidden_native_live_warmup'].includes(e.stage)))),replies:r.replies}:null,title:n,host:h?{protocol:h.protocol,presentationLease:h.presentationLease,startupTransition:h.startupTransition,nativeCanvasRequired:h.nativeCanvasRequired}:null,oldHost:!!(window.ValleyCrownR77StartupLeaseBridge||window.ValleyCrownR69StartupLeaseBridge||window.ValleyCrownR61PresentationBridge||window.ValleyCrownSpacingThreeBridge||window.ValleyCrownRenderBridge||window.ValleyCrownSpacingRenderBridge),nativeCanvas:rect(document.querySelector('#canvas')),overlay:rect(root),threeCanvas:rect(root?.querySelector('canvas.vc-world')),toggle:rect(document.querySelector('#r56-three-toggle')),touches:window.__r65ObservedTouches??[],frozenObserved:window.__r83FrozenObserved??[],hiddenWarmupObserved:window.__r86WarmObserved??[],serviceWorker:!!navigator.serviceWorker?.controller};}"""
def native_hd(q):
 h=(q.get('title') or {}).get('native_hd') or {};k=(q.get('title') or {}).get('native_detailed_keep') or {};rows=k.get('native_2k_structural_slots',[])
 return h.get('schema')=='vc-r70-native-four-hd-bindings/1' and h.get('native_ground_actual_bound') is True and h.get('ground_source_pixels')==[2048,2048] and h.get('ground_source_sha256')==['8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'] and h.get('actual_own_warden_structural_slots')==[] and bool(h.get('old_query_structural_slots_not_rendered')) and k.get('schema')=='vc-r78-native-detailed-keep-bindings/1' and k.get('actual_visible_detail') is True and k.get('original_visible_query_body_retained') is True and k.get('source_asset_sha256')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k.get('source_triangles')==15600 and k.get('old_query_triangles')==8570 and len(k.get('actual_mesh_roles',{}))==6 and k.get('actual_mesh_roles',{}).get('stone_l1')==7232 and len(rows)==1 and rows[0].get('role')=='stone_l1' and rows[0].get('diffuse_pixels')==2048 and rows[0].get('normal_pixels')==rows[0].get('arm_pixels')==1024 and rows[0].get('diffuse_sha256')=='de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041'
def native_env(q):
 e=(q.get('title') or {}).get('native_environment') or {};rows=e.get('actual_current_groves',[])
 return e.get('schema')=='vc-r82-native-environment/1' and e.get('actual_normal_maps_bound') is True and e.get('normal_source_pixels')==[1024,1024] and e.get('normal_source_sha256')==['c8591f9b01112d33c9227d62ec2a9d0cfccdb08bc7e24c204031d9456c14e957','a1225243fbb67d244bf36ab8493c7a961dfbe9f7461f5c3bdd8abf0685d86b12'] and e.get('native_authored_forest_admitted') is False and e.get('actual_active_grove_count')==0 and rows==[] and all(x.get('actual_existing_native_photo_mesh') is True for x in e.get('actual_prior_native_photo_groves',[]))
def native_arch(q):
 a=(q.get('title') or {}).get('native_architecture_hd') or {};rows=a.get('current_onscreen_castle_roles',[])
 return a.get('schema')=='vc-r82-native-architecture-material/1' and len(rows)==3 and sorted(x.get('triangles') for x in rows)==[48,180,6702] and all(x.get('diffuse_pixels')==2048 and x.get('normal_pixels')==x.get('arm_pixels')==1024 for x in rows)
def native_worker(q):
 w=(q.get('title') or {}).get('native_worker_detail') or {};rows=w.get('current_onscreen_worker_rows',[])
 return w.get('schema')=='vc-r83-native-worker-detail/1' and not w.get('error') and 0<len(rows)<=4 and all(x.get('real_source_sha256')=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca' and x.get('old_body_triangles')==5150 and x.get('authored_detail_body_triangles')==16816 and x.get('native_tool_triangles')==264 and x.get('same_native_skin_animation_and_body_transform') is True and x.get('exact_native_anatomy_binds')==17 and x.get('existing_native_total_binds')==20 and x.get('photographed_cloth_source_dimensions')==[2048,2052] and x.get('cloth_normal_dimensions')==[1024,1026] for x in rows)
def native_tactical(q):
 c=(q.get('title') or {}).get('native_tactical_camera') or {};n=(q.get('readback') or {}).get('native') or {};view=n.get('view') or {}
 return c.get('applied') is True and c.get('basis_unchanged') is True and c.get('input_projection_unchanged') is True and isinstance(c.get('new_size'),(int,float)) and c.get('old_size')==31 and 12<=c['new_size']<31 and abs(view.get('orthographic_size',-999)-c['new_size'])<1e-4 and len(c.get('new_castle_body',[]))==4 and len(c.get('old_castle_body',[]))==4 and c['new_castle_body'][2]>c['old_castle_body'][2] and c['new_castle_body'][3]>c['old_castle_body'][3]
def native_hud(q):
 h=(q.get('title') or {}).get('native_hud') or {};rows=h.get('actual_controls',{});safe=h.get('actual_safe_rect',[])
 if h.get('schema')!='vc-r72-native-hud-geometry/1' or h.get('actual_mounted') is not True or h.get('actual_geometry_hold') is not False or h.get('actual_native_command_identity_retained') is not True or len(safe)!=4:return False
 # In browser only actually measured current CSS viewport is admitted;
 # headless logical reference1.0 never qualifies browser geometry.
 scale=h.get('actual_css_scale');vp=h.get('actual_web_css_viewport',[]);canvas=(q.get('nativeCanvas') or {}).get('rect',[])
 if h.get('actual_css_scale_measured') is not True or h.get('actual_layout_scale_source')!='actual_web_canvas_css' or h.get('actual_touch_reference_hold') is not False or not isinstance(scale,(int,float)) or scale<=0 or h.get('actual_layout_scale')!=scale or len(vp)!=2 or len(canvas)!=4 or abs(vp[0]-canvas[2])>2 or abs(vp[1]-canvas[3])>2:return False
 for n in ('header','minimap','pause','menu','home','expand'):
  x=rows.get(n,{});r=x.get('rect',[])
  if x.get('visible') is not True or len(r)!=4 or min(r[2:])<=0 or r[0]<safe[0]-2 or r[1]<safe[1]-2 or r[0]+r[2]>safe[0]+safe[2]+2 or r[1]+r[3]>safe[1]+safe[3]+2:return False
  if n in ('pause','menu','home','expand') and min(r[2:])*scale<43.5:return False
 # The camera proof's tick0 layout had identical Home/menu rectangles.
 # Real browser screenshot qualifies only after actual deferred layout
 # settles distinct hit targets and visible meaningful status.
 status=rows.get('status',{});r=status.get('rect',[])
 if status.get('visible') is not True or len(r)!=4 or r[2]<44 or r[3]<30 or r[0]<safe[0]-2 or r[1]<safe[1]-2 or r[0]+r[2]>safe[0]+safe[2]+2 or r[1]+r[3]>safe[1]+safe[3]+2:return False
 hits=[rows[n]['rect'] for n in ('home','menu','pause','minimap','expand')]
 for i,a in enumerate(hits):
  for b in hits[i+1:]:
   if max(a[0],b[0])<min(a[0]+a[2],b[0]+b[2])-1 and max(a[1],b[1])<min(a[1]+a[3],b[1]+b[3])-1:return False
 return True
def active(q):
 r=q.get('readback') or {};n=r.get('native') or {};l=n.get('presentation_lease') or {};d=r.get('displayed') or {};o=q.get('overlay') or {};c=q.get('threeCanvas') or {}
 return r.get('state')=='overlay-visible' and r.get('actualFrameAdmitted') is True and r.get('nativeFresh') is True and n.get('active') and n.get('schema')==WIRE and (n.get('startup_transition') or {}).get('state')=='native' and not (n.get('startup_transition') or {}).get('native_changed_process') and l.get('state')=='active' and l.get('actual_viewport_disable_3d') is True and l.get('native_changed_3d') is True and d.get('session')==n.get('session') and o.get('opacity')=='1' and o.get('pointerEvents')=='auto' and c.get('width',0)>0 and c.get('height',0)>0
def same(n,identity):
 return n.get('session')==identity[0] and (n.get('presentation_lease') or {}).get('offer',{}).get('model_instance')==identity[1]
def touch(page,point,selector):
 need(page.evaluate("([p,s])=>{const e=document.elementFromPoint(...p);return !!e?.closest(s)}",[point,selector]),'actual touch target occluded '+selector)
 page.touchscreen.tap(*point)
def centered(rect):return [rect[0]+rect[2]/2,rect[1]+rect[3]/2]
def project(view,world):
 x,y,w,h=view['logical_rect'];H=view['orthographic_size'] if view['keep_aspect']==1 else view['orthographic_size']*h/w;W=H*w/h
 delta=[a-b for a,b in zip(world,view['position'])];dot=lambda a:sum(x*y for x,y in zip(delta,a))
 if not view['near']<=-dot(view['basis'][2])<=view['far']:return None
 return [x+w/2+dot(view['basis'][0])*w/W,y+h/2-dot(view['basis'][1])*h/H]
def actor_point(q):
 r=q['readback'];n=r['native'];d=r['displayed'];v=n['view'];rect=q['threeCanvas']['rect'];x,y,w,h=v['logical_rect']
 for a in n['actors']:
  if a.get('seat')!=0 or a.get('has_cargo') or not any(b['id']==a['id'] and math.dist(b['world'],a['world'])<.06 for b in d['actors']):continue
  p=project(v,[a['world'][0],a['world'][1]+.52,a['world'][2]])
  if p is None or not x+28<p[0]<x+w-28 or not y+28<p[1]<y+h-28:continue
  if any(z[0]-12<=p[0]<=z[0]+z[2]+12 and z[1]-12<=p[1]<=z[1]+z[3]+12 for z in n['hud']['world_input_exclusions']):continue
  collision=False
  for kind in ('actors','sites','keeps','stocks','flags'):
   for b in n[kind]:
    if kind=='actors' and b['id']==a['id']:continue
    z=project(v,b['world'])
    if z and math.dist(z,p)<(24 if kind=='actors' else 40):collision=True
  if not collision:return a['id'],[rect[0]+(p[0]-x)*rect[2]/w,rect[1]+(p[1]-y)*rect[3]/h]
 return None
def native_input_ready(q,ident):
 r=q.get('readback') or {};n=r.get('native') or {};s=n.get('startup_transition') or {};l=n.get('presentation_lease') or {};h=n.get('hud') or {};c=q.get('nativeCanvas') or {}
 return bool(r.get('nativeFresh') is True and r.get('actualFrameAdmitted') is True and n.get('active') is True and same(n,ident) and n.get('input_allowed') is True and n.get('paused') is False and s.get('state')=='native' and s.get('actual_native_process_disabled') is False and l.get('state')=='native' and l.get('actual_viewport_disable_3d') is False and h.get('lifecycle_state')=='battle' and not h.get('pending') and not h.get('rally') and h.get('selected')==[] and h.get('facility',-1)==-1 and c.get('connected') is True and c.get('visibility')=='visible' and c.get('display')!='none' and c.get('pointerEvents')!='none' and (q.get('overlay') or {}).get('pointerEvents','none')=='none')
def native_actor_candidate(previous,current,ident):
 if not native_input_ready(previous,ident) or not native_input_ready(current,ident):return None
 a=previous['readback']['native'];b=current['readback']['native'];v=b['view'];rect=current['nativeCanvas']['rect'];x,y,w,h=v['logical_rect']
 if a['sequence']>=b['sequence'] or a['view']!=v or previous['nativeCanvas']['rect']!=rect or min(w,h,*rect[2:])<=0:return None
 # Projection exactly matches native pick aim: model position +0.52m.
 # Long-distance stocks/keeps/flags and site footprint-cell centers exclude
 # ambiguous selection rays; current native GUI blockers excluded twice.
 byid={z['id']:z for z in a['actors']}
 for row in b['actors']:
  old=byid.get(row['id'])
  if not old or row.get('seat')!=0 or row.get('selected') or row.get('has_cargo') or row.get('hp',0)<=0 or row.get('mode')!='idle' or old.get('mode')!='idle' or old.get('cell')!=row.get('cell') or math.dist(old['world'],row['world'])>.035:continue
  p=project(v,[row['world'][0],row['world'][1]+.52,row['world'][2]])
  if p is None or not x+32<p[0]<x+w-32 or not y+32<p[1]<y+h-32:continue
  if any(z[0]-16<=p[0]<=z[0]+z[2]+16 and z[1]-16<=p[1]<=z[1]+z[3]+16 for pkt in (a,b) for z in pkt['hud']['world_input_exclusions']):continue
  blocked=False
  for pkt in (a,b):
   for other in pkt['actors']:
    if other['id']==row['id']:continue
    z=project(v,[other['world'][0],other['world'][1]+.52,other['world'][2]])
    if z and math.dist(z,p)<32:blocked=True
   for kind in ('sites','keeps','stocks','flags'):
    for other in pkt[kind]:
     z=project(v,other['world'])
     # conservative 6m keep/plot margin; native direct radius max8px.
     if z and math.dist(z,p)<(6.0 if kind in ('keeps','sites') else 3.0)*h/v['orthographic_size']:blocked=True
  if not blocked:
   return {'actor':row,'logical_point':p,'css_point':[rect[0]+(p[0]-x)*rect[2]/w,rect[1]+(p[1]-y)*rect[3]/h],'previous_sequence':a['sequence'],'current_sequence':b['sequence'],'camera':v,'canvas':rect,'native_input_exclusions':b['hud']['world_input_exclusions']}
 return None
def observe_native_direct_selection(page,initial,ident,snap,touch):
 result={'pass':False,'attempted':False,'scope':'actual native direct trusted touch; no bridge command; ground move not attempted because existing readback does not expose exact current terrain mask','reason':'no safe isolated stationary native actor'}
 previous=initial
 try:
  # Only one actual tap, after bounded observation of two actual publications.
  for _ in range(4):
   page.wait_for_timeout(200);q=snap(page)
   aim=native_actor_candidate(previous,q,ident)
   if aim is None:
    if previous['readback']['native']['sequence']!=q['readback']['native']['sequence']:previous=q
    continue
   if not page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",aim['css_point']):return {**result,'reason':'native canvas target occluded'}
   result.update({'attempted':True,'aim':aim,'reason':'awaiting native direct selection readback'})
   floor=len(q['touches']);touch(page,aim['css_point'],'#canvas')
   for _ in range(10):
    page.wait_for_timeout(250);post=snap(page);n=post['readback']['native'];records=post['touches'][floor:floor+2]
    result['actual_post']={'session':n.get('session'),'model':(n.get('presentation_lease') or {}).get('offer',{}).get('model_instance'),'sequence':n.get('sequence'),'tick':n.get('tick'),'hud_selected':(n.get('hud') or {}).get('selected'),'hud_facility':(n.get('hud') or {}).get('facility'),'hud_status':(n.get('hud') or {}).get('status'),'actual_actor':next((z for z in n.get('actors',[]) if z.get('id')==aim['actor']['id']),None)};result['trusted_touches']=records
    expected=aim['actor']['id'];actual=result['actual_post']
    trusted=len(records)==2 and [z['type'] for z in records]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and not z['three'] for z in records)
    if trusted and same(n,ident) and post['readback'].get('nativeFresh') is True and n['sequence']>aim['current_sequence'] and n['input_allowed'] is True and actual['hud_selected']==[expected] and actual['hud_facility']==-1 and (actual['actual_actor'] or {}).get('selected') is True:
     result.update({'pass':True,'reason':'actual current native selection confirmed'});return result
   result['reason']='one actual trusted tap; exact current native selected actor not confirmed';return result
  return result
 except Exception as e:
  result['reason']='bounded native direct selection HOLD: '+str(e);return result

def forest_ab_capture_witness(q):
 # Actual existing readback only; projected coordinates derived from exact
 # native camera for the identical current stock identity/mask comparison.
 r=q.get('readback') or {};n=r.get('native') or {};v=n.get('view') or {};title=q.get('title') or {};a=n.get('stock_art_current') or {};stock_rows=a.get('rows',[])
 projected=[]
 for row in stock_rows:
  try:xy=project(v,row['world'])
  except (KeyError,TypeError,ValueError):xy=None
  projected.append({'id':row.get('id'),'kind':row.get('kind'),'cell':row.get('cell'),'current_world_projection_logical':xy})
 return {'native_session':n.get('session'),'native_model_instance':(n.get('presentation_lease') or {}).get('offer',{}).get('model_instance'),'sequence':n.get('sequence'),'tick':n.get('tick'),'view':v,'stocks':n.get('stocks',[]),'stock_art_current':a,'current_stock_center_projections':projected,'native_canvas':q.get('nativeCanvas'),'native_environment':title.get('native_environment'),'native_tactical_camera':title.get('native_tactical_camera'),'actual_readback_only':True}
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('result',type=Path);p.add_argument('--stage-sha256',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--preview-timeout',type=int,default=180,choices=range(30,241));a=p.parse_args()
 a.result.mkdir(exist_ok=False);stage=a.stage.resolve();r,files,m=exact_stage(stage,a.stage_sha256)
 result={'schema':'vc-r86-actual-native-product-browser-proof/1','stage_sha256':STAGE,'pack_sha256':PACK,'actual_browser_run':True,'phone_performance_verified':False,'public':False,'deployment':False,'native_pass':False,'native_hd_pass':False,'native_hud_pass':False,'native_env_pass':False,'native_arch_opening_pass':False,'native_worker_detail_pass':False,'native_tactical_pass':False,'lease_pass':False,'renewal_pass':False,'trusted_input_pass':False,'restoration_pass':False,'pass':False,'screenshots':[],'requests':[],'responses':[],'page_errors':[],'failure':None}
 def persist():(a.result/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 server=ThreadingHTTPServer(('127.0.0.1',0),handler(stage,files));threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port);t=time.monotonic()
 def snap(page):return page.evaluate(READ)
 def capture(page,name,before,qualifier):
  # Never create or replace screenshots with fabricated art. Preserve actual
  # capture only, and label unqualified if state changed while acquiring it.
  q=before;need(qualifier(q),'screenshot precondition')
  dst=a.result/(name+'.png');page.screenshot(path=str(dst),timeout=12000)
  data=dst.read_bytes();need(data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==VIEW,'actual screenshot dimensions')
  post=snap(page);result['screenshots'].append({'path':dst.name,'sha256':sha(dst),'bytes':len(data),'actual_browser_pixels':True,'qualified':bool(qualifier(post)),'before_state':q['readback']['state'],'after_state':post['readback']['state']})
  if name=='actual-native-product-before':
   pre=forest_ab_capture_witness(q);after=forest_ab_capture_witness(post)
   result['forest_ab_A']={'screenshot_path':dst.name,'screenshot_sha256':sha(dst),'actual_before':pre,'actual_after':after,'same_session_model':(pre['native_session'],pre['native_model_instance'])==(after['native_session'],after['native_model_instance']),'same_actual_camera_and_native_canvas':pre['view']==after['view'] and pre['native_canvas']==after['native_canvas'],'actual_current_stock_art_before_after_equal':pre['stock_art_current']==after['stock_art_current'],'scope':'actual native screenshot and readback; forest comparison requires independently matched B camera and current stock identity, no synthetic pixels'}
  persist();return post
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r83-private-') as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':VIEW[0],'height':VIEW[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]))
   page.on('request',lambda e:result['requests'].append({'url':e.url,'method':e.method}))
   page.on('response',lambda e:result['responses'].append({'url':e.url,'status':e.status,'bytes':e.header_value('content-length')}))
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+ENTRY,wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR83PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&n.buttons?.length===1&&!n.transition}",timeout=100000,polling=400)
   q=snap(page);n=q['title'];b=n['buttons'][0];cv=q['nativeCanvas']['rect'];vw,vh=n['viewport'];x,y,w,h=b['rect']
   need(q['host']=={'protocol':WIRE,'presentationLease':'vc-r61-native-3d-lease/1','startupTransition':'vc-r83-pulse-ack-frozen-visible-scene/1','nativeCanvasRequired':True} and not q['oldHost'] and not q['serviceWorker'] and b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'],'actual new native title')
   q=capture(page,'actual-r76-native-title',q,lambda q:q['title']['title'] is True and not q['title']['transition'] and q['title']['buttons'][0]['name']=='NewSpacingFour')
   title_floor=len(q['touches']);touch(page,[cv[0]+(x+w/2)*cv[2]/vw,cv[1]+(y+h/2)*cv[3]/vh],'#canvas')
   page.wait_for_function("()=>{const r=window.ValleyCrownR83PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.actualFrameAdmitted&&r.nativeFresh&&r.native?.active&&n?.active&&n.seats===4&&n.model_bound&&n.tick>=1&&!n.transition}",timeout=100000,polling=400)
   q=snap(page);start_touches=q['touches'][title_floor:title_floor+2];need(len(start_touches)==2 and [z['type'] for z in start_touches]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in start_touches),'actual trusted native start touch');result['trusted_start']=start_touches;n=q['readback']['native'];lease=n['presentation_lease'];ident=(n['session'],lease['offer']['model_instance'])
   need(lease['state']=='native' and lease['actual_viewport_disable_3d'] is False and n['startup_transition']['state']=='native' and not n['startup_transition']['actual_native_process_disabled'],'actual native viewport before optional 3D')
   result['native_pass']=True;result['native_identity']=ident;result['native_opening_tick']=n['tick']
   # Bounded observation of actual current native material/HUD binding,
   # not additional gameplay or a renderer retry.
   for _ in range(20):
    if native_hd(q) and native_hud(q) and native_env(q) and native_arch(q) and native_worker(q) and native_tactical(q):break
    page.wait_for_timeout(500);q=snap(page)
   # One real pre-lease native battle capture.
   q=capture(page,'actual-native-product-before',q,lambda q:same(q['readback']['native'],ident) and q['readback']['native']['presentation_lease']['state']=='native' and not q['readback']['native']['presentation_lease']['actual_viewport_disable_3d'])
   result['native_hd_pass']=native_hd(q);result['native_hud_pass']=native_hud(q);result['native_env_pass']=native_env(q);result['native_arch_opening_pass']=native_arch(q);result['native_worker_detail_pass']=native_worker(q);result['native_tactical_pass']=native_tactical(q);result['actual_native_worker_detail']=(q['title'] or {}).get('native_worker_detail');result['actual_native_tactical_camera']=(q['title'] or {}).get('native_tactical_camera');result['actual_native_environment']=(q['title'] or {}).get('native_environment');result['actual_native_architecture']=(q['title'] or {}).get('native_architecture_hd');result['actual_native_hd']=(q['title'] or {}).get('native_hd');result['actual_native_detailed_keep']=(q['title'] or {}).get('native_detailed_keep');result['actual_native_hud']=(q['title'] or {}).get('native_hud');result['screenshots'][-1]['native_hd_binding_verified']=result['native_hd_pass'];result['screenshots'][-1]['native_hud_geometry_verified']=result['native_hud_pass'];result['screenshots'][-1]['native_environment_binding_verified']=result['native_env_pass'];result['screenshots'][-1]['native_architecture_opening_binding_verified']=result['native_arch_opening_pass'];result['screenshots'][-1]['native_worker_detail_binding_verified']=result['native_worker_detail_pass'];result['screenshots'][-1]['native_tactical_camera_verified']=result['native_tactical_pass'];persist()
   need(result['native_hd_pass'] and result['native_hud_pass'] and result['native_env_pass'],'actual native product binding/HUD geometry HOLD (real native screenshot retained)')
   result['actual_native_direct_selection']=observe_native_direct_selection(page,q,ident,snap,touch);persist();q=snap(page)
   preview_floor=len(q['touches']);touch(page,centered(q['toggle']['rect']),'#r56-three-toggle')
   deadline=time.monotonic()+a.preview_timeout;frozen_samples=[]
   while time.monotonic()<deadline:
    q=snap(page);rd=q.get('readback') or {};events=rd.get('events') or [];n=rd.get('native') or {};st=n.get('startup_transition') or {}
    if st.get('state')=='preparing' and rd.get('nativeFresh') is True:
     frozen_samples.append({'sequence':n['sequence'],'tick':n['tick'],'state':st,'nativeCanvas':q['nativeCanvas']})
    starts=[e for e in events if e['kind']=='actual-r83-native-lease-first-frame']
    renewals=[e for e in events if e['kind']=='actual-r65-native-lease-renewed']
    if active(q) and starts and any(e['tick']>starts[0]['tick'] for e in renewals):break
    if rd.get('state') in ('native-three-hold','native-return','native-boot-hold'):
     result['actual_startup_gate_replies']=[z for z in rd.get('replies',[]) if z.get('startup_eligibility') is not None];result['actual_gpu_diagnostics']=[z for z in events if z.get('kind')=='r86-actual-gpu-diagnostic'];result['actual_hidden_warmup_events']=[z for z in events if z.get('stage')=='r86_hidden_native_live_warmup'];result['actual_hidden_warmup_dom_samples']=q.get('hiddenWarmupObserved',[]);result['actual_native_state_at_hold']=rd.get('native');persist();raise ValueError('actual renderer HOLD: '+str(rd.get('reason')))
    page.wait_for_timeout(350)
   else:
    result['actual_startup_gate_replies']=[z for z in rd.get('replies',[]) if z.get('startup_eligibility') is not None]
    result['actual_gpu_diagnostics']=[z for z in events if z.get('kind')=='r86-actual-gpu-diagnostic']
    result['actual_hidden_warmup_events']=[z for z in events if z.get('stage')=='r86_hidden_native_live_warmup']
    result['actual_native_state_at_hold']=rd.get('native');result['actual_renderer_state_at_timeout']=rd.get('state');persist()
    raise ValueError('bounded actual hidden warmup/frozen-frame/commit/resumed-native-renewal timeout')
   rd=q['readback'];events=rd['events'];first=next(e for e in events if e['kind']=='actual-r83-native-lease-first-frame');freeze=first['actualFrozenScene'];ack=first['actualNativeAck'];resume=first['actualNativeResume'];renew=next(e for e in events if e['kind']=='actual-r65-native-lease-renewed' and e['tick']>first['tick'])
   need(same(rd['native'],ident) and freeze['state']=='preparing' and freeze['actual_native_process_disabled'] and freeze['native_changed_process'] and freeze['native_3d_enabled'] and freeze['actual_watchdog_always_mode'] and freeze['actual_watchdog_outside_frozen_subtree'] and freeze['frozen_sequence']==first['sequence'] and freeze['frozen_tick']==first['tick'] and freeze['frozen_model_instance']==ident[1] and re.fullmatch('[0-9a-f]{64}',freeze['digest']) and all(first['actualGpuProof'][k] is True for k in ('gpu_completion_observed','context_confirmed','frame_submitted')) and first['actualGpuProof']['backend']=='webgl2' and first['actualGpuProof']['source_sequence']==freeze['frozen_sequence'] and ack['state']=='active' and ack['actual_viewport_disable_3d'] and ack['ack_frame_sequence']==freeze['frozen_sequence'] and resume['state']=='native' and not resume['actual_native_process_disabled'] and not resume['native_changed_process'] and renew['actualGpuProof']['gpu_completion_observed'] and renew['sequence']>first['sequence'] and renew['tick']>first['tick'] and first['session']==renew['session']==ident[0],'actual frozen source GPU, atomic native resume and advancing current renewal')
   preview_touches=q['touches'][preview_floor:preview_floor+2];need(len(preview_touches)==2 and [z['type'] for z in preview_touches]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='r56-three-toggle' for z in preview_touches),'actual trusted explicit preview control');result['trusted_preview']=preview_touches
   frozen_samples+=q.get('frozenObserved',[]);need(any(z['sequence']>freeze['frozen_sequence'] and z['state']['actual_watchdog_pulses']>freeze['actual_watchdog_pulses'] and z['nativeCanvas']['connected'] and z['nativeCanvas']['visibility']=='visible' and z['nativeCanvas']['display']!='none' for z in frozen_samples),'actual fresh distinct frozen heartbeat and watchdog pulse not independently observed')
   need(all(z['state']['digest']==freeze['digest'] and z['tick']==freeze['frozen_tick'] and z['state']['nonce']==freeze['nonce'] for z in frozen_samples),'observed frozen native snapshot digest changed')
   gates=[z for z in rd.get('replies',[]) if z.get('startup_eligibility') is not None];result['actual_startup_gate_replies']=gates;result['actual_gpu_diagnostics']=[z for z in events if z.get('kind')=='r86-actual-gpu-diagnostic'];result['actual_hidden_warmup_events']=[z for z in events if z.get('stage')=='r86_hidden_native_live_warmup'];result['actual_hidden_warmup_dom_samples']=q.get('hiddenWarmupObserved',[]);need(any(z.get('phase')=='settled' and z.get('neverDisplayOrCommitWarmup') is True and z.get('nativeLease') is False and z.get('actualWarmupGPU',{}).get('notVisibleFrameProof') is True and z.get('actualWarmupGPU',{}).get('actualGpuCompletionObserved') is True for z in result['actual_hidden_warmup_events']),'actual hidden nonbranded warmup fence not observed');need(any(z.get('accepted') and z['startup_eligibility'].get('watchdog_post_intent_native_process_pulse') is True and all(x is True for x in z['startup_eligibility'].values()) and z.get('startup_watchdog_ack',{}).get('actual_process_callback') is True and z['startup_watchdog_ack']['accepted_pulse']>z['startup_watchdog_ack']['request_pulse'] and z['startup_watchdog_ack']['accepted_pulse']==freeze['actual_watchdog_pulses'] for z in gates),'actual later native watchdog process pulse intent ACK absent');result['lease_pass']=True;result['renewal_pass']=True;result['freeze']=freeze;result['observed_fresh_frozen_samples']=frozen_samples;result['activate']=first;result['renew']=renew;persist()
   q=capture(page,'actual-three-leased',q,lambda q:active(q) and same(q['readback']['native'],ident))
   need(active(q),'lease no longer active after actual screenshot')
   aim=actor_point(q)
   if aim:
    prior=max([0]+[z.get('request_id',0) for z in q['readback']['replies']]);floor=len(q['touches']);touch(page,aim[1],ROOT+' canvas.vc-world')
    deadline=time.monotonic()+5
    while time.monotonic()<deadline:
     q=snap(page);r0=q['readback'];new=[z for z in r0['replies'] if z.get('request_id',0)>prior and z.get('accepted') and z.get('reason')=='routed_native_input' and aim[0] in (z.get('selected') or [])]
     touches=q['touches'][floor:];genuine=len(touches)>=2 and all(z['trusted'] and z['pointerType']=='touch' and z['three'] for z in touches[:2])
     if new and genuine and same(r0['native'],ident):result['trusted_input_pass']=True;result['actual_selection']={'aim':aim,'reply':new[-1],'touches':touches[:2]};break
     if not active(q):break
     page.wait_for_timeout(150)
   else:result['selection_hold']='no safe stable isolated visible actor; no guessed tap'
   # Real user pause command is also trusted native input, and the native
   # watchdog must restore its 3D property without replacing the model.
   q=snap(page);need(active(q),'lease inactive before actual restoration command')
   loc=page.locator(ROOT+' [data-actual-lifecycle-action="pause"]');need(loc.count()==1 and loc.is_visible() and loc.is_enabled(),'actual native pause button unavailable')
   b=loc.bounding_box();floor=len(q['touches']);prior=max([0]+[z.get('request_id',0) for z in q['readback']['replies']]);touch(page,[b['x']+b['width']/2,b['y']+b['height']/2],ROOT+' [data-actual-lifecycle-action="pause"]')
   deadline=time.monotonic()+8
   while time.monotonic()<deadline:
    q=snap(page);r0=q['readback'];n=r0['native'];l=n.get('presentation_lease') or {}
    if same(n,ident) and n['paused'] and l.get('state')=='native' and l.get('actual_viewport_disable_3d') is False and not l.get('native_changed_3d') and q.get('overlay') is None:
     touches=q['touches'][floor:];need(len(touches)>=2 and all(z['trusted'] and z['pointerType']=='touch' and z['life']=='pause' for z in touches[:2]),'actual trusted pause touch unconfirmed')
     replies=[z for z in r0['replies'] if z.get('request_id',0)>prior and z.get('accepted') is True and z.get('reason')=='routed_native_input'];need(replies,'actual native pause command acceptance missing');result['restoration_pass']=True;result['trusted_input_pass']=True;result['actual_pause_restore']={'native':n,'accepted_native_replies':replies,'touches':touches[:2],'fallback':[e for e in r0['events'] if e['kind']=='r65-native-fallback']};break
    page.wait_for_timeout(150)
   need(result['restoration_pass'],'actual native viewport restoration after pause not observed')
   capture(page,'actual-native-restored',q,lambda q:same(q['readback']['native'],ident) and q['readback']['native']['presentation_lease']['state']=='native' and not q['readback']['native']['presentation_lease']['actual_viewport_disable_3d'])
   ctx.close()
 except Exception as e:result['failure']=repr(e)
 finally:
  server.shutdown()
  pack_requests=[z for z in result['requests'] if '.pck' in z['url']];result['exact_pack_transfer']=pack_requests==[{'url':origin+'/'+m['pack']['path'],'method':'GET'}] and any(z['url']==origin+'/'+m['pack']['path'] and z['status']==200 and z['bytes']==str(m['pack']['bytes']) for z in result['responses'])
  result['pass']=all(result[k] for k in ('native_pass','native_hd_pass','native_hud_pass','native_env_pass','lease_pass','renewal_pass','trusted_input_pass','restoration_pass','exact_pack_transfer')) and not result['failure'] and not result['page_errors'];result['elapsed_seconds']=round(time.monotonic()-t,2);persist()
 print(json.dumps({k:v for k,v in result.items() if k in ('pass','native_pass','native_hd_pass','native_hud_pass','native_env_pass','native_arch_opening_pass','native_worker_detail_pass','native_tactical_pass','lease_pass','renewal_pass','trusted_input_pass','restoration_pass','exact_pack_transfer','screenshots','failure','elapsed_seconds')},indent=2));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
