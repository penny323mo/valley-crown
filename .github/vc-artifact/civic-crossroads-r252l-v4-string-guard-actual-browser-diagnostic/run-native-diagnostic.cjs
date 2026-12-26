'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{createRequire}=require('node:module');
const [mat,chrome,out,reviewPath,countReviewPath]=process.argv.slice(2).map(x=>path.resolve(x));assert(mat&&chrome&&out&&!fs.existsSync(out));fs.mkdirSync(out);
const transfer=path.join(mat,'transfer'),site=path.join(mat,'site-v4'),D=path.join(transfer,'runtime'),A=path.join(transfer,'assets');
const R=createRequire(path.join(transfer,'package.json')),{chromium}=R('playwright'),{PNG}=R('pngjs');
const read=f=>fs.readFileSync(f),J=f=>JSON.parse(read(f)),H=b=>crypto.createHash('sha256').update(b).digest('hex'),row=b=>({bytes:b.length,sha256:H(b)});
const siteFiles=J(path.join(mat,'site-v4-manifest.json')),asset=J(path.join(A,'verified-assets.json')),catalog=J(path.join(A,'assembled-catalog.json'));const actualNew=J(path.join(mat,'actual-new-v4-official-pin.json')),eq=J(path.join(mat,'actual-prior-v4-one-gdc-comparison-proof.json'));assert(actualNew.actual_independent_artifact_pass&&!actualNew.actual_browser_qualified&&!actualNew.public&&siteFiles['index.pck'].sha256===actualNew.pack.sha256&&eq.new_pack.sha256===actualNew.pack.sha256&&eq.prior_pack.sha256==='97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22'&&eq.changed_only.length===1&&eq.changed_only[0]==='frontier_v21_crossroads_webgpu_bridge.gdc'&&eq.exact_other_prior_raw_entries===1776);assert.equal(H(read(path.join(A,'assembled-catalog.json'))),asset.catalog_sha256);assert.equal(catalog.statics.filter(x=>x.key.startsWith('flag:')&&x.key.includes(':team:')).length,6);
const gate=J(path.join(transfer,'actual-windows-webgpu-gate.json'));assert(process.platform==='win32'&&gate.actual_same_tab_backend_admission===true&&gate.actual_three_webgpu_compositor_pass===true&&H(read(chrome))===gate.chrome_sha256);
const W=844,VH=390,shell='index-regional-royal.html',importmap='<script type="importmap">'+JSON.stringify({imports:{three:'/__three/build/three.module.js','three/webgpu':'/__three/build/three.webgpu.js','three/tsl':'/__three/build/three.tsl.js','three/addons/':'/__three/examples/jsm/'}})+'</script>';
const html=read(path.join(site,shell));assert.deepEqual(row(html),siteFiles[shell]);assert.equal((html.toString().match(/<head>/g)||[]).length,1);
const shellDerived=Buffer.from(html.toString().replace('<head>','<head>'+importmap));
const seeds=J(path.join(mat,'exact-disposable-native-seeds.json'));assert.equal(Object.keys(seeds).length,7);
const receipt={schema:'vc-r252k-actual-string-sentinel-v4-native-diagnostic/1',actual_browser:true,actual_rendered_live:false,actual_gameplay_qualified:false,public:false,viewport:[W,VH],status:'HOLD_PENDING',source_pck:siteFiles['index.pck'],actual_reviewed_anchor_prior_pck:eq.prior_pack,actual_title_source_one_bridge_gdc_only:true,actual_shell_source:row(html),derived_shell:row(shellDerived),seed_hashes:Object.fromEntries(Object.entries(seeds).map(([k,v])=>[k,H(Buffer.from(v))])),checks:[],screenshots:[],served:[],errors:[]};
const save=()=>fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(receipt,null,2)+'\n'),ck=(c,m)=>{receipt.checks.push({ok:!!c,msg:m});save();assert(c,m)};
const runtimePins=new Map(),assetPins=asset.files,three=path.join(transfer,'node_modules','three');assert.equal(J(path.join(three,'package.json')).version,'0.188.0');
for(const k of fs.readdirSync(D))if(/\.(mjs|js|css|json|png)$/.test(k))runtimePins.set(k,row(read(path.join(D,k))));
function mime(f){return f.endsWith('.wasm')?'application/wasm':/\.(js|mjs)$/.test(f)?'text/javascript':f.endsWith('.html')?'text/html':f.endsWith('.css')?'text/css':f.endsWith('.png')?'image/png':/\.jpe?g$/.test(f)?'image/jpeg':f.endsWith('.json')?'application/json':'application/octet-stream'}
const server=http.createServer((req,res)=>{try{
 let name=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname.slice(1));assert(!name.split('/').includes('..')&&!name.includes('\\'));let b;
 if(name==='__seed.html')b=Buffer.from('<!doctype html><title>isolated fixture only</title>');
 else if(name===shell)b=shellDerived;
 else if(name==='favicon.ico'){b=read(path.join(site,'index.icon.png'));assert.deepEqual(row(b),siteFiles['index.icon.png']);}
 else if(name.startsWith('__new/')){let k=name.slice(6);assert(runtimePins.has(k));b=read(path.join(D,k));assert.deepEqual(row(b),runtimePins.get(k));}
 else if(name.startsWith('__assets/')){let k=name.slice(9);assert(assetPins[k]);b=read(path.join(A,k));assert.deepEqual(row(b),assetPins[k]);}
 else if(name.startsWith('__three/')){let k=name.slice(8);assert((k.startsWith('build/')||k.startsWith('examples/jsm/'))&&k.endsWith('.js'));b=read(path.join(three,k));}
 else{assert(siteFiles[name]);b=read(path.join(site,name));assert.deepEqual(row(b),siteFiles[name]);}
 if(!receipt.served.some(x=>x.name===name))receipt.served.push({name,...row(b)});
 res.writeHead(200,{'content-type':name==='favicon.ico'?'image/png':mime(name),'content-length':b.length,'cache-control':'no-store','cross-origin-opener-policy':'same-origin','cross-origin-embedder-policy':'require-corp','cross-origin-resource-policy':'same-origin'});res.end(b);
}catch(e){receipt.errors.push('denied '+req.url);save();res.writeHead(404);res.end('denied');}});
const inline=f=>read(path.join(D,f)).toString().replace(/^import .*;\r?$/gm,'').replace(/^export /gm,'');
const early=inline('riverwood-authority.mjs')+'\n'+inline('bridge-client.mjs')+'\n'+inline('host-external-draw-lease.mjs')+`
const q={errors:[],received:0,attached:0,detached:0,replies:[],requests:[],latest:null,game:null,rawCount:0,rawRows:[],rawLast:null,attachTimes:[],detachTimes:[]};
q.client=installBridge(window,{riverwoodLive:true,artDelta:false,nonwoodArt:false,onSnapshot:s=>{q.received++;q.latest=s},onReply:p=>{q.replies.push(p);q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach,detach=host.detach,receive=host.receive;
host.attach=cb=>{q.attached++;q.attachTimes.push(performance.now());return attach.call(host,cb)};
host.detach=()=>{q.detached++;q.detachTimes.push(performance.now());return detach.call(host)};
host.receive=encoded=>{q.rawCount++;try{const wire=JSON.parse(encoded),s=wire?.snapshot;q.rawLast=encoded;const r={at:performance.now(),type:wire.type??null,active:s?.active??null,lineage:s?.lineage??null,tick:s?.tick??null,paused:s?.paused??null,input:s?.input_allowed??null,session:s?.session??null,sequence:s?.sequence??null,riverwood_live:s?.riverwood_live??null,lifecycle:s?.hud?.lifecycle_state??null,native_draw_budget:s?.native_draw_budget??null};q.rawRows.push(r);if(q.rawRows.length>32)q.rawRows.shift();}catch(e){q.errors.push("diagnostic wire parse "+String(e))}return receive.call(host,encoded)};
host.art_profile="r188-current-stock";host.grand_slot_commands="r198-current-grand-v1";q.drawLease=createNativeDrawLease(host);q.project=worldToLogical;window.__R252d=q;`;
const known=J(path.join(mat,'known-native-anchors-844.json'));
assert(reviewPath&&countReviewPath&&H(read(countReviewPath))==='363a8681fd0f9ba01d0de23899767009a5d049b5ec490e33f640a5e678439686');const picked=J(reviewPath),countReviewed=J(countReviewPath);
for(const r of [picked,countReviewed])assert(r.scope==='actual-v4-844-web-reviewed-exact-labels'&&r.source_pck===eq.prior_pack.sha256&&Array.isArray(r.anchors)&&r.anchors.length===1);
assert(picked.anchors[0].id==='continueRiverwood4-v4-picker'&&countReviewed.anchors[0].id==='continue4-v4-count');const reviewed={...picked,anchors:[countReviewed.anchors[0],picked.anchors[0]]};
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,'base64');assert.equal(H(b),c.sha256);const r=PNG.sync.read(b),[l,t,x2,y2]=c.rect;assert.deepEqual([r.width,r.height],[x2-l,y2-t]);let sum=0,big=0,n=0;for(let y=t;y<y2;y++)for(let x=l;x<x2;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*r.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-r.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==='web'?6:12)&&big/n<=(a.kind==='web'?.08:.18);});}
let context;
(async()=>{try{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
 context=await chromium.launchPersistentContext(path.join(out,'isolated-profile'),{executablePath:chrome,channel:'chrome',chromiumSandbox:true,headless:gate.headless,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:gate.args,serviceWorkers:'block'});
 await context.addInitScript({content:early});const page=context.pages()[0]??await context.newPage();page.on('pageerror',e=>{receipt.errors.push(String(e));save()});page.on('console',e=>{if(e.type()==='error'||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(e.text())){receipt.errors.push('console '+e.type()+': '+e.text());(receipt.consoleChronology??=[]).push({at:Date.now(),stage:receipt.diagnosticStage??'before-pick',message:e.text()});save()}});page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('blob:')&&!r.url().startsWith('data:')){receipt.errors.push('external request '+r.url());save()}});
 const storage=()=>page.evaluate(()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])));
 await page.goto(origin+'/__seed.html');ck(Object.keys(await storage()).length===0,'fresh isolated test origin, no user storage');
 await page.evaluate(s=>{for(const [k,v]of Object.entries(s))localStorage.setItem(k,v)},seeds);ck(JSON.stringify(await storage())===JSON.stringify(seeds),'exact disposable R252b native bytes copied into isolated namespace, no generated saves');
 await page.goto(origin+'/'+shell,{waitUntil:'domcontentloaded'});
 const capture=async name=>{const b=await page.screenshot({scale:'css',timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);fs.writeFileSync(path.join(out,name+'.png'),b,{flag:'wx'});receipt.screenshots.push({name:name+'.png',...row(b),actual_original_png:true});save();return {b,im}};
 async function tapAnchor(a){
  ck(!!a,'exact reviewed genuine raw anchor exists');
  let stale=0,last=null;
  for(let i=0;i<50;i++){
   const start=Date.now(),b=await page.screenshot({scale:'css',timeout:45000}),captured=Date.now(),im=PNG.sync.read(b);
   const matched=im.width===W&&im.height===VH&&matches(im,a);
   last={b,start,captured,matched};
   if(!matched){await page.waitForTimeout(400);continue;}
   const box=await page.locator('canvas#canvas').boundingBox(),geometry=Date.now();
   if(!box||a.point[0]<box.x||a.point[0]>=box.x+box.width||a.point[1]<box.y||a.point[1]>=box.y+box.height)continue;
   // Strict gate immediately before raw touch: no file or receipt write between
   // timestamp and send. Preserve rejected same-anchor captures separately.
   const tapStarted=Date.now(),age=tapStarted-start;
   if(age>10000){
    const n='superseded-'+a.id+'-'+(++stale)+'.png';fs.writeFileSync(path.join(out,n),b,{flag:'wx'});
    receipt.screenshots.push({name:n,...row(b),actual_original_png:true,actual_verified_crop:true,superseded_no_tap:true,point:a.point,age_ms:age,capture_start_ms:start,capture_done_ms:captured,geometry_done_ms:geometry});save();
    if(stale>=3)throw Error('HOLD strict 10s actual same-anchor freshness, no raw touch: '+a.id);
    continue;
   }
   await page.touchscreen.tap(...a.point);const tapCompleted=Date.now();
   const n='anchor-'+a.id+'.png';fs.writeFileSync(path.join(out,n),b,{flag:'wx'});
   receipt.screenshots.push({name:n,...row(b),actual_original_png:true,actual_verified_crop:true,point:a.point,age_ms:age,capture_start_ms:start,capture_done_ms:captured,geometry_done_ms:geometry,actual_raw_send_ms:tapStarted,actual_raw_completed_ms:tapCompleted});save();return;
  }
  if(last){const n='HOLD-last-anchor-'+a.id+'.png';fs.writeFileSync(path.join(out,n),last.b,{flag:'wx'});receipt.screenshots.push({name:n,...row(last.b),actual_original_png:true,actual_matched:last.matched,superseded_no_tap:true});save();}
  throw Error('HOLD genuine label or geometry not matched: '+a.id);
 }
 for(const id of ['primary','civic','crossroads'])await tapAnchor(known.find(a=>a.id===id));
 // Separate actual current Web discovery at the previously unreviewed 4-choice UI.
 // No coordinates are guessed by source. A subsequent exact review file may
 // contain count Continue and v4 row; each still passes live screenshot crop.
 if(!reviewed?.anchors.some(a=>a.id==='continue4-v4-count')){await page.waitForTimeout(1200);await capture('HOLD-unreviewed-current-four-lineage-count-menu');ck(JSON.stringify(await storage())===JSON.stringify(seeds),'all seven exact slots unchanged');receipt.status='HOLD_ACTUAL_COUNT_MENU_REVIEW';save();return;}
 await tapAnchor(reviewed.anchors.find(a=>a.id==='continue4-v4-count'));
 if(!reviewed.anchors.some(a=>a.id==='continueRiverwood4-v4-picker')){await page.waitForTimeout(1200);await capture('HOLD-unreviewed-current-four-lineage-picker');ck(JSON.stringify(await storage())===JSON.stringify(seeds),'all seven exact slots unchanged');receipt.status='HOLD_ACTUAL_V4_PICKER_REVIEW';save();return;}
 await tapAnchor(reviewed.anchors.find(a=>a.id==='continueRiverwood4-v4-picker'));

 // Diagnostic only: the exact final raw 河谷 action already happened above.
 // No renderer loads, no new raw touch/paid action, no forced state, no clock
 // mutation. Preserve actual current original and raw native adapter state.
 receipt.diagnosticStage='after-real-v4-picker-tap';save();
 const sample=()=>page.evaluate(async()=>{const q=window.__R252d,h=window.ValleyCrownRenderBridge,s=q?.client.snapshot,canvas=document.querySelector('canvas#canvas'),gl=canvas?.getContext('webgl2');
  const desc=(o,k)=>{const d=Object.getOwnPropertyDescriptor(o??{},k);return d&&{value:typeof d.value==='function'?'function':d.value,writable:d.writable,configurable:d.configurable}};
  const b=canvas?.getBoundingClientRect();const current=s?.active?{schema:s.schema,lineage:s.lineage,tick:s.tick,session:s.session,seq:s.sequence,paused:s.paused,input:s.input_allowed,riverwood_live:s.riverwood_live,hud:s.hud,view:s.view,actors:s.actors,sites:s.sites,stocks:s.stocks,flags:s.flags,keeps:s.keeps,terrain:s.terrain,settlement_authority:s.settlement_authority,stock_art_current:s.stock_art_current,native_draw_budget:s.native_draw_budget}:s??null;
  return {at:performance.now(),attached:q?.attached??null,attachTimes:q?.attachTimes??[],detached:q?.detached??null,detachTimes:q?.detachTimes??[],received:q?.received??null,rawCount:q?.rawCount??null,rawRows:q?.rawRows??[],rawLast:q?.rawLast??null,adapterErrors:q?.errors??[],snapshot:current,host:{enabled:h?.enabled,protocol:h?.protocol,namespace:desc(h,'save_namespace'),globalNamespace:desc(window,'ValleyCrownNewEngineSaveNamespace'),riverwood:desc(h,'riverwood_live'),verifier:desc(h,'riverwood_snapshot_authority'),nativeDrawState:h?.native_draw_state,nativeDrawSession:h?.native_draw_session,nativeDrawHeartbeat:h?.native_draw_heartbeat},nativeCanvas:b?[b.x,b.y,b.width,b.height]:null,gl:gl?{available:true,contextLost:gl.isContextLost(),maxTextureImageUnits:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),renderer:gl.getParameter(gl.RENDERER)}:{available:false}};
 });
 receipt.postPickSamples=[];
 for(const delay of [0,4000,8000,16000,30000]){
  if(delay)await page.waitForTimeout(delay);
  const q=await sample();receipt.postPickSamples.push(q);save();
  if(q.snapshot?.active===true&&q.snapshot.lineage===4&&q.snapshot.tick===479&&q.snapshot.paused===true&&!q.snapshot.input&&q.snapshot.riverwood_live?.actual_product_scope===true){receipt.actual_cold_restored_diagnostic=true;break;}
 }
 const shot=await capture('actual-post-v4-picker-native-diagnostic');
 const storageAfter=await storage();receipt.actual_post_pick_storage_hashes=Object.fromEntries(Object.entries(storageAfter).map(([k,v])=>[k,H(Buffer.from(v))]));receipt.all_seven_raw_slots_unchanged=JSON.stringify(storageAfter)===JSON.stringify(seeds);
 receipt.status=receipt.actual_cold_restored_diagnostic?'PRIVATE_DIAGNOSTIC_REAL_V4_NATIVE_COLD_CONFIRMED_RENDERER_NOT_LOADED':'HOLD_ACTUAL_NATIVE_POST_PICK_SCOPE_DIAGNOSTIC';
 receipt.actual_rendered_live=false;receipt.actual_gameplay_qualified=false;save();

}catch(e){receipt.error=String(e);receipt.status='HOLD_ACTUAL_BROWSER';save();process.exitCode=1;}finally{await context?.close();server.close();save();}})();
