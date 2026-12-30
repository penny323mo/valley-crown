"""Exact parallel PCK lineage + source-admitted actual ore and helm gates.
Historical baseline is supplied only from finalized genuine R46 parallel receipt."""
from pathlib import Path
import json,math,re,struct
from prior_scope_gate import PROFILE,GEOMETRY,MODEL,MODE,STEM,EXACT_PACK_SHA,EXACT_MANIFEST_SHA,EXACT_STAGE_SHA as PRIOR_STAGE_SHA,sha,need,hex_,trusted,native_gate,frame_gate as prior_frame,exact_stage as prior_stage
ROUTE='frontier-six-r47-parallel-art-pilot.html'
EXACT_STAGE_SHA='511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f'
COMPOSE_SHA='97f45ca46e52add799ea493dc1f288976d2ee9f5bf881d8d35a9e8e422064d0f'
ORE_SHA='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'
OLD_ORE_SHA='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db'
HELM_SHA='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'
BODY_SHA='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293'
ORE_CREDITS='assets/ash/notices/art__LANDSCAPE-CREDITS.md'
HELM_CREDITS='assets/licenses/art/frontier_donor/ASSET-CREDITS.txt'
ORE_PROFILE='r46-photo-ore-native-mask-outcrop/1'
HELM_PROFILE='r47-vinish-stone-spear-kettle-helm/1'
FIT_REV='r47-parallel-r42-rigid-component-padded-triangles-wood-art-yaw/1'
OLD_REV='r42-rigid-component-padded-triangles-wood-art-yaw/1'
MAPS={'map','normalMap','roughnessMap','metalnessMap'}
ORE_IMAGES=['boulder_01_nor_gl_1k','boulder_01_diff_1k','boulder_01_arm_1k']
SIZES={7:[1.5992735624313354,0.8061964511871338,1.8028948307037354],19:[3.462578058242798,0.9369310140609741,2.0952560901641846]}
PLANS={7:[{'scale':1.48,'yaw':.56,'x':0,'z':0}],19:[{'scale':1.72,'yaw':.56,'x':-.66,'z':.10},{'scale':1.28,'yaw':-.73,'x':.77,'z':-.12}]}
CLIPS={'attack':1,'death':1.5,'hit':.4166666567325592,'idle':2.4166667461395264,'walk':.8333333134651184}
ADD_NAMES={'assets/landscape/photo-ore-cluster.glb','assets/roles/donor-man-at-arms.glb',ROUTE,'runtime/boot_verified_parallel_r47_art.mjs'}|{'runtime/compatibility-parallel-'+x+'-r47-art.mjs' for x in ('host','scene','stock-fit','contact','resource-pigment','ore-outcrop','stone-helm')}
def exact_stage(web,receipt):
 web=web.resolve();r=json.loads(receipt.read_text());need(sha(receipt)==EXACT_STAGE_SHA,'R47 exact private art stage digest')
 need(r.get('schema')=='vc-r47-private-parallel-art-stage/1' and r.get('private') is True and r.get('public') is False and r.get('browser') is False and r.get('new_native_export') is False and r.get('prior_routes_exact') is True and r.get('route')==ROUTE and r.get('prior_stage_sha256')==PRIOR_STAGE_SHA and r.get('compose_sha256')==COMPOSE_SHA,'R47 additive private stage only')
 old=prior_stage(web,web/'parallel-pilot-stage-receipt.json');need(old['pack']==r.get('native_pack') and old['manifest_sha256']==r.get('native_manifest_sha256')==EXACT_MANIFEST_SHA,'R47 exact unchanged R46 pack and manifest')
 need(set(r['added'])==ADD_NAMES and len(r['added'])==11,'R47 exact 11 additions')
 for name,row in r['added'].items():
  f=web/name;need(f.resolve().is_relative_to(web) and not f.is_symlink() and f.is_file() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'R47 addition exact '+name)
 need(sha(web/ORE_CREDITS)=='36171f6a2d85df8ed0dbcdb9d6659de57e18ec48e41b39c933e4edccc259d7d3' and sha(web/HELM_CREDITS)=='398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3' and sha(web/'assets/roles/spear-team0.glb')==BODY_SHA and sha(web/'assets/statics/stock-2.glb')==OLD_ORE_SHA,'original source credits/base assets')
 need(r['added']['assets/landscape/photo-ore-cluster.glb']=={'sha256':ORE_SHA,'bytes':250652} and r['added']['assets/roles/donor-man-at-arms.glb']=={'sha256':HELM_SHA,'bytes':1255176},'new genuine authored donors')
 page=(web/ROUTE).read_text();matches=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page);need(len(matches)==1,'one R47 native config')
 cfg=json.loads(matches[0]);p=old['pack'];need(cfg.get('mainPack')==p['path'] and cfg.get('executable')==STEM and cfg.get('fileSizes',{}).get(p['path'])==p['bytes'] and 'boot_verified_parallel_r47_art.mjs' in page and 'engine.startGame(' not in page and 'frontier-six-r39' not in page,'exact new art boot route no stale pack')
 return {**old,'stage_receipt_sha256':EXACT_STAGE_SHA,'prior_stage_receipt_sha256':PRIOR_STAGE_SHA,'compose_sha256':COMPOSE_SHA,'route':ROUTE,'art_additions':11,'ore_donor_sha256':ORE_SHA,'helm_donor_sha256':HELM_SHA,'source_credits_verified':True}
