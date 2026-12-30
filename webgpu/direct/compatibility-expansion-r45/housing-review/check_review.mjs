import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),runtime='/tmp/vc-r44-six-preview/runtime';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'r45-housing-fixture-'));
const checks={};const check=(name,v)=>{assert.ok(v,name);checks[name]=true;};
class El{
 constructor(){this.children=[];this.style={};this.dataset={};this.handlers={};this.isConnected=true;this.hidden=false;this.captures=new Set();}
 append(...a){this.children.push(...a)}
 replaceChildren(...a){this.children=a}
 setAttribute(k,v){this[k]=v}
 addEventListener(k,f){this.handlers[k]=f}
 removeEventListener(k,f){if(this.handlers[k]===f)delete this.handlers[k]}
 getBoundingClientRect(){return {left:0,top:0,width:960,height:540}}
 setPointerCapture(id){this.captures.add(id)}hasPointerCapture(id){return this.captures.has(id)}releasePointerCapture(id){this.captures.delete(id)}
 event(k,point=[480,270],trusted=true,id=1){if(k==='click'&&this.disabled)return;this.handlers[k]?.({isTrusted:trusted,button:0,pointerType:'touch',pointerId:id,currentTarget:this,clientX:point[0],clientY:point[1],preventDefault(){},stopImmediatePropagation(){}});}
}
try{
 for(const f of ['compatibility-six-authority-r39.mjs','actual-topology.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(runtime,f),path.join(dir,f));
 for(const f of fs.readdirSync(path.join(here,'prepared')))if(f.endsWith('.mjs'))fs.copyFileSync(path.join(here,'prepared',f),path.join(dir,f));
 const {admitSixHousing,createSixHousing,nativeHousingOption,housingContext,verifyPaidHousing}=await import(pathToFileURL(path.join(dir,'compatibility-six-placement-r45-housing-pilot.mjs')));
 const {createSixInteraction}=await import(pathToFileURL(path.join(dir,'compatibility-six-interaction-r45-housing-pilot.mjs')));
 const {physicalCenter,cellIndex}=await import(pathToFileURL(path.join(dir,'actual-topology.mjs')));
 const example=JSON.parse(fs.readFileSync('/tmp/vc-r44-prep/map-preview/native-qualification-result.json','utf8')).native_result;
 const t={hex:true,radius:168,width:337,cell_m:.85,current:new Uint8Array(337*337),explored:new Uint8Array(337*337),known:new Uint8Array(337*337)};
 for(const q of [...example.preview.footprint,[104,20]]){const i=cellIndex(t,...q);t.current[i]=1;t.explored[i]=1;t.known[i]=1;}
 const [wx,wz]=physicalCenter(t,...example.cell),v={logical_rect:[0,0,960,540],position:[wx,20,wz],basis:[[1,0,0],[0,0,-1],[0,1,0]],orthographic_size:30,keep_aspect:1,near:.1,far:100,focus:[wx,0,wz]};
 const root=new El(),canvas=new El(),doc={createElement:()=>new El(),createElementNS:()=>new El()};canvas.style.visibility='visible';
 let tick=100,sequence=1,pending='',bank=[115,110,24],sites=[],sent=[];
 const worker={id:1,kind:'worker',seat:0,cell:[104,20]},pack=()=>({active:true,input_allowed:true,session:3,sequence,tick:42,seat:0,hud:{selected:[1],pending,rally:false,lifecycle_state:'battle',commands:[{action:'grand_house',method:'grand_slot',token:'button:123:grand:'+'a'.repeat(64),rect:[0,0,100,44],label:pending==='housing'?'取消民居':'民居 45木'}]},actors:[worker]});
 let raw=pack(),a,r,surface;
 function refresh(){raw=pack();a={active:true,session:3,sequence,tick:42,view:v,terrain:t,proof:{actualMapCount:6},native:{input_allowed:true,paused:false,winner:-1,selected:[1],bank},rows:{actors:[worker],sites}};r={actualFrame:true,session:3,sequence,tick:42,actualCamera:v};surface={session:3,sequence,tick:42,pending,rally:false,exclusions:[[0,0,100,44]]};}
 refresh();let at=tick;const get=()=>({canvas,a,r,surface,raw,epoch:1,startingSession:3,at});
 const old=createSixInteraction({getContext:get,getCallback:()=>x=>sent.push(JSON.parse(x)),now:()=>tick});
 const transfer=()=>{if(!old.canHousingHandoff())return false;old.close('fixture handoff');return true;};
 let callbackAvailable=true;const ctr=createSixHousing({doc,getContext:get,getCallback:()=>callbackAvailable?x=>sent.push(JSON.parse(x)):null,legacyHandoff:transfer,reserveId:()=>old.reserveHousingRequestId(),now:()=>tick});
 ctr.mount(root);ctr.bind(canvas);ctr.update();
 const [svg,toolbar]=root.children,[note,modeButton,commitButton]=toolbar.children;
 check('no exported pack admission including alleged old pack',!admitSixHousing({private:true,public:false,profile:'r44-current-ground-preview-v1',loadedPckSha256:'64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'}));
 check('exact current visible native house token',nativeHousingOption(housingContext(get(),tick),false)?.kind==='arm');
 modeButton.event('click',undefined,false);check('untrusted arm blocked',sent.length===0);
 modeButton.event('click');check('explicit native arm token',sent.length===1&&sent[0].type==='command'&&sent[0].request_id===1);
 pending='housing';sequence++;tick+=20;at=tick;refresh();
 ctr.acknowledge({request_id:1,session:3,accepted:true,snapshot:raw},a);ctr.update();
 canvas.event('pointerdown',[480,270],false);canvas.event('pointerup',[480,270],false);check('untrusted candidate blocked',ctr.read().candidate===null);
 canvas.event('pointerdown');canvas.event('pointerup');
 check('trusted candidate exact axial cell not paid',JSON.stringify(ctr.read().candidate.cell)===JSON.stringify(example.cell)&&sent.length===1);
 tick+=249;ctr.update({allowQuery:true});check('stability under 250 ms no query',sent.length===1);
 tick++;ctr.update();check('native receive/update path no query dispatch',sent.length===1);
 ctr.update({allowQuery:true});check('RAF once exact read-only query',sent.length===2&&sent[1].type==='placement_preview_current_v1'&&sent[1].view_sequence===sequence&&sent[1].request_id===2&&sent[1].kind==='housing');
 const sampled=sequence;
 // Zero-ID and other responses do not retire the outstanding request.
 ctr.acknowledge({request_id:0,session:3,accepted:false,snapshot:raw},a);check('zero id cannot settle housing request',ctr.read().pending?.id===2);
 sequence++;tick+=50;at=tick;refresh();
 const receipt={...example.preview,kind:'housing',session:3,tick:42,sample_sequence:sampled};
 ctr.acknowledge({request_id:2,session:3,accepted:true,reason:'read_only_current_ground_preview',snapshot:raw,placement_preview_current_v1:receipt},a);ctr.update();
 check('exact fixture receipt paints all 13 current cells',svg.children.length===13&&svg.children.every(p=>p.stroke==='#8de3a5'));
 sequence++;tick+=10;at=tick;refresh();ctr.update({allowQuery:true});
 check('next sequence clears green; neutral single current cell, no repeated query',svg.children.length===1&&svg.children[0].stroke==='#ead3a0'&&sent.length===2);
 commitButton.event('click',undefined,false);check('untrusted paid action blocked',sent.length===2);
 callbackAvailable=false;commitButton.event('click');check('local refused handoff did not mark paid attempt or send',sent.length===2&&ctr.read().candidate.paidAttempted===false);callbackAvailable=true;
 commitButton.event('click');check('explicit separate original native point route despite neutral preview',sent.length===3&&sent[2].type==='world_tap_px'&&sent[2].request_id===3&&JSON.stringify(sent[2].at)==='[480,270]');
 ctr.update();check('no advisory repaint while payment pending',svg.children.length===0&&svg.hidden&&note.textContent==='原生建造確認中…');
 commitButton.event('click');check('no duplicate paid attempt',sent.length===3);
 pending='';bank=[115,65,24];sites=[{id:9,kind:'housing',owner:0,done:false,cell:example.cell,footprint:example.preview.footprint}];sequence++;tick+=20;at=tick;refresh();
 const payReply={request_id:3,session:3,accepted:true,reason:'routed_native_input',snapshot:raw};ctr.acknowledge(payReply,a);ctr.update();
 check('paid evidence requires new exact native site and 45 wood delta',ctr.read().lastPaid?.site===9&&ctr.read().lastPaid?.paid===true&&ctr.read().lastPaid.completed===false);
 const prior={id:3,session:3,sequence:sequence-1,cell:example.cell,priorIds:[9],bank:[115,110,24]};
 check('existing site never counted as paid',verifyPaidHousing(payReply,a,prior)===null);
 check('different native ACK reason never counted as paid',verifyPaidHousing({...payReply,reason:'snapshot'},a,{...prior,priorIds:[]})===null);
 check('wrong bank delta never counted as paid',verifyPaidHousing(payReply,a,{...prior,priorIds:[],bank:[115,100,24]})===null);
 ctr.unbind();check('closed candidate no forwarding',ctr.read().candidate===null);
 console.log(JSON.stringify({schema:'r45-six-housing-pilot-review-detached/1',scope:'fabricated browser/native transport/DOM fixture; uses exact R44 copied-source qualified footprint data, not actual UI, bridge dispatch, phone or exported PCK',checks,count:Object.keys(checks).length,pass:true},null,2));
}finally{fs.rmSync(dir,{recursive:true,force:true});}
