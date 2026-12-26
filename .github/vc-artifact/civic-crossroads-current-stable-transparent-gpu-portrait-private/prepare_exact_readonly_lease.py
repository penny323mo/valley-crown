from pathlib import Path
from collections import defaultdict
import json,hashlib,sys
assert len(sys.argv)==6
D=Path(__file__).resolve().parent;A,O=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest();J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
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
  raw=b''.join(mode.lstrip('0').encode()+b' '+name.encode()+bytes([0])+bytes.fromhex(sha)for name,(mode,typ,sha)in sorted(dirs[q].items(),key=lambda z:z[0].encode()+(b'/' if z[1][1]=='tree' else b'')));digest=hashlib.sha1(b'tree '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
  if q:
   pp=Path(q);up=''if str(pp.parent)=='.'else str(pp.parent);dirs[up][pp.name]=('040000','tree',digest)
  else:return digest
l={x['path']:(x['mode'],x['type'],x['sha'])for x in t['tree']};assert tree(l)==t['sha'];old=l.copy()
# Current exact combined source donor in Main must remain unchanged.
prior='.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-lf-private/'
prior_expected={'SHA256SUMS': '6e638d0a3c6c884afb119116bf77a20776af74ae', 'actual-prebrowser-crlf-only-hold.json': 'a4761f5a4f760893a6f5823cf180d724ea2e5955', 'actual-prior-art-source-gates.json': 'ec1541910a881ea1395076317cda66da098c7f16', 'actual-prior-recovery-scope.json': '7a2d9fe1cf62a11752379e333001cde0559391e8', 'actual-prior-selected-pair.json': 'f2e668f30f1174f7cf3e10263a54290177ce75a7', 'actual-prior-static-scope.json': '1813a75145d94d9c642970e5c5b0fbc8c280810f', 'actual-private-candidate-pin.json': '67c6f68ddad694fbfb7215f74b757cb14bb6c265', 'actual-safe-baseline-materialization.json': '3ecd20652162bcd6dcb8c9cee270efea3b69d5aa', 'actual-safe-transfer-audit.json': '2f4cc52be0854eea59f6e82a9b2584f4ed8bba22', 'actual-safe-transfer-manifest.json': '08c2c64a188cff791a320faf4570a264fa18f913', 'bind-private-static-candidate.py': '1e68d5b42961e4d833f8fad83aaa9def294f7547', 'build-exact-static.py': '3085dea58d2bf47ed8664bbce01684a4f7a7f702', 'full-raw-static-controls.cjs': '621cbf92f31e87531ef5aa28738312bc36e8983d', 'independent-actual-candidate-byte-audit.json': '834043ebeb1b891f0acdbca51fe476cb21677e0d', 'overlay/index.html': '7d17cf522b19383da93e78bdcf3f187170976e59', 'overlay/runtime/battle-console-portraits.mjs': 'b5b85f6fa1f612c4b4f405f0f453e72140cc43ef', 'overlay/runtime/current-nonwood-stock-pilot.mjs': 'a889b81db2d435e84dadd57b90dc5c1e96dafe28', 'overlay/runtime/current-terrain-pbr-r193.mjs': 'fe24551e206337b76ab7dd7231634ae8c4c3faac', 'overlay/runtime/current-terrain-tufts.mjs': 'c45f3562efac38e8b92ae83a39f8dc296eef70ff', 'overlay/runtime/current-woods-pilot.mjs': 'ed229f1241c8198090f4b8894a4ba0c43e48199e', 'overlay/runtime/dynamic-battle-scene.mjs': '5f3a19e1a91c78c66523566256858cc918499bc2', 'overlay/runtime/hosted-integrate.mjs': '34105fea6cf8e5e2a476103fd4a23fe7c9786d9c', 'overlay/runtime/mature-fortress-court.mjs': '1e786eb0093b568adf8fb9a6f46f4b59459c1cc0', 'overlay/runtime/mature-fortress-geometry.mjs': '8f853540fbce9a8c895fd77e883090f4fb53e941', 'overlay/runtime/premium-console-presentation.mjs': '6668239a501b54f14996d93f335291b60da0fbdd', 'overlay/runtime/premium-current-console.css': 'c823e82218f73a28cb72ebd9984972d5a8390618', 'overlay/runtime/tevy-pilot.mjs': '76b689c61b1a4d06ff1aad5b693aefd8703c8c7d', 'overlay/runtime/verified-command-portraits.mjs': 'f280b909363e733eedcda0efbc5e3d9d28f960c6', 'overlay/vc-launch.js': '2dbc77d868de84d2a429e5567294d115dbc5e60f', 'run-static-no-injection.cjs': '4405c94b52b40ddc98b16f215d763cdc96fa388a', 'source-proposal.json': '5102097447220e4e15ab0268a3c4108d905630a2', 'static-package-materialization.json': '3ecd20652162bcd6dcb8c9cee270efea3b69d5aa', 'static-source/index.html': 'd1418c42cb01b2d74364fda30dbf55f782b63cd4', 'static-source/runtime/crossroads-entry-title-host.mjs': '0d4ac625829ccdb3a38619f31a5d78f6c16bb8ab', 'static-source/runtime/crossroads-title-host.mjs': '2e75cc8e68fc598b2ad4553686ebd271fcf9bfc2', 'static-source/runtime/crossroads-title.css': '6816d7b63b3de2b52c1923a947805ad69a0dc390', 'static-source/runtime/static-loading.css': '173abc5b618af7b99ef1807592d289147b721ea4', 'static-source/vc-launch.js': '377f512da3bd67f1dffd784bb8cbccbd1ee23473', 'static-source/vc-static-config.js': '7525dd9c509d734b8afdcbe5a630b171a23658c6', 'verify-transfer.py': '45352d926a0c3e3c4d606a80d57fcd833d850b19'}
assert all(l[prior+k][2]==v for k,v in prior_expected.items()),"actual exact combined LF base source"
files={}
for line in (D/'SHA256SUMS').read_text().splitlines():
 sha,n=line.split('  ',1);b=(D/n).read_bytes();assert H(b)==sha;files[n]=b
files['SHA256SUMS']=(D/'SHA256SUMS').read_bytes();assert len(files)==11
prefix='.github/vc-artifact/civic-crossroads-current-stable-transparent-gpu-portrait-private/'
marker=dump({'schema':'vc-current-stable-transparent-gpu-portrait-private/1','private':True,'public':False,'gameplay_screenshot':False,'checksum_manifest_sha256':H(files['SHA256SUMS']),'prior_studio_hold_sha256':H(files['prior-studio-hold.json']),'scope':'Exact qualified paid stable mesh, source studio transparency only, original failure and distinct offscreen GPU readback. No gameplay or publication.'})
O.mkdir(parents=True,exist_ok=False)
def step(name,rows):
 before=tree(l);els=[]
 for k,b in rows:
  assert k not in l;l[k]=('100644','blob',G(b));els.append({'path':k,'mode':'100644','type':'blob','content':b.decode()})
 req=dump({'repository_full_name':'penny323mo/valley-crown','base_tree_sha':before,'tree_elements':els});fn=name+'-request.json';(O/fn).write_bytes(req);return {'file':fn,'request_sha256':H(req),'base_tree':before,'target_tree':tree(l),'additions':len(rows),'replacements':0,'deletes':0,'leaf_count':len(l),'exact_paths_and_blobs':{k:G(b)for k,b in rows}}
payload=step('dormant-source',[(prefix+k,v)for k,v in sorted(files.items())]);flow=step('dormant-workflow',[('.github/workflows/reviewed-current-stable-transparent-gpu-portrait-private.yml',files['workflow.DORMANT.yml'])]);activate=step('sole-activation',[(prefix+'approved.json',marker)])
assert all(l[k]==v for k,v in old.items()) and len(l)==len(old)+len(files)+2
result={'schema':'vc-current-stable-transparent-gpu-portrait-lease/1','actual_base_main':c['sha'],'actual_base_tree':t['sha'],'actual_base_leaves':len(old),'actual_recursive_readback_sha256':H(A.read_bytes()),'actual_source_manifest_sha256':H(files['SHA256SUMS']),'all_prior_exact':True,'payload':payload,'workflow':flow,'activation':activate,'private':True,'publish':False,'playable':False,'remote_writes':0}
(O/'lease.json').write_bytes(dump(result));print(H((O/'lease.json').read_bytes()),json.dumps(result,indent=2))
