// Hosted candidate title only. Caller supplies ordinary actual booted page and exact
// immutable admission metadata; no fake DOM or direct bridge invocation.
const fs=require("node:fs/promises"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto");
const sha=b=>crypto.createHash("sha256").update(b).digest("hex");
async function rawTitleQualification({page,out,width,height,backend,expectedPck,expectedSource,mode="new",count=4,lineage=3}){
 assert([568,844].includes(width)&&[320,390].includes(height)&&[2,4,6].includes(count)&&[2,3].includes(lineage));assert(["webgpu","webgl2"].includes(backend));assert(/^[0-9a-f]{64}$/.test(expectedPck)&&/^[0-9a-f]{40}$/.test(expectedSource));await fs.mkdir(out,{recursive:true});
 const receipt={schema:"vc-r242-actual-raw-title/1",expectedPck,expectedSource,width,height,backend,mode,count,lineage,steps:[],complete:false};
 const dump=()=>fs.writeFile(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
 const obs=async kind=>page.evaluate(k=>window[k==="entry"?"ValleyCrownEntryTitleStatus":"ValleyCrownTitleStatus"]?.read(),kind);
 async function state(kind,wanted){await page.waitForFunction(({kind,wanted})=>{const x=window[kind==="entry"?"ValleyCrownEntryTitleStatus":"ValleyCrownTitleStatus"]?.read();return x?.visible&&x.snapshot?.state===wanted},{kind,wanted},{timeout:120000});return obs(kind);}
 async function shot(label){const bytes=await page.screenshot({scale:"css",animations:"allow",timeout:30000}),capturedAtMs=Date.now();assert.equal(bytes.readUInt32BE(16),width);assert.equal(bytes.readUInt32BE(20),height);const name=label+".png";await fs.writeFile(path.join(out,name),bytes);return {file:name,sha256:sha(bytes),bytes:bytes.length,dimensions:[width,height],capturedAtMs,actualUnmodifiedCssOriginal:true};}
 async function tap(kind,wanted,name,label){
  const before=await state(kind,wanted),row=before.snapshot.rows.find(r=>r.name===name);
  const all=await page.evaluate(({kind,rows})=>rows.map(r=>{const attr=kind==="entry"?"data-actual-entry-token":"data-actual-title-token",v=[...document.querySelectorAll("["+attr+"]")].filter(b=>b.getAttribute(attr)===r.token);const b=v[0],q=b?.getBoundingClientRect();return {name:r.name,count:v.length,enabled:b?!b.disabled:null,label:b?.getAttribute("aria-label")||b?.textContent,rect:q?[q.x,q.y,q.width,q.height]:null};}),{kind,rows:before.snapshot.rows});
  assert(all.every(r=>r.count===1&&r.rect&&r.rect[2]>=44&&r.rect[3]>=44&&r.rect[0]>=0&&r.rect[1]>=0&&r.rect[0]+r.rect[2]<=width+.5&&r.rect[1]+r.rect[3]<=height+.5&&r.enabled===before.snapshot.rows.find(q=>q.name===r.name).enabled&&r.label===before.snapshot.rows.find(q=>q.name===r.name).label),"all actual current title rows legible, unclipped and at least 44 CSS pixels");assert(row?.enabled,name+" actual enabled row");
  const a=kind==="entry"?"data-actual-entry-token":"data-actual-title-token",selector="["+a+'="'+row.token+'"]',control=page.locator(selector);assert.equal(await control.count(),1);
  const rect=await control.boundingBox();assert(rect&&rect.width>=44&&rect.height>=44&&rect.x>=0&&rect.y>=0&&rect.x+rect.width<=width+.5&&rect.y+rect.height<=height+.5);
  const x=rect.x+rect.width/2,y=rect.y+rect.height/2;
  assert(await page.evaluate(({x,y,selector})=>!!document.elementFromPoint(x,y)?.closest(selector),{x,y,selector}));
  const traceStart=await page.evaluate(()=>{if(!window.__vcActualTitleAuditEvents){const events=[];Object.defineProperty(window,"__vcActualTitleAuditEvents",{value:events});for(const type of ["pointerdown","pointerup","pointercancel"])document.addEventListener(type,e=>{const b=e.target instanceof Element?e.target.closest("[data-actual-entry-token],[data-actual-title-token]"):null;events.push({type,trusted:e.isTrusted,pointerType:e.pointerType,token:b?.dataset.actualEntryToken||b?.dataset.actualTitleToken||null,x:e.clientX,y:e.clientY,wallMs:Date.now()});},true);}return window.__vcActualTitleAuditEvents.length;});
  const original=await shot(label+"-before"),captureEnd=original.capturedAtMs;const now=await obs(kind);
  assert(now?.visible&&now.snapshot.generation===before.snapshot.generation&&now.snapshot.rows.some(r=>r.token===row.token&&r.name===name&&r.enabled));
  assert(Date.now()-captureEnd<=10000,"fresh original screenshot before real raw touchscreen");
  await page.touchscreen.tap(x,y);
  await page.waitForFunction(({kind,token,lease,generation,sequence})=>{const a=window[kind==="entry"?"ValleyCrownEntryTitleStatus":"ValleyCrownTitleStatus"]?.read();const requests=a?.requests?.filter(r=>r.lease===lease&&r.generation===generation&&r.sequence>=sequence&&r.token===token)||[];return requests.length===1&&a?.replies?.some(r=>r.accepted&&r.lease===lease&&r.generation===generation&&r.token===token&&r.request_id===requests[0].request_id);},{kind,token:row.token,lease:now.snapshot.lease,generation:now.snapshot.generation,sequence:now.snapshot.sequence},{timeout:120000});
  const actualRawEvents=await page.evaluate(i=>window.__vcActualTitleAuditEvents.slice(i),traceStart);
  assert(actualRawEvents.length===2&&actualRawEvents[0].type==="pointerdown"&&actualRawEvents[1].type==="pointerup"&&actualRawEvents.every(e=>e.trusted&&e.pointerType==="touch"&&e.token===row.token&&Math.hypot(e.x-x,e.y-y)<=2&&e.wallMs>=captureEnd&&e.wallMs-captureEnd<=10000),"actual trusted same-token touchscreen down/up within 10s");
  const after=await obs(kind);receipt.steps.push({kind,wanted,name,realNativeRow:row,allCurrentControlGeometry:all,actualRawEvents,rect,rawTouch:[x,y],original,actualBefore:before,actualAfter:after});await dump();
 }
 try{
  await tap("entry","primary","TitleCompactV5","01-primary");
  await tap("entry","map_selector","CompactV5CivicProduct","02-selector");
  await tap("entry","civic_title","OpenCrossroads","03-civic");
  const title=await state("title","crossroads_title");receipt.realInitialRows=title.snapshot.rows;receipt.titleOpening=await shot("04-real-crossroads-title");await dump();
  for(const n of [2,4,6]){assert(title.snapshot.rows.some(r=>r.name==="NewPockets"+n&&r.enabled));assert(title.snapshot.rows.some(r=>r.name==="ContinuePockets"+n));}
  if(mode==="new"||mode==="new-start"){
   await tap("title","crossroads_title","NewPockets"+count,"05-new-"+count);
   const picker=await state("title","new_variant");assert.equal(picker.snapshot.picker_count,count);receipt.realPickerRows=picker.snapshot.rows;receipt.pickerOriginal=await shot("06-real-new-picker");
   assert(picker.snapshot.rows.some(r=>r.name==="CrossroadsNewStandard"&&r.enabled));assert(picker.snapshot.rows.some(r=>r.name==="CrossroadsNewTimber"&&r.enabled));
   if(mode==="new-start"){
    await tap("title","new_variant",lineage===3?"CrossroadsNewTimber":"CrossroadsNewStandard","07-start-real-native");
    await page.waitForFunction(()=>window.ValleyCrownTitleStatus?.read()?.visible===false,{},{timeout:120000});
    receipt.actualTitleReleasedToNative=true;
    // Do not infer playable renderer from disappearing title. The independent
    // whole-game admission must separately prove real new battle and raw inputs.
   }else{
    await tap("title","new_variant","CrossroadsCancelPicker","07-cancel");
    await state("title","crossroads_title");
   }
  }else if(mode==="continue"){
   await tap("title","crossroads_title","ContinuePockets"+count,"05-continue-"+count);
   const picker=await state("title","continue_variant");assert.equal(picker.snapshot.picker_count,count);receipt.realPickerRows=picker.snapshot.rows;receipt.pickerOriginal=await shot("06-real-save-picker");
   await tap("title","continue_variant","CrossroadsCancelPicker","07-cancel");
   await state("title","crossroads_title");
  }else throw Error("unknown mode");
  receipt.complete=true;receipt.scope="actual live title only; no gameplay or public admission";await dump();return receipt;
 }catch(e){receipt.failure=String(e.stack||e);try{receipt.failureOriginal=await shot("99-actual-failure");}catch{}await dump();throw e;}
}
module.exports={rawTitleQualification};
