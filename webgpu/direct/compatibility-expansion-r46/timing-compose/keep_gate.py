"""Exact source and candidate admission gates; no browser side effects."""
import hashlib,json,math,struct
from pathlib import Path
STAGE_RECEIPT_SHA='7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935'
COMPOUND_SHA='f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c'
COMPOUND_BYTES=1446116
CREDITS_SHA='328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4'
CREDITS='assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt'
NATIVE_PCK_SHA='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
TEVY_SHA='8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f'
PROFILE='r45-existing-vinish-compound-native-hex/1'
MATERIAL_FIELDS=('name','triangles','map','normalMap','roughnessMap','metalnessMap','aoMap')
PHYSICAL_SIZE=[5.945600128173829,5.2179199218750005,5.1129096984863285]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def source_contract(root,stage):
    assert digest(stage)==STAGE_RECEIPT_SHA,'wrong private R45 stage receipt'
    t=json.loads(stage.read_text());assert t['private'] is True and t['public'] is False and t['new_file_count']==7 and len(t['added'])==7 and t['native_export_pck']==NATIVE_PCK_SHA
    for name,row in t['added'].items():
        p=root/name
        assert p.stat().st_size==row['bytes'] and digest(p)==row['sha256'],name
    assert digest(root/'frontier-six-r39.pck')==NATIVE_PCK_SHA
    assert digest(root/CREDITS)==CREDITS_SHA
    path=root/'assets/strongholds/stone-keep-compound.glb';b=path.read_bytes()
    assert len(b)==COMPOUND_BYTES and hashlib.sha256(b).hexdigest()==COMPOUND_SHA
    magic,version,size,n,kind=struct.unpack('<IIIII',b[:20])
    assert (magic,version,size,kind)==(0x46546c67,2,COMPOUND_BYTES,0x4e4f534a)
    g=json.loads(b[20:20+n]);assert len(g['nodes'])==1 and g['nodes'][0]['name']=='LicensedCastleEnsemble' and len(g['meshes'])==1
    assert len(g['images'])==22 and all('bufferView' in row and 'uri' not in row and row['mimeType']=='image/jpeg' for row in g['images'])
    assert len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
    rows=[]
    for p in g['meshes'][0]['primitives']:
        m=g['materials'][p['material']];pbr=m['pbrMetallicRoughness'];count=g['accessors'][p['indices']]['count']
        assert count%3==0 and 'POSITION' in p['attributes'] and 'NORMAL' in p['attributes']
        rows.append({'name':m['name'],'triangles':count//3,'map':'baseColorTexture' in pbr,'normalMap':'normalTexture' in m,'roughnessMap':'metallicRoughnessTexture' in pbr,'metalnessMap':'metallicRoughnessTexture' in pbr,'aoMap':'occlusionTexture' in m})
    assert len(rows)==23 and sum(r['triangles'] for r in rows)==8570
    return {'stage_sha256':STAGE_RECEIPT_SHA,'new_file_count':7,'native_pck_sha256':NATIVE_PCK_SHA,'credits_sha256':CREDITS_SHA,'source_sha256':COMPOUND_SHA,'source_bytes':len(b),'source_material_rows':rows,'triangles':8570,'primitives':23,'embedded_images':22,'scope':'original authored exact source rows, not blanket PBR/AO claim; runtime separately qualified'}
def renderer(d):return ((d.get('presentation') or {}).get('renderer') or {})
def keep_row(d):
    rows=[r for r in renderer(d).get('rendered',[]) if r.get('id')=='keep:0']
    return rows[0] if len(rows)==1 else {}
def _on_screen(camera,world):
    try:
        _,_,w,h=camera['logical_rect'];ratio=w/h;hh=camera['orthographic_size'] if camera['keep_aspect']==1 else camera['orthographic_size']/ratio
        d=[world[i]-camera['position'][i] for i in range(3)]
        x=sum(d[i]*camera['basis'][0][i] for i in range(3));y=sum(d[i]*camera['basis'][1][i] for i in range(3))
        return abs(x)<hh*ratio/2 and abs(y)<hh/2
    except (KeyError,TypeError,IndexError,ZeroDivisionError):return False
def pose(row):
    return [row.get('id'),row.get('key'),row.get('actualWorld'),row.get('actualYaw')]
def valid_center(d,row):
    if not row:return False
    world=row.get('actualWorld');y=row.get('actualYaw')
    return bool(row.get('id')=='keep:0' and row.get('key')=='settlement:town_center' and isinstance(world,list) and len(world)==3 and all(type(x) in (float,int) and math.isfinite(x) for x in world) and type(y) in (int,float) and math.isfinite(y) and row.get('centerOnScreen') is True and _on_screen(renderer(d).get('actualCamera') or {},world))
def marker(d,contract):
    r=renderer(d);row=keep_row(d);q=row.get('actualR45SixKeepCourt') or {};fit=q.get('fit') or {};top=r.get('actualR45SixKeepCourt') or {}
    try:
        expected=sorted(tuple(v[k] for k in MATERIAL_FIELDS) for v in contract['source_material_rows'])
        actual=sorted(tuple(v[k] for k in MATERIAL_FIELDS) for v in q['sourceMaterialRows'])
        mat=bool(len(actual)==23 and all(type(v[j]) is bool for v in actual for j in range(2,7)) and expected==actual)
        size=q.get('physicalSize')
        size_ok=len(size)==3 and all(abs(a-b)<1e-5 for a,b in zip(size,PHYSICAL_SIZE))
        matches=[v for v in top.get('actualSourceRows',[]) if v.get('id')=='keep:0']
        fit_ok=(fit.get('ok') is True and fit.get('sourceSha')==COMPOUND_SHA and fit.get('classification')=='PADDED_TRIANGLES_FIT_WITH_COMPONENT_GAPS'
            and fit.get('exactNativePose') is True and fit.get('currentNativeMask') is True and fit.get('nativeMutation') is False and fit.get('maskCells')==60
            and fit.get('nativeWorld')==row.get('actualWorld') and fit.get('nativeYaw')==row.get('actualYaw') and fit.get('uniformScale')==1.6
            and fit.get('wholeBoundsFits') is False and fit.get('pieceCount')==fit.get('pieceChecks')==929 and fit.get('failedPieceCount')==0 and type(fit.get('componentBoundsRejectedCount')) is int and fit['componentBoundsRejectedCount']>0 and type(fit.get('triangleFallbackChecks')) is int and fit['triangleFallbackChecks']>0 and fit.get('triangleFallbackFailed')==0)
        auth=q['originalAssetAuthorship']
        ok=(valid_center(d,row) and row.get('assetSha')==COMPOUND_SHA and row.get('triangles')==8570 and row.get('fullPaddedTriangleSupport') is True and row.get('fullStaticBounds') is False
            and q.get('profile')==PROFILE and q.get('sourceSha')==COMPOUND_SHA and q.get('sourceBytes')==COMPOUND_BYTES and q.get('sourceTriangles')==8570 and q.get('sourcePrimitives')==23 and q.get('sourceEmbeddedImages')==22
            and all(q.get(k) is True for k in ('actualOriginalMapsRetained','actualOriginalNormalsRetained','actualSourceTrianglesUnchanged','authoredKeepGatehouseCurtainAndTwoRoofedTowers','actualDrawCallsNotMeasured'))
            and q.get('uniformScale')==1.6 and q.get('selectableEntitiesAdded')==0 and q.get('priorTevyTriangles')==15600 and q.get('triangleDelta')==-7030
            and q.get('priorSourceDrawBudget')==6 and q.get('candidateSourcePrimitiveDrawBudget')==23 and q['actualExistingStoneBannerTint']['nativeTeamColor']=='#71a8bb'
            and auth['creator']=='Vinish.Dev' and auth['license']=='CC BY 4.0' and auth['credits']==CREDITS
            and mat and size_ok and fit_ok and top.get('actualAdmittedKeepIds',[]).count('keep:0')==1 and len(matches)==1 and {k:v for k,v in matches[0].items() if k!='id'}==q)
        if ok:return {'keep_id':'keep:0','pose':pose(row),'source_sha256':COMPOUND_SHA,'source_triangles':8570,'source_primitives':23,'source_material_rows':q['sourceMaterialRows'],'physical_size':size,'native_fit':fit,'source_authorship':auth,'prior_triangles':15600,'draw_calls_measured':False}
    except (TypeError,KeyError,ValueError,IndexError):pass
    return {}
def old_keep(d):
    r=renderer(d);row=keep_row(d);q=r.get('actualR43SixKeepFinish') or {}
    return bool(valid_center(d,row) and row.get('assetSha')==TEVY_SHA and row.get('triangles')==15600 and row.get('fullStaticBounds') is True and q.get('sourceSha')==TEVY_SHA and q.get('applied') is True and 'keep:0' in q.get('actualAdmittedKeepIds',[]) and not row.get('actualR45SixKeepCourt'))
def same_pose_camera(before,after):
    a,b=renderer(before),renderer(after)
    return bool(a.get('actualCamera') and a['actualCamera']==b.get('actualCamera') and pose(keep_row(before))==pose(keep_row(after)))
def live_bracket(before,after,valid):
    a,b=renderer(before),renderer(after)
    return bool(valid(before) and valid(after) and a.get('session')==b.get('session') and type(a.get('sequence')) is int and type(b.get('sequence')) is int and a['sequence']<=b['sequence'])
def visual_bracket(before,after,contract,valid):
    x=marker(before,contract);y=marker(after,contract);live=live_bracket(before,after,valid);pose_ok=same_pose_camera(before,after)
    fallback=bool(old_keep(before) and old_keep(after))
    return {'pass':bool(live and pose_ok and x and y and x==y),'partial':bool(live and pose_ok and fallback),'same_camera_and_native_keep_pose':pose_ok,'live':live,'compound_before':x,'compound_after':y,'baseline_tevy_keep_visible':fallback,
            'fallback_before':(renderer(before).get('actualR45SixKeepCourt') or {}).get('fallbackKeepStatuses'),'fallback_after':(renderer(after).get('actualR45SixKeepCourt') or {}).get('fallbackKeepStatuses')}
def baseline_compare(path,pin,before,after,contract,valid):
    if not pin:return {'eligible':False,'failure':'No exact completed historical R44 receipt digest supplied'}
    try:
        b=path.read_bytes();sha=hashlib.sha256(b).hexdigest();old=json.loads(b)
        assert sha==pin and old['schema']=='vc-r44-native-six-three-browser-preview/1' and 'elapsed_seconds' in old,'R44 receipt missing final identity'
        oa=old['preview_before'];ob=old['preview_after'];img=old.get('actual_preview_screenshot') or old['actual_partial_preview_screenshot'];assert Path(img['path']).name==img['path'],'invalid capture path';png=path.parent/img['path'];bits=png.read_bytes();d=hashlib.sha256(bits).hexdigest()
        assert len(bits)==img['bytes'] and d==img['sha256'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390),'not exact real captured PNG'
        assert (old.get('actual_visual_bracket') or {}).get('partial') is True and live_bracket(oa,ob,valid) and old_keep(oa) and old_keep(ob) and same_pose_camera(oa,ob),'historical R44 camera/keep unsupported'
        candidate=visual_bracket(before,after,contract,valid)
        eligible=bool(candidate['pass'] and all(same_pose_camera(oa,frame) for frame in (ob,before,after)))
        return {'eligible':eligible,'baseline_receipt_sha256':sha,'baseline_png_sha256':d,'baseline_png':str(png),'baseline_original_visual_pass':old.get('visual_pass'),'candidate_compound_qualified':candidate['pass'],'same_native_camera_keep_pose':all(same_pose_camera(oa,frame) for frame in (ob,before,after)),'scope':'exact camera and keep native origin/yaw, changed source geometry, different game ticks. Not pixel deltas, keep mask width equality, or device performance.'}
    except (OSError,ValueError,KeyError,TypeError,IndexError,AssertionError,struct.error) as e:return {'eligible':False,'failure':repr(e)}
