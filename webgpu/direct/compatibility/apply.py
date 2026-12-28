#!/usr/bin/env python3
"""Build an isolated compatibility research entry, never replace the WebGPU route."""
from pathlib import Path
import argparse,hashlib,json
BASE='c14898ce7504ebd527a98dc7d48853fcf9b20bcf5fc0f6076e374931f0a8a75c'
HERE=Path(__file__).resolve().parent
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected anchor '+a[:60])
 return s.replace(a,b,1)
def apply(root):
 manifest=root/'manifest.json'; package=root/'package';raw=manifest.read_bytes()
 if rec(raw)['sha256']!=BASE:raise ValueError('not exact pinned base')
 m=json.loads(raw)
 if {p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}!=set(m['files']):raise ValueError('not exact closure')
 for name,r in m['files'].items():
  if rec((package/name).read_bytes())!=r:raise ValueError('bad base '+name)
 launcher=(package/'vc-launch.js').read_text(); html=(package/'index.html').read_text(); hosted=(package/'runtime/hosted-integrate.mjs').read_text();console=(package/'runtime/battle-console-portraits.mjs').read_text()
 # Copy exact original native bridge and menu closures. This is a distinct
 # explicit backend arm. Original runtime/launch/proof and native save wiring
 # are not changed. Run only on isolated loopback origin, fresh test profile.
 launcher=once(launcher,'const cfg=window.ValleyCrownStaticConfig;',"""if(!['127.0.0.1','localhost'].includes(location.hostname))throw Error('Private compatibility research is loopback only');
const cfg=window.ValleyCrownStaticConfig;""")
 launcher=once(launcher,'if(!navigator.gpu)throw Error("WebGPU unsupported; this candidate has no admitted fallback");','if(!document.createElement("canvas").getContext("webgl2"))throw Error("Compatibility research requires actual WebGL2");')
 marker=' const [c,b,a]=await Promise.all([exactJSON("assembled-catalog.json")'
 end=' if(client.snapshot.native_viewport_recovery?.profile'
 a=launcher.index(marker,launcher.index('async function begin(s)'));b=launcher.index(end,a)
 launcher=launcher[:a]+(HERE/'open-compat.fragment.js').read_text()+launcher[b:]
 launcher=once(launcher,'e.actual_backend===cfg.backend&&e;','e.actual_backend==="webgl2"&&e;')
 launcher=once(launcher,'gpu.actual_backend!=="webgpu"||gpu.actual_gpu_queue_completed!==true','gpu.actual_backend!=="webgl2"||gpu.webgl2_context_confirmed!==true')
 launcher=once(launcher,'log("actual-matched-visible-frame",{session:sid,tick:frozenTick,sequence:matched.sequence,backend:gpu.actual_backend,actual_gpu_queue_completed:true});','log("actual-matched-compatibility-visible-frame",{session:sid,tick:frozenTick,sequence:matched.sequence,backend:gpu.actual_backend,webgl2_context_confirmed:true,public:false});')
 launcher=once(launcher,'scope:"Timber4",backend:cfg.backend','scope:"Timber4 compatibility",backend:"webgl2"')
 launcher=once(launcher,'async function handleSnapshot(s){if(!navigator.gpu)return;','async function handleSnapshot(s){')
 launcher=once(launcher,'if(!navigator.gpu){fatal=true;overlay("此瀏覽器未支援 WebGPU。此測試版不會將舊引擎當成新版顯示。",true,false);drawLease.native("failed");}','if(!document.createElement("canvas").getContext("webgl2")){fatal=true;overlay("此裝置沒有 WebGL2。",true,false);drawLease.native("failed");}')
 launcher=launcher.replace('正在載入全新 3D 戰場…','正在載入相容性研究戰場（WebGL2）…')
 launcher=launcher.replace('makeStaticEntryTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:cfg.backend','makeStaticEntryTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:"webgl2"')
 launcher=launcher.replace('makeStaticCrossroadsTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:cfg.backend','makeStaticCrossroadsTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:"webgl2"')
 # Separate integrator, same safe recovery behavior; *no* fake renderer or
 # edits to old WebGPU gate. Enforce WebGL2 in the cloned arm instead.
 hosted=once(hosted,'export async function openActualHostedGame(','export async function openCompatibilityGame(')
 hosted=once(hosted,'if(safeViewportRecovery&&(!drawLease||expectedBackend!=="webgpu"))throw Error("Actual safe new-only viewport authority requires WebGPU lease");','if(!safeViewportRecovery||!drawLease||expectedBackend!=="webgl2")throw Error("Private compatibility requires real WebGL2 and safe native draw lease");')
 hosted=once(hosted,'from "./battle-console-portraits.mjs"','from "./compatibility-console.mjs"')
 hosted=hosted.replace('actual-webgpu-','actual-compatibility-webgl2-')
 console=once(console,'premiumCurrent!==true||expectedBackend!=="webgpu")throw Error("Actual explicit premium WebGPU authority menu host required");','premiumCurrent!==true||expectedBackend!=="webgl2")throw Error("Explicit compatibility WebGL2 authority menu host required");')
 html=once(html,'<script src="vc-launch.js"></script>','<script src="vc-compat-launch.js"></script>')
 html=once(html,'<title>Valley Crown Rebuild</title>','<title>Valley & Crown | Local WebGL2 compatibility research</title>')
 additions={'vc-compat-launch.js':launcher.encode(),'runtime/compatibility-integrate.mjs':hosted.encode(),'compatibility.html':html.encode(),'runtime/compatibility-console.mjs':console.encode()}
 for name,data in additions.items():
  target=package/name
  if target.exists():raise ValueError('unexpected existing compatibility file '+name)
  target.write_bytes(data);m['files'][name]=rec(data)
 m['payload_bytes']=sum(r['bytes'] for r in m['files'].values());m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-compatibility-research-v1',candidate_provenance={'base_manifest_sha256':BASE,'added_files':sorted(additions),'original_WebGPU_route_unchanged':True,'compatibility_renderer_not_public':True,'native_unchanged':True})
 temp=manifest.with_suffix('.candidate');temp.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n');temp.replace(manifest)
 print(json.dumps({'manifest':rec(manifest.read_bytes())['sha256'],'added':{n:m['files'][n] for n in additions}},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);apply(p.parse_args().root)
