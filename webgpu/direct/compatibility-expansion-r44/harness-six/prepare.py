from pathlib import Path
import hashlib
source=Path('/tmp/vc-r43-prep/harness/smoke_bridge.py')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='7b0eb806fa0ad20a8144744390cee6fce018521d426fc86519d33a77529410bc'
s=source.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,old[:100]
 s=s.replace(old,new)
for old,new in [('R43 browser run','R44 browser run'),('vc-r43-native-six-three-browser-preview/1','vc-r44-native-six-three-browser-preview/1'),('frontier-six-r43.html','frontier-six-r44.html'),('r43-six-browser-profile-','r44-six-browser-profile-'),('legacy-r43-disposable-sentinel-','legacy-r44-disposable-sentinel-'),('/tmp/vc-r42-six-smoke/receipt.json','/tmp/vc-r43-six-smoke/receipt.json'),('actual-r43-six-preview-candidate.png','actual-r44-six-preview-candidate.png'),('actual-r43-six-partial.png','actual-r44-six-partial.png'),('actual-r43-six-keep-finish.png','actual-r44-six-resource-ground.png'),('r42_baseline_comparison','r43_baseline_comparison')]:
 s=s.replace(old,new)
rep('"R43_ACTUAL_SIX_READ_ONLY_PROJECTION")','"R43_ACTUAL_SIX_READ_ONLY_PROJECTION","R44_ACTUAL_SIX_READ_ONLY_PROJECTION")')
rep('maps_retained=all(set(x.get(\'retainedMaps\') or [])>=','maps_retained=all(set(x.get(\'retainedMaps\') or [])==')
rep("{'map','normalMap','roughnessMap','metalnessMap','aoMap'}","{'map','normalMap','roughnessMap','metalnessMap'}")
rep("def named_scope(d):", '''# Exact R43 Tevy source has four PBR textures, not an aoMap texture.
# AO is preserved multiplicatively through source color (explicit marker).
RESOURCE_PROFILE='r44-native-stock-mask-biome-pigment'
RESOURCE_SHA={'stock:0':'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767','stock:1':WOOD_SHA,'stock:2':'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db'}
BASELINE_RECEIPT_SHA='f8d63340ade98cc1c79e9f0ef81cb57c4c9af15147f90f3939221fe97106422e'
BASELINE_PNG_SHA='e00b34d4d32ce0c59e023671a9e0404d81f8a873277b96f2ad576eb7bdf6d167'
def resource_marker(d):
    if not valid_preview(d):return {}
    p=d['presentation'];r=p['renderer'];q=r.get('actualR44SixResourceGround') or {}
    contact=(r.get('actualR42SixContact') or {}).get('actualResourceGround')
    if q.get('profile')!=RESOURCE_PROFILE or contact!=q:return {}
    if not all(q.get(k) is True for k in ('onlyCurrentKnownMeadow','onlyNativeCurrentStockMaskAndOneCellFeather','otherNativeOccupancyExcluded','terrainTypeUnchanged','sourceGeometryUnchanged')):return {}
    if not all(q.get(k)==0 for k in ('addedTriangles','addedDrawCalls','addedSamplers')):return {}
    unique=q.get('actualUniqueVerticesByStockType') or {};candidate=q.get('actualCandidateVerticesByType') or {}
    count=q.get('actualDressedVertices');evaluations=q.get('actualLocalEvaluations')
    if (set(unique)!=set(RESOURCE_SHA) or set(candidate)!=set(RESOURCE_SHA) or not all(type(v) is int and v>0 for v in unique.values()) or not all(type(candidate[k]) is int and candidate[k]>=unique[k] for k in RESOURCE_SHA)
       or type(count) is not int or count!=sum(unique.values()) or type(evaluations) is not int or evaluations<count):return {}
    ids=q.get('actualAdmittedStockIds')
    if not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)):return {}
    rows={row.get('id'):row for row in r.get('rendered',[]) if row.get('id') in ids}
    if set(rows)!=set(ids):return {}
    for id,row in rows.items():
        k=row.get('key');fit=row.get('stockFit') or {}
        if (k not in RESOURCE_SHA or row.get('assetSha')!=RESOURCE_SHA[k] or fit.get('sourceSha')!=RESOURCE_SHA[k] or fit.get('id')!=id or fit.get('session')!=p.get('session') or fit.get('ok') is not True or fit.get('failedPieceCount')!=0
            or fit.get('pose')!={'world':row.get('actualWorld'),'yaw':row.get('actualYaw')} or not fit.get('maskSignature') or type(fit.get('maskCells')) is not int or fit['maskCells']<=0
            or not any(row.get(v) is True for v in ('fullStaticBounds','fullRigidPieceBounds','fullPaddedTriangleSupport'))):return {}
    visible={id:row for id,row in actual_static_rows(d).items() if id in rows}
    if {row.get('key') for row in visible.values()}!=set(RESOURCE_SHA):return {}
    return {'admitted_ids':sorted(ids),'visible_ids':sorted(visible),'unique_vertices_by_type':unique,'candidate_vertices_by_type':candidate,'dressed_vertices':count,'local_evaluations':evaluations,
            'scope':'aggregate unique existing vertices by stock type; exact admitted native mask IDs, no per-stock changed-vertex count claimed'}
def stock_same(a,b):
    return same_static(a,b) and (a.get('stockFit') or {}).get('maskSignature')==(b.get('stockFit') or {}).get('maskSignature') and bool((a.get('stockFit') or {}).get('maskSignature'))
def named_scope(d):''')
rep("'exact_keep_finish':art_marker(d)}","'exact_keep_finish':art_marker(d),'resource_ground':resource_marker(d)}")
rep("return q['keep'] and bool(q['retained_fit_woodlands']) and q['exact_keep_finish']","return q['keep'] and bool(q['retained_fit_woodlands']) and q['exact_keep_finish'] and bool(q['resource_ground'])")
rep("    partial=bool(live and camera and keep and stocks)\n    return {'pass':bool(partial and fixed and finish_same),'partial':partial,'live':live,'same_camera':camera,'keep_matched':keep,'stock_ids_matched':stocks,'retained_r42_woodland_ids':fixed,'actual_r43_keep_finish_both':art,'same_material_grades_both':finish_same,'before_scope':named_scope(before),'after_scope':named_scope(after)}",'''    partial=bool(live and camera and keep and stocks)
    ga=resource_marker(before);gb=resource_marker(after)
    resource_ids=[i for i in sorted(set(ga.get('visible_ids',[]))&set(gb.get('visible_ids',[]))) if i in matched and stock_same(a[i],b[i])]
    resource_types=sorted({a[i].get('key') for i in resource_ids})
    resource_pass=bool(ga and gb and set(resource_types)==set(RESOURCE_SHA))
    return {'pass':bool(partial and fixed and finish_same and resource_pass),'partial':partial,'live':live,'same_camera':camera,'keep_matched':keep,'stock_ids_matched':stocks,'retained_r42_woodland_ids':fixed,'actual_r43_keep_finish_both':art,'same_material_grades_both':finish_same,
        'resource_ground_pass':resource_pass,'actual_resource_ground_before':ga,'actual_resource_ground_after':gb,'same_visible_resource_ids':resource_ids,'same_visible_resource_types':resource_types,'before_scope':named_scope(before),'after_scope':named_scope(after)}''')
