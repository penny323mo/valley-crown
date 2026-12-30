"""Detached source-only transform against exact R55 route+engine bytes.
Never modifies R55 stage or public files. Rebase on new admitted route only with
new whole source pins; no blind replacement or mutation of engine authority."""
from pathlib import Path
import hashlib,json,base64
HERE=Path(__file__).resolve().parent
STAGE=Path('/tmp/vc-r55-parallel-private')
ENGINE='frontier-parallel-r46'
WASM_SHA='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'
WASM_SIZE=37700666
PINS={
 'frontier-six-r55-parallel-visual-pilot.html':'908a0413e8156593d110fba5ce007c5b05a73cb7ad0a34ab80c79c4949dcfdaa',
 ENGINE+'.js':'e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981',
 'runtime/boot_verified_parallel_r55_visual.mjs':'0d224c430800b9356001ff1f414dff2955ad89ac2b34794e9f92961e9c5bc699',
 'runtime/compatibility-parallel-scene-r55-visual.mjs':'a5615ec8f77f47b12b101acacc09b8f177c390318c346d41edaa23f3150586f6',
 'runtime/compatibility-parallel-host-r55-visual.mjs':'a9b0c60e4c948920521778cb31d51dc8f4938d969de3dc2c0eacb6e063f700d0',
}
FRESH=Path('/tmp/vc-r53-prep/latest-entry/overlay-final/fresh_entry.py')
FRESH_SHA='795d21fe6bf3f2b19243524a201c6d45ce49d4c082f383f7858b9244e34086b8'
NEW_ENGINE=ENGINE+'-verified-cache-r56.js'
NEW_ROUTE='frontier-six-r56-parallel-cached-pilot.html'
NEW_BOOT='boot_verified_parallel_r56_cached.mjs'
NEW_HOST='compatibility-parallel-host-r56-cached.mjs'
NEW_SCENE='compatibility-parallel-scene-r56-cached.mjs'
def sha(b):return hashlib.sha256(b).hexdigest()
def once(s,old,new):
 assert s.count(old)==1, f'anchor count {s.count(old)}: {old[:100]}'
 return s.replace(old,new)
