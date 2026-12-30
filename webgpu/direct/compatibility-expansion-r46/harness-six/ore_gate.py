"""Exact pinned source and current-authority ore qualification. No browser side effects."""
import hashlib,json,math,struct
from pathlib import Path
STAGE_SHA='77d217a3eace8e61cccff0a1a74b03b8ea67a5d1e52a3a2b759586d4329e7db8'
SOURCE_SHA='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'
SOURCE_BYTES=250652
OLD_SHA='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db'
PCK_SHA='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
CREDITS='assets/ash/notices/art__LANDSCAPE-CREDITS.md'
CREDITS_SHA='36171f6a2d85df8ed0dbcdb9d6659de57e18ec48e41b39c933e4edccc259d7d3'
R44_RAW_SHA='280c650de6db674e4df11b54d3c92b4258baa6a618f2762904f37c88f05105ea'
R44_PNG_SHA='ff49a4df02512eddc5ff079e5c6c3a41f0743afd1d6654f382aa6105f2a3d058'
PROFILE='r46-photo-ore-native-mask-outcrop/1'
FIT_REV='r42-rigid-component-padded-triangles-wood-art-yaw/1'
KEYS={'stock:2':19,'stock:3':7}
# Exact previous native-current mask signatures, captured R44. Same native PCK.
MASKS={'stock:2':'73,-6;73,-7;73,-8;74,-6;74,-7;74,-8;74,-9;75,-10;75,-6;75,-7;75,-8;75,-9;76,-10;76,-7;76,-8;76,-9;77,-10;77,-8;77,-9',
       'stock:3':'93,12;93,13;94,11;94,12;94,13;95,11;95,12'}
SIZE={7:[1.5992735624313354,0.8061964511871338,1.8028948307037354],19:[3.462578058242798,0.9369310140609741,2.0952560901641846]}
PLAN={7:[{'scale':1.48,'yaw':.56,'x':0,'z':0}],19:[{'scale':1.72,'yaw':.56,'x':-.66,'z':.10},{'scale':1.28,'yaw':-.73,'x':.77,'z':-.12}]}
MAPS={'map','normalMap','roughnessMap','metalnessMap'}
IMAGES=['boulder_01_nor_gl_1k','boulder_01_diff_1k','boulder_01_arm_1k']
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def source_contract(root,stage):
    assert digest(stage)==STAGE_SHA,'wrong exact staged R46 receipt'
    q=json.loads(stage.read_text());assert q['schema']=='vc-r46-private-six-route-stage/1' and q['private'] is True and q['public'] is False and q['new_file_count']==len(q['added'])==7 and q['native_export_pck']==PCK_SHA and q['r45_stage_receipt_sha256']=='7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935'
    for name,row in q['added'].items():
        p=root/name;assert p.stat().st_size==row['bytes'] and digest(p)==row['sha256'],name
    assert digest(root/'frontier-six-r39.pck')==PCK_SHA and digest(root/CREDITS)==CREDITS_SHA and digest(root/'assets/statics/stock-2.glb')==OLD_SHA
    path=root/'assets/landscape/photo-ore-cluster.glb';b=path.read_bytes()
    assert len(b)==SOURCE_BYTES and hashlib.sha256(b).hexdigest()==SOURCE_SHA
    magic,version,size,n,kind=struct.unpack('<IIIII',b[:20]);assert (magic,version,size,kind)==(0x46546c67,2,SOURCE_BYTES,0x4e4f534a)
    g=json.loads(b[20:20+n]);assert len(g['nodes'])==1 and g['nodes'][0]['name']=='ActualPhotogrammetryOre' and len(g['meshes'])==len(g['materials'])==1
    assert len(g['meshes'][0]['primitives'])==1
    p=g['meshes'][0]['primitives'][0];attrs=p['attributes'];assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'} and g['accessors'][p['indices']]['count']==6120
    m=g['materials'][p['material']];pbr=m['pbrMetallicRoughness'];assert m['name']=='boulder_01' and 'normalTexture' in m and 'baseColorTexture' in pbr and 'metallicRoughnessTexture' in pbr and pbr['metallicFactor']==0 and 'occlusionTexture' not in m
    assert [x['name'] for x in g['images']]==IMAGES and all('bufferView' in x and x['mimeType']=='image/jpeg' and 'uri' not in x for x in g['images'])
    assert len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
    return {'stage_sha256':STAGE_SHA,'new_file_count':7,'unchanged_native_pck_sha256':PCK_SHA,'credits_sha256':CREDITS_SHA,'source_sha256':SOURCE_SHA,'source_bytes':SOURCE_BYTES,'source_triangles':2040,'source_maps':sorted(MAPS),'source_images':IMAGES,'source_metallic_factor':0,'previous_source_sha256':OLD_SHA,'scope':'exact original source document; runtime proof separately confirms decoded textures and actual outline; no picture or performance claim'}