start=s.index('def baseline_compare(');end=s.index('def tap_button',start)
s=s[:start]+'''def baseline_compare(path,before,after):
    # Genuine R43 partial capture: the original qualification falsely required
    # an AO *texture*. Re-evaluate the exact same saved brackets against the
    # corrected exact source maps/AO-color gates, without relabeling that run.
    try:
        blob=path.read_bytes();old=json.loads(blob);oa=old['preview_before'];ob=old['preview_after'];img=old['actual_partial_preview_screenshot'];png=path.parent/img['path'];bits=png.read_bytes()
        digest=hashlib.sha256(bits).hexdigest();receipt_sha=hashlib.sha256(blob).hexdigest()
        old_bracket=old.get('actual_visual_bracket') or {}
        old_pass=bool(receipt_sha==BASELINE_RECEIPT_SHA and digest==BASELINE_PNG_SHA and old.get('visual_pass') is False and old_bracket.get('partial') is True and old_bracket.get('live') is True and old_bracket.get('same_camera') is True and old_bracket.get('keep_matched') is True and len(bits)==img['bytes'] and digest==img['sha256'] and bits[:8]==b'\\x89PNG\\r\\n\\x1a\\n' and struct.unpack('>II',bits[16:24])==(844,390)
            and all(valid_preview(q) and art_marker(q) and not ((q['presentation']['renderer']).get('actualR44SixResourceGround')) for q in (oa,ob)))
        views=[q['presentation']['renderer']['actualCamera'] for q in (oa,ob,before,after)]
        rows=[actual_static_rows(q) for q in (oa,ob,before,after)]
        keep=all('keep:0' in r for r in rows) and all(same_static(r['keep:0'],rows[0]['keep:0']) for r in rows)
        camera=all(v==views[0] for v in views)
        new_proof=visual_bracket(before,after)
        ids=sorted(set(new_proof['same_visible_resource_ids'])&set.intersection(*[set(r) for r in rows]))
        ids=[i for i in ids if all(stock_same(r[i],rows[0][i]) for r in rows)]
        types=sorted({rows[0][i]['key'] for i in ids})
        return {'eligible':bool(old_pass and camera and keep and new_proof['pass'] and set(types)==set(RESOURCE_SHA)),'baseline_png_sha256':digest,'baseline_receipt_sha256':receipt_sha,
                'same_native_camera_keep_pose_and_geometry':bool(camera and keep),'baseline_actual_partial_capture':old_pass,'baseline_original_visual_pass':old.get('visual_pass'),'baseline_corrected_exact_keep_finish':art_marker(oa) and art_marker(ob),
                'exact_r44_bracket':new_proof['pass'],'same_visible_resource_ids':ids,'same_visible_resource_types':types,'scope':'same camera, exact posed native stock masks/source and keep geometry, different game ticks, actual R43 partial PNG; no per-stock pixel/delta or phone claim'}
    except (OSError,ValueError,KeyError,TypeError,IndexError,struct.error) as exc:return {'eligible':False,'failure':repr(exc)}
''' +s[end:]
rep("elements:{preview:element('vc-r39-six-preview')", "cueEvents:window.__stageCue??[],elements:{cue:element('vc-r44-six-gesture-feedback'),preview:element('vc-r39-six-preview')")
# Keep one Chromium-native pinch: scroll is single finger, multi-CDP direct dispatch introduced the original 4.43s expiry.
rep("    end=time.monotonic()+8;out=None","    end=time.monotonic()+12;out=None")
rep("        if j.get('lastReply') or not j.get('enabled'):break\n        page.wait_for_timeout(500)",'''        timing=(j.get('cameraTiming') or [{}])[-1]
        if timing.get('status')=='matching-visible-render-committed' and valid_preview(out):break
        if str(timing.get('status','')).startswith('unmeasured:') or not j.get('enabled'):break
        if j.get('lastReply') and not j.get('cameraTiming'):break
        page.wait_for_timeout(600)''')
