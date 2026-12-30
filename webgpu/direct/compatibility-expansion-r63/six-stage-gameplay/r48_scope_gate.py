import json,re,struct,math
from pathlib import Path
from r47_scope_gate import exact_stage as prior_stage,frame_gate,native_gate,stable_current,rr,on_screen,pose,sha,need,hex_,trusted,PROFILE,GEOMETRY,MODEL,MODE,EXACT_PACK_SHA,EXACT_MANIFEST_SHA,EXACT_STAGE_SHA as PRIOR_STAGE_SHA
ROUTE='frontier-six-r48-parallel-full-pilot.html'
EXACT_STAGE_SHA='204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5'
KEEP='f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c'
PINS=['1f23f1c2579db66f7ab6fe2761a386088d6d08a3be14658291c16bbd3e2674d1','116100efedc8f990668d3cfae1a333f1abe7ec6db320ffa9ac480572a03d156f','4cfe98a10168a9dc121314606226bc040fd6e2b307c28d0913f209fa62604a9d']
def exact_stage(web,receipt):
 r=json.loads(receipt.read_text());need(sha(receipt)==EXACT_STAGE_SHA,'R48 stage SHA')
 old=prior_stage(web,web/'parallel-art-stage-receipt-r47.json')
 need(r['schema']=='vc-r48-private-parallel-integrated-stage/1' and r['route']==ROUTE and r['private'] and not r['public'] and not r['browser'] and not r['new_native_export'] and r['native_identity_unchanged'] and r['prior_stage_sha256']==PRIOR_STAGE_SHA and r['native_pack']==old['pack'] and r['native_manifest_sha256']==EXACT_MANIFEST_SHA and len(r['added'])==10,'exact R48 inherited parallel pack')
 for n,q in r['added'].items():
  f=web/n;need(f.resolve().is_relative_to(web.resolve()) and not f.is_symlink() and f.stat().st_size==q['bytes'] and sha(f)==q['sha256'],'R48 exact addition '+n)
 need(sha(web/'assets/strongholds/stone-keep-compound.glb')==KEEP and sha(web/'assets/ash/notices/art__ASSET-CREDITS.md')=='270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e' and sha(web/'assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt')=='328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4','exact keep and tracked notices')
 return {**old,'stage_receipt_sha256':EXACT_STAGE_SHA,'prior_stage_receipt_sha256':PRIOR_STAGE_SHA,'route':ROUTE,'full_additions':10}
def keep_scope(d,new):
 out={}
 for x in rr(d).get('rendered',[]):
  if x.get('key')!='settlement:town_center' or x.get('assetSha')!=KEEP or x.get('triangles')!=8570 or not on_screen(d,x):continue
  i=x['id'];c=x.get('actualR45SixKeepCourt') or {};f=c.get('fit') or {}
  try:
   ok=c['sourceSha']==KEEP and c['sourceTriangles']==8570 and c['sourcePrimitives']==23 and c['sourceEmbeddedImages']==22 and c['actualExistingStoneBannerTint']['nativeTeamColor']=='#71a8bb' and f['ok'] and f['maskCells']==60 and f['pieceCount']==929 and f['failedPieceCount']==f['triangleFallbackFailed']==0 and f['sourceSha']==KEEP and f['nativeWorld']==x['actualWorld'] and f['nativeYaw']==x['actualYaw'] and f['exactNativePose'] and f['currentNativeMask'] and not f['nativeMutation']
   if not ok:continue
   q=x.get('actualR48KeepMasonry') or {}
   if new:
    rows=q['actualReboundMaterialRows'];maps={'map':PINS[0],'normalMap':PINS[1],'roughnessMap':PINS[2],'aoMap':PINS[2]}
    globalrow=rr(d)['actualR48ParallelKeepMasonry']
    ok=q['profile']=='r48-parallel-keep-original-uv-photo-masonry/1' and q['sourceSha']==KEEP and q['actualKeepId']==i and q['actualNativeProfile']==PROFILE and q['actualNativeGeometry']==GEOMETRY and q['actualNativeModel']==MODEL and q['actualCurrentNativeFit']==f and q['actualRuntimeDecoded'] and q['sameOriginVerifiedAtRuntime'] and c['actualOriginalMapContractDecodedBeforeRemap'] and not c['actualOriginalMapsRetained'] and q['actualReboundTriangles']==5625 and q['actualRetainedOtherPrimitiveRows']==21 and q['distinctNewTextureObjects']==3 and q['sharedTextureBytes']==257695 and q['sourceGeometryUnchanged'] and q['teamBannerTintUnchanged'] and not q['nativeMutation'] and q['addedTriangles']==0 and q['actualDrawCallsNotMeasured'] and len(rows)==2 and [(v['material'],v['triangles'],v['vertices'],v['uvScale']) for v in rows]==[('Stone',4264,5868,.38),('Stone_Trim',1361,1746,.24)] and all(v['actualSourceMaps']==maps and v['originalMapReplaced'] and v['metalnessFactor']==0 for v in rows) and [v['sha256'] for v in q['actualTextureBindings']]==PINS and all(v['width']==v['height']==512 for v in q['actualTextureBindings']) and i in globalrow['actualAdmittedKeepIds'] and any(v=={'id':i,**q} for v in globalrow['actualSourceRows'])
   else:ok=c['actualOriginalMapsRetained'] and not q
   if ok:out[i]={'pose':pose(x),'fit':f,'material':q if new else c}
  except (KeyError,TypeError,ValueError):continue
 return out
