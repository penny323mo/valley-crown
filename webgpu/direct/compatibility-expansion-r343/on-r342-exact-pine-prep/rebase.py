from pathlib import Path
import hashlib,json,subprocess,tempfile
W=Path(__file__).resolve().parent
BASE=W.parent/'vc-r342-integrated-private-source'; P=BASE/'project'
LANE=W.parent/'vc-r343-six-pine-non-emissive-fallback-prep'; R340=W.parent/'vc-r340-integrated-six-rally-beech-dock-prep'
N='frontier_r332_six_pine_alpha.gd'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ex(p,s):assert h(p)==s,(p,h(p),s)
def load(p,s):ex(p,s);return json.loads(p.read_text())
def dump(n,v):p=W/n;p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');return h(p)
r=load(BASE/'actual-import-receipt.json','0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0')
l=load(LANE/'source-receipt.json','1433287addb2284592be435545be3885df8abbb81cb2a93dfad2489acff79b2b')
s=load(BASE/'actual-source-files.json',r['source_files_sha256']);f=load(BASE/'actual-full-files.json',r['full_files_sha256']);i=load(BASE/'actual-import-files.json',r['import_files_sha256']);u=load(BASE/'actual-uid-path-map-files.json',r['actual_uid_semantic_map_sha256'])
assert (len(s),len(f),len(i),len(u))==(2653,3555,810,1196)
assert r['actual_import_exit']==0 and r['actual_uid_changed']==r['actual_uid_removed']==0
assert all(f[k]==v for k,v in s.items()) and all(f[k]==v for k,v in i.items())
assert f['.godot/uid_cache.bin']==r['actual_post_uid_cache_sha256']
a={str(k.relative_to(P)):h(k) for k in P.rglob('*') if k.is_file()}
assert a==f,(len(a),set(a)^set(f),[k for k in a.keys()&f.keys() if a[k]!=f[k]][:20])
r340=json.loads((R340/'source-receipt.json').read_text())
pins={}
for k,v in l['critical_exact_source_pins'].items():
    if v!=s[k]:
        assert k in ('frontier_r293_six_woodland.gd','frontier_r46_parallel_fronts_view.gd')
        assert r340['changed_source'][k]['before']==v and r340['changed_source'][k]['after']==s[k]
    pins[k]={'original_R343_R336':v,'actual_R342':s[k]}
# Confirm the inherited route still calls exact R332 helpers in unchanged original positions.
old=(W.parent/'vc-r336-integrated-private-source/project/frontier_r293_six_woodland.gd').read_text()
new=(P/'frontier_r293_six_woodland.gd').read_text()
for line in ('const R332Pine=preload("res://frontier_r332_six_pine_alpha.gd")','var r332_pine=R332Pine.new()','\tr332_pine.reset()','\tif r332_pine.step(self,v):return','"r332_native_pine_fallback":r332_pine.receipt(self,v)'):
    assert old.count(line)==new.count(line)==1
for name in ('_r293_scope','_r293_stock'):
    assert old.split('func '+name+'(')[1].split('\nfunc ')[0]==new.split('func '+name+'(')[1].split('\nfunc ')[0]
old46=(W.parent/'vc-r336-integrated-private-source/project/frontier_r46_parallel_fronts_view.gd').read_text()
new46=(P/'frontier_r46_parallel_fronts_view.gd').read_text()
start=new46.index('# R337:')
end=new46.index('func exact_open_pad_fallback_active',start)
assert old46==new46[:start]+new46[end:]
change=l['forward_existing_source_changes'][N]
assert s[N]==f[N]==change['old'];ex(P/N,change['old']);ex(LANE/'project'/N,change['new'])
with tempfile.TemporaryDirectory(dir=W) as d:
    d=Path(d);(d/N).write_bytes((P/N).read_bytes())
    for filename,key,want in [('r343-forward.patch','source_patch_sha256','new'),('r343-inverse.patch','inverse_patch_sha256','old')]:
        patch=LANE/filename;ex(patch,l[key])
        p=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0','-i',str(patch)],cwd=d,capture_output=True,text=True)
        assert p.returncode==0,(p.stdout,p.stderr);ex(d/N,change[want])
s2=dict(s);f2=dict(f);s2[N]=f2[N]=change['new']
assert {k for k,v in s.items() if s2[k]!=v}=={N}=={k for k,v in f.items() if f2[k]!=v}
assert all(f2[k]==v for k,v in i.items()) and f2['.godot/uid_cache.bin']==f['.godot/uid_cache.bin']
assert s2[N+'.uid']==s[N+'.uid'] and len(u)==1196
sh=dump('expected-source-files.json',s2);fh=dump('expected-full-files.json',f2)
out={'schema':'vc-r343-exact-pine-on-actual-r342-source-only/1','sealed_original_lane_sha256':h(LANE/'source-receipt.json'),'base_actual_import_receipt_sha256':h(BASE/'actual-import-receipt.json'),'base_actual_source_sha256':r['source_files_sha256'],'base_actual_full_sha256':r['full_files_sha256'],'expected_source_sha256':sh,'expected_full_sha256':fh,'expected_source_count':len(s2),'expected_full_count':len(f2),'expected_import_count':len(i),'expected_import_files_sha256':r['import_files_sha256'],'expected_uid_count':len(u),'expected_uid_semantic_sha256':r['actual_uid_semantic_map_sha256'],'expected_preimport_uid_raw_sha256':r['actual_post_uid_cache_sha256'],'expected_new_uid':0,'actual_base_full_files_rehashed_exact':True,'exact_forward_inverse_patch_verified':True,'source_change':{N:change},'critical_pins':pins,'r293_exact_pine_call_scope_stock_preserved':True,'r46_exact_only_r337_rally_added':True,'forward_patch_sha256':l['source_patch_sha256'],'inverse_patch_sha256':l['inverse_patch_sha256'],'recipe_sha256':h(W/'rebase.py'),'actual_materialization':False,'actual_import':False,'actual_export':False,'actual_browser':False,'actual_raster':False,'actual_runtime':False,'remote':False}
print(dump('source-receipt.json',out),sh,fh)
