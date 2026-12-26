import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {poseMountedOriginalHorse} from './actual-mounted-rider-candidate.mjs';
const ck=(a,m)=>{if(!a)throw Error('HOLD '+m)};
const H=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function pinnedGLB(r){const b=await(await fetch('/asset/'+r.file)).arrayBuffer();ck(b.byteLength===r.bytes&&await H(b)===r.sha256,'actual source GLB bytes');return await new GLTFLoader().parseAsync(b,'/asset/');}
const count=n=>{let triangles=0,skins=0;n.traverse(x=>{if(x.isMesh){triangles+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3;skins+=+!!x.isSkinnedMesh;}});return {triangles,skins};};
function pose(n,clips,name,phase){const c=clips.find(x=>x.name===name);ck(c&&c.duration>0,'exact source clip '+name);const mixer=new T.AnimationMixer(n),action=mixer.clipAction(c);action.play();mixer.setTime(c.duration*phase);n.updateMatrixWorld(true);n.traverse(x=>{if(x.isSkinnedMesh)x.skeleton.update();});return {mixer,duration:c.duration,tracks:c.tracks.length,phase,seconds:c.duration*phase};}
export async function runStudio(team,mode){
 const m=await(await fetch('/inputs.json')).json();ck([0,1].includes(team)&&['idle','walk'].includes(mode),'studio scope');
 const row=m.horse.rows.find(x=>x.team===team),lr=m.licensed.roles.find(x=>x.key==='actor:armour:'+team);ck(row&&lr&&row.actual_original_factory_audited,'source audited');
 const h=await pinnedGLB({file:row.file,bytes:row.actual_bytes,sha256:row.actual_glb_sha256}),r=await pinnedGLB(lr);
 // Exact audit rows use actual_source_node_paths; adapt name only.
 const candidate=poseMountedOriginalHorse({horse:h.scene,horseClips:h.animations,horseActualReceipt:{...row,source_node_paths:row.actual_source_node_paths},licensedRider:r.scene,licensedRiderRow:lr,team});
 const before=count(h.scene),after=count(candidate.node);ck(before.triangles===4178&&before.skins===0&&after.triangles===8277&&after.skins===1,'exact actual horse/new skin triangle count');
 const p=mode==='idle'?.25:.375,bp=pose(h.scene,h.animations,mode,p),ap=pose(candidate.node,candidate.animations,mode,p);
 ck(bp.tracks===102&&ap.tracks===51&&bp.duration===ap.duration,'exact retained horse animation scope');
 const box=new T.Box3().setFromObject(h.scene,true).union(new T.Box3().setFromObject(candidate.node,true)),center=box.getCenter(new T.Vector3()),ext=box.getSize(new T.Vector3()),radius=Math.max(ext.x,ext.y,ext.z);
 const canvas=document.querySelector('canvas'),renderer=new T.WebGPURenderer({canvas,antialias:true,alpha:false});await renderer.init();
 ck(renderer.backend.isWebGPUBackend===true&&renderer.backend.device?.queue,'actual WebGPU backend no WebGL2');const dev=renderer.backend.device,errors=[];let lost=null;dev.lost.then(x=>{lost=x.message||x.reason;});dev.addEventListener('uncapturederror',x=>errors.push(String(x.error)));
 renderer.setPixelRatio(1);renderer.setSize(512,512,false);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
 const camera=new T.OrthographicCamera(-1,1,1,-1,.01,20);const yaw=55*Math.PI/180,elev=28*Math.PI/180;camera.position.copy(center).addScaledVector(new T.Vector3(Math.sin(yaw)*Math.cos(elev),Math.sin(elev),Math.cos(yaw)*Math.cos(elev)),radius*3+1);camera.lookAt(center);camera.updateMatrixWorld(true);
 let half=0;for(const a of [box.min.x,box.max.x])for(const b of[box.min.y,box.max.y])for(const c of[box.min.z,box.max.z]){const q=new T.Vector3(a,b,c).applyMatrix4(camera.matrixWorldInverse);half=Math.max(half,Math.abs(q.x),Math.abs(q.y));}
 half*=1.13;camera.left=-half;camera.right=half;camera.bottom=-half;camera.top=half;camera.updateProjectionMatrix();
 const scene=new T.Scene();scene.background=new T.Color(0x353e43);const sun=new T.DirectionalLight(0xffedda,3),rim=new T.DirectionalLight(0xe2f0ff,.8);sun.position.copy(center).add(new T.Vector3(-3,6,5));rim.position.copy(center).add(new T.Vector3(5,3,-4));sun.target.position.copy(center);rim.target.position.copy(center);scene.add(new T.HemisphereLight(0xe1efff,0x9a846c,1.7),sun,sun.target,rim,rim.target);
 const arms={old:h.scene,new:candidate.node};let current=null;
 window.drawActualStudio=async which=>{ck(arms[which],'named actual studio arm');if(current)scene.remove(current);current=arms[which];scene.add(current);renderer.render(scene,camera);await dev.queue.onSubmittedWorkDone();await new Promise(requestAnimationFrame);ck(!lost&&errors.length===0,'actual GPU error '+JSON.stringify({lost,errors}));return {backend:'webgpu',queue_completed:true,draws:renderer.info.render.drawCalls??renderer.info.render.calls,triangles:count(current),camera:{position:camera.position.toArray(),half,yaw,elev},source_phase:p,source_clip:mode,source_clip_seconds:bp.seconds,source_track_count:which==='old'?bp.tracks:ap.tracks,errors,lost};};
 return {team,mode,before,after,source_genuine:true,licensed_rider_source:lr,actual_original_source:row,pose:candidate.evidence,camera:{position:camera.position.toArray(),half,yaw,elev},gameplay:false,public:false};
}