rep("res['interaction_pass']=result['exact_native_camera_ack'];", "res['interaction_pass']=bool(result['exact_native_camera_ack'] and result['exact_visible_frame_timing']);")
rep("def interaction_proof(out):","""def camera_key(v):
    return [v[k] for k in ('logical_rect','position','basis','orthographic_size','keep_aspect','near','far')]
def exact_timing(out,req,ack,trace):
    h=(out or {}).get('presentation') or {};j=h.get('interaction') or {};r=h.get('renderer') or {}
    timings=[t for t in (j.get('cameraTiming') or []) if t.get('request_id')==req.get('id') and t.get('session')==req.get('session')]
    if len(timings)!=1:return False,None
    t=timings[0];frame=t.get('frame') or {};a=t.get('ack') or {}
    releases=[x for x in trace if x.get('event')=='pointerup' and x.get('predicate')=='exact-current' and isinstance(x.get('at'),(int,float))]
    if not releases:return False,t
    last=max(releases,key=lambda x:x['at'])
    try:
        source_stamp={k:req[k] for k in ('session','sequence','tick')}
        timestamps=[t['releasedAt'],t['sentAt'],a['at'],frame['drawCommittedAt'],frame['observedAt']]
        ordered=all(type(x) in (int,float) for x in timestamps) and all(x<=y for x,y in zip(timestamps,timestamps[1:]))
        def match_delta(got,want):return type(got) in (int,float) and abs(got-want)<1e-6
        event=t.get('releaseEvent') or {};event_at=event.get('eventTimestampMs')
        event_valid=type(event_at) in (int,float) and 0<=event_at<=t['releasedAt']
        optional_event=match_delta(frame.get('eventReleaseToFrameCommitMs'),frame['drawCommittedAt']-event_at) if event_valid else frame.get('eventReleaseToFrameCommitMs') is None
        timing_ok=(t.get('status')=='matching-visible-render-committed' and t.get('epoch')==req.get('epoch') and t.get('source')==source_stamp
                and t.get('releasedAt')==last['at'] and t.get('sentAt')==req.get('sentAt') and event_at==last.get('eventTimestampMs') and ordered and optional_event
                and json.loads(t['sourceCameraKey'])==camera_key(req['camera']) and json.loads(a['cameraKey'])==camera_key(ack['camera'])
                and a.get('request_id')==ack.get('request_id')==req.get('id') and a.get('sequence')==ack.get('sequence') and a.get('tick')==ack.get('tick')
                and frame.get('session')==ack.get('session') and type(frame.get('sequence')) is int and frame['sequence']>=ack['sequence']
                and type(frame.get('tick')) is int and frame['tick']>=ack['tick'] and t.get('endedAt')==frame['observedAt']
                and match_delta(frame.get('releaseToFrameCommitMs'),frame['drawCommittedAt']-t['releasedAt']) and match_delta(frame.get('releaseToObservationMs'),frame['observedAt']-t['releasedAt'])
                and match_delta(frame.get('ackToFrameCommitMs'),frame['drawCommittedAt']-a['at']))
        current_render_ok=valid_preview(out) and r.get('session')==frame['session'] and r.get('sequence',-1)>=frame['sequence'] and r.get('tick',-1)>=frame['tick'] and r.get('actualCamera')==ack['camera']
        return bool(timing_ok and current_render_ok),t
    except (KeyError,TypeError,ValueError):return False,t
def interaction_proof(out):""")
rep("    result={'exact_native_camera_ack':exact,","""    timing,measure=exact_timing(out,req,ack,goodtrace) if exact else (False,None)
    cues=(out or {}).get('cueEvents') or []
    motion=j.get('motionTiming') or []
    cue_during=bool(any(c.get('hidden') is False and c.get('connected') is True and c.get('pointerEvents')=='none' and '放手生效' in str(c.get('text','')) and isinstance(c.get('at'),(int,float)) and any(isinstance(m.get('first',{}).get('at'),(int,float)) and isinstance(m.get('last',{}).get('at'),(int,float)) and m['first']['at']<=c['at']<=max([x.get('at',-1) for x in goodtrace if x.get('event')=='pointerup'] or [-1]) for m in motion) for c in cues))
    result={'exact_visible_frame_timing':bool(timing),'camera_timing':measure,'cue_dom_observed_during_motion':cue_during,'cue_dom_events':cues,'cue_scope':'actual DOM hidden flag/label only, not in-gesture screenshot or physical compositor evidence','exact_native_camera_ack':exact,""")