def renderer(d):return ((d.get('presentation') or {}).get('renderer') or {})
def stock_row(d,id):
    rows=[x for x in renderer(d).get('rendered',[]) if x.get('id')==id];return rows[0] if len(rows)==1 else {}
def on_screen(v,w):
    try:
        _,_,cw,ch=v['logical_rect'];ratio=cw/ch;hh=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']/ratio
        delta=[w[i]-v['position'][i] for i in range(3)]
        x=sum(delta[i]*v['basis'][0][i] for i in range(3));y=sum(delta[i]*v['basis'][1][i] for i in range(3))
        return abs(x)<hh*ratio/2 and abs(y)<hh/2
    except (KeyError,TypeError,IndexError,ZeroDivisionError):return False
def eq(a,b,tol=1e-5):
    return isinstance(a,list) and isinstance(b,list) and len(a)==len(b) and all(type(x) in (int,float) and type(y) in (int,float) and math.isfinite(x) and abs(x-y)<tol for x,y in zip(a,b))
def common(d,id,sha,tri):
    row=stock_row(d,id);f=row.get('stockFit') or {};p=row.get('actualStockPlacement') or {};world=row.get('actualWorld');yaw=row.get('actualYaw')
    try:
        return bool(row.get('key')=='stock:2' and row.get('assetSha')==sha and row.get('triangles')==tri and row.get('centerOnScreen') is True and len(world)==3 and eq(world,world) and type(yaw) in (int,float) and math.isfinite(yaw) and yaw==0 and on_screen(renderer(d).get('actualCamera') or {},world)
            and f.get('ok') is True and f.get('revision')==FIT_REV and f.get('session')==renderer(d).get('session') and f.get('id')==id and f.get('sourceSha')==sha
            and f.get('pose')=={'world':world,'yaw':yaw} and f.get('maskCells')==KEYS[id] and f.get('maskSignature')==MASKS[id] and len(set(f['maskSignature'].split(';')))==KEYS[id]
            and f.get('placement')==p and p.get('nativeYawAbsent') is True and p.get('nativeYaw') is None and p.get('artLocalYaw')==0 and p.get('renderedYaw')==0 and p.get('placementRevision')=='native-yaw-or-default/1'
            and f.get('failedPieceCount')==f.get('triangleFallbackFailed')==0 and f.get('componentBoundsRejectedCount')==0 and f.get('meshCount')==1
            and row.get('fullRigidPieceBounds') is True and row.get('fullPaddedTriangleSupport') is False)
    except (KeyError,TypeError,ValueError):return False
def pose(row):
    f=row.get('stockFit') or {}
    return {'id':row.get('id'),'kind':row.get('key'),'world':row.get('actualWorld'),'yaw':row.get('actualYaw'),'maskCells':f.get('maskCells'),'maskSignature':f.get('maskSignature')}
def old_marker(d,id):
    row=stock_row(d,id);f=row.get('stockFit') or {}
    if not common(d,id,OLD_SHA,2040) or row.get('actualR46SixOreOutcrop') or f.get('pieceCount')!=3 or f.get('pieceChecks')!=3 or f.get('classification') not in ('WHOLE_AND_PIECES_FIT','PIECES_FIT_WITH_WHOLE_GAP'):return {}
    b=f.get('wholeBounds');
    if not isinstance(b,list) or len(b)!=4 or not eq(b,b):return {}
    return {'pose':pose(row),'triangles':2040,'sourceSha':OLD_SHA,'fit':f,'actualWidthDepth':[b[2]-b[0],b[3]-b[1]]}