def rr(d):return (d.get('presentation') or {}).get('renderer') or {}
def row(d,id):
 a=[q for q in rr(d).get('rendered',[]) if q.get('id')==id];return a[0] if len(a)==1 else {}
def nums(a):return isinstance(a,list) and all(type(x) in (int,float) and math.isfinite(x) for x in a)
def eq(a,b,tol=1e-5):return nums(a) and nums(b) and len(a)==len(b) and all(abs(x-y)<tol for x,y in zip(a,b))
def near(a,b,tol=1e-5):return type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol
def on_screen(d,x):
 v=rr(d).get('actualCamera') or {};w=x.get('actualWorld')
 try:
  _,_,cw,ch=v['logical_rect'];ratio=cw/ch;hh=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']/ratio
  delta=[w[i]-v['position'][i] for i in range(3)];xx=sum(delta[i]*v['basis'][0][i] for i in range(3));y=sum(delta[i]*v['basis'][1][i] for i in range(3))
  return x.get('centerOnScreen') is True and nums(w) and len(w)==3 and abs(xx)<hh*ratio/2 and abs(y)<hh/2
 except (KeyError,TypeError,IndexError,ZeroDivisionError):return False
def physical_mask(world,n):
 """Reconstruct expected complete native radius mask from exact native world
 centre; compare with actual authoritative renderer mask signature, never
 supply a new mask or infer actual visibility from authored layout."""
 if n not in (7,19) or not nums(world) or len(world)!=3 or abs(world[1])>1e-5:return None
 fz=world[2]/(.85*math.sqrt(3)/2);fx=world[0]/.85-fz/2
 x,z=round(fx),round(fz)
 if max(abs(fx-x),abs(fz-z))>1e-4:return None
 rad=1 if n==7 else 2
 cells=[(x+q,z+r) for q in range(-rad,rad+1) for r in range(-rad,rad+1) if max(abs(q),abs(r),abs(q+r))<=rad]
 if any(max(abs(q),abs(r),abs(q+r))>167 for q,r in cells):return None
 return ';'.join(sorted(f'{q},{r}' for q,r in cells))
def pose(x,ore=False):
 f=x.get('stockFit') or {}
 q={'id':x.get('id'),'kind':x.get('key'),'world':x.get('actualWorld'),'yaw':x.get('actualYaw')}
 if ore:q.update(maskCells=f.get('maskCells'),maskSignature=f.get('maskSignature'))
 return q
def ore_common(d,id,source_sha,triangles,revision):
 x=row(d,id);f=x.get('stockFit') or {};p=x.get('actualStockPlacement') or {};w=x.get('actualWorld');y=x.get('actualYaw');n=f.get('maskCells');s=physical_mask(w,n)
 return bool(id.startswith('stock:') and x.get('key')=='stock:2' and x.get('assetSha')==source_sha and x.get('triangles')==triangles and on_screen(d,x) and y==0 and f.get('ok') is True and f.get('revision')==revision and f.get('session')==rr(d).get('session') and f.get('id')==id and f.get('sourceSha')==source_sha
   and s is not None and f.get('maskSignature')==s and f.get('pose')=={'world':w,'yaw':y} and f.get('placement')==p and p.get('nativeYawAbsent') is True and p.get('nativeYaw') is None and p.get('artLocalYaw')==0 and p.get('renderedYaw')==0 and f.get('failedPieceCount')==f.get('triangleFallbackFailed')==0 and f.get('componentBoundsRejectedCount')==0 and f.get('meshCount')==1 and x.get('fullRigidPieceBounds') is True and x.get('fullPaddedTriangleSupport') is False)
