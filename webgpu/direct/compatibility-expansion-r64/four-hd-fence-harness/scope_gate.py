"""R56 exact stage and actual-frame/interaction evidence. Read-only pure gates."""
import hashlib,json,math,base64,re
from pathlib import Path
from urllib.parse import urlsplit
ROUTE='frontier-four-r64-HD-fence-handoff-private.html'
STAGE='stage-receipt.json'
MANIFEST='r56-four-manifest.json'
BOOT='runtime/boot-verified-r56-four.mjs'
NATIVE_READ='vc-r51-spacing-four-readback/1'
READ='vc-r56-private-browser-readback/1'
WIRE='vc-r53-spacing-three-render/1'
PROFILE='vc-r51-spacing-four/1'
MODEL='vc-r50-timber-reserved-contacts/1'
GEOMETRY='v15_civic_crossroads_4p_geometry_v1'
NATIVE_MODEL='v17_civic_crossroads_timber_model_4p_v1'
MODE='fresh_only_codec_unqualified'
PACK='aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41'
ADMISSION='d9206d8513ab794d146a710cf7a274cea893d864afb6c7c8aed533d017eda106'
PROOF='dd061034f891ea5ab8220a6593234d644025feec0fdd4342fb2d03655e677a3a'
STEM='frontier-spacing-three-r55'
VIEW=[1168,540]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def num(x):return type(x) in (int,float) and math.isfinite(x)
def integer(x):return num(x) and float(x).is_integer()
def vec(x,n):return isinstance(x,list) and len(x)==n and all(num(i) for i in x)
def close(a,b,t=1e-5):
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(close(x,y,t) for x,y in zip(a,b))
 return num(a) and num(b) and abs(a-b)<=t
def cell(c):return vec(c,2) and all(integer(i) for i in c) and max(abs(i) for i in c)<128
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def rowcheck(root,n,r):
 p=root/n
 need(n and not n.startswith('/') and all(x not in ('','.','..') for x in n.split('/')) and not p.is_symlink() and p.is_file() and isinstance(r,dict) and p.stat().st_size==r.get('bytes') and sha(p)==r.get('sha256'),'exact staged file '+n)
STAGE_SHA='80f7810033f3c0e3df34fa0b2a5511fa6bc528311fdfd9b9fa90f1b33782dada'
MANIFEST_SHA='2faadf172e931f8cfc098bbe44af4bbf4f9c664173a885cdf020b0c5aad6e6c5'
SOURCE_SHA='6d47f9a32296324ca9ce38a51636ee31f94b4c0d03f21df703a1f4370cc8187b'
def manifest_url(raw,rows):
 if not isinstance(raw,str) or not raw.startswith('/') or any(ord(ch)<33 or ord(ch)>126 for ch in raw):return None
 try:u=urlsplit(raw)
 except ValueError:return None
 if u.scheme or u.netloc or u.fragment or u.path.startswith('//') or '%' in u.path or chr(92) in u.path:return None
 k=u.path[1:]
 if k not in rows or any(part in ('','.','..') for part in k.split('/')):return None
 h=rows[k].get('sha256','')
 if not re.fullmatch('[a-f0-9]{64}',h):return None
 if raw not in ('/'+k,'/'+k+'?vc_asset_sha256='+h):return None
 return k
