/* Manual-only isolated public-runner QA. No external service, no artifact
 * upload, no screenshot bytes in logs, no package/browser download. */
import {createHash} from 'node:crypto';
import {spawn} from 'node:child_process';
import {readFileSync,existsSync,statSync,createReadStream,readdirSync,mkdirSync} from 'node:fs';
import {createServer} from 'node:http';
import {resolve,join,basename} from 'node:path';
const [stageArg,receiptArg,scratchArg,chrome]=process.argv.slice(2);
const need=(ok,m)=>{if(!ok)throw Error(m)}, sleep=ms=>new Promise(r=>setTimeout(r,ms));
const stage=resolve(stageArg), scratch=resolve(scratchArg), pins=JSON.parse(readFileSync(receiptArg,'utf8'));
const begin=performance.now(),now=()=>Math.round(performance.now()-begin);
const log=(kind,fields={})=>console.log('VC_MANUAL_WEB '+JSON.stringify({kind,elapsed_ms:now(),...fields}));
const sha=b=>createHash('sha256').update(b).digest('hex');
async function fileSha(p){const h=createHash('sha256');for await(const b of createReadStream(p))h.update(b);return h.digest('hex')}
const members=Object.keys(pins.files);need(pins.entry==='private-adoption.html'&&pins.public===false,'private stage only');
need(readdirSync(stage).sort().join('|')===members.sort().join('|'),'exact stage filenames');
for(const n of members){need(/^[a-zA-Z0-9._-]+$/.test(n),'safe staged file name');const p=join(stage,n);need(statSync(p).size===pins.files[n].bytes&&await fileSha(p)===pins.files[n].sha256,'exact stage artifact hash')}
function memory(){
 const mem={};for(const l of readFileSync('/proc/meminfo','utf8').split('\n')){const m=l.match(/^(MemAvailable|MemFree|SwapTotal|Shmem):\s+(\d+) kB/);if(m)mem[m[1]]=Number(m[2])*1024;}
 for(const key of ['memory.current','memory.max','memory.events','memory.peak'])try{mem[key]=readFileSync('/sys/fs/cgroup/'+key,'utf8').trim().slice(0,700)}catch{}
 return mem;
}
const available=memory().MemAvailable;need(available>=3*1024**3,'HOLD memory guard not met');
need(existsSync(chrome)&&statSync(chrome).isFile(),'runner Chrome unavailable');
log('preflight',{mem:memory(),entry:pins.entry,pck:Object.entries(pins.files).filter(([n])=>n.endsWith('.pck')).map(([n,v])=>v),wasm:Object.entries(pins.files).filter(([n])=>n.endsWith('.wasm')).map(([n,v])=>v)});
const mime={html:'text/html',js:'application/javascript',wasm:'application/wasm',pck:'application/octet-stream',png:'image/png'};
const server=createServer((req,res)=>{try{const u=new URL(req.url,'http://127.0.0.1'),name=u.pathname.slice(1);if(req.method!=='GET'||u.search||!members.includes(name)){res.writeHead(404);res.end();return}
 const p=join(stage,name);res.writeHead(200,{'Content-Type':mime[name.split('.').at(-1)]||'application/octet-stream','Content-Length':pins.files[name].bytes,'Cache-Control':'no-store','Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp'});createReadStream(p).pipe(res);log('local_response',{file:name,status:200,bytes:pins.files[name].bytes});
 }catch{res.writeHead(500);res.end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/'+pins.entry;
const profile=join(scratch,'chrome-profile');mkdirSync(profile);
let child,ws,seq=0,sid=null,crash=false,startTaps=0,opening=false,tickAdv=false,lastMem=0,roles=[];
const pending=new Map();
function procMetrics(){const rows=[]; for(const p of roles){try{const lines=readFileSync('/proc/'+p.id+'/status','utf8').split('\n');const row={pid:p.id,type:p.type};for(const l of lines){const m=l.match(/^(VmRSS|VmHWM|RssAnon|RssFile|RssShmem|VmSwap):\s+(\d+) kB/);if(m)row[m[1]]=Number(m[2])*1024;}rows.push(row)}catch{}}return rows;}
const sample=setInterval(()=>{const mem=memory();if(now()-lastMem>4000){lastMem=now();log('memory_sample',{mem,chrome:procMetrics()});}},1000);
function wire(method,params={},sessionId=null,ms=20000){return new Promise((resolve,reject)=>{if(crash||!ws||ws.readyState!==WebSocket.OPEN){reject(Error('CDP target unavailable'));return}
 const id=++seq;const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout '+method))},ms);
 pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}: {})}));});}
