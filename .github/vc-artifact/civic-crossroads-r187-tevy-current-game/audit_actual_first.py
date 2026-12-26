"""Standalone independent receipt/geometry/screenshot integrity audit.
Use actual terminal official artifact unmodified; root visual review separate.
No screenshot synthesis, no release qualification."""
from pathlib import Path
import hashlib,json,struct,sys,math,base64
assert len(sys.argv)==3
d,receipt_out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();p=d/'receipt.json';r=json.loads(p.read_bytes())
assert r['schema']=='vc-r185-actual-private-three-game-first-v1' and r['private'] and not r['public'] and not r['full_game_release']
assert r['complete'] and r['actual_game_rendered'] and r['actual_opening_and_direct_move_verified'] and not r['errors'] and all(q['ok'] for q in r['checks'])
official=json.loads((Path(__file__).resolve().parent/'actual-official-pin.json').read_bytes()); assert r['pck_sha256']==official['pckSha256'] and official['actualNativeLifecycleBridgeVerified'] and official['actualNativeCurrentTevyAuthorityVerified']
backend=r['actual_backend'];assert backend==r['requested_backend'] and backend in ('webgpu','webgl2')
assert r['first_frame_device']['actual_backend']==backend and not r['first_frame_device']['device_lost'] and not r['first_frame_device']['uncaptured_errors']
assert r['first_frame_device']['actual_gpu_queue_completed'] if backend=='webgpu' else r['first_frame_device']['webgl2_context_confirmed']
if backend=='webgpu':assert r['actual_gpu_canary']['ok']
assert len(r['anchors'])==5 and len(r['screenshots'])==5 and len(r['snapshots'])==4 and r['viewport'] in ([568,320],[844,390])
assert [x['label'] for x in r['snapshots']]==['actual-three-opening','actual-three-selected','actual-three-direct-moved','actual-three-pinch-pan-zoom']
assert [x['id'] for x in r['anchors']]==['primary','civic','crossroads','new4','variantTimber4']
for a in r['anchors']+r['screenshots']:
 b=(d/a['file']).read_bytes();assert H(b)==a['sha256'] and b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==tuple(r['viewport'])
 if 'bytes' in a:assert a['bytes']==len(b)
prior,opening,selected,moved,camera=r['original_before_state'],*[v['sample'] for v in r['snapshots']]
assert prior['session']==opening['session']==selected['session']==moved['session']
assert prior['tick']<=opening['tick']<=selected['tick']<=moved['tick']
assert prior['lineage']==opening['lineage']==selected['lineage']==moved['lineage']==3
for s in (opening,selected,moved,camera):
 assert s['ui']['visible'] and not s['ui']['hold'] and not s['ui']['nativeFallback']
 g=s['render'];assert g['actual_backend']==backend and g['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and g['missing']==[] and g['actual_source_roles_only'] and not g['actual_world_geometry_loaded'] and not g['public']
 assert g['tevy']['rendered'] and g['currentTerrainArt']['status']=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN' and g['lighting'];assert g['session']==s['session'] and g['sequence']<=s['sequence'] and g['tick']<=s['tick']
 t=s['terrain'];w=t['width'];rad=t['radius'];q=[base64.b64decode(t[k]) for k in ('current_b64','explored_b64','known_terrain_b64')]
 assert w==257 and rad==128 and not t['hex'] and all(len(x)==w*w for x in q)
 row_ids={a['id']:a for a in s['actors']};assert all(a['id'] in row_ids for a in g['actors'])
 if g['sequence']==s['sequence']:
  for a in g['actors']:
   x,z=row_ids[a['id']]['cell'];i=(z+rad)*w+x+rad;assert q[0][i] and q[1][i] and q[2][i] in (1,2,3)
 assert g['terrain']['unknownRendered'] is False
 assert len(s['hud']['bank'])==3 and all(type(n) is int and n>=0 for n in s['hud']['bank'])
sel=r['snapshots'][1]['target'];move=r['snapshots'][2]['move'];assert sel['id']==move['id'] and sel['id'] in selected['hud']['selected']
a=next(x for x in moved['actors'] if x['id']==move['id']);z=next(x for x in moved['render']['actors'] if x['id']==move['id'])
assert a['cell']==move['cell'] and math.dist(a['world'],move['oldWorld'])>.4 and math.dist(a['world'],z['position'])<.14
for v in (sel,move):
 requests=[x for x in r['requests'] if x['type']=='tap' and math.dist(x['at'],v['logical'])<2]
 assert requests and any(p['request_id']==q['request_id'] and p['accepted'] and p['session']==prior['session'] for q in requests for p in r['replies'])
o=r['snapshots'][3]['pinchStart'];assert camera['view']['orthographic_size']<o['oldSize']-.01 and math.dist(camera['view']['focus'],o['oldFocus'])>.05 and camera['view']['basis']==o['basis']
assert any(q['name']=='index.pck' and q['sha256']==r['pck_sha256'] for q in r['served'])
assert any(q['name']=='__three/build/three.webgpu.js' for q in r['served'])
same_cam=prior['view']==opening['view'];same_tick=prior['tick']==opening['tick']
out={'schema':'vc-r185-actual-first-independent-scope-v1','actual_private_direct_touch_pass':True,'actual_backend':backend,'actual_webgpu':backend=='webgpu','public':False,'full_game_release':False,'physical_iphone_unverified':True,'root_visual_review_pending':True,'receipt_sha256':H(p.read_bytes()),'screenshots':[{'file':x['file'],'sha256':x['sha256'],'kind':x['kind']}for x in r['screenshots']],'real_selected_actor_id':sel['id'],'actual_movement_target':move['cell'],'native_before_tick':prior['tick'],'new_opening_tick':opening['tick'],'comparison_same_camera':same_cam,'comparison_same_tick':same_tick,'no_exact_matched_frame_claim':not(same_cam and same_tick)}
with receipt_out.open('x') as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