def exact_stage(root,pin):
 root=Path(root).resolve();r=json.loads((root/STAGE).read_text());need(pin==STAGE_SHA and sha(root/STAGE)==pin,'stage receipt SHA')
 need(r.get('schema')=='vc-r64-private-four-hd-fence-stage/1' and r.get('private') is True and r.get('public') is False and r.get('browser') is False and r.get('native_canvas_required') is True and r.get('native_draw_lease') is False and r.get('original_held_export_preserved') is True and r.get('actual_native_post_export_qualification') is True and r.get('new_export') is False and r.get('route')==ROUTE and r.get('render_source_sha256')==SOURCE_SHA and r.get('manifest_sha256')==MANIFEST_SHA,'exact actual stage receipt')
 need(sha(root/MANIFEST)==MANIFEST_SHA,'manifest exact SHA')
 m=json.loads((root/MANIFEST).read_text())
 need(m.get('schema')=='vc-r64-private-four-hd-fence-stage-manifest/1' and m.get('private') is True and m.get('public') is False and m.get('profile')==PROFILE and m.get('wire')==WIRE and m.get('model')==MODEL and m.get('geometry')==GEOMETRY and m.get('nativeCanvasRequired') is True and m.get('nativeDrawLease') is False and m.get('saveMode')==MODE and m.get('originalExportGateHeld') is True and m.get('noNewExport') is True and m.get('admissionReceiptSha256')==ADMISSION and m.get('actualPostExportNativeProofSha256')==PROOF,'exact admitted manifest')
 need(m.get('pack',{}).get('sha256')==PACK and m['pack'].get('bytes')==58338500 and m['pack'].get('path')==STEM+'-'+PACK+'.pck','new exact held-but-admitted PCK')
 need(m.get('engineJS',{}).get('path')==STEM+'.js' and m.get('wasm',{}).get('path')==STEM+'.wasm','exact engine identity')
 # Receipt inventory schema frozen explicitly once actual stage arrives.
 files=inventory(r);need(isinstance(files,dict) and len(files)==1050,'full stage closure')
 need(set(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file())==set(files)|{STAGE},'unexpected stage closure')
 for n,row in files.items():rowcheck(root,n,row)
 # Preserve exact R56 failure and explicitly admit only the repaired integrator source.
 correction=r.get('r57_integrator_pin_correction',{})
 prior='5d657965e33d9f0f6bd8c2d0944a9a2eae4ad254872619f04484de615da2e4ba'
 corrected='57d1cb173e5e9cc0581eaff13d6467bb2c8e8670e9c2fbceced09c6e2941274c'
 old='363c30d70728b7418452f904bb829b8624b799bfd4a88449186f3fd0240c0b61'
 bpin='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'
 need(correction.get('prior_stage_receipt_sha256')==prior and m.get('priorStageReceiptSha256')==prior and correction.get('failed_browser_receipt_sha256')=='62fc19fa45f2350d9202e6a9211d16fbc13c637d8dead0d593c035b7fe662594','exact R56 hold preserved')
 need(correction.get('path')=='runtime/r53-spacing-integrate.mjs' and correction.get('new_sha256')==corrected and correction.get('old_sha256')==old and len(correction.get('old_barracks_pin',''))==63 and correction.get('correct_barracks_pin')==bpin,'distinct repaired integration')
 need(files[correction['path']]['sha256']==corrected and files['assets/barracks/barracks-source.json']['sha256']==bpin and len(bpin)==64,'actual corrected file closure')
 source=(root/correction['path']).read_text()
 need("sha256:'"+bpin+"'" in source and "sha256:'"+correction['old_barracks_pin']+"'" not in source,'actual source uses corrected pin')
 need(all(re.fullmatch('[0-9a-f]{64}',a['sha256']) and files[a['path']]['sha256']==a['sha256'] and files[a['path']]['bytes']==a['bytes'] for a in correction.get('asset_pins',{}).values()) and len(correction['asset_pins'])==7,'all seven corrected source fences verified')
 need(sha(root/'r56-render-source-closure.json')==SOURCE_SHA and json.loads((root/'r56-render-source-closure.json').read_text())['r57_pin_correction']==correction,'actual corrected source closure')
 audit_sha='005435a3f59c716d8d8dfaa1cd5441a16ac5e05b5368618a47385c67241b70af'
 prior_r57='4e3d209cd1188b0b1c1cd7093ba7f26a46d24f3811916df91ad4e5676d09ce57'
 need(r.get('r58_asset_url_closure_sha256')==audit_sha and r.get('r58_old_stage_receipt_sha256')==prior_r57 and m.get('r58AssetURLClosureSha256')==audit_sha and m.get('r58PriorStageReceiptSha256')==prior_r57 and sha(root/'r58-asset-url-closure.json')==audit_sha,'R58 exact new URL closure and previous stage')
 audit=json.loads((root/'r58-asset-url-closure.json').read_text())
 need(audit.get('old_stage_receipt_sha256')==prior_r57 and len(audit['actual_404s'])==7,'exact prior failures')
 need(all(files[row['path']]==row['row'] and manifest_url(row['actual_old_404'],files)==row['path'] for row in audit['actual_404s']),'all seven actual prior URLs allowed with exact staged source')
 r59sha='a9d883bff13c1e21c74f1233ffa5d8eedadf89bf15423876ada961f9f75b3a2c';r59prior='b545d24da9e81c509b41bd32e549ae16c03c7051d30cc87e15e3b5faf35308f8'
 r60sha='11b370e084d6175322dc838a973e2e9f89254186fd4d62b5c5100faed14e65ce';r60prior='1db9d9f96b532dbafcab7dd6ebcdc57b786396c7a268ed7c3f707c09812d1d25'
 need(r.get('r59_hd_asset_url_closure_sha256')==r59sha and r.get('r59_old_stage_receipt_sha256')==r59prior and m.get('r59HDAssetURLClosureSha256')==r59sha and sha(root/'r59-hd-asset-url-closure.json')==r59sha,'exact prior HD stage')
 need(r.get('r60_progressive_source_receipt_sha256')==r60sha and r.get('r60_old_stage_receipt_sha256')==r60prior and m.get('r60ProgressiveSourceReceiptSha256')==r60sha and sha(root/'r60-hd-progressive-source-receipt.json')==r60sha,'distinct R60 progressive source')
 hd=json.loads((root/'r59-hd-asset-url-closure.json').read_text())['modes']['full-2k']['rows']
 need(set(hd)==set(m['hdModes']['full-2k']['rows']) and len(hd)==7 and sum(x['bytes'] for x in hd.values())==27968322,'full original 2K HD rows')
 need(all(files[n]['sha256']==row['sha256']==row['officialSha256'] and files[n]['bytes']==row['bytes'] and row['derived'] is False and row['width']==row['height']==2048 for n,row in hd.items()),'exact original 2K bytes')
 prog=json.loads((root/'r60-hd-progressive-source-receipt.json').read_text())
 r61sha='7f74ad7be0826144e1ad6084acc554a4c2f8183ab872116e12dc1669d6d9ac1c';r61prior='0b94ea6abac3d1359447097d1b08c3fd70a79feb123b924e3df668f84ad935a0'
 need(r.get('r61_handoff_source_receipt_sha256')==r61sha and r.get('r61_old_stage_receipt_sha256')==r61prior and m.get('r61HandoffSourceReceiptSha256')==r61sha and sha(root/'r61-hd-handoff-source-receipt.json')==r61sha,'distinct R61 handoff')
 hand=json.loads((root/'r61-hd-handoff-source-receipt.json').read_text())
 integ='runtime/r58-four-hd-integrate.mjs';scene='runtime/r58-four-hd-scene.mjs'
 need(set(prog['overrides'])=={integ,scene} and files[scene]==prog['overrides'][scene]['new'] and set(hand['overrides'])=={integ} and hand['overrides'][integ]['old']==prog['overrides'][integ]['new'],'exact progressive and fresh handoff replacement')
 need(hand.get('base_stage_receipt_sha256')==r61prior and hand.get('known_base_blocker','').startswith('R60 native and actual full HD source initialization passed first sync'),'R60 hold retained')

 global HD_ROWS
 HD_ROWS=hd
 r64sha='48f270cfc104ffe1bd668bf1f1486ca1a3c2a4fecf3a046ae57229378a88f7b8';r64prior='259af0820d147c875a815a17dd4136e3cc87f382ef74cb7e55cada0e093fe861'
 need(r.get('r64_fence_source_receipt_sha256')==r64sha and r.get('r64_old_stage_receipt_sha256')==r64prior and m.get('r64FenceSourceReceiptSha256')==r64sha and sha(root/'r64-hd-fence-source-receipt.json')==r64sha,'distinct R64 fence repair')
 fence=json.loads((root/'r64-hd-fence-source-receipt.json').read_text())
 need(fence.get('base_stage_receipt_sha256')==r64prior and fence.get('inherited_handoff_source_receipt_sha256')==r61sha and 'HOLD in-flight GPU frame gate' in fence.get('known_base_blocker','') and set(fence['overrides'])=={integ} and fence['overrides'][integ]['old']==hand['overrides'][integ]['new'] and fence['overrides'][integ]['old']['sha256']=='3c2899319408af04b8fe05fe13f29bd912f32456753b6278efc37b7e3c0f062c' and files[integ]==fence['overrides'][integ]['new'] and files[integ]['sha256']=='51d8edfd3f9dd40907131f78143df112fa02a27b4ef107717963e031d791093b','exact old failure and new fence source')
 need(files.get(MANIFEST,{}).get('sha256')==sha(root/MANIFEST),'manifest receipt pin')
 need(files.get(m['pack']['path'],{}).get('sha256')==PACK and files.get(m['wasm']['path'],{}).get('sha256')==m['wasm']['sha256'] and files.get(m['engineJS']['path'],{}).get('sha256')==m['engineJS']['sha256'],'pack and engine pinned')
 need(ROUTE in files and BOOT in files and m.get('finalRendererFiles') and all(files.get(n)==r or (files.get(n,{}).get('sha256')==r.get('sha256') and files.get(n,{}).get('bytes')==r.get('bytes')) for n,r in m['finalRendererFiles'].items()),'exact renderer sources')
 return {'receipt_sha256':pin,'manifest_sha256':sha(root/MANIFEST),'manifest':m,'files':files,'stage_receipt':r}