rep("'gesture_semantics':'native zoom input, size changes in reported zoom direction'","'gesture_semantics':'native zoom on release only; exact visible current render commit timing, not physical display/pan/live camera motion'")
rep('window.__stageTouch=[];addEventListener',"""window.__stageTouch=[];window.__stageCue=[];const cueMount=new MutationObserver(()=>{const e=document.getElementById('vc-r44-six-gesture-feedback');if(!e)return;cueMount.disconnect();const witness=()=>{window.__stageCue.push({at:performance.now(),hidden:e.hidden,connected:e.isConnected,pointerEvents:e.style.pointerEvents,text:e.textContent?.slice(0,150)});if(window.__stageCue.length>24)window.__stageCue.shift();};const cueObserver=new MutationObserver(witness);cueObserver.observe(e,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden']});witness();});cueMount.observe(document,{subtree:true,childList:true});addEventListener""")
Path(__file__).with_name('smoke_bridge.py').write_text(s)
# Keep the source map contract verifiable directly against the staged GLB.
rep("def resource_marker(d):", '''def keep_source_contract(path):
    data=path.read_bytes();sha=hashlib.sha256(data).hexdigest()
    if sha!=KEEP_SHA or data[:4]!=b'glTF':raise ValueError('wrong pinned Tevy keep GLB')
    size,kind=struct.unpack('<II',data[12:20])
    if kind!=0x4e4f534a:raise ValueError('GLB missing JSON')
    g=json.loads(data[20:20+size]);expected={'body_stone':'stone_l1','body_dressed':'dressed_l1','body_lead':'lead_l1'};rows={}
    for mesh in g['meshes']:
        name=mesh.get('name')
        if name not in expected:continue
        primitive=mesh['primitives'][0]
        if len(mesh['primitives'])!=1:raise ValueError('changed keep mesh primitive count')
        material=g['materials'][primitive['material']];pbr=material.get('pbrMetallicRoughness') or {};attrs=primitive['attributes']
        if material.get('name')!=expected[name] or 'normalTexture' not in material or 'baseColorTexture' not in pbr or 'metallicRoughnessTexture' not in pbr or 'occlusionTexture' in material or 'COLOR_0' not in attrs:raise ValueError('changed exact source PBR/color contract')
        rows[name]={'material':material['name'],'retainedThreeMaps':['map','normalMap','roughnessMap','metalnessMap'],'sourceColorAttribute':attrs['COLOR_0'],'sourceOcclusionTexture':False}
    if set(rows)!=set(expected):raise ValueError('missing pinned keep mesh')
    return {'sha256':sha,'bytes':len(data),'sourceMeshContract':rows,'ambientOcclusionScope':'source COLOR_0 is present; runtime marker separately asserts multiplicative AO preservation; no occlusionTexture in the exact three source materials'}
def resource_marker(d):''')
rep("def run(page):\n", "def run(page):\n    res['keep_source_contract']=keep_source_contract(a.web_dir/'assets/tevy/castle-keep-lod1.glb');persist()\n")
Path(__file__).with_name('smoke_bridge.py').write_text(s)
