"""R23 cinematic full-screen, native-evidence-only startup milestones and exact
immutable manifest caching. No source state, authority, route or saves modified.
"""
def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError("R23 startup anchor: "+a[:100]+" matches "+str(s.count(a)))
    return s.replace(a,b,1)

CSS=r'''
#vc-static-loading{background:
  radial-gradient(ellipse at 52% 28%,rgba(82,103,76,.18),transparent 52%),
  linear-gradient(112deg,#101712 2%,#27372a 48%,#111b16 93%)!important;
  color:#dfd8c5!important;display:grid!important;align-items:center;justify-items:center;
  padding:max(16px,env(safe-area-inset-top)) max(20px,env(safe-area-inset-right)) max(16px,env(safe-area-inset-bottom)) max(20px,env(safe-area-inset-left))!important;
  overflow:auto;isolation:isolate}
#vc-static-loading[hidden]{display:none!important}
#vc-static-loading::before,#vc-static-loading::after{content:"";position:absolute;inset:8% 5%;border:1px solid #ae96584d;pointer-events:none;z-index:-1;clip-path:polygon(0 0,17% 0,17% 1px,1px 1px,1px 99%,17% 99%,17% 100%,0 100%,0 0,100% 0,100% 100%,83% 100%,83% 99%,99% 99%,99% 1px,83% 1px,83% 0)}
#vc-static-loading::after{inset:9% 6%;border-color:#af956f1e}
#vc-static-loading>div{max-width:min(90vw,540px)!important;width:100%;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;padding:10px 6px!important;display:grid;justify-items:center;gap:8px}
#vc-static-loading .vc-r23-loading-crest{height:clamp(62px,15vh,124px);width:auto;aspect-ratio:1;border:1px solid #a58d57;border-radius:20%;box-shadow:0 0 22px #c2a66222,0 12px 30px #0008}
#vc-static-loading h2{font-family:Georgia,"Noto Serif TC",serif!important;color:#f3e1ad!important;font-weight:700;letter-spacing:.14em!important;font-size:clamp(28px,6vw,48px)!important;line-height:1.12!important;margin:2px 0!important;text-shadow:0 2px 5px #0009}
#vc-static-loading .vc-r23-loading-mark{display:flex;align-items:center;gap:13px;width:min(100%,330px);color:#b9a373;letter-spacing:.24em;font:600 10px/1.3 Georgia,serif}
#vc-static-loading .vc-r23-loading-mark::before,#vc-static-loading .vc-r23-loading-mark::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,#87754b)}
#vc-static-loading .vc-r23-loading-mark::after{transform:scaleX(-1)}
#vc-static-loading p{font:500 clamp(14px,2.9vw,19px)/1.5 system-ui,sans-serif!important;min-height:1.5em;color:#d1ccba;max-width:470px}
#vc-static-loading .vc-r23-load-line{list-style:none;display:flex;justify-content:space-between;gap:3px;width:min(95%,440px);padding:13px 0 2px;margin:0;position:relative;font-size:10px;font-weight:600}
#vc-static-loading .vc-r23-load-line[hidden]{display:none!important}
#vc-static-loading .vc-r23-load-line::before{content:"";height:1px;position:absolute;top:20px;left:9%;right:9%;background:#71613d;z-index:-1}
#vc-static-loading .vc-r23-load-line>li{min-width:0;flex:1;color:#aba58d;display:grid;justify-items:center;gap:7px;line-height:1.2}
#vc-static-loading .vc-r23-load-line>li::before{content:"";width:12px;height:12px;border:1px solid #98835a;background:#17251a;transform:rotate(45deg);display:block}
#vc-static-loading .vc-r23-load-line>li[data-state="done"]{color:#f1dfad}
#vc-static-loading .vc-r23-load-line>li[data-state="done"]::before{background:#bba264;border-color:#dfcb8e}
#vc-static-loading .vc-r23-load-line>li[data-state="active"]{color:#f1dfad}
#vc-static-loading .vc-r23-load-line>li[data-state="active"]::before{box-shadow:0 0 0 3px #d3b57144,0 0 13px #d3b57199;border-color:#ecd39a}
#vc-static-loading button{border-radius:2px!important;box-shadow:0 2px 4px #0009;min-height:48px!important}
@media(max-height:350px) and (orientation:landscape){#vc-static-loading>div{gap:4px;padding:2px!important}#vc-static-loading .vc-r23-loading-crest{height:50px}#vc-static-loading .vc-r23-loading-mark{display:none}#vc-static-loading h2{font-size:29px!important}#vc-static-loading .vc-r23-load-line{padding-top:6px}#vc-static-loading .vc-r23-load-line::before{top:13px}}
'''
# Classic script tail; styles isolated to the verified loading cover, not title,
# main battle, native recovery canvas or command UI.
JS=r'''
const r23LoadingStyle=document.createElement("style");r23LoadingStyle.textContent=__CSS__;document.head.append(r23LoadingStyle);
const r23Crest=document.createElement("img");r23Crest.className="vc-r23-loading-crest";r23Crest.src=new URL("index.apple-touch-icon.png",base).href;r23Crest.alt="";
const r23Mark=document.createElement("div");r23Mark.className="vc-r23-loading-mark";r23Mark.textContent="VALLEY & CROWN";
const r23Line=document.createElement("ol");r23Line.className="vc-r23-load-line";r23Line.setAttribute("aria-label","實際載入階段");r23Line.hidden=true;
const r23Labels=["鎖定戰局","核對資料","建立戰場","同步戰局","確認畫面"];
const r23Nodes=r23Labels.map(t=>{const x=document.createElement("li");x.textContent=t;r23Line.append(x);return x;});
function r23SetLoading(completed=-1){
 r23Line.hidden=completed<0;
 for(let i=0;i<r23Nodes.length;i++){const state=i<completed?"done":i===completed?"active":"pending";r23Nodes[i].dataset.state=state;if(state==="active")r23Nodes[i].setAttribute("aria-current","step");else r23Nodes[i].removeAttribute("aria-current");}
}
function r23ActualStage(e){
 if(e.ok!==true)return;
 const gates={
   "actual_native_paused_for_loading":[1,"核對戰局資料…"],
   "pinned_catalog_and_module_parallel":[2,"建立地形、建築及軍隊…"],
   "scene_initialization_total":[3,"同步戰局及地圖資訊…"],
   "wait_actual_matched_snapshot":[4,"確認首個戰場畫面…"],
   "actual_first_frame_completion":[5,"戰場準備就緒"]
 };
 const gate=gates[e.stage];if(gate){r23SetLoading(gate[0]);overlay(gate[1],true);}
}
'''
def transform_launch(s):
    import json
    s=once(s,'box.append(head,sub,returnButton);cover.append(box);',
      JS.replace('__CSS__',json.dumps(CSS))+'\nbox.append(r23Crest,r23Mark,head,sub,r23Line,returnButton);cover.append(box);')
    s=once(s,'ownedPause=null;overlay("正在載入相容性研究戰場（WebGL2）…",true);',
      'ownedPause=null;r23SetLoading(0);overlay("正在準備戰局…",true);')
    s=once(s,' const manifestStart=performance.now();',' r23ActualStage({stage:"actual_native_paused_for_loading",ok:true});\n const manifestStart=performance.now();')
    # Stage logger already rejects stale generation, so visible progress cannot
    # update from an abandoned prior async startup.
    s=once(s,'actualStartupStages.push(row);log("actual-r23-startup-stage",row);',
      'actualStartupStages.push(row);r23ActualStage(row);log("actual-r23-startup-stage",row);')
    s=once(s,'fatal=true;nativeMenuBadge.hidden=true;loading=false;ownedPause=null;',
      'fatal=true;r23SetLoading(-1);nativeMenuBadge.hidden=true;loading=false;ownedPause=null;')
    s=once(s,'else overlay("正在等候原生選單確認…",true);',
      'else{r23SetLoading(-1);overlay("正在準備主選單…",true);}')
    # Cache only pinned manifests, not rotating latest pointer or mutable shell;
    # every returned byte still checked against exact source pin.
    s=once(s,'const response=await fetch(url,{cache:"no-store",redirect:"error"});if(!response.ok)throw Error("Actual asset unavailable: "+rel);',
      'url.searchParams.set("vc_asset_sha256",p.sha256);const response=await fetch(url,{cache:"force-cache",redirect:"error"});if(!response.ok)throw Error("Actual asset unavailable: "+rel);')
    return s

