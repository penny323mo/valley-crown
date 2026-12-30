from pathlib import Path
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
 g=orig.read_text()
 # Static evidence exact generated APIs and actual MEMFS ownership behaviour.
 anchors={
  'no_threads':'godot.web.template_release.wasm32.nothreads.wasm',
  'startGame_network_preload':'this.preloadFile(pack, pack)',
  'preloaded_to_fs':"me.rtenv['copyToFS'](file.path, file.buffer)",
  'copy_to_fs_copies':'FS.writeFile(path,new Uint8Array(buffer))',
  'memfs_can_own':'node.contents=buffer.subarray(offset,offset+length);node.usedBytes=length;return length',
  'memfs_normal_copy':'node.contents=buffer.slice(offset,offset+length);node.usedBytes=length;return length',
  'write_file_can_own':'FS.write(stream,data,0,data.byteLength,undefined,opts.canOwn)',
  'start_call_main':"me.rtenv['callMain'](me.config.args)",
 }
 for k,needle in anchors.items():assert needle in g,k
 # Dedicated exact original pack method; no modification to general engine FS
 # copying, drag/drop, thread model, main loop, runtime state or native rules.
 shim=f'''let vcR99OwnedPackAttempted=false;Module["vcR99InstallVerifiedMainPack"]=async function(path,buffer){{
  if(vcR99OwnedPackAttempted)throw new Error("R99 already attempted immutable main pack");vcR99OwnedPackAttempted=true;
  const expectedPath="{packpath}",expectedSha="{packsha}",expectedBytes={packsize};
  if(path!==expectedPath||!(buffer instanceof ArrayBuffer)||buffer.byteLength!==expectedBytes||buffer.resizable===true||buffer===HEAP8.buffer)throw new Error("R99 exact owned pack input");
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",buffer)),x=>x.toString(16).padStart(2,"0")).join("");
  if(actual!==expectedSha)throw new Error("R99 reconstructed whole pack SHA mismatch");
  try{{FS.stat(path);throw new Error("R99 existing pack path refused")}}catch(e){{if(e.errno!==44)throw e}}
  try{{
   FS.writeFile(path,new Uint8Array(buffer),{{canOwn:true}});
   const node=FS.lookupPath(path,{{follow:true}}).node,stat=FS.stat(path);
   const same=!!node&&node.mount.type===MEMFS&&node.contents instanceof Uint8Array&&node.contents.buffer===buffer&&node.contents.byteOffset===0&&node.contents.byteLength===expectedBytes&&node.usedBytes===expectedBytes&&stat.size===expectedBytes;
   if(!same)throw new Error("R99 actual MEMFS ownership not observed; refuse duplicate-full fallback");
   return Object.freeze({{path,bytes:stat.size,sha256:actual,actualOwnedMemfsSameArrayBuffer:true,actualMemfsContentsBytes:node.usedBytes,noEnginePreloadQueue:true}});
  }}catch(e){{try{{FS.unlink(path)}}catch{{}}throw e}}
 }};
 '''
 g=change(g,'Module["copyToFS"]=GodotFS.copy_to_fs;', 'Module["copyToFS"]=GodotFS.copy_to_fs;'+shim)
 g=change(g,"Engine.prototype['copyToFS'] = Engine.prototype.copyToFS;","Engine.prototype['copyToFS'] = Engine.prototype.copyToFS;\n\t\tEngine.prototype['vcR99InstallVerifiedMainPack'] = function(path,buffer){if(!this.rtenv||typeof this.rtenv['vcR99InstallVerifiedMainPack']!=='function')throw new Error('R99 engine init required');return this.rtenv['vcR99InstallVerifiedMainPack'](path,buffer);};")
 # Dedicated exact WASM Response install; no direct WASM HTTP fallback.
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
 engine=O/(stem+'-'+hashlib.sha256(g.encode()).hexdigest()+'.js');engine.write_text(g)
 # Original native manifest identity preserved, new transport proof separate.
 m=json.loads((S/'native-only-manifest.json').read_text());assert m['pack']=={'path':packpath,'bytes':packsize,'sha256':packsha}
 mp=O/f'multipart-pck-{packsha}.json';mw=O/f'multipart-wasm-{wasmsha}.json'
 m['schema']='vc-r103-private-native-multipart-stage/1';m['multipart']={'path':mp.name,**pin(mp)};m['multipart_wasm']={'path':mw.name,**pin(mw)}
 m['transport']={'original_pck_logical_name':packpath,'single_full_pck_http_object':False,'single_full_wasm_http_object':False,'require_actual_owned_memfs_same_buffer':True,'actual_browser_transport_proof_pending':True}
 m['files']['runtime/r103-multipart-artifact.mjs']=pin(O/'runtime/r103-multipart-artifact.mjs')
 m['generated_engine_source']={'original_sha256':sha(orig),'patched':{'path':engine.name,**pin(engine)},'scope':'dedicated exact original WASM response + PCK adoption APIs only'}
 man_bytes=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode();man=O/('native-only-manifest-'+hashlib.sha256(man_bytes).hexdigest()+'.json');man.write_bytes(man_bytes)
 # Native boot: load/verify WASM and init (no callMain) before PCK allocation,
 # then reconstruct and transfer exact ownership, install native passive host,
 # and only then use Engine.start (never startGame / preload).
 b=(S/'runtime/native-only-boot.mjs').read_text()
 b=change(b,f"const MANIFEST_SHA='{original_manifest_sha}',MANIFEST_BYTES={original_manifest_bytes};",f"const MANIFEST_SHA='{sha(man)}',MANIFEST_BYTES={man.stat().st_size};")
 b=change(b,"bytes('native-only-manifest.json',",f"bytes('{man.name}',")
 b=change(b,f"m.schema==='{original_manifest_schema}'","m.schema==='vc-r103-private-native-multipart-stage/1'&&m.transport.require_actual_owned_memfs_same_buffer===true")
 b=change(b,"let latest=null,client=null,booted=false,state='native-loading',reason='';","let latest=null,client=null,booted=false,state='native-loading',reason='',multipartReceipt=null;")
 b=change(b,"renderer:'native_webgl2_only'","renderer:'native_webgl2_only',multipartReceipt")
 a="""  let pack=await bytes(p.path,p);
   const response=await Engine.load(m.stem,m.wasm.bytes);let w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');w=null;
   const admitted=installSpacingThreeHost(window,{actualSha256:p.sha256,routeProofSha256:m.native_art_proof_sha256,renderSourceSha256:m.passive_host_source_sha256},{onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}});
   ck(admitted.ok&&isSpacingRendererHostAdmitted(window)&&window[HOST]?.protocol===WIRE,'exact native packet transport only');client=admitted.client;
   // Never call any command, userOptIn, startupPrepare, lease, or overlay API.
   const e=new Engine(cfg);await e.init(m.stem);await e.preloadFile(pack,p.path);pack=null;"""
 z="""  const bounded=(promise,label,ms)=>new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('R99 bounded '+label+' expired; no retry')),ms);Promise.resolve(promise).then(v=>{clearTimeout(timer);resolve(v)},e=>{clearTimeout(timer);reject(e)});});
   // Actual engine init only; generated Engine.start is the callMain boundary.
   // Do not keep the cloned WASM verification array alive during PCK assembly.
   await bytes('runtime/r103-multipart-artifact.mjs',m.files['runtime/r103-multipart-artifact.mjs']);
   const {reconstructOriginalArtifact}=await import('./r103-multipart-artifact.mjs');
   const wasmRaw=await bytes(m.multipart_wasm.path,m.multipart_wasm),wasmParts=JSON.parse(new TextDecoder().decode(wasmRaw));
   ck(typeof Engine.vcR103LoadVerifiedWasm==='function','exact generated verified WASM API');
   let wasm=await reconstructOriginalArtifact({kind:'wasm',manifest:wasmParts,expected:m.wasm,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}}});
   let wasmReceipt;try{wasmReceipt=await Engine.vcR103LoadVerifiedWasm(m.stem,wasm);ck(wasmReceipt.sha256===m.wasm.sha256&&wasmReceipt.bytes===m.wasm.bytes&&wasmReceipt.actualVerifiedWasmResponseInstalled===true,'actual original verified WASM transport');}finally{wasm=null;}
   const e=new Engine(cfg);await bounded(e.init(m.stem),'engine init (before main)',120000);ck(typeof e.vcR99InstallVerifiedMainPack==='function','exact generated owned-pack API');
   const rawParts=await bytes(m.multipart.path,m.multipart),parts=JSON.parse(new TextDecoder().decode(rawParts));
   let pack=await reconstructOriginalArtifact({kind:'pck',manifest:parts,expected:p,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}multipartReceipt={...q,wasmReceipt,actualWholePackVerified:false};}});
   try{
    const adopted=await e.vcR99InstallVerifiedMainPack(p.path,pack);
    ck(adopted.path===p.path&&adopted.bytes===p.bytes&&adopted.sha256===p.sha256&&adopted.actualOwnedMemfsSameArrayBuffer===true,'actual verified original PCK ownership');
    multipartReceipt={...multipartReceipt,...adopted,actualWholePackVerified:true};
   }finally{pack=null;}
   const admitted=installSpacingThreeHost(window,{actualSha256:multipartReceipt.sha256,routeProofSha256:m.native_art_proof_sha256,renderSourceSha256:m.passive_host_source_sha256},{onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}});
   ck(admitted.ok&&isSpacingRendererHostAdmitted(window)&&window[HOST]?.protocol===WIRE,'exact native packet transport only');client=admitted.client;
   // Never call any command, userOptIn, startupPrepare, lease, overlay,
   // startGame or preloadFile; main pack already exists in exact MEMFS."""
 a="\n".join([a.split("\n")[0],*[line[1:] if line.startswith(" ") else line for line in a.split("\n")[1:]]]);b=change(b,a,z)
 b=change(b,"if(!navigator.serviceWorker?.controller","if(!navigator.serviceWorker?.controller") if 'if(!navigator.serviceWorker?.controller' in b else b
 b=change(b,"if(status)status.remove();booted=true;state='native-ready';","if(status)status.remove();booted=true;state='native-ready';if(new URL(location.href).searchParams.get('from-latest')==='1'){try{history.replaceState(null,'',new URL('index.html',root).href);multipartReceipt.latestUrlRestored=true;}catch{multipartReceipt.latestUrlRestored=false;}}")
 boot=O/'runtime'/('native-only-boot-'+hashlib.sha256(b.encode()).hexdigest()+'.mjs');boot.write_text(b)
 # Immutable entry path based on original exact new transport manifest + boot + engine.
 key=hashlib.sha256((sha(man)+sha(boot)+sha(engine)).encode()).hexdigest()
 entry=f'frontier-four-r{revision}-native-multipart-{key}.html'
 html=(S/v['stage_receipt']['entry']).read_text()
 html=change(html,sri(orig),sri(engine))
 html=change(html,'src="'+stem+'.js"','src="'+engine.name+'"')
 html=change(html,sri(S/'runtime/native-only-boot.mjs'),sri(boot))
 html=change(html,'src="runtime/native-only-boot.mjs"','src="runtime/'+boot.name+'"')
 (O/entry).write_text(html)
 pointer=O/'latest-native.json';pointer.write_text(json.dumps({'schema':'vc-native-current-entry/1','entry':entry,'entry_sha256':sha(O/entry),'entry_bytes':(O/entry).stat().st_size,'pack_sha256':packsha,'native_manifest_sha256':sha(man)},sort_keys=True,indent=2)+'\n')
 latest=O/'runtime/latest-native-entry.mjs'
 latest.write_text('''const need=(q,m)=>{if(!q)throw Error(m)};
 const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
 const root=new URL("../",import.meta.url),status=document.querySelector("#latest-status");
 try{
  need(isSecureContext&&crypto.subtle&&!navigator.serviceWorker?.controller,"偵測到舊快取控制，請用全新瀏覽器分頁重開");
  const u=new URL("latest-native.json",root);u.searchParams.set("fresh",Date.now()+"-"+Array.from(crypto.getRandomValues(new Uint8Array(8)),x=>x.toString(16).padStart(2,"0")).join(""));
  const f=await fetch(u,{cache:"no-store",credentials:"same-origin",redirect:"error"});need(f.ok&&f.url===u.href,"最新版本索引未能載入");
  const p=await f.json();need(p.schema==="vc-native-current-entry/1"&&/^frontier-four-r[0-9]+-native-(?:multipart|playable)-[a-f0-9]{64}\\.html$/.test(p.entry)&&/^[a-f0-9]{64}$/.test(p.entry_sha256)&&Number.isSafeInteger(p.entry_bytes)&&p.entry_bytes>0&&p.entry_bytes<128*1024,"最新版本索引格式錯誤");
  const e=new URL(p.entry,root);need(e.origin===location.origin&&e.pathname.startsWith(root.pathname),"版本路徑錯誤");
  const r=await fetch(e,{cache:"force-cache",credentials:"same-origin",redirect:"error"});need(r.ok&&r.url===e.href,"版本入口未能載入");const b=await r.arrayBuffer();need(b.byteLength===p.entry_bytes&&await sha(b)===p.entry_sha256,"版本入口內容不符");
  e.searchParams.set("from-latest","1");location.replace(e.href);
 }catch(e){status.textContent=String(e);}
 ''')
 (O/'index.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>霧谷王旗</title><link rel="apple-touch-icon" href="'+stem+'.apple-touch-icon.png"><style>body{margin:0;background:#141e1f;color:#ead6a2;display:grid;place-items:center;min-height:100svh;font:16px system-ui}main{text-align:center;padding:1.5rem}h1{font-size:clamp(28px,5vw,44px)}</style><main><h1>霧谷王旗</h1><p id="latest-status">正在核對最新戰場版本…</p></main><script type="module" src="runtime/latest-native-entry.mjs" integrity="'+sri(latest)+'" crossorigin="anonymous"></script></html>')
 old_skip={packpath,m['wasm']['path'],stem+'.js',v['stage_receipt']['entry'],'native-only-manifest.json','runtime/native-only-boot.mjs'}
 companions={n:p for n,p in v['stage_receipt']['files'].items() if n not in old_skip}
 assert all(p['bytes']<=8*1024*1024 for p in companions.values())
 r={'schema':'vc-r103-source-only-native-multipart-package/1','source_stage_sha256':v['stage_sha256'],'source_export_sha256':v['export_sha256'],'actual_native_receipt_sha256':v['native_sha256'],'actual_native_source_receipt_sha256':v['source_sha256'],'actual_native_scope':v['native_scope'],'original_pack':m['pack'],'original_wasm':m['wasm'],'generated_engine_static_evidence':anchors,'entry':entry,'entry_sha256':sha(O/entry),'immutable_manifest':man.name,'original_generated_engine_sha256':sha(orig),'original_companions':companions,'actual_pack_chunks_written':False,'actual_wasm_chunks_written':False,'actual_runtime':False,'actual_browser':False,'public':False,'files':{str(p.relative_to(O)):pin(p) for p in sorted(O.rglob('*')) if p.is_file()}}
 assert all(p['bytes']<=8*1024*1024 for p in r['files'].values())
 (D/'source-receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
 (D/'private-input-locations.json').write_text(json.dumps({k:v[k] for k in ('stage','export','native_receipt','source_receipt','stage_sha256','export_sha256','native_sha256','source_sha256')},indent=2,sort_keys=True)+'\n')
 print(entry,sha(D/'source-receipt.json'))