def hud_scope(d):
 h=d.get('presentation') or {};u=d.get('hud') or {}
 if not h.get('hudMounted') or h.get('hudFault') or not u.get('visible') or not u.get('map',{}).get('visible') or u['map'].get('size')!=[192,166]:return {}
 banks=u.get('bank',[]);cards=u.get('cards',[]);colors=u['map'].get('colorCounts',{});tokens=[c.get('token') for c in cards]
 if len(banks)!=3 or not all(re.fullmatch(r'.+ \d+',x or '') for x in banks) or not all(re.fullmatch(r'button:\d{1,24}(?::(?:grand|presentation):[a-f0-9]{64})?',x or '') for x in tokens) or len(tokens)!=len(set(tokens)) or not all(c.get('label') and c.get('height',0)>=44 for c in cards) or not colors.get('102,127,70,255') or not colors.get('15,22,20,255'):return {}
 return {'bank':banks,'cards':cards,'selected':u.get('selected'),'map':u['map'],'source_scope':'actual HUD DOM and raster from exact validated native-only source; raw bank/token DTO not independently exposed; no command result claim'}
def complete_scope(d):return bool(keep_scope(d,True) and hud_scope(d))
def bracket(a,b,pack):
 live=pack==EXACT_PACK_SHA and stable_current(a,b,frame_gate);aa=keep_scope(a,True);bb=keep_scope(b,True);matched={i:q for i,q in aa.items() if q['pose']==bb.get(i,{}).get('pose') and q['fit']==bb[i]['fit']} if live else {}
 ha,hb=hud_scope(a),hud_scope(b)
 return {'pass':bool(live and matched and ha and hb),'partial':bool(live and (matched or ha and hb)),'same_camera_exact_current_bracket':live,'keeps':matched,'hud_before':ha,'hud_after':hb,'risk':'DOM bank/token values are not independently exposed by native readback'}
def baseline_load(path,pin):
 if not path:return None
 need(hex_(pin) and sha(path)==pin,'exact finalized R47 receipt SHA');q=json.loads(path.read_text())
 need(q.get('schema')=='vc-r47-parallel-art-web-browser-smoke/1' and 'elapsed_seconds' in q and q.get('native_pass') and q.get('pack_single_request_exact') and not q.get('nonlocal_requests') and q['stage']['stage_receipt_sha256']==PRIOR_STAGE_SHA and q['stage']['pack']['sha256']==EXACT_PACK_SHA,'exact real prior R47 native+pack')
 a,b=q['preview_before'],q['preview_after'];need(stable_current(a,b,frame_gate),'R47 actual stable camera')
 img=q.get('actual_game_screenshot') or q.get('actual_partial_game_screenshot') or q.get('diagnostic_unqualified_screenshot') or {};raw=q['raw_actual_capture'];need(Path(img['path']).name==img['path'] and img['sha256']==raw['sha256'] and img['bytes']==raw['bytes'],'R47 genuine raw image')
 p=path.parent/img['path'];bits=p.read_bytes();need(sha(p)==img['sha256'] and len(bits)==img['bytes'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390),'R47 exact PNG')
 aa=keep_scope(a,False);bb=keep_scope(b,False);keep={i:v for i,v in aa.items() if v['pose']==bb.get(i,{}).get('pose') and v['fit']==bb[i]['fit']}
 need(keep,'R47 no stable same source keep')
 return {'receiptSha':pin,'pngSha':img['sha256'],'png':str(p),'camera':rr(a)['actualCamera'],'keeps':keep,'originalVisualPass':q.get('visual_pass') is True}
def compare_baseline(base,a,b,proof):
 if not base or not proof['same_camera_exact_current_bracket'] or base['camera']!=rr(a)['actualCamera'] or base['camera']!=rr(b)['actualCamera']:return {'eligible':False,'reason':'no genuine matching R47 parallel baseline/camera'}
 ids=[i for i,q in proof['keeps'].items() if q['pose']==base['keeps'].get(i,{}).get('pose') and q['fit']==base['keeps'][i]['fit']]
 return {'eligible':bool(ids),'matched_ids':ids,'baseline':base,'scope':'same current source keep and exact camera; different ticks allowed; no pixel-quality claim'}
def pan_proof(pre,post):
 a=pre['presentation'];b=post['presentation'];i=b['interaction'];r=i.get('lastRequest') or {};ack=i.get('lastReply') or {};m=next((q for q in i.get('cameraTiming',[]) if q.get('request_id')==r.get('id')),{});f=m.get('frame') or {}
 try:
  return bool(frame_gate(post,EXACT_PACK_SHA) and r['type']=='camera' and r['expected']['kind']=='map-pan' and r['expected']['oneBoundedStep'] and r['zoom']==1 and r['session']==ack['session']==b['session']==a['session'] and ack['accepted'] and ack['request_id']==r['id']>0 and ack['sequence']>r['sequence'] and m['status']=='matching-visible-render-committed' and m['ack']['request_id']==r['id'] and f['sequence']>=ack['sequence'] and f['session']==r['session'] and f['drawCommittedAt']>=m['ack']['at'] and ack['camera']==rr(post)['actualCamera'] and ack['camera']!=r['camera'] and i['sent']==a['interaction']['sent']+1 and trusted(post,'hud-map'))
 except (KeyError,TypeError):return False