OWNERSHIP=r'''
// Only original verified GLTF render-resource objects. Capture before
// procedural adornment/material substitution, so other modules retain owner
// responsibility. Scope per battlefield; no GPU-byte or FPS inference.
export function createR23OriginalRoleOwnership(){
 const geo=new Set(),mat=new Set(),tex=new Set(),skel=new Set();
 let closed=false,released=null;
 function register(root){
  if(closed||!root?.traverse)throw Error("HOLD invalid raw role owner");
  root.traverse(n=>{
   if(!n.isMesh)return;
   const g=n.geometry;if(g?.isBufferGeometry&&g.dispose)geo.add(g);
   if(n.isSkinnedMesh&&n.skeleton?.dispose)skel.add(n.skeleton);
   for(const m of Array.isArray(n.material)?n.material:[n.material]){
    if(!m?.isMaterial||!m.dispose)continue;
    mat.add(m);
    // GLTFLoader's original texture references only, before added Node
    // materials or authored surface replacements can enter this inventory.
    for(const value of Object.values(m))if(value?.isTexture&&value.dispose)tex.add(value);
   }
  });
 }
 function evidence(){return {actualOriginalRoleGeometry:geo.size,actualOriginalRoleMaterials:mat.size,actualOriginalRoleTextures:tex.size,actualOriginalRoleSkeletons:skel.size,rawVerifiedBeforeAdaptation:true,actualReleased:released,measuredGpuMemoryFreed:false};}
 function release(){
  if(closed)return released;
  closed=true;released={geometry:0,material:0,texture:0,skeleton:0,failures:0};
  for(const [name,items] of [["skeleton",skel],["geometry",geo],["material",mat],["texture",tex]]){
   for(const x of items){try{x.dispose();released[name]++;}catch{released.failures++;}}
   items.clear();
  }
  // Do not close shared bitmap backing or global resource cache entries.
  return {...released};
 }
 return {register,evidence,release};
}
'''
def transform_scene(s):
    s=once(s,'import {createR22StaticBounds,createR22ActorRetirement,createR22PinnedAssetReader} from "./compatibility-r22-live-resource-ownership.mjs";',
      'import {createR22StaticBounds,createR22ActorRetirement,createR22PinnedAssetReader} from "./compatibility-r22-live-resource-ownership.mjs";\nimport {createR23OriginalRoleOwnership} from "./compatibility-r23-original-role-ownership.mjs";')
    s=once(s,'const templates=new Map(),live=new Map(),terrainGroup=new T.Group(),entityGroup=new T.Group();',
      'const r23OriginalRoleOwnership=createR23OriginalRoleOwnership();\n const templates=new Map(),live=new Map(),terrainGroup=new T.Group(),entityGroup=new T.Group();')
    # Capture raw parser result before any procedural adaptation and even if
    # another catalog parser fails in the same bounded queue.
    s=once(s,'const parse=()=>loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./");',
      'const parse=async()=>{const parsed=await loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./");r23OriginalRoleOwnership.register(parsed.scene);return parsed;};')
    s=once(s,'for(const x of r19Queue.values)x?.family?.material?.dispose();throw r19Queue.failed.error;',
      'for(const x of r19Queue.values)x?.family?.material?.dispose();r23OriginalRoleOwnership.release();throw r19Queue.failed.error;')
    s=once(s,'if(r16RoleBaseFailure){if(r16RoleBase[1].status==="fulfilled")',
      'if(r16RoleBaseFailure){r23OriginalRoleOwnership.release();if(r16RoleBase[1].status==="fulfilled")')
    # Run only after existing live/pilot retirement; raw-only resources are
    # kept alive during every battle, even if a native actor is temporarily absent.
    s=once(s,'renderer.dispose();}};', 'r23OriginalRoleOwnership.release();renderer.dispose();}};')
    s=once(s,'actualR22PinnedAssetCache:r22PinnedAssetReader.evidence(),',
      'actualR23OriginalRoleResources:r23OriginalRoleOwnership.evidence(),actualR22PinnedAssetCache:r22PinnedAssetReader.evidence(),')
    return s
def overlay(p):
    return {'runtime/compatibility-r23-original-role-ownership.mjs':OWNERSHIP.encode()}