def old_ore(d,id):
 x=row(d,id);f=x.get('stockFit') or {}
 if not ore_common(d,id,OLD_ORE_SHA,2040,OLD_REV) or x.get('actualR46SixOreOutcrop') or f.get('pieceCount')!=3 or f.get('pieceChecks')!=3 or f.get('classification') not in ('WHOLE_AND_PIECES_FIT','PIECES_FIT_WITH_WHOLE_GAP'):return {}
 return {'pose':pose(x,True),'sourceSha':OLD_ORE_SHA,'triangles':2040,'fit':f}
def new_ore(d,id):
 x=row(d,id);f=x.get('stockFit') or {};q=x.get('actualR46SixOreOutcrop') or {};r=rr(d);g=r.get('actualR46SixOreOutcrop') or {};pa=r.get('actualR47ParallelArt') or {};ground=r.get('actualR44SixResourceGround') or {}
 n=f.get('maskCells')
 if n not in (7,19):return {}
 count=len(PLANS[n]);tri=2040*count
 try:
  fit=f.get('classification')=='PIECES_FIT_WITH_WHOLE_GAP' and f.get('wholeBoundsFits') is False and x.get('fullStaticBounds') is False and f.get('pieceCount')==f.get('pieceChecks')==3*count and f.get('triangleFallbackChecks')==f.get('triangleFallbackRescuedPieces')==0 and f.get('vertexCount')==2520*count
  t=q['oreTint'];tint=len(t['before'])==3 and all(y>0 for y in t['before']) and eq(t['after'],[y*z for y,z in zip(t['before'],[.78,.87,.98])])
  credit=q['sourceCredit'];matches=[a for a in g.get('actualSourceRows',[]) if a.get('id')==id]
  bounds=q['localBounds'];size=[bounds[1][i]-bounds[0][i] for i in range(3)]
  groundok=ground.get('actualR46OreOutcropAdmittedIds',[]).count(id)==1 and ground.get('actualAdmittedStockIds',[]).count(id)==1 and (r.get('actualR42SixContact') or {}).get('actualResourceGround')==ground and ground.get('onlyNativeCurrentStockMaskAndOneCellFeather') is True and ground.get('otherNativeOccupancyExcluded') is True and ground.get('addedTriangles')==ground.get('addedDrawCalls')==ground.get('addedSamplers')==0
  ok=ore_common(d,id,ORE_SHA,tri,FIT_REV) and fit and q.get('profile')==ORE_PROFILE and q.get('sourceSha')==ORE_SHA and q.get('sourceBytes')==250652 and q.get('sourceTriangles')==2040 and q.get('sourceEmbeddedImages')==ORE_IMAGES and set(q.get('actualSourceMapKeys',[]))==MAPS and q.get('sourceMetallicFactor')==0 and all(q.get(k) is True for k in ('actualOriginalMapsRetained','existingPhotogrammetricGeometry','sourceGeometryUnaltered','exactCurrentNativeMask','actualDrawCallsNotMeasured'))
  ok=ok and q.get('newResourceEntities')==0 and q.get('sourceMaterialDrawGroups')==1 and q.get('priorTriangles')==2040 and q.get('assembledWholeDonorClusters')==count and q.get('actualSourceTriangles')==tri and q.get('addedTriangles')==tri-2040 and q.get('plan')==PLANS[n] and eq(q.get('physicalSize'),SIZES[n]) and eq(size,SIZES[n]) and abs(bounds[0][1])<1e-5 and q.get('maskCells')==n and q.get('exactNativeWorld')==x.get('actualWorld') and q.get('exactNativeYaw')==x.get('actualYaw')
  ok=ok and credit['creator']=='Rico Cilliers / Poly Haven' and credit['asset']=='Boulder 01' and credit['license']=='CC0 1.0' and credit['notice']==ORE_CREDITS and tint and g.get('actualAdmittedStockIds',[]).count(id)==1 and len(matches)==1 and {k:v for k,v in matches[0].items() if k not in ('id','fit')}==q and matches[0].get('fit')==f and g.get('actualDrawCallsNotMeasured') is True and groundok and pa.get('oreAdmittedIds',[]).count(id)==1
  if ok:return {'pose':pose(x,True),'sourceSha':ORE_SHA,'triangles':tri,'fit':f,'proof':q,'ground_admitted':True}
 except (KeyError,TypeError,IndexError,ValueError):pass
 return {}