def inventory(r):
 return r.get('verified_at_stage')
def view_ok(v):
 return isinstance(v,dict) and vec(v.get('logical_rect'),4) and min(v['logical_rect'][2:])>0 and vec(v.get('position'),3) and isinstance(v.get('basis'),list) and len(v['basis'])==3 and all(vec(b,3) for b in v['basis']) and v.get('keep_aspect') in [0,1] and num(v.get('orthographic_size')) and v['orthographic_size']>0 and num(v.get('near')) and num(v.get('far')) and v['near']<v['far']
def camera_key(p):
 v=p['view'];return [v[k] for k in ('logical_rect','position','basis','orthographic_size','keep_aspect','near','far')]
def packet_ok(p):
 if not isinstance(p,dict) or p.get('schema')!=WIRE or p.get('active') is not True or p.get('lineage')!=51 or not all(integer(p.get(k)) for k in ('session','sequence','tick')) or min(p['session'],p['sequence'])<=0 or p['tick']<0 or not view_ok(p.get('view')):return False
 a=p.get('spacing_authority',{});r=p.get('r53_render_authority',{});h=p.get('hud',{})
 if a.get('profile')!=PROFILE or a.get('geometry')!=GEOMETRY or a.get('model')!=MODEL or a.get('native_model_identity')!=NATIVE_MODEL or a.get('count')!=4 or a.get('coordinate_space')!='square_xy' or a.get('native_direct_scene') is not True or a.get('native_canvas_required') is not True or a.get('host_native_draw_lease') is not False or a.get('save_mode')!=MODE:return False
 if r.get('schema')!='vc-r53-current-spacing-art/1' or r.get('base_scope')!=PROFILE or r.get('model')!=MODEL or r.get('geometry')!=GEOMETRY or r.get('native_canvas_required') is not True or r.get('native_draw_lease') is not False or r.get('native_simulation_mutation') is not False or r.get('actual_terrain_eligible') is not True or r.get('public') is not False:return False
 if any(k in p for k in ('native_draw_budget','native_viewport_recovery','traffic_states','own_logistics_current')):return False
 for name in ('actors','sites','keeps','stocks','flags'):
  if not isinstance(p.get(name),list):return False
  ids=set()
  for q in p[name]:
   if not isinstance(q,dict) or not integer(q.get('id')) or q['id'] in ids or not cell(q.get('cell')) or not vec(q.get('world'),3) or any(k in q for k in ('goal','path','traffic_states')):return False
   ids.add(q['id'])
   if name=='actors' and (not integer(q.get('seat')) or q['seat'] not in (0,1,2,3) or not close(q.get('cell_world'),[q['cell'][0]*.85,0,q['cell'][1]*.85],1e-4)):return False
   if name=='sites' and (not isinstance(q.get('footprint'),list) or not q['footprint'] or not all(cell(i) for i in q['footprint'])):return False
 if not isinstance(h.get('selected'),list) or not all(any(x['id']==i and x['seat']==0 and x.get('selected') is True for x in p['actors']) for i in h['selected']) or not isinstance(h.get('world_input_exclusions'),list) or not all(vec(i,4) for i in h['world_input_exclusions']):return False
 if any(q.get('action') in ('request_save','confirm_save','cancel_save','resume_external_renderer') for q in h.get('lifecycle_commands',[])):return False
 return True
