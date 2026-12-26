'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path'),crypto=require('node:crypto');
const src=fs.readFileSync(path.join(__dirname,'runtime/frontier_v21_crossroads_webgpu_bridge.gd'),'utf8');
const line=src.split('\n').find(x=>x.includes('JavaScriptBridge.eval')&&x.includes('vc-riverwood-live-enabled'));assert(line);const expr=line.match(/JavaScriptBridge\.eval\("([^"]+)",true\)/)[1];
const set=(o,k,value,writable=false,configurable=false)=>Object.defineProperty(o,k,{value,writable,configurable});
function make({host=true,globalValue='vc-three-v1',ns='vc-three-v1',profile='vc-riverwood-live-v1',gw=false,gc=false,nw=false,nc=false,rw=false,rc=false}={}){
 const window={};if(host){const h={};window.ValleyCrownRenderBridge=h;set(h,'save_namespace',ns,nw,nc);set(h,'riverwood_live',profile,rw,rc)}set(window,'ValleyCrownNewEngineSaveNamespace',globalValue,gw,gc);return window;
}
const cases=[['valid',{},'vc-riverwood-live-enabled'],['no-host',{host:false},'vc-riverwood-live-absent'],['wrong-global',{globalValue:'legacy'},'vc-riverwood-live-absent'],['wrong-ns',{ns:'legacy'},'vc-riverwood-live-absent'],['wrong-profile',{profile:'vc-riverwood-live-v0'},'vc-riverwood-live-absent'],['global-writable',{gw:true},'vc-riverwood-live-absent'],['global-configurable',{gc:true},'vc-riverwood-live-absent'],['native-ns-writable',{nw:true},'vc-riverwood-live-absent'],['native-ns-configurable',{nc:true},'vc-riverwood-live-absent'],['river-writable',{rw:true},'vc-riverwood-live-absent'],['river-configurable',{rc:true},'vc-riverwood-live-absent']];
const results=cases.map(([name,x,expected])=>{const actual=vm.runInNewContext(expr,{window:make(x)});assert.equal(typeof actual,'string');assert.equal(actual,expected);return{name,actual,expected}});
console.log(JSON.stringify({source_only:true,actual_browser:false,actual_native_engine:false,exact_js_expression_sha256:crypto.createHash('sha256').update(expr).digest('hex'),cases:results,public:false}));