def old_helm(d,id):
 x=row(d,id)
 if id.startswith('actor:') and x.get('key')=='actor:spear:0' and x.get('assetSha')==BODY_SHA and x.get('triangles')==8545 and x.get('actualNativePose') is True and on_screen(d,x) and type(x.get('actualYaw')) in (int,float) and math.isfinite(x['actualYaw']) and not x.get('actualR47SixStoneSpearHelm'):return {'pose':pose(x),'sourceSha':BODY_SHA,'triangles':8545,'actual_native_pose':True}
 return {}
def new_helm(d,id):
 x=row(d,id);q=x.get('actualR47SixStoneSpearHelm') or {};r=rr(d);g=r.get('actualR47SixStoneSpearHelm') or {};pa=r.get('actualR47ParallelArt') or {}
 try:
  matches=[y for y in g.get('actualSourceRows',[]) if y.get('id')==id];credit=q['sourceCredit'];c=q.get('nativeClip');phase=q.get('nativePhase');action=q.get('actualActionTime')
  clipok=c in CLIPS and type(phase) in (int,float) and math.isfinite(phase) and 0<=phase<=CLIPS[c]+1e-5 and near(q.get('actualAppliedMixerTime'),phase) and type(q.get('nativePlaying')) is bool and type(q.get('nativeSpeed')) in (int,float) and math.isfinite(q['nativeSpeed']) and q['nativeSpeed']>=0
  wrap=q.get('clipEndpointWrapped');clipok=clipok and (wrap is True and near(phase,CLIPS[c]) and near(action,0) or wrap is False and near(action,phase))
  coverage=q['coverage'];mat=q.get('actualHeadWorldMatrix');hm=q.get('actualHelmWorldMatrix')
  ok=id.startswith('actor:') and x.get('key')=='actor:spear:0' and x.get('assetSha')==BODY_SHA and x.get('triangles')==10069 and x.get('actualNativePose') is True and on_screen(d,x) and q.get('profile')==HELM_PROFILE and q.get('donorSha')==HELM_SHA and q.get('donorBytes')==1255176 and q.get('sourceTriangles')==1840 and q.get('sourceComponentTriangles')==[1120,432,288] and type(q.get('sourceVertexCount')) is int and q['sourceVertexCount']>0 and q.get('sourceAtlasConstantUV')==[.5078125,.2578125] and set(q.get('sourceMapKeys',[]))==MAPS and q.get('sourceOriginalMaterialName')=='Mobile single PBR atlas' and q.get('sourceDrawMeshCount')==1
  ok=ok and all(q.get(k) is True for k in ('actualOriginalMapsRetained','sourceUVAndNormalsRetained','sourceOnlyHelmetNoDonorBodyOrAnimation','nativeSpearAndShieldAndBodyPreserved','noNewActorOrNativeMutation','nativeRenderScaleUnchanged','actualDrawCallsNotMeasured','exactNativeClipAndPhase','actualHeadAttachment')) and q.get('baseSourceSha')==BODY_SHA and q.get('baseSourceTriangles')==8545 and q.get('oldHelmetTriangles')==316 and q.get('actualActorTriangles')==10069 and q.get('addedTriangles')==1524 and q.get('addedSourceMeshDrawSlots')==0 and q.get('oldAttachmentRemoved')=='_MeshInstance3D_7' and q.get('nativeSocket')=='Head' and set(q.get('nativeRigClipsRetained',[]))==set(CLIPS)
  ok=ok and eq(q.get('oldHelmetSourceWorldSize'),[.16418952202215492,.16679040783258747,.20791678719271134]) and eq(q.get('newHelmetSourceWorldSize'),[.2922002408287641,.11782808897061336,.3097323433694693]) and q.get('fit')=={'scale':.92,'brimY':1.744,'sourceBrimY':1.662,'targetZ':-.005} and coverage.get('upperScalpVertices')==coverage.get('aboveScalpTopRays')==130 and coverage.get('minimumTopRayClearanceBodyUnits',0)>.07
  ok=ok and credit['creator']=='Vinish.Dev' and credit['asset']=='Man-at-Arms' and credit['license']=='CC BY 4.0' and credit['notice']==HELM_CREDITS and id=='actor:'+str(q.get('nativeActorId')) and q.get('nativeActorKind')=='spear' and q.get('nativeTeam')==0 and q.get('nativeFaction')=='wardens' and q.get('nativeWorld')==x.get('actualWorld') and q.get('nativeYaw')==x.get('actualYaw') and clipok and nums(mat) and len(mat)==16 and eq(mat,hm)
  ok=ok and g.get('actualAdmittedActorIds',[]).count(id)==1 and len(matches)==1 and {k:v for k,v in matches[0].items() if k!='id'}==q and g.get('actualDrawCallsNotMeasured') is True and pa.get('helmAdmittedActorIds',[]).count(id)==1
  if ok:return {'pose':pose(x),'baseSourceSha':BODY_SHA,'donorSha':HELM_SHA,'triangles':10069,'proof':q}
 except (KeyError,TypeError,IndexError,ValueError):pass
 return {}