def transform_engine(s,*,stem=ENGINE,wasm_sha=WASM_SHA,wasm_size=WASM_SIZE):
 # exact source bytes and independent wasm bytes pinned by calling stage. No
 # replacement of native wasm, PCK, generated authority or emscripten internals.
 previous='''\tEngine.load = function (basePath, size) {
\t\tif (loadPromise == null) {
\t\t\tloadPath = basePath;
\t\t\tloadPromise = preloader.loadPromise(`${loadPath}.wasm`, size, true);
\t\t\trequestAnimationFrame(preloader.animateProgress);
\t\t}
\t\treturn loadPromise;
\t};'''
 new=f'''\t// R56 additive verified-only load lane. Never fetch/retry WASM implicitly.
\tEngine.load = function (basePath) {{
\t\tif (loadPromise == null || basePath !== loadPath) throw Error('HOLD R56 explicit exact WASM admission required');
\t\treturn loadPromise;
\t}};
\tEngine.loadVerifiedWasm = function (basePath, buffer) {{
\t\tif (loadPromise != null || initPromise != null || basePath !== {json.dumps(stem)} ||
\t\t\t!(buffer instanceof ArrayBuffer) || buffer.byteLength !== {wasm_size} || !globalThis.crypto?.subtle ||
\t\t\tnavigator.serviceWorker?.controller) throw Error('HOLD R56 exact verified WASM context');
\t\tloadPath = basePath;
\t\t// Copy to immutable Blob before async hash, never expose mutable verified buffer.
\t\tconst bytes = new Blob([buffer], {{type:'application/wasm'}});
\t\tloadPromise = (async()=>{{
\t\t\tconst got = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await bytes.arrayBuffer())),x=>x.toString(16).padStart(2,'0')).join('');
\t\t\tif(got !== {json.dumps(wasm_sha)} || navigator.serviceWorker?.controller) throw Error('HOLD R56 exact WASM mismatch');
\t\t\treturn new Response(bytes, {{status:200,headers:{{'Content-Type':'application/wasm','Content-Length':String(bytes.size)}}}});
\t\t}})();
\t\treturn loadPromise;
\t}};'''
 s=once(s,previous,new)
 s=once(s,"\t\tEngine.prototype['load'] = Engine.load;","\t\tEngine.prototype['load'] = Engine.load;\n\t\tEngine.prototype['loadVerifiedWasm'] = Engine.loadVerifiedWasm;")
 s=once(s,"\tSafeEngine['load'] = Engine.load;","\tSafeEngine['load'] = Engine.load;\n\tSafeEngine['loadVerifiedWasm'] = Engine.loadVerifiedWasm;")
 # Native start() uses a preloaded PCK buffer, never engine.startGame. Further
 # enforce no direct string preloader escape or SW registration on this route.
 s=once(s,"\t\t\tpreloadFile: function (file, path) {\n\t\t\t\treturn preloader.preload(file, path, this.config.fileSizes[file]);","\t\t\tpreloadFile: function (file, path) {\n\t\t\t\tif (typeof file === 'string') return Promise.reject(new Error('HOLD R56 explicit preverified native bytes required'));\n\t\t\t\treturn preloader.preload(file, path, this.config.fileSizes[file]);")
 s=once(s,"\t\t\t\t\t\tme.installServiceWorker();","\t\t\t\t\t\t// R56 never installs a service worker.")
 old='''\t\t\tinstallServiceWorker: function () {
\t\t\t\tif (this.config.serviceWorker && 'serviceWorker' in navigator) {
\t\t\t\t\ttry {
\t\t\t\t\t\treturn navigator.serviceWorker.register(this.config.serviceWorker);
\t\t\t\t\t} catch (e) {
\t\t\t\t\t\treturn Promise.reject(e);
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\treturn Promise.resolve();
\t\t\t},'''
 s=once(s,old,"\t\t\tinstallServiceWorker: function () { return Promise.reject(new Error('HOLD R56 service workers not permitted')); },")
 return s
