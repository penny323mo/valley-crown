/* Manual owner-only loopback QA. One fresh Chrome session per invocation.
 * No public hosting, external service, screenshot bytes in logs or game-file upload. */
import {createHash} from 'node:crypto';
import {spawn} from 'node:child_process';
import {readFileSync,writeFileSync,renameSync,existsSync,statSync,createReadStream,readdirSync,mkdirSync} from 'node:fs';
import {createServer} from 'node:http';
import {resolve,join} from 'node:path';

const [stageArg,receiptArg,scratchArg,chrome,modeArg,artifactArg]=process.argv.slice(2);
const need=(ok,m)=>{if(!ok)throw Error(m)},sleep=ms=>new Promise(r=>setTimeout(r,ms));
const r102=modeArg==="6-r102";
const mode=r102?6:Number(modeArg);
need(["4","6","6-r102"].includes(modeArg),'exact mode 4, 6 or 6-r102 required');
const stage=resolve(stageArg),scratch=resolve(scratchArg),artifact=resolve(artifactArg);
need(artifact!==stage&&!artifact.startsWith(stage+'/'),'separate artifact directory');
mkdirSync(scratch,{recursive:false});need(existsSync(artifact)&&statSync(artifact).isDirectory(),'artifact directory required');
const begin=performance.now(),now=()=>Math.round(performance.now()-begin);
const sha=b=>createHash('sha256').update(b).digest('hex');
const report={schema:'vc-private-browser-diagnostic/2',commit:process.env.GITHUB_SHA||null,mode,status:'RUNNING',phase:'preflight',private:true,public:false,physical_iPhone_tested:false,viewport_css:[844,390],fresh_chrome_profile:false,mode_taps:0,start_taps:0,timings_ms:{},screenshots:{},errors:[],error_count:0,download:{},battle:null};
if(r102)report.route_variant="r402-private-r102-fresh-only";
const reportPath=join(scratch,'mode-report.json');
function persist(){const temp=reportPath+'.tmp';writeFileSync(temp,JSON.stringify(report,null,2)+'\n');renameSync(temp,reportPath);}
function log(kind,fields={}){console.log('VC_MANUAL_WEB '+JSON.stringify({mode,kind,elapsed_ms:now(),...fields}));}
function phase(name){report.phase=name;persist();log(name);}
function safeText(line){
 return String(line??'').replace(/https?:\/\/[^\s)\]"']+/gi,'[url]').replace(/(?:file:\/\/)?(?:\/home\/|\/tmp\/|\/opt\/|\/runner\/|\/workspace\/|\/__w\/)[^\s)\]"']+/g,'[local-path]').replace(/\b(?:Bearer|token|password|secret|authorization)\s*[:= ]\s*[^\s,;]+/gi,'[redacted]').replace(/[A-Za-z0-9_+\/-]{100,}={0,2}/g,'[long-value]').replace(/[\u0000-\u001f]+/g,' ').slice(0,400);
}
function recordError(kind,line){if(report.status!=='RUNNING')return;report.error_count++;const message=safeText(line)||'(no message)';if(report.errors.length<40)report.errors.push({kind,message});log('browser_error',{kind,message});persist();}
async function fileSha(p){const h=createHash('sha256');for await(const b of createReadStream(p))h.update(b);return h.digest('hex')}
function memory(){
 const mem={};for(const l of readFileSync('/proc/meminfo','utf8').split('\n')){const m=l.match(/^(MemAvailable|MemFree|SwapTotal|Shmem):\s+(\d+) kB/);if(m)mem[m[1]]=Number(m[2])*1024;}
 for(const key of ['memory.current','memory.max','memory.events','memory.peak'])try{mem[key]=readFileSync('/sys/fs/cgroup/'+key,'utf8').trim().slice(0,700)}catch{}
 return mem;
}
let child,ws,server,sample,sid=null,seq=0,crash=false,roles=[],lastMem=0,pins,url;
let firstResponseMs=null,lastCompletedMs=null;
const pending=new Map(),requests=new Map(),completed=[];
function procMetrics(){const rows=[];for(const p of roles){try{const lines=readFileSync('/proc/'+p.id+'/status','utf8').split('\n');const row={pid:p.id,type:p.type};for(const l of lines){const m=l.match(/^(VmRSS|VmHWM|RssAnon|RssFile|RssShmem|VmSwap):\s+(\d+) kB/);if(m)row[m[1]]=Number(m[2])*1024;}rows.push(row)}catch{}}return rows;}
function localName(value){try{const u=new URL(value);return u.origin===new URL(url).origin?u.pathname.slice(1):null}catch{return null}}
function downloadSummary(){
 const rows={};for(const row of completed){const q=rows[row.file]??={responses:0,streamed_body_bytes:0,declared_content_length_bytes:0};q.responses++;q.streamed_body_bytes+=row.body;q.declared_content_length_bytes+=row.declared;}
 let encoded=0,bodyObserved=0,finishedCount=0;for(const r of requests.values())if(r.finished&&r.local){encoded+=r.transfer||0;bodyObserved+=r.data||0;finishedCount++;if(rows[r.local]){rows[r.local].cdp_finished=(rows[r.local].cdp_finished||0)+1;rows[r.local].cdp_encoded_transfer_bytes=(rows[r.local].cdp_encoded_transfer_bytes||0)+(r.transfer||0);rows[r.local].cdp_data_received_bytes=(rows[r.local].cdp_data_received_bytes||0)+(r.data||0);}}
 return {server_completed_response_count:completed.length,server_streamed_body_bytes:completed.reduce((n,r)=>n+r.body,0),server_declared_content_length_bytes:completed.reduce((n,r)=>n+r.declared,0),cdp_completed_request_count:finishedCount,cdp_encoded_transfer_bytes:encoded,cdp_data_received_bytes:bodyObserved,first_response_ms:firstResponseMs,last_completed_response_ms:lastCompletedMs,download_duration_ms:firstResponseMs===null||lastCompletedMs===null?null:lastCompletedMs-firstResponseMs,per_file:rows,notes:'Server body bytes are completed loopback stream bytes; CDP encoded transfer may include HTTP headers. No cache, no claim about external internet speed.'};
}
function wire(method,params={},sessionId=null,ms=20000){return new Promise((resolve,reject)=>{if(crash||!ws||ws.readyState!==WebSocket.OPEN){reject(Error('CDP target unavailable'));return}const id=++seq;const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout '+method))},ms);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});}
function onMessage(ev){let m;try{m=JSON.parse(ev.data)}catch{return}
 if(m.id){const p=pending.get(m.id);if(!p)return;pending.delete(m.id);clearTimeout(p.timer);if(m.error)p.reject(Error('CDP '+m.error.code+' '+safeText(m.error.message)));else p.resolve(m.result);return;}
 if(m.method==='Target.targetCrashed'||m.method==='Inspector.targetCrashed'){crash=true;recordError('target_crashed',m.method+' '+(m.params?.status||'')+' '+(m.params?.errorCode||''));for(const [id,p] of pending){clearTimeout(p.timer);p.reject(Error('CDP target crashed'));pending.delete(id)}return;}
 if(m.sessionId!==sid)return;
 const v=m.params||{};
 if(m.method==='Network.requestWillBeSent'){const local=localName(v.request?.url);if(local)requests.set(v.requestId,{local,data:0,finished:false});}
 if(m.method==='Network.responseReceived'){const r=requests.get(v.requestId);if(r){r.status=v.response?.status;r.content_length=v.response?.headers?.['Content-Length']??v.response?.headers?.['content-length']??null;if(r.status>=400)recordError('http_error',r.local+' HTTP '+r.status);}}
 if(m.method==='Network.dataReceived'){const r=requests.get(v.requestId);if(r)r.data+=Number(v.dataLength)||0;}
 if(m.method==='Network.loadingFinished'){const r=requests.get(v.requestId);if(r){r.finished=true;r.transfer=Number(v.encodedDataLength)||0;}}
 if(m.method==='Network.loadingFailed'){const r=requests.get(v.requestId);if(r)recordError('network_failed',r.local+' '+v.errorText);}
 if(m.method==='Runtime.exceptionThrown')recordError('runtime_exception',v.exceptionDetails?.exception?.description||v.exceptionDetails?.text);
 if(m.method==='Log.entryAdded'&&v.entry?.level==='error')recordError('browser_log_error',v.entry.text);
 if(m.method==='Runtime.consoleAPICalled'){
  const a=v.args||[];const line=a.map(x=>typeof x.value==='string'?x.value:(x.description||'')).join(' ');
  if(line.startsWith('VC_FOUR_STARTUP_MEMORY '))try{const q=JSON.parse(line.slice(23));if(typeof q.phase==='string'&&/^[a-z0-9_]{1,80}$/.test(q.phase))log('native_phase',{phase:q.phase,ms:q.ms,frame:q.frame,godot_static_bytes:q.godot_static_bytes,godot_object_count:q.godot_object_count,godot_resource_count:q.godot_resource_count,counters_may_be_unavailable_in_release:true})}catch{}
  else if(line.startsWith('VC_PRIVATE_PACK_TRANSPORT ')){const p=line.split(' ')[1];if(/^[a-z0-9_]{1,80}$/.test(p))log('transport_phase',{phase:p});}
  else if(v.type==='error'||/^(?:SCRIPT ERROR:|ERROR:|Parse Error:)/.test(line))recordError('console_error',line);
 }
}
const js=`(()=>{const r=window.ValleyCrownR222NativeRoute||null,f=window.ValleyCrownSpacingReadback||null,s=window.ValleyCrownR122SixNativeReadback||null,c=document.querySelector('canvas'),b=c?.getBoundingClientRect(),v=window.visualViewport;const pick=(x,keys)=>x?Object.fromEntries(keys.map(k=>[k,x[k]])):null;return {r:pick(r,['state','viewport','buttons','title_modes','title_observation','web_admission','sequence','epoch','published_browser_ms','native_identity','geometry','model_instance','seats','keep_nodes','width','hex','tick','paused','input_allowed','actual_route_release','save_mode','research_admitted','actual_six_manual_slot_closed','actual_no_save_button','bot_count','fog_size']),n:pick(f,['active','paused','tick','seats','keep_nodes','model_bound','actual_art_model_instance','actual_art_browser_published_ms']),s:pick(s,['active','paused','tick','seats','keep_nodes','model_bound','profile','geometry','model','actual_model_instance','sequence','input_allowed','actual_route_release','published_browser_ms']),canvas:c?{backing:[c.width,c.height],rect:[b.x,b.y,b.width,b.height]}:null,window:[innerWidth,innerHeight,devicePixelRatio,v?.width,v?.height],adoption:window.ValleyCrownPrivatePackTransport?.()||null}})()`;
async function observation(){const q=await wire('Runtime.evaluate',{expression:js,returnByValue:true},sid,25000);need(!q.exceptionDetails&&q.result?.value,'passive native observation unavailable');return q.result.value;}
async function screenshot(label){const q=await wire('Page.captureScreenshot',{format:'png',fromSurface:true},sid,20000),b=Buffer.from(q.data,'base64');need(b.length>100&&b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))&&b.readUInt32BE(12)===0x49484452&&b.readUInt32BE(16)>0&&b.readUInt32BE(20)>0,'actual PNG screenshot');const name=label+'-'+(r102?'6p-r102':mode+'p')+'.png';need(!existsSync(join(artifact,name)),'screenshot already exists');writeFileSync(join(artifact,name),b,{flag:'wx'});report.screenshots[label]={file:name,bytes:b.length,width:b.readUInt32BE(16),height:b.readUInt32BE(20),sha256:sha(b),actual_cdp_capture:true};persist();log('actual_screenshot',report.screenshots[label]);}
function titleReady(q,selected){const r=q?.r,o=r?.title_observation;return r?.state==='hub'&&r.title_modes?.actual_selected_count===selected&&o?.actual_real_button_callbacks===true&&o.actual_live_safe_geometry===true&&r.buttons?.length>0;}
async function tap(q,action,selected){const b=q.r.buttons.find(x=>x.action===action);need(b?.actual_exact_connected_callback===true,'actual callback unavailable '+action);if(action==='start_selected')need(b.actual_selected_count===selected,'actual selected start mismatch');const [x,y,w,h]=b.clip,[vx,vy,vw,vh]=q.r.viewport,[cx,cy,cw,ch]=q.canvas.rect;const tx=cx+(x+w/2-vx)*cw/vw,ty=cy+(y+h/2-vy)*ch/vh;need(w*cw/vw>=44&&h*ch/vh>=44&&tx>=cx&&ty>=cy&&tx<cx+cw&&ty<cy+ch,'actual CSS touch geometry '+action);const hit=await wire('Runtime.evaluate',{expression:`document.elementFromPoint(${tx},${ty})===document.querySelector('canvas')`,returnByValue:true},sid);need(hit.result?.value===true,'actual canvas touch hit '+action);await wire('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:tx,y:ty,id:1}]},sid);await wire('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]},sid);log('physical_touch',{action,point:[tx,ty]});}
function live(q){const r=q?.r;if(mode===4){const n=q?.n;return r?.state==='four_native_unchanged'&&n?.active===true&&n.paused===false&&n.seats===4&&n.keep_nodes===4&&n.model_bound===true&&n.actual_art_model_instance?{state:r.state,model_instance:n.actual_art_model_instance,identity:'v17_civic_crossroads_timber_model_4p_v1',geometry:'v15_civic_crossroads_4p_geometry_v1',identity_evidence:'validated SpacingScope.active_view current native readback',seats:4,keeps:4,tick:n.tick,epoch:r.epoch,published_browser_ms:n.actual_art_browser_published_ms}:null;}
 const n=q?.s,release=n?.actual_route_release;
 if(r102){
  const p=release?.actual_initial_resource_proof;
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const real=r?.state==="six_r102_private"&&r.native_identity==="v102_parallel_fronts_equal_neutral_model_v1"&&r.geometry==="v102_parallel_fronts_equal_neutral_geometry_v1"&&r.seats===6&&r.keep_nodes===6&&r.width===337&&r.hex===true&&r.bot_count===5&&r.fog_size===113569&&r.paused===false&&r.input_allowed===true&&r.save_mode==="fresh_only_codec_unqualified"&&r.actual_six_manual_slot_closed===true&&r.actual_no_save_button===true&&r.research_admitted===false&&n?.active===true&&n.model_bound===true&&n.paused===false&&n.seats===6&&n.keep_nodes===6&&n.profile==="vc-r402-private-r102-six-web/1"&&n.model===r.native_identity&&n.geometry===r.geometry&&n.actual_model_instance===r.model_instance&&n.input_allowed===true&&release?.actual_process_running===true&&release.actual_input_released===true&&release.actual_tick_zero_at_router_release===true&&release.actual_process_off_before_release===true&&release.actual_gui_held_before_release===true&&release.actual_unhandled_input_held_before_release===true&&release.actual_model_instance===n.actual_model_instance&&release.actual_router_epoch===r.epoch&&eq(r.actual_route_release,release)&&p?.ok===true&&p.actual_tick===0&&p.model===n.model&&p.geometry===n.geometry&&p.manifest_sha==="c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2"&&p.r218_service_claim===false&&eq(p.actual_home_totals,Array(6).fill([660,840,240]))&&eq(p.actual_neutral_totals,Array(7).fill([230,260,85]));
  return real?{state:r.state,model_instance:n.actual_model_instance,identity:n.model,geometry:n.geometry,identity_evidence:"matching concrete router/R102 native readback and held tickzero model proof",seats:6,keeps:6,tick:n.tick,epoch:r.epoch,published_browser_ms:n.published_browser_ms,actual_fresh_only:true,actual_no_save_button:r.actual_no_save_button,actual_six_manual_slot_closed:r.actual_six_manual_slot_closed,research_admitted:r.research_admitted,actual_initial_resource_proof:p,actual_route_release:release}:null;
 }

 return r?.state==='six_balanced_private'&&r.native_identity==='v218_parallel_fronts_equal_service_model_v1'&&r.geometry==='v218_parallel_fronts_equal_service_geometry_v1'&&r.seats===6&&r.keep_nodes===6&&r.width===337&&r.hex===true&&r.paused===false&&r.input_allowed===true&&n?.active===true&&n.model_bound===true&&n.paused===false&&n.seats===6&&n.keep_nodes===6&&n.profile==='vc-r272-private-six-balanced-web/1'&&n.model===r.native_identity&&n.geometry===r.geometry&&n.actual_model_instance===r.model_instance&&n.input_allowed===true&&release?.actual_process_running===true&&release.actual_input_released===true&&release.actual_model_instance===n.actual_model_instance?{state:r.state,model_instance:n.actual_model_instance,identity:n.model,geometry:n.geometry,identity_evidence:'matching concrete R222 router and R122 native readback',seats:6,keeps:6,tick:n.tick,epoch:r.epoch,published_browser_ms:n.published_browser_ms}:null;
}
persist();
try{
 pins=JSON.parse(readFileSync(receiptArg,'utf8'));const members=Object.keys(pins.files);
 need(pins.entry==='private-adoption.html'&&pins.public===false,'private stage only');
 const args=['--vc-four-startup-memory-probe',...(mode===6?[r102?'--r402-private-six-r102-web':'--r272-private-six-balanced-web']:[])];
 need(JSON.stringify(pins.private_diagnostic_user_args)===JSON.stringify(args),'exact private mode stage args');
 need(readdirSync(stage).sort().join('|')===members.sort().join('|'),'exact stage filenames');
 for(const n of members){need(/^[a-zA-Z0-9._-]+$/.test(n),'safe staged file name');const p=join(stage,n);need(statSync(p).size===pins.files[n].bytes&&await fileSha(p)===pins.files[n].sha256,'exact stage artifact hash');}
 need(memory().MemAvailable>=3*1024**3,'memory guard not met');need(existsSync(chrome)&&statSync(chrome).isFile(),'runner Chrome unavailable');
 const pck=members.find(n=>n.endsWith('.pck')),wasm=members.find(n=>n.endsWith('.wasm'));need(pck&&wasm,'exact pack and wasm');
 report.expected_payload={pck:pins.files[pck],wasm:pins.files[wasm]};report.stage_args=args;persist();
 const mime={html:'text/html',js:'application/javascript',wasm:'application/wasm',pck:'application/octet-stream',png:'image/png'};
 server=createServer((req,res)=>{try{const u=new URL(req.url,'http://127.0.0.1'),name=u.pathname.slice(1);if(req.method!=='GET'||u.search||!members.includes(name)){res.writeHead(404);res.end();return;}
  const p=join(stage,name),declared=pins.files[name].bytes;let body=0;if(firstResponseMs===null)firstResponseMs=now();const stream=createReadStream(p);stream.on('data',b=>body+=b.length);stream.on('error',()=>{res.destroy();recordError('server_stream','local stream failed '+name);});res.on('finish',()=>{completed.push({file:name,declared,body});lastCompletedMs=now();report.download=downloadSummary();persist();log('local_response_complete',{file:name,status:200,declared_content_length:declared,streamed_body:body});});res.writeHead(200,{'Content-Type':mime[name.split('.').at(-1)]||'application/octet-stream','Content-Length':declared,'Cache-Control':'no-store','Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp'});stream.pipe(res);
 }catch{res.writeHead(500);res.end();recordError('server_response','local response failed');}});
 await new Promise((r,j)=>{server.once('error',j);server.listen(0,'127.0.0.1',r)});url='http://127.0.0.1:'+server.address().port+'/'+pins.entry;
 const profile=join(scratch,'chrome-profile');mkdirSync(profile);report.fresh_chrome_profile=true;phase('chrome_launch');
 child=spawn(chrome,['--headless=new','--no-sandbox','--no-first-run','--disable-background-networking','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=844,390','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--disk-cache-size=1048576','about:blank'],{stdio:['ignore','ignore','pipe']});
 child.stderr.on('data',()=>{});child.on('error',e=>recordError('chrome_launch',e.message));
 child.on('exit',(code,signal)=>{if(report.status==='RUNNING'){crash=true;recordError('chrome_exit','code='+code+' signal='+signal)}});
 const portfile=join(profile,'DevToolsActivePort');for(let i=0;i<100&&!existsSync(portfile);i++)await sleep(100);
 need(existsSync(portfile),'Chrome debug port unavailable');const [port,endpoint]=readFileSync(portfile,'utf8').trim().split('\n');need(/^\d{1,5}$/.test(port)&&/^\/devtools\/browser\//.test(endpoint),'exact local CDP endpoint');
 ws=new WebSocket('ws://127.0.0.1:'+port+endpoint);await new Promise((r,j)=>{const t=setTimeout(()=>j(Error('CDP open timeout')),5000);ws.addEventListener('open',()=>{clearTimeout(t);r()},{once:true});ws.addEventListener('error',()=>{clearTimeout(t);j(Error('CDP open failed'))},{once:true})});
 ws.addEventListener('message',onMessage);await wire('Target.setDiscoverTargets',{discover:true});
 const v=await wire('Browser.getVersion'),g=await wire('SystemInfo.getInfo');report.browser={product:v.product,protocolVersion:v.protocolVersion,glRenderer:g.gpu?.auxAttributes?.glRenderer||null};persist();roles=(await wire('SystemInfo.getProcessInfo')).processInfo||[];
 sample=setInterval(()=>{if(now()-lastMem>4000){lastMem=now();log('memory_sample',{mem:memory(),chrome:procMetrics()})}},1000);
 const target=(await wire('Target.getTargets')).targetInfos.find(x=>x.type==='page');need(target,'browser target');sid=(await wire('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId;
 for(const domain of ['Page','Runtime','Network','Inspector','Performance','Log'])await wire(domain+'.enable',{},sid);
 await wire('Network.setCacheDisabled',{cacheDisabled:true},sid);report.cache_disabled=true;await wire('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:1,mobile:true,screenWidth:844,screenHeight:390},sid);await wire('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5},sid);
 report.timings_ms.navigation_start=now();phase('navigating');const nav=await wire('Page.navigate',{url},sid);need(!nav?.errorText,'navigation failed '+safeText(nav?.errorText));
 const titleDeadline=performance.now()+65000;let q;
 while(performance.now()<titleDeadline){q=await observation();if(titleReady(q,4))break;need(q?.adoption?.state!=='hold','private transport HOLD');await sleep(600);}
 need(titleReady(q,4),'actual default native title unavailable');
 const ad=q.adoption?.actualPackAdoption;need(ad?.actualSameBackingBuffer===true&&ad.actualExternalRefDropped===true&&ad.actualPackPreloadQueueUsed===false&&ad.actualWasmVerifiedBeforePack===true&&ad.actualBytes===pins.files[pck].bytes&&ad.actualPath==='frontier-r179-native-playable-private-'+pins.files[pck].sha256+'.pck','actual exact exclusive backing adoption');
 report.timings_ms.title_ready=now();report.timings_ms.navigation_to_title=report.timings_ms.title_ready-report.timings_ms.navigation_start;report.adoption={actualBytes:ad.actualBytes,actualSameBackingBuffer:true,actualWasmVerifiedBeforePack:true};report.title_default_four=true;persist();
 if(mode===6){need(q.r.web_admission?.includes(6),'actual private six mode not admitted');await tap(q,'mode_6',6);report.mode_taps=1;const selectDeadline=performance.now()+12000;while(performance.now()<selectDeadline){q=await observation();if(titleReady(q,6))break;await sleep(350);}need(titleReady(q,6),'actual six selection not confirmed');}
 else need(!q.r.web_admission?.includes(6),'four-only private stage unexpectedly admits six');
 report.timings_ms.selected_title=now();report.title_selected=mode;report.actual_window=q.window;report.actual_canvas=q.canvas;phase('selected_title');await screenshot('title');
 report.timings_ms.start_touch=now();report.start_taps=1;phase('starting_battle');await tap(q,'start_selected',mode);
 const startDeadline=performance.now()+95000;let first=null,last=null;
 while(performance.now()<startDeadline){q=await observation();const n=live(q);if(n){if(first===null){first=n;report.battle={...n,first_tick:n.tick,final_tick:null,tick_advanced:false};report.timings_ms.battle_ready=now();report.timings_ms.start_to_battle=report.timings_ms.battle_ready-report.timings_ms.start_touch;phase('battle_ready');}else if(n.model_instance===first.model_instance&&n.epoch===first.epoch&&n.tick>first.tick&&n.published_browser_ms>first.published_browser_ms){last=n;break;}}await sleep(600);}
 need(first&&last,'actual advancing same native battle absent');report.battle={...last,first_tick:first.tick,final_tick:last.tick,tick_advanced:true};report.timings_ms.tick_advance=now();report.timings_ms.start_to_tick_advance=report.timings_ms.tick_advance-report.timings_ms.start_touch;phase('battle_running');await screenshot('battle');
 report.download=downloadSummary();for(const n of [pck,wasm]){const row=report.download.per_file[n];need(row?.responses===1&&row.streamed_body_bytes===pins.files[n].bytes&&row.declared_content_length_bytes===pins.files[n].bytes&&row.cdp_finished===1&&row.cdp_encoded_transfer_bytes>0,'actual completed one exact '+n+' download');}
 need(report.error_count===0,'browser reported '+report.error_count+' error(s)');
 report.status='PASS';phase('completed');log('PASS',{start_taps:report.start_taps,mode_taps:report.mode_taps,battle:report.battle,download:report.download,timings_ms:report.timings_ms});
}catch(e){report.status='HOLD';report.reason=safeText(e.message);report.crash=crash;report.download=downloadSummary();log('HOLD',{reason:report.reason,phase:report.phase,error_count:report.error_count,start_taps:report.start_taps,mode_taps:report.mode_taps});process.exitCode=1;}
finally{report.elapsed_ms=now();report.download=downloadSummary();persist();if(sample)clearInterval(sample);if(ws?.readyState===WebSocket.OPEN)ws.close();for(const [id,p] of pending){clearTimeout(p.timer);pending.delete(id)}child?.kill('SIGTERM');server?.closeAllConnections();server?.close();}
