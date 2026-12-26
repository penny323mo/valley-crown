"""Actual fresh Main exact additive private diagnostic source/marker. No remote."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,sys
assert len(sys.argv)==6
D=Path(__file__).resolve().parent;A,O=map(Path,sys.argv[1:3]);W=D.parent
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
c={'sha':sys.argv[3],'tree':{'sha':sys.argv[4]}};t={'sha':c['tree']['sha'],'tree':[json.loads(x) for x in A.read_text().splitlines()]};assert len(t['tree'])==int(sys.argv[5]) and all(q['type']!='tree' for q in t['tree'])
def tree(leaf):
 dirs=defaultdict(dict)
 for path,entry in leaf.items():
  q=Path(path);parent='' if str(q.parent)=='.' else str(q.parent);dirs[parent][q.name]=entry
  while parent:
   q=Path(parent);up='' if str(q.parent)=='.' else str(q.parent)
   if q.name not in dirs[up]:dirs[up][q.name]=('040000','tree','')
   parent=up
 for q in sorted(dirs,key=lambda x:(x.count('/')+bool(x)),reverse=True):
  raw=b''.join(mode.lstrip('0').encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha)for name,(mode,typ,sha)in sorted(dirs[q].items(),key=lambda z:z[0].encode()+(b'/' if z[1][1]=='tree' else b'')));digest=hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
  if q:
   pp=Path(q);up=''if str(pp.parent)=='.'else str(pp.parent);dirs[up][pp.name]=('040000','tree',digest)
  else:return digest
l={x['path']:(x['mode'],x['type'],x['sha'])for x in t['tree']if x['type']!='tree'};assert tree(l)==t['sha'];old=l.copy()
GBASE=W/'recovery-r209g-windows-live-webgpu-source';gp='.github/vc-artifact/civic-crossroads-r209g-windows-live-webgpu/'
assert l[gp+'dynamic-battle-scene.mjs'][2]==G((GBASE/'dynamic-battle-scene.mjs').read_bytes()) and H((GBASE/'dynamic-battle-scene.mjs').read_bytes())=='f9b49ea5c62b1fc4f7b99cb4ec3e8c3fda66ab4793d81d183b8d038576241cfd';assert l[gp+'actual-windows-webgpu-gate.json'][2]==G((D/'actual-windows-webgpu-gate.json').read_bytes())
assert H((D/'actual-r223-gpu-court-audit.json').read_bytes())=='3820b2ab2e231fac4559d31b9fb95a90065d668e1d2ae3eb7f8d389667b35710'
assert H((D/'actual-leaf-material-source-proof.json').read_bytes())=='e0cfa6810eae38f6f3a41c83ebc4fbceeabb6c1440a05cc2feb7d4408fcd59e6'
for n in ('native-artifact-pins.json','actual-windows-webgpu-gate.json','verify_exact_prior_gpu_transfer.py'):
 oldpath='.github/vc-artifact/civic-crossroads-r223-webgpu-fortified-court-visual/'+n
 assert l[oldpath][2]==G((D/n).read_bytes())
files={}
for line in (D/'SHA256SUMS').read_text().splitlines():
 sha,f=line.split('  ',1);b=(D/f).read_bytes();assert H(b)==sha;files[f]=b
files['SHA256SUMS']=(D/'SHA256SUMS').read_bytes();assert len(files)>=28
prefix='.github/vc-artifact/civic-crossroads-r226b-webgpu-foliage-optics-visual/'
marker=dump({'schema':'vc-r226-private-actual-webgpu-foliage-activation/1','private':True,'public':False,'playable':False,'checksum_manifest_sha256':H(files['SHA256SUMS']),'actual_r223_audit':H(files['actual-r223-gpu-court-audit.json']),'actual_cpu_leaf_source':H(files['actual-leaf-material-source-proof.json']),'scope':'same actual 4P current native packet, actual WebGPU source-verified physical foliage scattering old/new pair; private no live claim'})
O.mkdir(parents=True,exist_ok=False)
def step(name,rows):
 before=tree(l);els=[]
 for k,b in rows:assert k not in l;l[k]=('100644','blob',G(b));els.append({'path':k,'mode':'100644','type':'blob','content':b.decode()})
 req=dump({'repository_full_name':'penny323mo/valley-crown','base_tree_sha':before,'tree_elements':els});fn=name+'-request.json';(O/fn).write_bytes(req);return {'file':fn,'request_sha256':H(req),'base_tree':before,'target_tree':tree(l),'additions':len(rows),'replacements':0,'deletes':0,'leaf_count':len(l),'exact_paths_and_blobs':{k:G(b)for k,b in rows}}
payload=step('dormant-source',[(prefix+k,v)for k,v in sorted(files.items())]);flow=step('dormant-workflow',[('.github/workflows/reviewed-r226b-webgpu-foliage-optics-visual.yml',files['workflow.DORMANT.yml'])]);activate=step('sole-activation',[(prefix+'approved.json',marker)])
assert all(l[k]==v for k,v in old.items()) and len(l)==len(old)+len(files)+2
result={'schema':'vc-r226-actual-webgpu-foliage-private-lease-v1','actual_base_main':c['sha'],'actual_base_tree':t['sha'],'actual_base_leaves':len(old),'actual_recursive_readback_sha256':H(A.read_bytes()),'actual_source_manifest_sha256':H(files['SHA256SUMS']),'prior_actual_r223_audit_sha256':H(files['actual-r223-gpu-court-audit.json']),'actual_cpu_leaf_source_sha256':H(files['actual-leaf-material-source-proof.json']),'all_prior_exact':True,'payload':payload,'workflow':flow,'activation':activate,'private':True,'publish':False,'playable':False,'remote_writes':0}
(O/'lease.json').write_bytes(dump(result));print(H((O/'lease.json').read_bytes()),json.dumps(result,indent=2))