def canvas_ok(c):
 return isinstance(c,dict) and c.get('connected') is True and c.get('display')!='none' and c.get('visibility')=='visible' and c.get('hidden') is False and vec(c.get('rect'),4) and min(c['rect'][2:])>0 and vec(c.get('backing'),2) and min(c['backing'])>0
def base(q):
 r=q.get('readback') or {};h=r.get('host') or {};g=q.get('host') or {};n=q.get('native') or {}
 return r.get('schema')==READ and r.get('booted') is True and r.get('private') is True and r.get('public') is False and r.get('phonePerformanceVerified') is False and h=={'wire':WIRE,'actualAdmitted':True,'nativeCanvasRequired':True} and g=={'protocol':WIRE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'enabled':True,'nativeCanvasRequired':True} and not q.get('old_host') and q.get('secure') is True and q.get('service_worker') is False and canvas_ok(q.get('nativeCanvas')) and q.get('status_visible') is False and n.get('schema')==NATIVE_READ and n.get('save_mode')==MODE
def native_gate(q):
 r=q.get('readback') or {};n=q.get('native') or {};p=r.get('native') or {}
 if not base(q) or r.get('nativeFresh') is not True or r.get('actualFrameAdmitted') is not True or not packet_ok(p) or p.get('paused') is not False or n.get('active') is not True or n.get('title') is not False or n.get('transition') or not n.get('model_bound') or n.get('seats')!=4 or n.get('keep_nodes')!=4 or n.get('fog_size')!=66049 or not integer(n.get('tick')) or abs(n['tick']-p['tick'])>12:return False
 return bool(p['actors'] and p['stocks'] and p['keeps'])
