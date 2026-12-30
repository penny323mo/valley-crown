"""Pin real, dynamically produced private stage receipt and exact browser frames.
No actual observations performed here; no mutation of game state."""
from pathlib import Path
import hashlib,json,re
PROFILE='vc-r46-parallel-fronts-six/1'
GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'
MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
MODE='fresh_only_codec_unqualified'
ROUTE='frontier-six-r46-parallel-pilot.html'
STEM='frontier-parallel-r46'
OLD={'64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe'}
PRIOR='08c1d5f6c578f40a7a69a2d513fb29f7b527e72cf03fc2eab828c4052b11f3ba'
EXACT_STAGE_SHA='5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b'
EXACT_MANIFEST_SHA='2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3'
EXACT_PACK_SHA='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
PILOT_SOURCE={
 'runtime/compatibility-parallel-authority-r46.mjs':'02317e05ed68a92fba2926bf41e275cd8139344e6fca4645699a1fc698ec48ac',
 'runtime/compatibility-parallel-host-r46.mjs':'0b85e5cb633a85d09ce4565bb6a6c241701d25406123d22060a467142831185c',
 'runtime/compatibility-parallel-scene-r46.mjs':'e8b38fe007c2304dcbefa14ffe80bf84cc7e8a3b849c8460d4ddde430d9e5ff8',
 'runtime/parallel-ground-r46.mjs':'bf0ad3ed22fcf3225715cb5555d7520909f3b0dc0e6e6073197ea83371d82455',
 'runtime/boot_verified_parallel_r46.mjs':'8dc2db8987e655c5f54ea7566a34fe4edb1ea52fd1c8b40266be6a379c44aecc',
}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise ValueError('HOLD R46 parallel '+m)
def hex_(x):return isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x))
def exact_stage(web,receipt):
 web=web.resolve();receipt=receipt.resolve();need(sha(receipt)==EXACT_STAGE_SHA,'frozen actual stage receipt SHA');r=json.loads(receipt.read_text())
 need(r.get('schema')=='r46-private-parallel-pilot-stage/1' and r.get('actual_export') is True and r.get('private') is True and r.get('public') is False and r.get('browser') is False and r.get('route')==ROUTE,'stage scope')
 manifest=web/'parallel-pilot-manifest-r46.json';need(sha(manifest)==r.get('manifest_sha256')==EXACT_MANIFEST_SHA,'stage manifest digest')
 m=json.loads(manifest.read_text());p=m.get('pack',{})
 need(m.get('schema')=='r46-private-parallel-fronts-six-web-pilot/1' and m.get('private') is True and m.get('public') is False and m.get('profile')==PROFILE and m.get('geometry')==GEOMETRY and m.get('model')==MODEL and m.get('saveMode')==MODE and m.get('mainScene')=='res://frontier_r46_parallel_fronts_view.tscn' and m.get('executable')==STEM and m.get('priorNativeProofSha256')==PRIOR,'manifest identities')
 need(all(hex_(m.get(k)) for k in ['targetNativeProofSha256','buildReceiptSha256','packedResourceProofSha256']),'qualified target/export/pack proof digest fields')
 need(p==r.get('pack') and hex_(p.get('sha256')) and p['sha256']==EXACT_PACK_SHA and p['sha256'] not in OLD and type(p.get('bytes')) is int and p['bytes']==58390640 and p.get('path')=='frontier-six-r46-parallel-'+p['sha256']+'.pck','actual new content-addressed pack')
 expected=set(PILOT_SOURCE)|{'runtime/parallel-pack-admission-r46.mjs','parallel-pilot-manifest-r46.json',ROUTE,p['path']}|{STEM+'.'+x for x in ['js','wasm','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']}
 need(set(r.get('added',{}))==expected,'exact stage additions')
 for name,row in r['added'].items():
  f=web/name
  need(f.resolve().is_relative_to(web) and not f.is_symlink() and f.is_file() and f.stat().st_size==row.get('bytes') and sha(f)==row.get('sha256'),'addition digest '+name)
  if name in PILOT_SOURCE:need(row['sha256']==PILOT_SOURCE[name],'reviewed pilot source '+name)
 need(r['added'][p['path']]['sha256']==p['sha256'] and r['added'][p['path']]['bytes']==p['bytes'],'pack receipt closure')
 need((web/p['path']).open('rb').read(4)==b'GDPC','PCK magic')
 pins=(web/'runtime/parallel-pack-admission-r46.mjs').read_text()
 need("EXPECTED_PACK_SHA='"+p['sha256']+"'" in pins and "EXPECTED_MANIFEST_SHA='"+r['manifest_sha256']+"'" in pins and '__PARALLEL_' not in pins,'exact installed boot pins')
 page=(web/ROUTE).read_text()
 one=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page);need(len(one)==1,'one staged config')
 cfg=json.loads(one[0]);need(cfg.get('mainPack')==p['path'] and cfg.get('executable')==STEM and cfg.get('fileSizes',{}).get(p['path'])==p['bytes'] and 'frontier-six-r39' not in page and 'engine.startGame(' not in page,'no stale implicit loader')
 return {'stage_receipt_sha256':sha(receipt),'manifest_sha256':r['manifest_sha256'],'pack':p,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'save_mode':MODE,'target_native_proof_sha256':m['targetNativeProofSha256'],'export_receipt_sha256':m['buildReceiptSha256'],'packed_resource_proof_sha256':m['packedResourceProofSha256']}

def trusted(d,element):
 return any(x.get('id')==element and x.get('trusted') is True and x.get('type')=='touch' for x in d.get('touches',[]))

