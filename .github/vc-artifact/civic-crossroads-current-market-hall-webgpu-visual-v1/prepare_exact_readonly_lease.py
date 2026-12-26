"""Actual fresh Main exact additive private diagnostic source/marker. No remote."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,sys
assert len(sys.argv)==6
D=Path(__file__).resolve().parent;A,O=map(Path,sys.argv[1:3]);W=D.parent.parent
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
assert H((D/'independent-actual-webgpu-contact-audit.json').read_bytes())=='f749e6512f8b58d8783e8527a76ee3b435e20ac603dfd92fb115e6817eb64b70'
assert H((D/'actual-native-market-pins.json').read_bytes())=='bf02f67df77be5b8463513d7eee4dc9b1250993ba8922b556031662af136af27'
assert H((D/'actual-paid-market-source-fit-proof.json').read_bytes())=='fb8e92b06b135e99f6a71ad172202cfc9284dac6f8fcd7f656ecf37f6bb4ea78'
assert l['.github/vc-artifact/civic-crossroads-current-market-hall-paid-native-v1b/source-pins.json'][2]==G((D.parent/'native-proof-retry/source-pins.json').read_bytes())
files={}
for line in (D/'SHA256SUMS').read_text().splitlines():
 sha,f=line.split('  ',1);b=(D/f).read_bytes();assert H(b)==sha;files[f]=b
files['SHA256SUMS']=(D/'SHA256SUMS').read_bytes();assert len(files)>=28
prefix='.github/vc-artifact/civic-crossroads-current-market-hall-webgpu-visual-v1/'
marker=dump({'schema':'vc-private-actual-webgpu-paid-market-hall-activation/1','private':True,'public':False,'playable':False,'checksum_manifest_sha256':H(files['SHA256SUMS']),'actual_market_native_pins':H(files['actual-native-market-pins.json']),'actual_market_source_fit':H(files['actual-paid-market-source-fit-proof.json']),'scope':'same genuine paid market tick751 current native packet actual matched WebGPU original/new architectural role; no live/public'})
O.mkdir(parents=True,exist_ok=False)
def step(name,rows):
 before=tree(l);els=[]
 for k,b in rows:assert k not in l;l[k]=('100644','blob',G(b));els.append({'path':k,'mode':'100644','type':'blob','content':b.decode()})
 req=dump({'repository_full_name':'penny323mo/valley-crown','base_tree_sha':before,'tree_elements':els});fn=name+'-request.json';(O/fn).write_bytes(req);return {'file':fn,'request_sha256':H(req),'base_tree':before,'target_tree':tree(l),'additions':len(rows),'replacements':0,'deletes':0,'leaf_count':len(l),'exact_paths_and_blobs':{k:G(b)for k,b in rows}}
payload=step('dormant-source',[(prefix+k,v)for k,v in sorted(files.items())]);flow=step('dormant-workflow',[('.github/workflows/reviewed-current-market-hall-webgpu-visual-v1.yml',files['workflow.DORMANT.yml'])]);activate=step('sole-activation',[(prefix+'approved.json',marker)])
assert all(l[k]==v for k,v in old.items()) and len(l)==len(old)+len(files)+2
result={'schema':'vc-paid-market-hall-webgpu-private-lease-v1','actual_base_main':c['sha'],'actual_base_tree':t['sha'],'actual_base_leaves':len(old),'actual_recursive_readback_sha256':H(A.read_bytes()),'actual_source_manifest_sha256':H(files['SHA256SUMS']),'actual_native_market_pins_sha256':H(files['actual-native-market-pins.json']),'actual_native_market_source_fit_sha256':H(files['actual-paid-market-source-fit-proof.json']),'all_prior_exact':True,'payload':payload,'workflow':flow,'activation':activate,'private':True,'publish':False,'playable':False,'remote_writes':0}
(O/'lease.json').write_bytes(dump(result));print(H((O/'lease.json').read_bytes()),json.dumps(result,indent=2))