def frame_gate(d,pack):
 p=rr(d).get('actualR47ParallelArt') or {}
 return bool(prior_frame(d,pack) and p.get('nativeProfile')==PROFILE and p.get('nativeGeometry')==GEOMETRY and p.get('nativeModel')==MODEL and p.get('nativeSaveMode')==MODE and p.get('exactCurrentOnly') is True and p.get('nativeMutation') is False)
def art_scope(d):
 rows=rr(d).get('rendered',[]);ores={};helms={}
 for x in rows:
  id=x.get('id','')
  if x.get('key')=='stock:2':
   q=new_ore(d,id)
   if q:ores[id]=q
  elif x.get('key')=='actor:spear:0':
   q=new_helm(d,id)
   if q:helms[id]=q
 return {'ore':ores,'helm':helms,'ore_fallback_statuses':(rr(d).get('actualR46SixOreOutcrop') or {}).get('fallbackStockStatuses'),'helm_fallback_statuses':(rr(d).get('actualR47SixStoneSpearHelm') or {}).get('fallbackActorStatuses')}
def classes(ore,helm):return {'19_cell_ore':any(x['pose'].get('maskCells')==19 for x in ore.values()),'7_cell_ore':any(x['pose'].get('maskCells')==7 for x in ore.values()),'stone_spear_helm':bool(helm)}
def complete_scope(d):q=art_scope(d);return all(classes(q['ore'],q['helm']).values())
def stable_current(a,b,gate):
 x,y=rr(a),rr(b)
 return bool(gate(a,EXACT_PACK_SHA) and gate(b,EXACT_PACK_SHA) and x.get('session')==y.get('session') and type(x.get('sequence')) is int and type(y.get('sequence')) is int and x['sequence']<=y['sequence'] and x['tick']<=y['tick'] and x.get('actualCamera') and x['actualCamera']==y.get('actualCamera'))
def bracket(a,b,pack):
 aa,bb=art_scope(a),art_scope(b);live=pack==EXACT_PACK_SHA and stable_current(a,b,frame_gate)
 # Ore retains exact static support. An idle actor's native clip phase may
 # advance in two exact adjacent frames; require same precise world/yaw/ID
 # and independently exact native animation proof, NOT same clip phase.
 ore={i:q for i,q in aa['ore'].items() if q==bb['ore'].get(i)} if live else {}
 helm={i:q for i,q in aa['helm'].items() if i in bb['helm'] and q['pose']==bb['helm'][i]['pose']} if live else {}
 cls=classes(ore,helm)
 return {'pass':bool(live and all(cls.values())),'partial':bool(live and (ore or helm)),'same_camera_exact_current_bracket':live,'exact_same_snapshot':bool(live and rr(a)['sequence']==rr(b)['sequence'] and rr(a)['tick']==rr(b)['tick']),'admitted_ore_ids':sorted(ore),'admitted_helm_ids':sorted(helm),'matched_classes':cls,'before_scope':aa,'after_scope':bb}