def marker(d,id,contract):
    n=KEYS[id];count=len(PLAN[n]);tri=2040*count
    row=stock_row(d,id);f=row.get('stockFit') or {};q=row.get('actualR46SixOreOutcrop') or {};r=renderer(d);top=r.get('actualR46SixOreOutcrop') or {};ground=r.get('actualR44SixResourceGround') or {}
    try:
        fits=(f.get('classification')=='PIECES_FIT_WITH_WHOLE_GAP' and f.get('wholeBoundsFits') is False and row.get('fullStaticBounds') is False and f.get('pieceCount')==f.get('pieceChecks')==3*count and f.get('triangleFallbackChecks')==0 and f.get('triangleFallbackRescuedPieces')==0 and f.get('vertexCount')==2520*count)
        t=q['oreTint'];tint=eq(t['after'],[x*y for x,y in zip(t['before'],[.78,.87,.98])]) and len(t['before'])==3 and all(x>0 for x in t['before'])
        credit=q['sourceCredit'];matches=[p for p in top.get('actualSourceRows',[]) if p.get('id')==id]
        # The top marker must independently mirror actual per-row fit/proof.
        ground_ok=(ground.get('actualR46OreOutcropAdmittedIds',[]).count(id)==1 and ground.get('actualAdmittedStockIds',[]).count(id)==1 and (r.get('actualR42SixContact') or {}).get('actualResourceGround')==ground and ground.get('onlyNativeCurrentStockMaskAndOneCellFeather') is True and ground.get('otherNativeOccupancyExcluded') is True and ground.get('addedTriangles')==ground.get('addedDrawCalls')==ground.get('addedSamplers')==0)
        bounds=q.get('localBounds');bound_size=[bounds[1][i]-bounds[0][i] for i in range(3)]
        ok=(common(d,id,SOURCE_SHA,tri) and fits and q.get('profile')==PROFILE and q.get('sourceSha')==contract['source_sha256'] and q.get('sourceBytes')==SOURCE_BYTES and q.get('sourceTriangles')==2040 and q.get('sourceEmbeddedImages')==IMAGES and set(q.get('actualSourceMapKeys',[]))==MAPS and q.get('sourceMetallicFactor')==0
            and all(q.get(k) is True for k in ('actualOriginalMapsRetained','existingPhotogrammetricGeometry','sourceGeometryUnaltered','actualDrawCallsNotMeasured','exactCurrentNativeMask'))
            and q.get('newResourceEntities')==0 and q.get('sourceMaterialDrawGroups')==1 and q.get('priorTriangles')==2040 and q.get('assembledWholeDonorClusters')==count and q.get('actualSourceTriangles')==tri and q.get('addedTriangles')==tri-2040 and q.get('plan')==PLAN[n]
            and eq(q.get('physicalSize'),SIZE[n]) and eq(bound_size,SIZE[n]) and abs(bounds[0][1])<1e-5 and q.get('maskCells')==n and q.get('exactNativeWorld')==row.get('actualWorld') and q.get('exactNativeYaw')==row.get('actualYaw')
            and credit['creator']=='Rico Cilliers / Poly Haven' and credit['asset']=='Boulder 01' and credit['license']=='CC0 1.0' and credit['notice']==CREDITS and tint
            and top.get('actualAdmittedStockIds',[]).count(id)==1 and len(matches)==1 and {k:v for k,v in matches[0].items() if k not in ('id','fit')}==q and matches[0].get('fit')==f and top.get('actualDrawCallsNotMeasured') is True and ground_ok)
        if ok:return {'pose':pose(row),'triangles':tri,'sourceSha':SOURCE_SHA,'fit':f,'proof':q,'ground_admitted':True}
    except (KeyError,TypeError,IndexError,ValueError):pass
    return {}
def named_scope(d,contract):
    return {'candidate':{i:marker(d,i,contract) for i in KEYS},'fallback':{i:old_marker(d,i) for i in KEYS},'fallback_statuses':(renderer(d).get('actualR46SixOreOutcrop') or {}).get('fallbackStockStatuses')}
def complete_scope(d,contract):return all(marker(d,i,contract) for i in KEYS)
def live_bracket(a,b,valid):
    x,y=renderer(a),renderer(b)
    return bool(valid(a) and valid(b) and x.get('session')==y.get('session') and type(x.get('sequence')) is int and type(y.get('sequence')) is int and x['sequence']<=y['sequence'])
