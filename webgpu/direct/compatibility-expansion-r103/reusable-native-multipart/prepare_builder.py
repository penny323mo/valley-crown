from pathlib import Path
src=Path('/tmp/vc-r101-prep/r100-multipart-pck/build_source_overlay.py').read_text()
s=src[src.index('g=orig.read_text()'):]
s=s.replace("mp=O/f'multipart-{packsha}.json'","mp=O/f'multipart-pck-{packsha}.json';mw=O/f'multipart-wasm-{wasmsha}.json'")
s=s.replace("m['schema']='vc-r99-private-native-multipart-stage/1';m['multipart']={'path':mp.name,**pin(mp)}","m['schema']='vc-r103-private-native-multipart-stage/1';m['multipart']={'path':mp.name,**pin(mp)};m['multipart_wasm']={'path':mw.name,**pin(mw)}")
s=s.replace("'single_full_pck_http_object':False","'single_full_pck_http_object':False,'single_full_wasm_http_object':False")
s=s.replace("m['files']['runtime/r99-multipart-pack.mjs']=pin(O/'runtime/r99-multipart-pack.mjs')","m['files']['runtime/r103-multipart-artifact.mjs']=pin(O/'runtime/r103-multipart-artifact.mjs')")
s=s.replace("'scope':'dedicated exact original pack adoption API only'","'scope':'dedicated exact original WASM response + PCK adoption APIs only'")
anchor="engine=O/(stem+'-'+hashlib.sha256(g.encode()).hexdigest()+'.js');engine.write_text(g)"
replacement="""# Dedicated exact WASM Response install; no direct WASM HTTP fallback.
wasmshim=f'''let vcR103WasmAttempted=false;
 Engine.vcR103LoadVerifiedWasm=async function(basePath,buffer){{
  if(vcR103WasmAttempted||loadPromise!==null)throw new Error("R103 WASM source already attempted");vcR103WasmAttempted=true;
  if(basePath!=="{stem}"||!(buffer instanceof ArrayBuffer)||buffer.byteLength!=={wasmsize}||buffer.resizable===true)throw new Error("R103 exact WASM input");
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",buffer)),x=>x.toString(16).padStart(2,"0")).join("");
  if(actual!=="{wasmsha}")throw new Error("R103 original WASM SHA mismatch");
  loadPath=basePath;
  loadPromise=Promise.resolve(new Response(buffer,{{headers:{{"content-type":"application/wasm"}}}}));
  return Object.freeze({{sha256:actual,bytes:buffer.byteLength,actualVerifiedWasmResponseInstalled:true}});
 }};
 Engine['vcR103LoadVerifiedWasm']=Engine.vcR103LoadVerifiedWasm;
 '''
assert 'Engine.unload = function () {' in g
g=change(g,'Engine.unload = function () {',wasmshim+'Engine.unload = function () {')
"""+anchor
assert s.count(anchor)==1;s=s.replace(anchor,replacement)
# Replace exact old manifest pin with dynamic original stage verified values.
s=s.replace("765e18ba896dfd3a0fe0551433bf49c56f4df7043fd6ad7bc21bfb548c331403",'{original_manifest_sha}').replace('MANIFEST_BYTES=1788','MANIFEST_BYTES={original_manifest_bytes}')
s=s.replace('b=change(b,"const MANIFEST_SHA=','b=change(b,f"const MANIFEST_SHA=')
s=s.replace("vc-r100-private-native-only-stage/1","{original_manifest_schema}").replace('b=change(b,"m.schema===\'','b=change(b,f"m.schema===\'')
s=s.replace('vc-r99-private-native-multipart-stage/1','vc-r103-private-native-multipart-stage/1')
a="""  let response=await bounded(Engine.load(m.stem,m.wasm.bytes),'WASM load',120000);let w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');w=null;
  const e=new Engine(cfg);await bounded(e.init(m.stem),'engine init (before main)',120000);response=null;ck(typeof e.vcR99InstallVerifiedMainPack==='function','exact generated owned-pack API');
  await bytes('runtime/r99-multipart-pack.mjs',m.files['runtime/r99-multipart-pack.mjs']);
  const {reconstructOriginalPack}=await import('./r99-multipart-pack.mjs');
  const rawParts=await bytes(m.multipart.path,m.multipart),parts=JSON.parse(new TextDecoder().decode(rawParts));
  let pack=await reconstructOriginalPack({manifest:parts,expected:p,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}multipartReceipt={...q,actualWholePackVerified:false};}});"""
