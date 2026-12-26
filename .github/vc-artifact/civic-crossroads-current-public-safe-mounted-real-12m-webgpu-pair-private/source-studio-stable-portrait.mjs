/** Post-admission actual source GLTF studio only. This is not game imagery.
 * Matches current command-card source portrait contract; cannot execute until
 * actual stable independently qualified and exact bytes verified. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const C=(v,m)=>{if(!v)throw Error('HOLD actual stable portrait '+m)};
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
export async function makeActualStablePortrait({stableSourceBytes,stableSourcePin,actualIndependentAudit,canvas}){
 C(actualIndependentAudit?.schema==='vc-actual-independent-paid-stable-source-pass/1'&&actualIndependentAudit.actual_source_qualified&&actualIndependentAudit.actual_geometry_materials_qualified&&actualIndependentAudit.actual_full_native_current_footprint&&!actualIndependentAudit.public,'actual independently qualified stable only');
 C(stableSourceBytes instanceof ArrayBuffer&&await H(stableSourceBytes)===stableSourcePin.sha256&&stableSourcePin.sha256===actualIndependentAudit.actual_glb_sha256,'exact source GLB');
 const gltf=await new GLTFLoader().parseAsync(stableSourceBytes,'');const root=gltf.scene;
 let tri=0;root.traverse(n=>{if(n.isMesh){C(n.material&&n.geometry.attributes.position,'actual stable material and mesh');tri+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;}});
 C(tri===actualIndependentAudit.actual_glb_triangles,'actual stable full source triangles');
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:false,alpha:true,antialias:true,timestampQuery:false});await renderer.init();C(renderer.backend.isWebGPUBackend===true&&renderer.backend.device?.queue?.onSubmittedWorkDone,'actual WebGPU device');
 const device=renderer.backend.device,uncaught=[];let lost=null;device.addEventListener('uncapturederror',x=>uncaught.push(x.error.message));device.lost.then(x=>lost=x.reason);renderer.setPixelRatio(1);renderer.setSize(256,256,false);renderer.setClearColor(0,0);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.20;
 const scene=new T.Scene();scene.background=null;scene.add(root);root.updateMatrixWorld(true);const box=new T.Box3().setFromObject(root,true),center=box.getCenter(new T.Vector3()),extent=box.getSize(new T.Vector3()),radius=Math.max(extent.x,extent.y,extent.z),dist=4*radius+1;C(radius>0,'actual stable source world bounds');
 const camera=new T.OrthographicCamera(-1,1,1,-1,.01,dist*3),dir=new T.Vector3(1,Math.SQRT2,1).normalize();camera.position.copy(center).addScaledVector(dir,dist);camera.lookAt(center);camera.updateMatrixWorld(true);
 let half=0;for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){const p=new T.Vector3(x,y,z).applyMatrix4(camera.matrixWorldInverse);half=Math.max(half,Math.abs(p.x),Math.abs(p.y))}half*=1.12;camera.left=-half;camera.right=half;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();
 const hemi=new T.HemisphereLight(0xe5edff,0x7b6751,1.65),sun=new T.DirectionalLight(0xfff0d9,3),rim=new T.DirectionalLight(0xd9edff,.7);sun.position.copy(center).add(new T.Vector3(-3,6,5).multiplyScalar(radius));sun.target.position.copy(center);rim.position.copy(center).add(new T.Vector3(5,3,-4).multiplyScalar(radius));rim.target.position.copy(center);scene.add(hemi,sun,sun.target,rim,rim.target);
 renderer.render(scene,camera);await device.queue.onSubmittedWorkDone();C(!lost&&!uncaught.length,'actual device queue no error');
 // Capture original transparent canvas pixels; actual browser WebGPU capture
 // may fail on software compositor, in which case retain HOLD (no substitute).
 const d=document.createElement('canvas');d.width=d.height=256;const ctx=d.getContext('2d',{willReadFrequently:true});ctx.clearRect(0,0,256,256);ctx.drawImage(canvas,0,0);const data=ctx.getImageData(0,0,256,256).data;
 let fg=0,bg=0,l=256,t=256,r=-1,b=-1;const colors=new Set();for(let y=0;y<256;y++)for(let x=0;x<256;x++){const i=(y*256+x)*4,a=data[i+3];if(a===0)bg++;if(a>=128){fg++;l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x);b=Math.max(b,y);colors.add((data[i]>>4)*256+(data[i+1]>>4)*16+(data[i+2]>>4))}}
 C(bg>8000&&fg>1500&&colors.size>=24&&l>=5&&t>=5&&r<=250&&b<=250,'actual transparent nonblank padded source silhouette');
 return {png:d.toDataURL('image/png'),proof:{schema:'vc-actual-command-portrait-source/1',key:'actual-native-stable',source_asset_sha256:stableSourcePin.sha256,source_triangles:tri,actual_source_render:true,backend:'webgpu',actual_gpu_queue_completed:true,actual_source_materials_preserved:true,actual_source_bounds:[box.min.toArray(),box.max.toArray()],alpha:{foreground:fg,background:bg,bounds:[l,t,r+1,b+1],colors:colors.size},gameplay_screenshot:false,public:false,license_refs:['Vinish.dev CC BY 4.0','ASSET-CREDITS.md']},dispose(){renderer.dispose()}};
}