def same_camera(*rows):
    return bool(rows and renderer(rows[0]).get('actualCamera') and all(renderer(q).get('actualCamera')==renderer(rows[0])['actualCamera'] for q in rows))
def visual_bracket(a,b,contract,valid):
    aa,bb=named_scope(a,contract),named_scope(b,contract)
    live=live_bracket(a,b,valid);camera=same_camera(a,b)
    matched=[i for i in KEYS if aa['candidate'][i] and aa['candidate'][i]==bb['candidate'][i]]
    fallback=[i for i in KEYS if aa['fallback'][i] and aa['fallback'][i]==bb['fallback'][i]]
    return {'pass':bool(live and camera and set(matched)==set(KEYS)),'partial':bool(live and camera and (matched or fallback)),'live':live,'same_camera':camera,'actual_candidate_ids':matched if live and camera else [],'actual_fallback_ids':fallback if live and camera else [],'before_scope':aa,'after_scope':bb}
def baseline_candidate(path,pin,a,b,contract,valid,expected):
    try:
        assert path is not None and pin and len(pin)==64,'missing root-supplied finalized receipt/path digest'
        blob=path.read_bytes();d=hashlib.sha256(blob).hexdigest();r=json.loads(blob)
        schema={'r45':'vc-r45-native-six-compound-browser-preview/1','r44':'vc-r44-native-six-three-browser-preview/1'}[expected]
        assert d==pin and r.get('schema')==schema and 'elapsed_seconds' in r,'baseline schema/digest/final-state identity'
        old_proof=r.get('actual_visual_bracket') or {};assert old_proof.get('pass') is True or old_proof.get('partial') is True,'no original qualified captured bracket'
        oa,ob=r['preview_before'],r['preview_after'];img=r.get('actual_preview_screenshot') or r['actual_partial_preview_screenshot'];assert Path(img['path']).name==img['path'],'unsafe capture path'
        png=path.parent/img['path'];bits=png.read_bytes();imsha=hashlib.sha256(bits).hexdigest()
        assert len(bits)==img['bytes'] and imsha==img['sha256'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390),'invalid capture bytes'
        if expected=='r44':assert d==R44_RAW_SHA and imsha==R44_PNG_SHA
        candidate=visual_bracket(a,b,contract,valid);cam=same_camera(oa,ob,a,b)
        eligible=[]
        if live_bracket(oa,ob,valid) and candidate['live'] and cam:
            for id in candidate['actual_candidate_ids']:
                x=old_marker(oa,id);y=old_marker(ob,id);n=marker(a,id,contract);m=marker(b,id,contract)
                if x and y and n and m and x['pose']==y['pose']==n['pose']==m['pose']:eligible.append(id)
        return {'eligible':bool(eligible),'full_comparison':set(eligible)==set(KEYS),'matched_native_stock_ids':eligible,'baseline_route':expected,'baseline_receipt_sha256':d,'baseline_png_sha256':imsha,'baseline_png':str(png),'baseline_original_visual_pass':r.get('visual_pass'),'same_camera_all_four_brackets':cam,'scope':'Same actual camera, exact native stock type/ID/mask signature/origin/yaw; different ticks and geometry. No pixel-delta, identical actor or phone claim.'}
    except (OSError,KeyError,ValueError,TypeError,IndexError,AssertionError,struct.error) as e:return {'eligible':False,'full_comparison':False,'matched_native_stock_ids':[],'baseline_route':expected,'failure':repr(e)}
def baseline_compare(r45,pin,r44,a,b,contract,valid):
    primary=baseline_candidate(r45,pin,a,b,contract,valid,'r45')
    if primary.get('full_comparison'):return {'selected':primary,'r45':primary,'r44':'not needed'}
    fallback=baseline_candidate(r44,R44_RAW_SHA,a,b,contract,valid,'r44')
    choice=primary if primary.get('eligible') and len(primary['matched_native_stock_ids'])>=len(fallback['matched_native_stock_ids']) else fallback if fallback.get('eligible') else None
    return {'selected':choice,'r45':primary,'r44':fallback}