HD_ROWS={}
def hd_proof(v,kind):
 roles=['meadow_diff','earth_diff','meadow_normal','earth_normal'] if kind=='ground' else ['fort_wall_diff','fort_wall_normal','fort_wall_arm']
 if not (isinstance(v,dict) and v.get('profile')=='vc-r54-real-cc0-photo-hd/1' and v.get('mode')=='full-2k' and v.get('preset')=='full' and v.get('kind')==kind and all(v.get(k) is True for k in ('actualRuntimeDecoded','actualExactByteIdentity','actualSourceDimensionsVerified','higherResolutionMapSourceNotUpscaled','actualHardwareSamplingNotMeasured'))):return False
 rows=v.get('sourceRows',[])
 if [row.get('role') for row in rows]!=roles or v.get('actualImageDimensions')!=[[2048,2048]]*len(roles):return False
 if any(row!=HD_ROWS.get('assets/'+row.get('file','')) for row in rows):return False
 if v.get('sourceTransferBytes')!=sum(row['bytes'] for row in rows):return False
 if kind=='ground':return all(v.get(k) is True for k in ('actualBoundNativeCurrentTSLTextures','unchangedNativeMasksAndUVExpressions','retainedExactR47ShoreAndCourtMaps'))
 return all(v.get(k) is True for k in ('actualMapBound','sameAuthoritativeGeometry','actualDonorUVTransformPreserved')) and v.get('actualBoundMaps')==['map','normalMap','roughnessMap','metalnessMap','aoMap']
def hd_evidence(e):
 ground=(e.get('currentTerrainArt') or {}).get('actualR58FourHDGround')
 keep=next((r for r in (e.get('tevy') or {}).get('rendered',[]) if r.get('id')=='keep:0'),{})
 stone=keep.get('actual_keep_court',{}).get('actual_original_warden_hall',{}).get('actual_material_provenance',{}).get('stone',{}).get('actualR58FourHDStone')
 return hd_proof(ground,'ground') and hd_proof(stone,'wall')
def progressive_ok(v):
 return isinstance(v,dict) and v.get('enabled') is True and isinstance(v.get('required'),list) and set(v.get('lanes',{}))=={'barracks','construction','storehouse'} and all(row.get('state')==('ready' if name in v['required'] else 'deferred') and row.get('error') is None for name,row in v['lanes'].items())
def fence_ok(event):
 h=event.get('actualFreshNativeHandoff') or {};trace=[e for e in event.get('actualStartupStages',[]) if e.get('stage')=='first_frame_fresh_native_handoff'];last=h.get('actualFenceRetirement') or {}
 def valid(q):
  return q.get('actualEnabled') is True and q.get('actualFencePending') is False and q.get('actualFault') is None and q.get('oneInFlight') is True and q.get('blockingWait') is False and q.get('nativeSimulationMutation') is False and q.get('heartbeatFromGate') is False and q.get('actualPendingFrame') is None and all(integer(q.get(k)) and q[k]>=0 for k in ('actualGpuSubmissions','actualCompletedFences','actualZeroWaitPolls','actualPendingDeferrals')) and q['actualGpuSubmissions']==q['actualCompletedFences']
 draws=[e for e in trace if e.get('phase')=='draw_started']
 after=[]
 for d in draws:
  i=trace.index(d);n=d.get('attempt')
  b=[e for e in trace[:i] if e.get('attempt')==n and e.get('phase')=='actual_gpu_gate_ready' and e.get('gatePhase')=='before_fresh_packet']
  a=[e for e in trace[i+1:] if e.get('attempt')==n and e.get('phase')=='actual_gpu_gate_ready' and e.get('gatePhase')=='after_gpu']
  if len(b)!=1 or len(a)!=1:return False
  b,a=b[0],a[0];q=b.get('actualGateReceipt') or {};z=a.get('actualGateReceipt') or {}
  if not (b.get('actualGateState')==a.get('actualGateState')=='ready' and valid(q) and valid(z) and a.get('actualSoftwareFenceRetired') is True and z['actualCompletedFences']==q['actualCompletedFences']+1 and z['actualGpuSubmissions']==q['actualGpuSubmissions']+1 and z['actualZeroWaitPolls']>q['actualZeroWaitPolls'] and num(z.get('lastActualFenceCompleteWallMs'))):return False
  if after and q['actualCompletedFences']!=after[-1]['actualGateReceipt']['actualCompletedFences']:return False
  after.append(a)
  pending=[e for e in trace[i+1:] if e.get('attempt')==n and e.get('phase')=='waiting_for_actual_gpu_fence' and e.get('phase')!='before_fresh_packet']
  # A zero-wait first poll may retire immediately, no fabricated pending sample required.
  if any(e.get('actualGateReceipt',{}).get('actualFencePending') is not True for e in pending):return False
 return bool(after and last.get('attempt')==h.get('attempt') and last.get('gatePhase')=='after_gpu' and last.get('actualGateState')=='ready' and last.get('actualSoftwareFenceRetired') is True and last.get('actualGateReceipt')==after[-1].get('actualGateReceipt'))