b="""  await bytes('runtime/r103-multipart-artifact.mjs',m.files['runtime/r103-multipart-artifact.mjs']);
  const {reconstructOriginalArtifact}=await import('./r103-multipart-artifact.mjs');
  const wasmRaw=await bytes(m.multipart_wasm.path,m.multipart_wasm),wasmParts=JSON.parse(new TextDecoder().decode(wasmRaw));
  ck(typeof Engine.vcR103LoadVerifiedWasm==='function','exact generated verified WASM API');
  let wasm=await reconstructOriginalArtifact({kind:'wasm',manifest:wasmParts,expected:m.wasm,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}}});
  let wasmReceipt;try{wasmReceipt=await Engine.vcR103LoadVerifiedWasm(m.stem,wasm);ck(wasmReceipt.sha256===m.wasm.sha256&&wasmReceipt.bytes===m.wasm.bytes&&wasmReceipt.actualVerifiedWasmResponseInstalled===true,'actual original verified WASM transport');}finally{wasm=null;}
  const e=new Engine(cfg);await bounded(e.init(m.stem),'engine init (before main)',120000);ck(typeof e.vcR99InstallVerifiedMainPack==='function','exact generated owned-pack API');
  const rawParts=await bytes(m.multipart.path,m.multipart),parts=JSON.parse(new TextDecoder().decode(rawParts));
  let pack=await reconstructOriginalArtifact({kind:'pck',manifest:parts,expected:p,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}multipartReceipt={...q,wasmReceipt,actualWholePackVerified:false};}});"""
assert s.count(a)==1;s=s.replace(a,b)
s=s.replace("entry=f'frontier-four-r101-native-multipart-{key}.html'","entry=f'frontier-four-r{revision}-native-multipart-{key}.html'")
s=s.replace("html=(S/'frontier-four-r100-native-playable-private.html').read_text()","html=(S/v['stage_receipt']['entry']).read_text()")
a=s.index("r={'schema':'vc-r99-source-only-multipart-pck-overlay/1'")
s=s[:a]+"""old_skip={packpath,m['wasm']['path'],stem+'.js',v['stage_receipt']['entry'],'native-only-manifest.json','runtime/native-only-boot.mjs'}
companions={n:p for n,p in v['stage_receipt']['files'].items() if n not in old_skip}
assert all(p['bytes']<=8*1024*1024 for p in companions.values())
r={'schema':'vc-r103-source-only-native-multipart-package/1','source_stage_sha256':v['stage_sha256'],'source_export_sha256':v['export_sha256'],'actual_native_receipt_sha256':v['native_sha256'],'actual_native_source_receipt_sha256':v['source_sha256'],'actual_native_scope':v['native_scope'],'original_pack':m['pack'],'original_wasm':m['wasm'],'generated_engine_static_evidence':anchors,'entry':entry,'entry_sha256':sha(O/entry),'immutable_manifest':man.name,'original_generated_engine_sha256':sha(orig),'original_companions':companions,'actual_pack_chunks_written':False,'actual_wasm_chunks_written':False,'actual_runtime':False,'actual_browser':False,'public':False,'files':{str(p.relative_to(O)):pin(p) for p in sorted(O.rglob('*')) if p.is_file()}}
assert all(p['bytes']<=8*1024*1024 for p in r['files'].values())
(D/'source-receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\\n')
(D/'private-input-locations.json').write_text(json.dumps({k:v[k] for k in ('stage','export','native_receipt','source_receipt','stage_sha256','export_sha256','native_sha256','source_sha256')},indent=2,sort_keys=True)+'\\n')
print(entry,sha(D/'source-receipt.json'))
"""
head="""from pathlib import Path
import hashlib,json,re,base64
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def change(s,a,b):
 assert s.count(a)==1,a[:100];return s.replace(a,b,1)
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def build(v,O,revision):
 D=O.parent;S=Path(v['stage']);m=v['manifest'];stem=m['stem'];packsha=m['pack']['sha256'];packpath=m['pack']['path'];packsize=m['pack']['bytes'];wasmsha=m['wasm']['sha256'];wasmsize=m['wasm']['bytes']
 original_manifest_sha=sha(S/'native-only-manifest.json');original_manifest_bytes=(S/'native-only-manifest.json').stat().st_size;original_manifest_schema=m['schema']
 orig=S/(stem+'.js')
 assert sha(orig)=='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981'
"""
out=Path('/tmp/vc-r103-prep/reusable-native-multipart/build_sources.py')
out.write_text(head+'\n'.join(' '+x if x else '' for x in s.splitlines())+'\n')
