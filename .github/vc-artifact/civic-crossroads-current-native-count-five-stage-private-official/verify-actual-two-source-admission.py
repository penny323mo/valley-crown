#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,io,zipfile,re,subprocess,sys,os
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda b:json.loads(b)
C=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
RECORDS=json.loads("[{\"arm\":\"count\",\"id\":17925363932,\"name\":\"actual-private-merged-native-count-parity-not-public\",\"bytes\":251774,\"sha256\":\"86e090d6478dfee1f06aecff1a0a0802af7442d022657e69cc1b5b96e4318307\",\"run\":51984333863,\"job\":160727818531,\"activation\":\"f37d4ece73688f4e8b195a55ea93f00dd1373bfb\"},{\"arm\":\"warehouse\",\"id\":17925264136,\"name\":\"actual-private-merged-native-stage-warehouse-not-public\",\"bytes\":249448,\"sha256\":\"0e970b0ade4d39f555e67f0af65229d69219a46f8c1e0e1f9e4869bf93984e2a\",\"run\":51984333863,\"job\":160727818258,\"activation\":\"f37d4ece73688f4e8b195a55ea93f00dd1373bfb\"},{\"arm\":\"four\",\"id\":17924964688,\"name\":\"actual-private-merged-native-stage-four-not-public\",\"bytes\":283515,\"sha256\":\"171cae80440b83fbdcc0d09feb7c8a6b478303cdcadcf67d6b3365753787026a\",\"run\":51984333863,\"job\":160727818554,\"activation\":\"f37d4ece73688f4e8b195a55ea93f00dd1373bfb\"}]")
B='frontier_v21_crossroads_webgpu_bridge.gd';L='frontier_v15_civic_crossroads_product_landscape_view.gd'
SHAS={B:'545f7a28b012cb67b28e2fd6068bf0ca20b062c5a70e045640205d06d0dc6e5d',L:'adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75'}
PCK='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'
def actual_log(z,name):
 assert z.read(name+'.exit')==b'0\n'
 log=z.read(name+'.log').decode(errors='replace')
 assert not re.search(r'(?im)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|SHADER ERROR|Shader compilation|R185_NATIVE HOLD|WARNING: ObjectDB instances leaked)',log),name