def handoff_ok(event):
 h=event.get('actualFreshNativeHandoff') or {};u=h.get('actualAfterConsoleSync') or {};s=event.get('sequence');tick=event.get('tick');session=event.get('session')
 def current(x): 
  b=x.get('actualNativePacketAgeBandMs') or {};upper=b.get('lte');lower=b.get('gt')
  return x.get('actualHostFresh1500ms') is True and x.get('admitted') is True and x.get('documentHidden') is False and x.get('closed') is False and x.get('actualNativeSequence')==s and x.get('actualNativeSession')==session and x.get('actualNativeTick')==tick and num(upper) and 0<=upper<=1500 and (lower is None or num(lower) and 0<=lower<upper)
 if not (h.get('proved') is True and h.get('submittedSequence')==s and h.get('submittedTick')==tick and integer(h.get('attempt')) and 1<=h['attempt']<=3 and current(h) and current(u)):return False
 if not all(num(h.get(k)) and 0<=h[k]<45000 for k in ('actualSceneSyncMs','actualGpuCompletionMs','actualHandoffWallMs')):return False
 trace=[e for e in event.get('actualStartupStages',[]) if e.get('stage')=='first_frame_fresh_native_handoff']
 draws=[e for e in trace if e.get('phase')=='draw_started'];proved=[e for e in trace if e.get('phase')=='proved']
 if not draws or len(draws)>3 or len(proved)<1 or not all(x.get('nativeRetained') is True and x.get('nativeDrawLease') is False for x in trace):return False
 if any(not integer(x.get('actualNativeSequence')) or x.get('actualHostFresh1500ms') is not True or x.get('admitted') is not True or x.get('actualNativeSession')!=session for x in draws):return False
 seq=[x['actualNativeSequence'] for x in draws]
 return all(b>a for a,b in zip(seq,seq[1:])) and draws[-1].get('attempt')==h['attempt'] and seq[-1]==s and proved[-1].get('submittedSequence')==s and proved[-1].get('attempt')==h['attempt'] and current(proved[-1])
def render_gate(q):
 if not native_gate(q):return False
 r=q['readback'];d=r.get('displayed') or {};p=r['native'];e=r.get('renderEvidence') or {};c=q.get('threeCanvas') or {};root=q.get('overlay') or {}
 if r.get('state')!='overlay-visible' or not packet_ok(d) or d['session']!=p['session'] or not 0<=p['sequence']-d['sequence']<=8 or not 0<=p['tick']-d['tick']<=25 or not close(camera_key(d),camera_key(p),.001) or e.get('actual_backend')!='webgl2' or e.get('status')!='PRIVATE_PLAYABLE_RENDERER_RESEARCH' or e.get('session')!=d['session'] or e.get('sequence')!=d['sequence'] or e.get('tick')!=d['tick'] or e.get('missing')!=[] or not num(e.get('draws')) or e['draws']<=0:return False
 if not canvas_ok(c) or root.get('connected') is not True or root.get('opacity')!='1' or root.get('pointerEvents')!='auto' or q['nativeCanvas'].get('pointerEvents')!='none' or not close(root.get('rect'),q['nativeCanvas']['rect'],.5):return False
 if not close(c['rect'],q['nativeCanvas']['rect'],.5) or not close(d['view']['logical_rect'][2:],VIEW,.1):return False
 if not any(v.get('kind')=='actual-r58-four-hd-three-first-frame' and v.get('r58HDMode')=='full-2k' and v.get('sourceReady') is True and handoff_ok(v) and fence_ok(v) and hd_proof(v.get('groundHD'),'ground') and progressive_ok(v.get('actualProgressivePaidSources')) and v.get('session')==d['session'] and v.get('nativeRetained') is True and v.get('nativeDrawLease') is False and v.get('physicalPhonePresentation') is False and (v.get('gpu') or {}).get('webgl2_context_confirmed') is True and not (v.get('gpu') or {}).get('device_lost') and not (v.get('gpu') or {}).get('uncaptured_errors') for v in r.get('events',[])):return False
 if q.get('overlayMode')!='full-2k' or not hd_evidence(e) or not progressive_ok(e.get('actualProgressivePaidSources')):return False
 g=e.get('actualR28bGraphicsQuality') or {};b=e.get('actualR32RasterBudget') or {}
 return bool(g.get('nativeLogicalCameraAndInputUnchanged') is True and vec(g.get('actualFramebuffer'),2) and min(g['actualFramebuffer'])>0 and g['actualFramebuffer']==b.get('actualFramebuffer') and close(c['backing'],g['actualFramebuffer'],2) and g.get('softwareConfirmed')==b.get('softwareConfirmed') and num(g.get('effectivePixelRatio')) and isinstance(e.get('actors'),list) and e['actors'])
