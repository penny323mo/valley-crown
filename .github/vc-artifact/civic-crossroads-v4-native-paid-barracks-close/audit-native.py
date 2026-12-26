from pathlib import Path
import base64,hashlib,json,struct,sys
O,P=map(Path,sys.argv[1:]);D=O/'candidate'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_bytes())
r=J(D/'receipt.json');p=J(P);f=r['facts'];pkt=D/'actual-v4-native-paid-barracks-close-packet.json';s=J(pkt)
assert (D/'actual.exit').read_text().strip()=='0' and r['schema']=='vc-v4-native-real-paid-barracks-close-packet/1' and r['stage']=='terminal' and r['native_only'] and not r['actual_webgpu_rendered'] and not r['public'] and not r['failures']
log=(D/'actual.log').read_text();assert not any(x in log for x in ['SCRIPT ERROR','ERROR:','Parse Error','HOLD '])
assert r['initial']==r['final']=={k:v['sha256'] for k,v in p['actual_seed_raw_files'].items()}
assert f['actual_native_full_close_packet_sha256']==H(pkt) and f['actual_native_full_close_packet_bytes']==pkt.stat().st_size and f['actual_authorized_native_camera_commands'] and f['actual_no_synthetic_view_or_model'] and not f['actual_native_close_raw_browser_touch']
q=f['actual_native_routed_requests'];assert [x['request']['type'] for x in q]==['lifecycle','camera','camera','camera','lifecycle'] and all(x['accepted'] and x['request_id']==x['request']['request_id'] and x['reason']=='routed_native_input' for x in q)
assert q[0]['before_view']['orthographic_size']==35 and q[0]['after_lifecycle']=='battle' and abs(q[1]['after_view']['orthographic_size']-17.5)<1e-4 and abs(q[2]['after_view']['orthographic_size']-12)<1e-4 and q[-1]['after_lifecycle']=='paused'
assert s['active'] and s['lineage']==4 and s['paused'] and not s['input_allowed'] and s['riverwood_live']['actual_product_scope'] and s['view']==f['actual_close_native_view'] and s['view']['orthographic_size']==12 and s['tick']>=479 and s['terrain_art_current']['eligible']
row=[x for x in s['settlement_authority']['rows'] if x['kind']=='barracks' and x['id']==4 and x['team']==0 and x['complete']];assert row==[f['actual_paid_original_row']] and len(row[0]['cells'])==21
site=[x for x in s['sites'] if x['id']==4 and x['kind']=='barracks' and x['done'] and x['owner']==0];assert len(site)==1 and site[0]['footprint']==row[0]['cells'] and site[0]['world']==row[0]['pose']['world']
t=s['terrain'];a=base64.b64decode(t['current_b64'],validate=True);b=base64.b64decode(t['explored_b64'],validate=True);assert len(a)==len(b)==257*257 and all(a[(z+128)*257+x+128]>0 and b[(z+128)*257+x+128]>0 for x,z in row[0]['cells'])
png=D/'actual-native-current-paid-barracks-close-before-pause.png';by=png.read_bytes();assert by[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',by[16:24])==(844,390)
out={'schema':'vc-independent-actual-native-current-v4-paid-barracks-close-packet/1','actual_native_stage_pass':True,'actual_native_routed_camera':True,'actual_native_camera_not_synthetic':True,'actual_native_raw_browser_touch':False,'actual_native_current_barracks_id':4,'actual_paid_current_cells':21,'actual_original_seed_sha256':p['actual_seed_raw_files']['realm-session-civic-crossroads-riverwood-v1-4.json']['sha256'],'actual_original_png_sha256':H(png),'actual_native_full_packet_sha256':H(pkt),'actual_native_full_packet_bytes':pkt.stat().st_size,'actual_receipt_sha256':H(D/'receipt.json'),'actual_native_close_view':s['view'],'actual_native_frozen_tick':s['tick'],'actual_native_frozen_sequence':s['sequence'],'actual_current_barracks_row':row[0],'actual_old_raw_slots_unchanged':True,'actual_webgpu_rendered':False,'public':False}
(O/'independent-native-close-audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
