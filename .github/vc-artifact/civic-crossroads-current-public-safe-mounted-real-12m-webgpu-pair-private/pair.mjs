import {validateSnapshot} from '/runtime/bridge-client.mjs';
import {createDynamicBattle} from '/runtime/dynamic-battle-scene.mjs';
const C=(v,m)=>{if(!v)throw Error('HOLD actual frozen cavalry pair '+m)};
async function H(b){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('')}
async function read(p,h,n){const r=await fetch(p,{cache:'no-store'});C(r.ok,p);const b=await r.arrayBuffer();C((n==null||b.byteLength===n)&&await H(b)===h,p+' exact source');return b;}
const J=b=>JSON.parse(new TextDecoder().decode(b));
async function run(){
 const q=new URLSearchParams(location.search),arm=q.get('arm'),phase=q.get('phase');
 if(q.get('studio')==='stable'){
  const config=await(await fetch('/pair-config.json',{cache:'no-store'})).json();
  C(config.actual_stable_independently_qualified&&config.private&&!config.public,'actual stable studio source authority');
  const m=await import('/source-studio-stable-portrait.mjs'),bytes=await read('/assets/'+config.stable.catalog_row.file,config.stable.catalog_row.sha256,config.stable.catalog_row.bytes),audit=J(await read('/candidate-assets/ACTUAL-STABLE-INDEPENDENT-AUDIT.json',config.files['candidate-assets/ACTUAL-STABLE-INDEPENDENT-AUDIT.json'].sha256,config.files['candidate-assets/ACTUAL-STABLE-INDEPENDENT-AUDIT.json'].bytes));
  const canvas=document.createElement('canvas');document.body.append(canvas);const result=await m.makeActualStablePortrait({stableSourceBytes:bytes,stableSourcePin:config.stable.catalog_row,actualIndependentAudit:audit,canvas});window.__actualStablePortrait={png:result.png,proof:result.proof};return;
 }
 C(['core','cc0'].includes(arm)&&phase==='close-arrived','explicit private source pair');
 const config=await (await fetch('/pair-config.json',{cache:'no-store'})).json();
 C(config.schema==='vc-current-safe-combined-public-safe-mounted-frozen-native-pair/1'&&config.private===true&&config.public===false&&config.native_game_stream===false&&config.actual_stable_independently_qualified===true,'actual stable pair release policy');
 const packetBytes=await read('/frozen/'+phase+'.json',config.packets[phase].sha256,config.packets[phase].bytes),raw=J(packetBytes),s=validateSnapshot(raw,{nonwoodArt:true});
 C(config.actual_native_close_independent_sha256==='8e6a74c500f3960611373e9287928fe16ed5f5ef2072f054c648112498304e04','actual independent native close authority pin');C(s.active&&s.lineage===3&&s.view.orthographic_size===12&&s.actors.some(a=>a.id===37&&a.kind==='horse'&&a.team===0&&a.mode==='idle'),'exact native real paid horse camera/mode');
 const actualStable=s.sites.find(a=>a.id===8&&a.kind==='stable'&&a.done&&a.owner===0);C(actualStable&&JSON.stringify(actualStable)===JSON.stringify(config.stable.source_site_row),'exact same genuine stable site');
 const catalog=J(await read('/assets/assembled-catalog.json',config.original_catalog.sha256,config.original_catalog.bytes));
 C(!catalog.statics.some(x=>x.key==='site:stable:0:complete'),'original source catalog remains unchanged');
 catalog.statics=[...catalog.statics,config.stable.catalog_row];
 const sources={horseBytes:await read('/candidate-assets/horse.glb',config.assets.horse.sha256,config.assets.horse.bytes),riderBytes:[await read('/candidate-assets/rider0.glb',config.assets.rider0.sha256,config.assets.rider0.bytes),await read('/candidate-assets/rider1.glb',config.assets.rider1.sha256,config.assets.rider1.bytes)],originalLanceBytes:await read('/candidate-assets/original-core.glb',config.assets.core.sha256,config.assets.core.bytes)};
 const bm=await (await fetch('/assets/barracks/barracks-source.json',{cache:'no-store'})).arrayBuffer(),ba=await(await fetch('/assets/barracks/independent-barracks-source-audit.json',{cache:'no-store'})).json();
 const canvas=document.createElement('canvas');canvas.dataset.actualPaidMountedArm=arm;document.body.append(canvas);
 const opts={canvas,catalog,assetBase:location.origin+'/assets/',pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend:'webgpu',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu',barracksBase:location.origin+'/assets/barracks/',barracksManifestPin:{file:'barracks-source.json',bytes:bm.byteLength,sha256:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'},barracksIndependentAudit:ba,tevyBase:location.origin+'/assets/tevy/',decoderBase:location.origin+'/assets/tevy-decoders/',terrainAssetBase:location.origin+'/assets/terrain-pbr/',woodlandAssetBase:location.origin+'/assets/woodland/',candidateKeepCourt:true,candidateFortifiedCourt:true,candidateMatureFortress:true,candidateArchitectureContact:true,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:location.origin+'/assets/nonwood/',privateMountedComparison:{mode:arm,explicitPrivateFrozenCurrent:true,exactCloseCoverage:true,sources}};
 const scene=await createDynamicBattle(opts),initial=scene.sync(s,1000);
 C(initial.actual_backend==='webgpu'&&initial.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&!initial.missing.length,'actual combined art no visible asset missing '+JSON.stringify(initial.missing));
 const vv=s.view,[,,vw,vh]=vv.logical_rect,dd=actualStable.world.map((x,i)=>x-vv.position[i]),dot=b=>dd.reduce((n,x,i)=>n+x*b[i],0),hh=vv.keep_aspect===1?vv.orthographic_size:vv.orthographic_size/(vw/vh),stableNear=Math.abs(dot(vv.basis[0]))<=hh*(vw/vh)/2+5&&Math.abs(dot(vv.basis[1]))<=hh/2+5;
 C(initial.staticRows.some(r=>r.id==='site:8'&&r.kind==='site:stable:0:complete')||!stableNear,'actual real visible stable source coverage');C(initial.actualCurrentWoodlandProjectionCoverage?.valid===true,'exact previous real native current woodland projected coverage at 12m');
 const player=initial.actors.find(a=>a.id===37&&a.kind==='horse');C(player&&player.pose.actual_authority_actor_id===37&&player.pose.actual_native_gameplay_mutation===false&&(arm==='cc0'?player.pose.actual_original_cc0_horse_source===true:player.pose.actual_original_native_core===true),'actual current selected arm role only');
 // Equal deterministic visual presentation time derived from source clip;
 // simulation stays frozen, no command/input or altered camera.
 const frame0=scene.frame(1000);for(let i=1;i<=16;i++)scene.frame(1000+i*50);
 const device=await scene.firstFrameEvidence(),health=scene.deviceHealth();C(device.actual_backend==='webgpu'&&device.actual_gpu_queue_completed&&!health.lost&&!health.uncaptured.length,'actual current graphics device healthy');
 const r=canvas.getBoundingClientRect();C(r.width===innerWidth&&r.height===innerHeight&&document.elementFromPoint(r.width/2,r.height/2)===canvas,'actual visible canvas ownership');
 C(await H(packetBytes)===config.packets[phase].sha256&&JSON.stringify(raw)===JSON.stringify(J(packetBytes)),'actual frozen source packet unchanged');
 window.__actualMountedPair={status:'ACTUAL_FROZEN_NATIVE_PACKET_WEBGPU_RENDERED',private:true,public:false,actual_game_stream:false,actual_native_packet_sha256:config.packets[phase].sha256,actual_native_tick:s.tick,actual_native_camera:s.view,actual_gpu_device:device,health,arm,phase,initial,frame0,intrinsic:[canvas.width,canvas.height],viewport:[r.width,r.height],actual_selected_hud_not_in_direct_canvas:true,actual_stable_source_sha256:config.stable.catalog_row.sha256,actualMountedBounds:scene.actualPrivateMountedBounds()};
}
run().catch(e=>{window.__actualMountedPair={status:'HOLD',error:String(e),stack:e.stack};window.__actualStablePortrait={status:'HOLD',error:String(e)};console.error(e)});