def transform_scene(s):
 s=once(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {verifiedAssetCacheFor,cacheEligibleURL} from './verified-immutable-bytes-r56.mjs';")
 return once(s," const r=await fetch(u,{cache:'no-store'});need(r.ok&&new URL(r.url).href===u.href,'exact asset HTTP');"," if(cacheEligibleURL(u))return verifiedAssetCacheFor(new URL('../',import.meta.url)).read(u,{sha256:row.sha256,bytes:row.bytes});\n const r=await fetch(u,{cache:'no-store',redirect:'error',credentials:'same-origin'});need(r.ok&&new URL(r.url).href===u.href,'exact asset HTTP');")
def transform_boot(s,*,stem=ENGINE,wasm_sha=WASM_SHA,wasm_size=WASM_SIZE):
 s=once(s,"from './compatibility-parallel-host-r55-visual.mjs'","from './"+NEW_HOST+"'")
 s=once(s,"const hex=bytes=>","import {verifiedAssetCacheFor,readFreshPinnedManifest} from './verified-immutable-bytes-r56.mjs';\nconst hex=bytes=>")
 start=s.index('async function verifiedBytes(')
 end=s.index('export async function bootVerifiedParallel',start)
 s=s[:start]+s[end:]
 s=once(s,"const mb=await verifiedBytes(sameOriginURL('parallel-pilot-manifest-r46.json',here),EXPECTED_MANIFEST_SHA);","const cache=verifiedAssetCacheFor(here);\n const mb=await readFreshPinnedManifest({scope:here,url:sameOriginURL('parallel-pilot-manifest-r46.json',here),sha256:EXPECTED_MANIFEST_SHA});")
 s=once(s,"const bytes=await verifiedBytes(sameOriginURL(m.pack.path,here),m.pack.sha256,m.pack.bytes);","const bytes=await cache.read(sameOriginURL(m.pack.path,here),{sha256:m.pack.sha256,bytes:m.pack.bytes});")
 s=once(s,"await engine.init(m.executable);",f"""if(m.executable!=={json.dumps(stem)}||typeof engine.loadVerifiedWasm!=='function')throw Error('HOLD R56 verified-only engine missing');
 const wasm=await cache.read(sameOriginURL(m.executable+'.wasm',here),{{sha256:{json.dumps(wasm_sha)},bytes:{wasm_size}}});
 await engine.loadVerifiedWasm(m.executable,wasm);
 await engine.init(m.executable);""")
 # Expose receipts only, not cache or byte controls.
 s=once(s,"await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path});","await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path});\n Object.defineProperty(window,'ValleyCrownVerifiedCacheReadbackR56',{value:()=>cache.receipt(),writable:false,configurable:false});")
 return s
def transform_html(s,engine_bytes):
 integrity=base64.b64encode(hashlib.sha256(engine_bytes).digest()).decode()
 s=once(s,f'<script src="{ENGINE}.js"></script>',f'<script src="{NEW_ENGINE}" integrity="sha256-{integrity}" crossorigin="anonymous"></script>')
 anchor="\tif (missing.length !== 0) {"
 start=s.index(anchor);end=s.index("\n\t} else {\n\t\tsetStatusMode('progress');",start)
 s=s[:start]+'''\tif(navigator.serviceWorker?.controller) {
\t\tdisplayFailureNotice('HOLD: service worker controls this route; cannot prove latest version.');
\t} else if (missing.length !== 0) {
\t\tdisplayFailureNotice('Error\\nThe following features required to run Godot projects on the Web are missing:\\n'+missing.join('\\n'));'''+s[end:]
 s=once(s,"./runtime/boot_verified_parallel_r55_visual.mjs","./runtime/"+NEW_BOOT)
 return s
def transform_latest(s):
 # Add two launcher checks. No root/index caching, no worker unregister, no
 # fallback to a possibly stale cached entry or automatic reload loop.
 s=once(s,'        const url = new URL("latest.json", root);','        if(navigator.serviceWorker?.controller)throw Error("HOLD controlled route");\n        const url = new URL("latest.json", root);')
 s=once(s,'        latest = candidate;','        if(navigator.serviceWorker?.controller)throw Error("HOLD controlled route");\n        latest = candidate;')
 return s
def main():
 out=HERE/'detached';out.mkdir(exist_ok=True)
 rows={}
 src={}
 for name,d in PINS.items():
  p=STAGE/name;b=p.read_bytes();assert sha(b)==d,name;src[name]=b.decode()
 b=(STAGE/(ENGINE+'.wasm')).read_bytes();assert len(b)==WASM_SIZE and sha(b)==WASM_SHA;del b
 eb=transform_engine(src[ENGINE+'.js']).encode()
 files={
 NEW_ENGINE:eb,
 NEW_ROUTE:transform_html(src['frontier-six-r55-parallel-visual-pilot.html'],eb).encode(),
 'runtime/'+NEW_BOOT:transform_boot(src['runtime/boot_verified_parallel_r55_visual.mjs']).encode(),
 'runtime/'+NEW_HOST:once(src['runtime/compatibility-parallel-host-r55-visual.mjs'],'compatibility-parallel-scene-r55-visual.mjs',NEW_SCENE).encode(),
 'runtime/'+NEW_SCENE:transform_scene(src['runtime/compatibility-parallel-scene-r55-visual.mjs']).encode(),
 'runtime/verified-immutable-bytes-r56.mjs':(HERE/'verified-immutable-bytes-r56.mjs').read_bytes(),
 }
 # Keep launcher as source-only overlay, not a deployable site root.
 fresh=FRESH.read_bytes();assert sha(fresh)==FRESH_SHA
 files['launcher-source-overlay/fresh_entry.py']=transform_latest(fresh.decode()).encode()
 for name,b in files.items():
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  rows[name]={'bytes':len(b),'sha256':sha(b)}
 r={'scope':'detached additive source only; no browser/native/export/push/public','input_pins':PINS,'input_wasm':{'sha256':WASM_SHA,'bytes':WASM_SIZE},'input_fresh_launcher_sha256':FRESH_SHA,'added':rows}
 (HERE/'apply-result.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