def native_gate(d,pack):
 n=d.get('native') or {};h=d.get('presentation') or {};a=h.get('authority') or {};m=n.get('mount') or {};rows=h.get('nativeRows') or {}
 return bool(n.get('schema')=='vc-r46-parallel-fronts-six-readback/1' and n.get('title') is False and n.get('active') is True and n.get('transition') is False and n.get('model_bound') is True and n.get('seats')==6 and n.get('keep_nodes')==6 and n.get('fog_size')==113569 and n.get('save_mode')==MODE and type(n.get('tick')) is int and n['tick']>=1 and all(m.get(x) is True for x in ['entry','controller','rebuild','bound_controller','view_scope','pause_mount','no_legacy_save_button']) and h.get('profile')==PROFILE and h.get('geometry')==GEOMETRY and h.get('model')==MODEL and h.get('pack')==pack and h.get('active') is True and h.get('nativeAttached') is True and not h.get('hostFault') and not h.get('packetFault') and h.get('acceptedPackets',0)>0 and a.get('profile')==PROFILE and a.get('geometry')==GEOMETRY and a.get('model')==MODEL and a.get('saveMode')==MODE and a.get('actualMapCount')==6 and a.get('exactFogBytes')==113569 and a.get('currentOnlyEntities') is True and a.get('unknownGeometry') is False and a.get('sourceArtNotInvented') is True and all(rows.get(x,0)>0 for x in ['actors','keeps','stocks']) and h.get('exactMasks',0)>0 and trusted(d,'canvas'))

def frame_gate(d,pack):
 if not native_gate(d,pack):return False
 h=d['presentation'];r=h.get('renderer') or {};a=h.get('authority') or {};el=(d.get('elements') or {}).get('canvas') or {}
 art=((r.get('actualR41SixArt') or {}).get('ground') or {}).get('actualR46ParallelGround') or {}
 pool=(r.get('diagnostics') or {}).get('assetPool') or {}
 return bool(h.get('previewOpen') is True and not h.get('previewFault') and trusted(d,'vc-r46-parallel-preview') and r.get('actualFrame') is True and pool.get('active')==0 and pool.get('queued')==0 and r.get('backend')=='webgl2' and r.get('actualMapCount')==6 and r.get('actualNativeGeometry')==GEOMETRY and r.get('actualNativeModel')==MODEL and r.get('unknownGeometry') is False and r.get('nativeMutation') is False and r.get('nativeDrawLease') is False and r.get('readOnly') is True and r.get('playable') is False and r.get('session')==h.get('session') and r.get('sequence')==h.get('sequence') and r.get('tick')==h.get('tick') and r.get('actualKnownCells')==a.get('knownCells') and r.get('actualCurrentCells')==a.get('currentCells') and r.get('actualTerrainTriangles')==a.get('knownCells',-1)*6 and r.get('actualNativeCurrentRoadCells')==a.get('nativeCurrentRoadCells') and r.get('actualNativeKnownBlockedHighlandCells')==a.get('nativeKnownHighlandCells') and r.get('actualNativeCurrentBlockedHighlandCells')==a.get('nativeCurrentHighlandCells') and art.get('knownBlockedHighlandVertices')==a.get('nativeKnownHighlandCells',-1)*7 and art.get('currentBlockedHighlandVertices')==a.get('nativeCurrentHighlandCells',-1)*7 and art.get('currentReservedRoadVertices')==a.get('nativeCurrentRoadCells',-1)*7 and art.get('nativeHeightInvented') is False and art.get('addedGeometry')==0 and art.get('addedDrawCalls')==0 and art.get('addedSamplers')==0 and isinstance(r.get('actualCamera'),dict) and isinstance(r.get('rendered'),list) and any(x.get('id','').startswith('keep:') and x.get('centerOnScreen') is True and (x.get('fullStaticBounds') is True or x.get('fullPaddedTriangleSupport') is True or x.get('fullRigidPieceBounds') is True) for x in r['rendered']) and any(x.get('id','').startswith('stock:') and (x.get('stockFit') or {}).get('ok') is True for x in r['rendered']) and el.get('connected') is True and el.get('hidden') is False and el.get('visibility')=='visible' and el.get('width',0)>0 and el.get('height',0)>0)

def bracket(before,after,pack):
 if not frame_gate(before,pack) or not frame_gate(after,pack):return {'pass':False,'reason':'exact native current preview missing in capture bracket'}
 b=before['presentation']['renderer'];a=after['presentation']['renderer']
 keys=['actualNativeGeometry','actualNativeModel','actualCamera','actualKnownCells','actualCurrentCells','actualTerrainTriangles','actualNativeCurrentRoadCells','actualNativeKnownBlockedHighlandCells','actualNativeCurrentBlockedHighlandCells']
 stable=all(a.get(k)==b.get(k) for k in keys) and a.get('session')==b.get('session') and a['sequence']>=b['sequence'] and a['tick']>=b['tick']
 def art_ids(r):
  return sorted((x['id'],x.get('assetSha'),x.get('actualWorld'),x.get('actualYaw')) for x in r['rendered'] if x['id'].startswith(('keep:','stock:')))
 stable=stable and art_ids(a)==art_ids(b)
 return {'pass':stable,'reason':None if stable else 'camera/current terrain or static source poses changed during capture','same_camera_and_current_static_scope':stable,'exact_same_snapshot':stable and a['sequence']==b['sequence'] and a['tick']==b['tick'],'before':{k:b[k] for k in ['session','sequence','tick']},'after':{k:a[k] for k in ['session','sequence','tick']}}