function onMessage(ev){let m;try{m=JSON.parse(ev.data)}catch{return}
 if(m.id){const p=pending.get(m.id);if(!p)return;pending.delete(m.id);clearTimeout(p.timer);if(m.error)p.reject(Error('CDP error '+m.error.code));else p.resolve(m.result);return;}
 if(m.method==='Target.targetCrashed'||m.method==='Inspector.targetCrashed'){crash=true;log('target_crashed',{event:m.method,status:m.params?.status,errorCode:m.params?.errorCode,mem:memory(),chrome:procMetrics()});for(const [id,p] of pending){clearTimeout(p.timer);p.reject(Error('CDP target crashed'));pending.delete(id)}}
 if(m.method==='Runtime.consoleAPICalled'){
  const a=m.params?.args||[];const line=a.map(x=>typeof x.value==='string'?x.value:'').join(' ');
  if(line.startsWith('VC_FOUR_STARTUP_MEMORY '))try{const q=JSON.parse(line.slice(23));need(typeof q.phase==='string'&&/^[a-z0-9_]{1,80}$/.test(q.phase),'native phase token');log('native_phase',{phase:q.phase,ms:q.ms,frame:q.frame,godot_static_bytes:q.godot_static_bytes,godot_object_count:q.godot_object_count,godot_resource_count:q.godot_resource_count,counters_may_be_unavailable_in_release:true})}catch{log('native_phase_parse_hold')}
  else if(line.startsWith('VC_PRIVATE_PACK_TRANSPORT ')){const phase=line.split(' ')[1];if(/^[a-z0-9_]{1,80}$/.test(phase))log('transport_phase',{phase});}
  else if(m.params.type==='error')log('browser_console_error',{sha256:sha(line),length:line.length});
 }
}
const js="(()=>{const r=window.ValleyCrownR222NativeRoute||null,n=window.ValleyCrownSpacingReadback||null,c=document.querySelector('canvas'),b=c?.getBoundingClientRect(),v=window.visualViewport;return {r:r?{state:r.state,viewport:r.viewport,buttons:r.buttons,title_modes:r.title_modes,title_observation:r.title_observation}:null,n:n?{active:n.active,paused:n.paused,tick:n.tick,seats:n.seats,keep_nodes:n.keep_nodes,model_bound:n.model_bound,actual_art_model_instance:n.actual_art_model_instance}:null,canvas:c?{backing:[c.width,c.height],rect:[b.x,b.y,b.width,b.height]}:null,window:[innerWidth,innerHeight,devicePixelRatio,v?.width,v?.height],adoption:window.ValleyCrownPrivatePackTransport?.()||null,heap:performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize,limit:performance.memory.jsHeapSizeLimit}:null}})()";
async function observation(){const q=await wire('Runtime.evaluate',{expression:js,returnByValue:true},sid,40000);need(!q.exceptionDetails&&q.result?.value,'passive native observation unavailable');return q.result.value;}
async function screenshot(label){const q=await wire('Page.captureScreenshot',{format:'png',fromSurface:true},sid,20000),b=Buffer.from(q.data,'base64');need(b.length>100&&b.readUInt32BE(12)===0x49484452,'actual PNG screenshot');log('actual_screenshot_digest_only',{label,bytes:b.length,width:b.readUInt32BE(16),height:b.readUInt32BE(20),sha256:sha(b),downloadable:false});}
try{
 child=spawn(chrome,['--headless=new','--no-sandbox','--no-first-run','--disable-background-networking','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=844,390','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--disk-cache-size=1048576','about:blank'],{stdio:['ignore','ignore','pipe']});
 // Chrome stderr may include paths/URLs; never write raw to public logs.
 child.stderr.on('data',()=>{});
 child.on('exit',(code,signal)=>{if(!tickAdv)log('chrome_exit',{code,signal});});
 const portfile=join(profile,'DevToolsActivePort');
 for(let i=0;i<100&&!existsSync(portfile);i++)await sleep(100);
 need(existsSync(portfile),'Chrome debug port unavailable');const [port,endpoint]=readFileSync(portfile,'utf8').trim().split('\n');
 need(/^\d{1,5}$/.test(port)&&/^\/devtools\/browser\//.test(endpoint),'exact local CDP endpoint');
 ws=new WebSocket('ws://127.0.0.1:'+port+endpoint);await new Promise((r,j)=>{const t=setTimeout(()=>j(Error('CDP open timeout')),5000);ws.addEventListener('open',()=>{clearTimeout(t);r()},{once:true});ws.addEventListener('error',()=>{clearTimeout(t);j(Error('CDP open failed'))},{once:true})});
 ws.addEventListener('message',onMessage);
 await wire('Target.setDiscoverTargets',{discover:true});
 const v=await wire('Browser.getVersion');log('browser',{product:v.product,protocolVersion:v.protocolVersion});
 const g=await wire('SystemInfo.getInfo');log('gpu',{devices:g.gpu?.devices?.map(x=>({vendorString:x.vendorString,deviceString:x.deviceString})),glRenderer:g.gpu?.auxAttributes?.glRenderer});
 roles=(await wire('SystemInfo.getProcessInfo')).processInfo||[];
 const target=(await wire('Target.getTargets')).targetInfos.find(x=>x.type==='page');need(target,'browser target');
 sid=(await wire('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId;
 for(const domain of ['Page','Runtime','Network','Inspector','Performance'])await wire(domain+'.enable',{},sid);
 await wire('Network.setCacheDisabled',{cacheDisabled:true},sid);
 await wire('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:1,mobile:true,screenWidth:844,screenHeight:390},sid);
 await wire('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5},sid);
 await wire('Page.navigate',{url},sid);log('navigated');
 const titleDeadline=performance.now()+60000;let q;
 while(performance.now()<titleDeadline){q=await observation();if(q.r?.state==='hub'&&q.r.buttons?.length)break;await sleep(600)}
 need(q?.r?.state==='hub','actual native title unavailable');
 const ad=q.adoption?.actualPackAdoption,pk=Object.entries(pins.files).find(([n,v])=>n.endsWith('.pck')&&ad?.actualBytes===v.bytes&&ad?.actualPath==='frontier-r179-native-playable-private-'+v.sha256+'.pck');
 need(ad?.actualSameBackingBuffer===true&&ad.actualExternalRefDropped===true&&ad.actualPackPreloadQueueUsed===false&&ad.actualWasmVerifiedBeforePack===true&&pk,'actual exact exclusive backing adoption');
 const r=q.r,o=r.title_observation;need(r.title_modes?.actual_selected_count===4&&o?.actual_real_button_callbacks===true&&o.actual_live_safe_geometry===true,'actual 4P title callback');
 const b=r.buttons.find(x=>x.action==='start_selected');need(b?.actual_exact_connected_callback===true&&b.actual_selected_count===4,'current real Start button');
 const [x,y,w,h]=b.clip,[vx,vy,vw,vh]=r.viewport,[cx,cy,cw,ch]=q.canvas.rect;
 const tx=cx+(x+w/2-vx)*cw/vw,ty=cy+(y+h/2-vy)*ch/vh;
 need(w*cw/vw>=44&&h*ch/vh>=44&&tx>=cx&&ty>=cy&&tx<cx+cw&&ty<cy+ch,'actual touch geometry');
 log('native_title',{actual_window:q.window,actual_native_viewport:r.viewport,actual_canvas:q.canvas,adoption:{actualBytes:ad.actualBytes,actualSameBackingBuffer:true},heap:q.heap});
 roles=(await wire('SystemInfo.getProcessInfo')).processInfo||[];log('pre_start_memory',{mem:memory(),chrome:procMetrics()});
 await screenshot('title');log('physical_start',{point:[tx,ty],action:b.action});startTaps=1;
 await wire('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:tx,y:ty,id:1}]},sid);
 await wire('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]},sid);
 const startDeadline=performance.now()+95000;let first=null;
 while(performance.now()<startDeadline){q=await observation();const n=q.n; if(q.r?.state==='four_native_unchanged'&&n?.active&&n.seats===4&&n.keep_nodes===4&&n.model_bound===true){if(first===null){first=n.tick;opening=true;log('actual_native_four_opening',{tick:first,seats:4,keeps:4,canvas:q.canvas,heap:q.heap});await screenshot('battle');}else if(n.tick>first){tickAdv=true;log('actual_native_tick_advance',{first,tick:n.tick});break}}await sleep(600)}
 need(tickAdv,'actual 4P advancing tick absent');
 log('PASS',{startTaps,opening,tickAdv,public:false,shareableScreenshot:false}); 
}catch(e){log('HOLD',{reason:String(e.message).slice(0,100),startTaps,opening,tickAdv,crash,mem:memory(),chrome:procMetrics(),public:false,shareableScreenshot:false});process.exitCode=1}
finally{clearInterval(sample);if(ws?.readyState===WebSocket.OPEN)ws.close();child?.kill('SIGTERM');server.close();}
