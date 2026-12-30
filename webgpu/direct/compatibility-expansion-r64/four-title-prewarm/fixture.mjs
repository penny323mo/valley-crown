import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
// Isolate the exact integrator's preparation boundary, replacing imported
// real factories with instrumentation. Not a browser or actual asset proof.
let source=await fs.readFile(new URL('./runtime/r58-four-hd-integrate.mjs',import.meta.url),'utf8');
source=source.replace(/^import .+;\n/gm,'');
const start=source.indexOf('async function actualJSON('),end=source.indexOf('function layer(',start);
source=source.slice(0,start)+'async function actualJSON(){return {verifiedFixture:true};}\n'+source.slice(end);
let scenes=0,disposals=0,portraitDisposals=0,syncs=0,glLosses=0;
let finish=null,delay=false;
globalThis.HTMLCanvasElement=class {constructor(){this.width=0;this.height=0;}getContext(){return {getExtension(){return {loseContext(){glLosses++}}}}}};
globalThis.document={hidden:false,createElement(){return new HTMLCanvasElement();}};
globalThis.location=new URL('https://example.test/game/index.html');
globalThis.window={};globalThis.devicePixelRatio=1;
globalThis.isSpacingRendererHostAdmitted=()=>true;
globalThis.createDynamicBattle=async options=>{
 scenes++;assert.equal(options.canvas.width,1);assert.equal(options.progressivePaidAssets,true);assert.equal(options.expectedBackend,'webgl2');
 if(delay)await new Promise(r=>{finish=r});
 return {backend:'webgl2',sync(){syncs++;},frame(){syncs++;},prepareCurrentPaidAssets(){syncs++;},deviceHealth(){return {lost:null,uncaptured:[]}},dispose(){disposals++}};
};
globalThis.loadVerifiedCommandPortraits=async()=>({dispose(){portraitDisposals++}});
const mod=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const nativeCanvas=new HTMLCanvasElement(),client={snapshot:{active:false,session:0}},args={client,nativeCanvas,assetBase:'https://example.test/game/assets/',r58HDMode:'full-2k'};
await assert.rejects(mod.prewarmFourTitle({...args,r58HDMode:'wrong'}));assert.equal(scenes,0);
client.snapshot={active:true,session:2};await assert.rejects(mod.prewarmFourTitle(args));assert.equal(scenes,0);
client.snapshot={active:false,session:0};
let h=await mod.prewarmFourTitle(args);assert.equal(scenes,1);assert.equal(syncs,0);h.dispose();h.dispose();assert.equal(disposals,1);assert.equal(portraitDisposals,1);assert.equal(glLosses,1);
const controller=new AbortController();delay=true;
const pending=mod.prewarmFourTitle({...args,signal:controller.signal});while(!finish)await new Promise(r=>setImmediate(r));
controller.abort();finish();await assert.rejects(pending);assert.equal(scenes,2);assert.equal(disposals,2);assert.equal(portraitDisposals,2);assert.equal(glLosses,2);assert.equal(syncs,0);
console.log(JSON.stringify({status:'PASS_DETACHED_PREWARM_LIFECYCLE_ONLY',explicitModeRejected:true,activeTitleRejected:true,hiddenSceneSyncs:syncs,constructed:scenes,disposed:disposals,portraitDisposals,glLosses,cancelAfterInflightFactory:true,realBrowser:false,actualAssets:false}));
