from pathlib import Path
import hashlib,json,sys,re,base64
D=Path(__file__).resolve().parent;P=Path(sys.argv[1]);o=P/'candidate';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_bytes())
assert (o/'actual.exit').read_text().strip()=='0' and not re.search(r'SCRIPT ERROR|^ERROR:|SHADER ERROR',(o/'actual.log').read_text(),re.M)
r=J(o/'receipt.json');t=J(o/'actual-native-construction-stage-tree.json');p=J(o/'actual-paid-packet.json');a=J(o/'actual-before-paid-packet.json');prior=J(D/'prior-actual-native-stage-pin.json')
assert r['schema']=='vc-current-native-construction-stage-transport/1' and not r['public'] and r['native_only'] and r['actual_paid'] and r['actual_readonly_preview'] and not r['failures']
f=r['result']['foundation_diagnostic'];b=r['result']['paid'];assert b==prior['actual_paid'] and f['actual_paid_model_guard']==prior['actual_native_model_guard'] and f['actual_stage_transport_exact'] and f['actual_native_storage_unchanged']
assert t['profile']=='grand_estates_realm' and t['settlement_profile']=='valley_compact_hall_combat' and t['foundation_mesh_class']=='null' and t['construction_exists'] and t['foundation_visible'] and t['facility_model_null'] and t['own'] and not t['legacy']
row=next(v for v in p['sites'] if v['id']==b['id']);assert row==t['site_wire']==f['actual_site_wire'] and not row['done'] and 'yaw' not in row and 'construction_box' not in row and row['footprint']==b['footprint']
stage=row['construction_stage'];assert stage['schema']=='vc-current-native-barracks-stage/1' and stage['source_factory_git_blob']=='e33037c8eeeb2a118b55edbd38b82c8418884d0d' and not stage['halted'] and stage['geometry_sha256']==prior['actual_geometry_sha256'] and p['tick']==a['tick']==b['tick']
visible=[n for n in t['node_rows'] if n.get('render_visible_mesh')];assert len(visible)==3 and [n['triangles'] for n in visible]==[84,288,72] and all(n['actual_geometry_complete'] for n in visible)
words=[]
for l,n in zip(stage['layers'],visible):
 assert l['name']==n['name'] and l['origin']==n['global_transform']['origin'] and l['basis']==n['global_transform']['basis'] and l['triangles']==n['triangles']
 for q,u in zip(l['slots'],n['surfaces'][0]['array_slots']):
  raw=base64.b64decode(q['b64'],validate=True);assert raw==base64.b64decode(u['variant_base64'],validate=True)[8:] and hashlib.sha256(raw).hexdigest()==q['sha256'];words.append(l['name']+':'+str(q['slot'])+':'+q['sha256'])
 assert not l['shadow']
assert hashlib.sha256('|'.join(words).encode()).hexdigest()==stage['geometry_sha256']
assert {k:v for k,v in row.items() if k!='construction_stage'}==prior['actual_site_wire']
out={'schema':'vc-actual-native-stage-transport-actual-audit/1','actual_paid':b,'actual_native_model_guard':f['actual_paid_model_guard'],'actual_real_native_geometry_transport_exact':True,'actual_geometry_sha256':stage['geometry_sha256'],'actual_native_triangles':444,'actual_native_current_cells':21,'actual_before_wire_delta_only':['construction_stage'],'actual_native_source_profile':t['profile'],'actual_files_sha256':{n:H(o/n) for n in ['receipt.json','actual-native-construction-stage-tree.json','actual-paid-packet.json','actual-before-paid-packet.json','actual.log','actual.exit']},'native_only':True,'actual_webgpu':False,'public':False}
(P/'actual-stage-transport-audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out))