def clean_hud(p,selected):
 h=p['hud'];return h.get('selected')==selected and h.get('facility')==-1 and not h.get('pending') and h.get('rally') is False and h.get('lifecycle_state')=='battle' and p.get('input_allowed') is True
def project(v,world):
 if not view_ok(v) or not vec(world,3):return None
 x,y,w,h=v['logical_rect'];H=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']*h/w;W=H*w/h
 d=[a-b for a,b in zip(world,v['position'])];dot=lambda a:sum(x*y for x,y in zip(d,a))
 depth=-dot(v['basis'][2])
 if depth<v['near'] or depth>v['far']:return None
 return [x+w/2+dot(v['basis'][0])*w/W,y+h/2-dot(v['basis'][1])*h/H]
def distance(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def hit_point(v,row):return project(v,[row['world'][0],row['world'][1]+.52,row['world'][2]])
def css_point(v,c,p):
 x,y,w,h=v['logical_rect'];r=c['rect'];return [r[0]+(p[0]-x)*r[2]/w,r[1]+(p[1]-y)*r[3]/h]
def inside(p,r,pad=0):
 return r[0]-pad<=p[0]<=r[0]+r[2]+pad and r[1]-pad<=p[1]<=r[1]+r[3]+pad
def unobstructed(v,p,pack,kind=None,ident=None):
 x,y,w,h=v['logical_rect']
 if not inside(p,[x+24,y+24,w-48,h-48]) or any(inside(p,r,12) for r in pack['hud']['world_input_exclusions']):return False
 for name in ('actors','sites','keeps','stocks','flags'):
  for a in pack[name]:
   if name==kind and a['id']==ident:continue
   point=hit_point(v,a) if name=='actors' else project(v,a['world'])
   if point and distance(point,p)<(44 if name=='actors' else 64):return False
 return True
def actor_aim(previous,current):
 if not render_gate(previous) or not render_gate(current):return None
 old=previous['readback']['native'];live=current['readback']['native'];shown=current['readback']['displayed'];e=current['readback']['renderEvidence'];v=live['view'];c=current['threeCanvas']
 if old['session']!=live['session'] or old['sequence']>=live['sequence'] or old['tick']>=live['tick'] or not close(camera_key(old),camera_key(live),.001) or not all(clean_hud(p,[]) for p in (old,live,shown)):return None
 for a in sorted(live['actors'],key=lambda a:(a.get('kind')!='worker',a['id'])):
  if a.get('seat')!=0 or a.get('mode')!='idle' or a.get('has_cargo') is not False or a.get('kind') not in ('worker','spear','archer','horse'):continue
  ident=a['id'];point=hit_point(v,a)
  if point is None or not close([a['world'][0],a['world'][2]],[a['cell_world'][0],a['cell_world'][2]],.2):continue
  matches=lambda p:[q for q in p['actors'] if q['id']==ident and q.get('seat')==0 and q.get('mode')=='idle' and q.get('has_cargo') is False and q.get('cell')==a['cell'] and close(q['world'],a['world'],.04)]
  if not matches(old) or not matches(shown) or not all(unobstructed(v,point,p,'actors',ident) for p in (old,shown,live)):continue
  er=[q for q in e['actors'] if q.get('id')==ident and q.get('kind')==a['kind'] and close(q.get('position'),a['world'],.04)]
  if len(er)!=1:continue
  return {'id':ident,'kind':a['kind'],'cell':a['cell'],'world':a['world'],'logical':point,'point':css_point(v,c,point),'session':live['session'],'sequence':live['sequence'],'tick':live['tick'],'camera':camera_key(live),'canvas_rect':c['rect']}
 return None
def stock_aim(current,selected):
 # Native authority readback excludes terrain arrays. No guessed open ground.
 # Only exact visible owned positive stock centre, stable same cell in rendered+native, no actor/other stock/structure ambiguity.
 if selected.get('kind')!='worker' or not render_gate(current):return None
 live=current['readback']['native'];shown=current['readback']['displayed'];e=current['readback']['renderEvidence'];v=live['view'];c=current['threeCanvas'];ident=selected['id']
 if not all(clean_hud(p,[ident]) and any(a['id']==ident and a.get('mode')=='idle' and a.get('has_cargo') is False for a in p['actors']) for p in (live,shown)):return None
 for a in live['stocks']:
  if a.get('owner')!=0 or a.get('kind') not in (0,1) or not num(a.get('left')) or a['left']<=0 or not close([a['world'][0],a['world'][2]],[a['cell'][0]*.85,a['cell'][1]*.85],.01):continue
  if not any(q['id']==a['id'] and q['cell']==a['cell'] and q.get('owner')==0 and q.get('kind')==a['kind'] and q.get('left',0)>0 and close(q['world'],a['world'],.01) for q in shown['stocks']):continue
  key='stock:'+str(a['id'])
  if not any(q.get('id')==key and q.get('kind') in ('actual-r210-current-nonwood','actual-tevy-current-woods') for q in e.get('staticRows',[])):continue
  point=project(v,[a['cell'][0]*.85,0,a['cell'][1]*.85])
  if not point or not all(unobstructed(v,point,p,'stocks',a['id']) for p in (live,shown)):continue
  if any(b['id']!=a['id'] and max(abs(b['cell'][i]-a['cell'][i]) for i in (0,1))<5 for p in (live,shown) for b in p['stocks']):continue
  return {'stock_id':a['id'],'stock_kind':a['kind'],'cell':a['cell'],'world':a['world'],'logical':point,'point':css_point(v,c,point),'session':live['session'],'sequence':live['sequence'],'tick':live['tick'],'camera':camera_key(live),'canvas_rect':c['rect'],'worker':ident}
 return None
def accepted_action(q,aim,prior,events,stock=False):
 if not render_gate(q):return None
 r=q['readback'];p=r['native'];selected=aim.get('worker') if stock else aim['id']
 if p['session']!=aim['session'] or p['sequence']<=aim['sequence'] or p['hud']['selected']!=[selected]:return None
 taps=[e for e in r.get('events',[]) if e.get('kind')=='r53-native-command-observation' and e.get('type')=='tap' and isinstance(e.get('request_id'),int) and e['request_id']>prior and e.get('session')==aim['session'] and close(e.get('at'),aim['logical'],2.0)]
 if len(taps)!=1:return None
 tap=taps[0]
 if stock and tap.get('touch_actor_intent'):return None
 if not stock and tap.get('touch_actor_intent') and tap['touch_actor_intent'].get('actor_id')!=selected:return None
 for e in events:
  if e.get('session')!=aim['session'] or e.get('sequence',-1)<aim['sequence'] or e.get('tick',-1)<aim['tick'] or not close(e.get('camera'),aim['camera'],.001):return None
  rows=e.get('stocks',[]) if stock else e.get('actors',[])
  match=[x for x in rows if x['id']==(aim['stock_id'] if stock else selected) and x.get('cell')==aim['cell'] and close(x.get('world'),aim['world'],.05)]
  if len(match)!=1:return None
 replies=[x for x in r.get('replies',[]) if x.get('request_id')==tap['request_id'] and x.get('schema')==WIRE and x.get('session')==aim['session'] and x.get('accepted') is True and x.get('selected')==[selected] and x.get('sequence',0)>aim['sequence']]
 if len(replies)!=1:return None
 a=next((a for a in p['actors'] if a['id']==selected),None)
 if stock and (not a or a.get('mode')!='gather' or ('村民已出發採集'+('糧食' if aim['stock_kind']==0 else '木材')) not in p['hud'].get('status','')):return None
 return {'native_reply':replies[0],'actual_touch_routed_event':tap,'post_actor':a,'native_status':p['hud'].get('status'),'observed_mode':a.get('mode') if a else None,'delivery_or_arrival_proved':False}
def overlap_sample(p):
 cells={};overlap=[]
 for a in p['actors']:
  key=(a['seat'],*a['cell'])
  if key in cells:overlap.append([key,cells[key],a['id']])
  cells[key]=a['id']
 return {'tick':p['tick'],'sequence':p['sequence'],'visible_count':len(p['actors']),'owned_visible_count':sum(a['seat']==0 for a in p['actors']),'same_seat_overlaps':overlap}
def bracket(before,after):
 if not render_gate(before) or not render_gate(after):return False
 a=before['readback']['displayed'];b=after['readback']['displayed']
 return a['session']==b['session'] and b['sequence']>=a['sequence'] and 0<=b['tick']-a['tick']<=20 and close(camera_key(a),camera_key(b),.001) and close(before['threeCanvas']['rect'],after['threeCanvas']['rect'],.1) and before['threeCanvas']['backing']==after['threeCanvas']['backing']