def audit(records,blobs):
 result={'schema':'vc-actual-independent-merged-count-five-stage-native-only/1','actual_prior_pck_sha256':PCK,'actual_source_sha256':SHAS,'actual_ash_current_scope':False,'public':False,'native_only':True,'actual_webgpu':False,'artifacts':{}}
 for p,b in zip(records,blobs):
  arm=p['arm'];assert len(b)==p['bytes'] and H(b)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(b))
  assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
  m,w,k=[J(z.read(x)) for x in ('artifact-meta.json','run-meta.json','job-meta.json')]
  assert m['id']==17922932720 and m['digest']=='sha256:3cf162d3022ba93388b3678d25a7476c02bf78550a0cefd90998d5ef9f87e5e0' and m['workflow_run']['id']==w['id']==k['run_id']==51976130654 and k['id']==160701793193 and w['conclusion']==k['conclusion']=='success'
  q={'metadata':p,'member_sha256':{n:H(z.read(n)) for n in sorted(z.namelist())}}
  if arm=='count':
   rows=[]
   fields=('map_metrics','actual_fog','actual_normalized_opening_sha256','actual_model_opening_sha256','actual_normalized_deck_sha256','actual_model_deck_sha256')
   for n in (2,4,6):
    paths=[f'{v}/{n}/receipt.json' for v in ('baseline','candidate')]
    x,y=(J(z.read(t)) for t in paths)
    assert x['schema']==y['schema']=='vc-r724-count-profile-native-headless-compare/1'
    for var,r in zip(('baseline','candidate'),(x,y)):
     actual_log(z,f'{var}/{n}/actual')
     assert r['native_only'] and not r['public'] and not r['webgpu_rendered'] and not r['failures'] and r['result']['actual_count']==n and r['result']['candidate']==(var=='candidate') and r['result']['actual_contextual_presentation_command']
    assert all(x['result'][k]==y['result'][k] for k in fields)
    rows.append({'count':n,'before_receipt':H(z.read(paths[0])),'after_receipt':H(z.read(paths[1])),'native_checks_before':x['checks'],'native_checks_after':y['checks'],'ordinary_model_opening_deck_parity':True,'private_count_scope_candidate_only':True})
   assert J(z.read('parity-audit.json'))=={'actual_native_parity':True,'public':False,'rows':rows,'webgpu_gameplay':False}
   q['actual_native_parity_rows']=rows
  else:
   actual_log(z,'parser');actual_log(z,'native/actual');assert 'VC_MULTI_EXACT_PARSER_OK' in z.read('parser.log').decode()
   pns=J(z.read('source-pins.json'));assert pns['actual_pck_sha256']==PCK and all(pns['research_sources'][n]==h for n,h in SHAS.items()) and pns['actual_packed_resources']['.godot/uid_cache.bin']['sha256']=='d9e674c782804223a81c0fe1afd8efd99223906dc1bd87650d56f47621baed23'
   receipt=J(z.read('native/receipt.json'));assert receipt['actual_bridge_source_sha256']==SHAS[B] and receipt['native_only'] and not receipt['actual_webgpu'] and not receipt['public'] and not receipt['failures'] and receipt['actual_storage_unchanged'] and receipt['actual_original_model_unmodified']
   fees={'housing':[0,45,0],'barracks':[0,70,0],'stable':[0,84,0],'market':[0,90,25]} if arm=='four' else {'barracks':[0,70,0],'storehouse':[0,65,10]}
   combos=set();points=[]
   for row in receipt['stage_rows']:
    raw=z.read('native/'+row['file']);assert H(raw)==row['sha256'];d=J(raw)
    assert all(d[k]==row[k] for k in ['kind','role','id','done','tick']) and d['actual_full_current'] and d['actual_native_factory_diagnostic'] and d['site_wire']['footprint']==d['actual_occupied_cells'] and len(set(map(tuple,d['actual_occupied_cells'])))==len(d['actual_occupied_cells'])
    wire=d['site_wire'];assert 'construction_stage' not in wire
    if d['done']:assert 'construction_art_pose' not in wire
    else:
     pose=wire['construction_art_pose'];assert pose['schema']=='vc-current-native-site-construction-presentation/2' and pose['site_id']==d['id'] and pose['actual_kind']==d['kind'] and pose['actual_owner']==d['owner'] and pose['actual_team']==d['team'] and pose['native_footprint_cells']==len(d['actual_occupied_cells']) and 'layers' not in pose and 'status' not in pose
     assert d['actual_visible_geometry_nodes'] and all(n['actual_geometry_complete'] and n['render_visible_mesh'] for n in d['actual_visible_geometry_nodes']) and pose['native_layer_triangles']==[n['triangles'] for n in d['actual_visible_geometry_nodes']]
    combos.add((d['kind'],d['role'],d['done']));points.append([row[k] for k in ('kind','role','done','id','tick','sha256')])
   expected={(kind,role,done) for kind in fees for role in ('own','ally','enemy') for done in (False,True)};assert combos==expected and len(points)==len(expected)
   orders=[a for a in receipt['actual_controlled_orders'] if a['kind'] in fees]
   assert len(orders)==len(fees)*4 and {(a['kind'],a['seat']) for a in orders}=={(kind,s) for kind in fees for s in range(4)}
   assert all(a['accepted'] and [x-y for x,y in zip(a['pre_bank'],a['post_bank'])]==fees[a['kind']] for a in orders)
   samples=receipt['actual_v2_wire_samples'];assert samples and all(x['native_v1_v2_v1_read_only'] and x['native_v1_before_sha256']==x['native_v1_after_sha256'] and x['native_v1_authority_sha256']==x['native_v2_authority_sha256'] and 0<x['old_bytes']<=2097152 and 0<x['v2_bytes']<=2097152 for x in samples)
   assert receipt['actual_positive_v2_rows']==len(expected)//2 and receipt['actual_default_v1_barracks_rows']==1
   q['actual_scope']={'actual_checks':receipt['checks'],'actual_paid_orders':len(orders),'actual_combinations':sorted(combos),'actual_default_v1_parity':True,'actual_v2_max_bytes':max(x['v2_bytes'] for x in samples),'actual_v1_max_bytes':max(x['old_bytes'] for x in samples),'actual_v2_samples':len(samples)}
   a=J(z.read('native/independent-native-scope.json'));assert a['actual_complete'] and a['actual_covered_combinations']==len(combos) and a['actual_scope_rows']==points and a['actual_paid_orders']==len(orders) and a['receipt_sha256']==H(z.read('native/receipt.json')) and not a['actual_failures'] and not a['actual_strict_log_errors'] and a['actual_v2_max_bytes']==q['actual_scope']['actual_v2_max_bytes'] and a['actual_v1_max_bytes']==q['actual_scope']['actual_v1_max_bytes']
  result['artifacts'][arm]=q
 assert set(result['artifacts'])=={'count','four','warehouse'}
 result.update(actual_merged_native_default_timber4_parity=True,actual_merged_native_count2_pass=True,actual_merged_native_count6_pass=True,actual_merged_native_stage_wire_five_roles=True)
 return result
def fetch(root):
 out=[]
 for p in RECORDS:
  def gh(path):return J(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path]))
  a=gh(f"actions/artifacts/{p['id']}");w=gh(f"actions/runs/{p['run']}");j=gh(f"actions/jobs/{p['job']}")
  assert a['id']==p['id'] and a['name']==p['name'] and a['size_in_bytes']==p['bytes'] and a['digest']=='sha256:'+p['sha256'] and not a['expired']
  assert a['workflow_run']['id']==w['id']==j['run_id']==p['run'] and a['workflow_run']['head_sha']==w['head_sha']==p['activation'] and j['id']==p['job'] and j['name']==p['arm'] and w['status']==j['status']=='completed' and w['conclusion']==j['conclusion']=='success'
  url=f"https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/{p['id']}/zip"
  b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize',str(p['bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],url]);out.append(b)
 return out
if __name__=='__main__':
 d,r=map(Path,sys.argv[1:]);a=audit(RECORDS,fetch(r));raw=C(a);assert raw==(d/'actual-two-source-independent-audit.json').read_bytes();(r/'actual-two-source-independent-audit.json').write_bytes(raw)
