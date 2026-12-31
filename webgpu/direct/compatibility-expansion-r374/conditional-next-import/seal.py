#!/usr/bin/env python3
"""One future exact R374 source-only compose receipt seal; never runs Godot."""
from materialize import *
def main():
 need(len(sys.argv)==2,'usage seal.py <exact combined compose source-receipt SHA>')
 R=sys.argv[1]
 need(re.fullmatch('[0-9a-f]{64}',R) is not None and not (D/'seal.json').exists(),'fresh exact seal only')
 r,old,target,ts,ti,uidmap=composed(R)
 # No mixed indentation: previous R359 actual parser stopped exactly here.
 indentation={}
 for k,x in r['changed_source'].items():
  if not k.endswith('.gd'):continue
  before=(P/k).read_text().splitlines();after=(W/x['from']).read_text().splitlines()
  def counts(lines):
   out={'space':0,'tab':0,'mixed':0}
   for line in lines:
    if not line.strip():continue
    prefix=line[:len(line)-len(line.lstrip(' \t'))]
    if prefix:out['mixed' if ' ' in prefix and '\t' in prefix else 'space' if ' ' in prefix else 'tab']+=1
   return out
  a,b=counts(before),counts(after)
  need(b['mixed']==0 and not (b['space'] and b['tab']),'mixed GDScript indentation '+k)
  indentation[k]={'before':a,'after':b}
 checks=set(k for k in r['changed_source'] if k.endswith('.gd'))
 # Godot check-only cannot consume a shader as --script. Its exact owning
 # preloaded binder and actual route + match router are directly checked;
 # official editor import's shader errors are also explicit fatal gates.
 shader_owner={'frontier_r142_six_ground.gdshader':'frontier_r142_six_materials.gd'}
 for k in r['changed_source']:
  if k.endswith('.gdshader'):
   need(k in shader_owner,'new shader lane needs explicit exact owner '+k);checks.add(shader_owner[k])
 checks.update(['frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'])
 need(all(k in ts and k.endswith('.gd') for k in checks),'existing exact parser entries')
 copies=sum((P/k).stat().st_size for k in old if not immutable(k))
 minimum=copies+sum(x['bytes'] for x in r['changed_source'].values())+97*1024*1024
 dump(D/'seal.json',{'schema':'vc-r374-conditional-next-import-seal/1','source_only':True,'actual_materialization':False,'actual_import':False,'actual_raster':False,'public':False,'base_pins':BASE_PINS,'compose_receipt_sha256':R,'materialize_sha256':sha(D/'materialize.py'),'runner_sha256':sha(D/'run_exact_parser_import.py'),'seal_recipe_sha256':sha(D/'seal.py'),'source_files_sha256':r['expected_source_files_sha256'],'full_files_sha256':r['expected_pre_import_full_files_sha256'],'import_files_sha256':r['expected_import_files_sha256'],'required_direct_parser_checks':sorted(checks),'actual_source_only_indentation_audit':indentation,'verified_expected_counts':[2667,810,3569,1201],'new_raw_paths':0,'new_uid_paths':0,'new_source_paths':0,'minimum_workspace_clone_bytes':minimum,'available_workspace_at_seal_bytes':shutil.disk_usage(W).free,'actual_engine_executed':False,'runtime_commands_permitted_only_after_future_fresh_guard':True})
 print('R374_CONDITIONAL_SOURCE_SEAL',sha(D/'seal.json'),'fresh clone guard',minimum,'current free',shutil.disk_usage(W).free)
if __name__=='__main__':main()
