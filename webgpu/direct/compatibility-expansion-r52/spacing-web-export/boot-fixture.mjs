import fs from 'node:fs';
import {createHash,webcrypto} from 'node:crypto';
import assert from 'node:assert/strict';
const sha=b=>createHash('sha256').update(b).digest('hex');
const text=b=>new TextDecoder().decode(b);
const pack=Buffer.from('synthetic test pack bytes'),wasm=Buffer.from('synthetic test wasm bytes');
const packSha=sha(pack),wasmSha=sha(wasm),jsSha='a'.repeat(64),proofSha='b'.repeat(64);
const stem='frontier-spacing-r52',packPath=stem+'-'+packSha+'.pck';
const host=fs.readFileSync(new URL('./native-spacing-host-r51.mjs',import.meta.url),'utf8');
const hostSha=sha(host);
const sri='sha256-'+Buffer.from(jsSha,'hex').toString('base64');
const manifest={schema:'vc-r52-private-spacing-canvas-stage-manifest/1',private:true,public:false,profile:'vc-r51-spacing-four/1',geometry:'v15_civic_crossroads_4p_geometry_v1',model:'vc-r50-timber-reserved-contacts/1',nativeModel:'v17_civic_crossroads_timber_model_4p_v1',mainScene:'res://frontier_r51_spacing_view.tscn',executable:stem,saveMode:'fresh_only_codec_unqualified',nativeCanvasRequired:true,priorNativeProofSha256:proofSha,hostSourceSha256:hostSha,exportReceiptSha256:'c'.repeat(64),packedResourceProofSha256:'d'.repeat(64),pack:{sha256:packSha,path:packPath,bytes:pack.length},wasm:{sha256:wasmSha,path:stem+'.wasm',bytes:wasm.length},engineJS:{sha256:jsSha,path:stem+'.js',sri}};
const mb=Buffer.from(JSON.stringify(manifest)+'\n');
let body=fs.readFileSync(new URL('./boot-verified-spacing-r52.mjs.inc',import.meta.url),'utf8');
const substitutions={__MANIFEST_SHA__:sha(mb),__MANIFEST_BYTES__:String(mb.length),__PACK_SHA__:packSha,__WASM_SHA__:wasmSha,__JS_SHA__:jsSha,__ROUTE_PROOF_SHA__:proofSha,__HOST_SOURCE_SHA__:hostSha};
for(const [a,b] of Object.entries(substitutions)){assert.equal(body.split(a).length,2);body=body.replace(a,b);}
assert.equal(body.split('boot();').length,2);
body=body.replace('boot();','export {boot};');
const adapter=host.replace("export const QUALIFIED_PACK_SHA256='';","export const QUALIFIED_PACK_SHA256='"+packSha+"';").replace("export const QUALIFIED_ROUTE_PROOF_SHA256='';","export const QUALIFIED_ROUTE_PROOF_SHA256='"+proofSha+"';");
const m=await import('data:text/javascript;base64,'+Buffer.from(adapter+'\n'+body).toString('base64'));
const results=[];
const check=(name,condition)=>{assert.ok(condition,name);results.push(name);};
async function run(mode){
 const calls=[],win={},loc=new URL('https://private.test/spacing-r52-'+packSha+'/frontier-spacing-r52.html');
 const stat={style:{},remove(){calls.push('status_removed')}},bar={style:{}},notice={style:{},textContent:''};
 const config={executable:stem,mainPack:packPath,fileSizes:{[packPath]:pack.length,[stem+'.wasm']:wasm.length},experimentalVK:false,ensureCrossOriginIsolationHeaders:false,persistentPaths:[],gdextensionLibs:[]};
 globalThis.window=win;globalThis.location=loc;
 Object.defineProperty(globalThis,'isSecureContext',{value:true,configurable:true});
 Object.defineProperty(globalThis,'crypto',{value:webcrypto,configurable:true});
 Object.defineProperty(globalThis,'navigator',{value:{serviceWorker:{controller:mode==='sw'?{}:null}},configurable:true});
 globalThis.document={getElementById(id){return {'status':stat,'status-progress':bar,'status-notice':notice,'spacing-native-config':{textContent:JSON.stringify(config)},'spacing-native-engine':{src:new URL(stem+'.js',loc).href,integrity:sri}}[id]}};
 globalThis.fetch=async (url,options)=>{
  calls.push(['fetch',url.href,options.cache,options.redirect]);
  const data=url.pathname.endsWith('spacing-r52-manifest.json')?mb:(mode==='bad-pack'?Buffer.from('bad'):pack);
  const response=new Response(data);Object.defineProperty(response,'url',{value:url.href});return response;
 };
 const retained=new Response(mode==='bad-wasm'?Buffer.from('bad'):wasm);
 globalThis.Engine=class {
  static getMissingFeatures(){return []}
  static async load(exe,size){calls.push(['load',exe,size]);return retained;}
  constructor(cfg){calls.push(['construct',cfg.persistentPaths]);}
  async init(exe){calls.push(['init',exe]);assert.equal(text(await retained.clone().arrayBuffer()),text(wasm));}
  async preloadFile(bytes,path){calls.push(['preload',path,sha(Buffer.from(bytes))]);}
  async start(opts){calls.push(['start',opts.args,opts.persistentPaths]);}
  async startGame(){throw Error('legacy implicit fetch forbidden')}
 };
 const old=console.error;console.error=()=>{};
 try{await m.boot();}finally{console.error=old;}
 return {calls,win,notice:notice.textContent};
}
const valid=await run('ok');
check('synthetic exact bytes install only distinct native host',valid.win.ValleyCrownSpacingRenderBridge?.protocol==='vc-r51-native-spacing-render/1'&&!valid.win.ValleyCrownRenderBridge);
check('WASM retained load response verified once, then init',valid.calls.filter(x=>x[0]==='load').length===1&&valid.calls.findIndex(x=>x[0]==='load')<valid.calls.findIndex(x=>x[0]==='init'));
check('pack loaded once as exact verified buffer',valid.calls.filter(x=>x[0]==='fetch').length===2&&valid.calls.some(x=>x[0]==='preload'&&x[1]===packPath&&x[2]===packSha));
check('fresh no persistent storage paths in construct/start',valid.calls.some(x=>x[0]==='construct'&&x[1].length===0)&&valid.calls.some(x=>x[0]==='start'&&x[1][1]===packPath&&x[2].length===0));
check('native start completes without legacy path',valid.calls.includes('status_removed'));
const badPack=await run('bad-pack');
check('tampered pack HOLD before engine load/host',badPack.notice.includes('HOLD')&&!badPack.win.ValleyCrownSpacingRenderBridge&&!badPack.calls.some(x=>x[0]==='load'));
const badWasm=await run('bad-wasm');
check('tampered actual WASM HOLD before engine init/host',badWasm.notice.includes('HOLD')&&!badWasm.win.ValleyCrownSpacingRenderBridge&&badWasm.calls.some(x=>x[0]==='load')&&!badWasm.calls.some(x=>x[0]==='init'));
const sw=await run('sw');
check('existing service worker HOLD no asset fetch',sw.notice.includes('HOLD')&&sw.calls.length===0);
console.log(JSON.stringify({checks:results.length,results,synthetic_fixture:true,actual_engine:false,actual_browser:false,actual_export:false,actual_stage:false}));