def baseline_load(path,pin):
 """Require actual finalized pinned R46 parallel receipt with genuine PNG and
 own exact same-camera target scope; no old radial R44/R45 fallback."""
 need(path is not None and hex_(pin),'finalized R46 parallel receipt/digest required')
 need(sha(path)==pin,'R46 parallel baseline receipt digest');q=json.loads(path.read_text())
 need(q.get('schema')=='vc-r46-parallel-web-browser-smoke/1' and 'elapsed_seconds' in q and q.get('native_pass') is True and q.get('pack_single_request_exact') is True and not q.get('nonlocal_requests'),'R46 independently proved native/pack/current stage')
 s=q.get('stage') or {};need(s.get('stage_receipt_sha256')==PRIOR_STAGE_SHA and s.get('manifest_sha256')==EXACT_MANIFEST_SHA and (s.get('pack') or {}).get('sha256')==EXACT_PACK_SHA and s.get('profile')==PROFILE and s.get('geometry')==GEOMETRY and s.get('model')==MODEL and s.get('save_mode')==MODE,'R46 exact same parallel packed model')
 a,b=q['preview_before'],q['preview_after'];need(stable_current(a,b,prior_frame),'R46 actual baseline capture bracket not same current camera/session')
 raw=q.get('raw_actual_capture') or {};img=q.get('actual_game_screenshot') or q.get('diagnostic_unqualified_screenshot') or {};need(bool(img) and Path(img['path']).name==img['path'] and raw.get('sha256')==img.get('sha256') and raw.get('bytes')==img.get('bytes'),'R46 no genuine captured evidence')
 p=path.parent/img['path'];bits=p.read_bytes();need(sha(p)==img['sha256'] and len(bits)==img['bytes'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390),'R46 exact captured PNG bytes')
 oldore={};oldhelm={}
 for x in rr(a).get('rendered',[]):
  id=x.get('id','')
  if x.get('key')=='stock:2':
   u,v=old_ore(a,id),old_ore(b,id)
   if u and u==v:oldore[id]=u
  elif x.get('key')=='actor:spear:0':
   u,v=old_helm(a,id),old_helm(b,id)
   if u and v and u['pose']==v['pose']:oldhelm[id]=u
 need(bool(oldore or oldhelm),'R46 actual capture has no stable current ore/Stone spear baseline scope')
 return {'receiptSha':pin,'pngSha':img['sha256'],'png':str(p),'originalVisualPass':q.get('visual_pass') is True,'originalBroaderBracketPass':(q.get('visual_bracket') or {}).get('pass') is True,'ownCurrentArtSubsetAccepted':True,'camera':rr(a)['actualCamera'],'ore':oldore,'helm':oldhelm,'classes':classes(oldore,oldhelm),'scope':'independent exact current same-camera art subset of genuine R46 parallel receipt; not relabeling original broader pass'}
def compare_baseline(base,a,b,proof):
 if not proof.get('same_camera_exact_current_bracket') or base['camera']!=rr(a).get('actualCamera') or base['camera']!=rr(b).get('actualCamera'):
  return {'eligible':False,'reason':'different actual camera or current candidate bracket','matched_classes':classes({},{}),'matched_ore_ids':[],'matched_helm_ids':[]}
 ore={i:new_ore(a,i) for i in proof['admitted_ore_ids'] if i in base['ore'] and base['ore'][i]['pose']==new_ore(a,i).get('pose')==new_ore(b,i).get('pose')}
 helm={i:new_helm(a,i) for i in proof['admitted_helm_ids'] if i in base['helm'] and base['helm'][i]['pose']==new_helm(a,i).get('pose')==new_helm(b,i).get('pose')}
 cls=classes(ore,helm)
 return {'eligible':bool(ore or helm),'full_comparison':all(cls.values()),'matched_classes':cls,'matched_ore_ids':sorted(ore),'matched_helm_ids':sorted(helm),'baseline_receipt_sha256':base['receiptSha'],'baseline_png_sha256':base['pngSha'],'baseline_png':base['png'],'baseline_original_visual_pass':base['originalVisualPass'],'scope':'exact same actual new parallel camera, native current ore ID/type/mask/world/yaw or actor ID/type/world/yaw, different native clip phase/ticks allowed with independently exact current proof; no pixel-delta or identical physical animation claim'}
