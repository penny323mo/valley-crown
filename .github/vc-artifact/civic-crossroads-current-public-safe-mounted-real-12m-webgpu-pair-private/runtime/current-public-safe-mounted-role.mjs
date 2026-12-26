/** Public-safe original CC0 horse + actual existing CC-BY native rider. 
 * Presentation-only, explicit opt-in, actual authoritative horse rows only.
 * No protected Warhorse source dependency. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
const C=(x,m)=>{if(!x)throw Error('HOLD public-safe mounted role '+m)};
const HORSE_SHA='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70';
const RIDER_SHA=['2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a','26d9cf1dd0ae3024d9fcf727d8a97cc1df4560c9560ca6ea8b515a2b9577e758'];
const ORIGINAL_LANCE_SOURCE='735936a7d7ce50a045ed75326330ab0f1a32228ee50c3a3f1d31e5b97409b084';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const H=(s)=>/^[a-f0-9]{64}$/.test(s);
function unique(root,pred,label){const n=[];root.traverse(x=>{if(pred(x))n.push(x)});C(n.length===1,'exact source '+label);return n[0];}
const named=(n,k)=>unique(n,x=>x.name===k,k);
function triangles(n){let tr=0,skin=0;n.traverseVisible(x=>{if(x.isMesh){tr+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3;skin+=+!!x.isSkinnedMesh;}});return{triangles:tr,skin};}
const boneWorld=n=>n.getWorldPosition(V());
function direction(b,c,target){const a=boneWorld(b),e=boneWorld(c),q=b.getWorldQuaternion(new T.Quaternion()),delta=new T.Quaternion().setFromUnitVectors(e.sub(a).normalize(),target.clone().sub(a).normalize()),parent=b.parent.getWorldQuaternion(new T.Quaternion()).invert();b.quaternion.copy(parent.multiply(delta.multiply(q)));b.updateMatrixWorld(true);}
function solve(b,c,e,target,bend){const a=boneWorld(b),m=boneWorld(c),z=boneWorld(e),L1=a.distanceTo(m),L2=m.distanceTo(z),d0=target.clone().sub(a),d=d0.length();C(Math.abs(L1-L2)+.001<d&&d<L1+L2-.001,'actual leg/arm reachable');const ax=d0.normalize(),h=(L1*L1-L2*L2+d*d)/(2*d),o=Math.sqrt(Math.max(0,L1*L1-h*h)),t=bend.clone().addScaledVector(ax,-bend.dot(ax)).normalize();C(t.lengthSq()>.99,'actual source bend');direction(b,c,a.clone().addScaledVector(ax,h).addScaledVector(t,o));direction(c,e,target);const err=boneWorld(e).distanceTo(target);C(err<=.002,'actual anatomical joint registration');return err;}
function setWorldOrientation(b,q){const p=b.parent.getWorldQuaternion(new T.Quaternion()).invert();b.quaternion.copy(p.multiply(q));b.updateMatrixWorld(true);}
function weightedVertexIndices(mesh,name,min){const idx=mesh.skeleton.bones.findIndex(b=>b.name===name);C(idx>=0,'exact actual source skin bone '+name);const j=mesh.geometry.attributes.skinIndex,w=mesh.geometry.attributes.skinWeight,out=[];for(let i=0;i<j.count;i++){let weight=0;for(let k=0;k<4;k++)if(j.getComponent(i,k)===idx)weight+=w.getComponent(i,k);if(weight>=min)out.push(i);}C(out.length>10,'actual source weighted vertices '+name);return out;}
function skinPoints(mesh,ids){mesh.skeleton.update();return ids.map(i=>mesh.localToWorld(mesh.getVertexPosition(i,V())));}
function sourceWeaponDerivative(mesh){const g=mesh.geometry.clone(),i=g.index.array,si=g.attributes.skinIndex,sw=g.attributes.skinWeight;C(i.length===18597,'exact original native rider index');const keep=[],weapon=new Set();for(let n=0;n<6199;n++){const a=[i[n*3],i[n*3+1],i[n*3+2]];if(n>=3265&&n<=3422||n>=6151&&n<=6198){for(const k of a){C(si.getX(k)===10&&Math.abs(sw.getX(k)-1)<1e-5,'exact source disconnected rigid weapon');if(n>=6151)weapon.add(k);}}else keep.push(...a);}g.setIndex(keep);C(keep.length===5993*3,'exact original weapon-only removal');const helmet=mesh.material.clone();helmet.color.multiply(new T.Color('#929894'));helmet.metalness=.72;helmet.roughness=.5;for(let k=1425*3;k<3265*3;k++){const v=keep[k];C(si.getX(v)===4&&Math.abs(sw.getX(v)-1)<1e-5,'exact original head-rigid helmet');}g.clearGroups();g.addGroup(0,1425*3,0);g.addGroup(1425*3,1840*3,1);g.addGroup(3265*3,keep.length-3265*3,0);return{geometry:g,materials:[mesh.material,helmet],weapon:[...weapon]};}
function exactCurrentActor(snapshot,actor,id,team){const a=snapshot?.actors?.find(x=>x.id===id);const t=snapshot?.terrain,cell=actor?.cell;C(t&&Array.isArray(cell)&&cell.length===2&&cell.every(Number.isInteger)&&Number.isInteger(t.radius)&&t.width===t.radius*2+1&&cell.every(q=>Math.abs(q)<=t.radius),'exact native current visibility domain');const current=atob(t.current_b64);C(current.length===t.width*t.width&&current.charCodeAt((cell[1]+t.radius)*t.width+cell[0]+t.radius)===255,'exact current visible horse only');C(a&&a===actor&&actor.kind==='horse'&&actor.team===team&&snapshot.active&&Array.isArray(actor.world)&&actor.world.length===3&&actor.world.every(Number.isFinite)&&Number.isFinite(actor.yaw),'actual current authorized actor row only');return a;}
async function decodeExact(loader,bytes,expected){C(bytes instanceof ArrayBuffer,'actual exact bytes');const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');C(sha===expected,'exact source bytes '+expected);return loader.parseAsync(bytes,'');}
export async function loadPublicSafeMountedSources({horseBytes,riderBytes,originalLanceBytes}){
 const loader=new GLTFLoader(),horse=await decodeExact(loader,horseBytes,HORSE_SHA),native=await decodeExact(loader,originalLanceBytes,ORIGINAL_LANCE_SOURCE);
 C(triangles(horse.scene).triangles===10444&&triangles(horse.scene).skin===5,'actual original horse five skinned glTF primitives');
 for(const k of ['Idle','Walk','Trot','Run','Rear','Death'])C(horse.animations.some(x=>x.name===k&&x.tracks.length===168),'exact actual CC0 gait '+k);
 const lance=named(native.scene,'Part_0032_Lance');C(triangles(lance).triangles===280,'actual game-owned native lance');
 const roles=[];for(const t of[0,1]){const gl=await decodeExact(loader,riderBytes[t],RIDER_SHA[t]),mesh=unique(gl.scene,x=>x.isSkinnedMesh,'actual admissible CC-BY rider skin');C(triangles(gl.scene).triangles===6199,'actual rider source');
 roles[t]={gl,derivative:sourceWeaponDerivative(mesh)};}
 return{horse,native,lance,roles,actualPublicSafeSource:true};
}
export function createPublicSafeMountedActor(src,{snapshot,actor,enable=false}){
 C(enable&&src.actualPublicSafeSource,'explicit candidate');const id=actor.id,team=actor.team;exactCurrentActor(snapshot,actor,id,team);
 const root=new T.Group(),horse=cloneSkeleton(src.horse.scene),rider=cloneSkeleton(src.roles[team].gl.scene),socket=named(horse,'VC_RiderSocket');
 horse.scale.setScalar(.62);horse.rotation.y=Math.PI;root.add(horse);socket.add(rider);
 rider.scale.setScalar(.95/.78);
 const body=unique(rider,x=>x.isSkinnedMesh,'actual original rider skin');body.geometry=src.roles[team].derivative.geometry;body.material=src.roles[team].derivative.materials;
 const bind=[];rider.traverse(n=>{if(n.isBone)bind.push({n,p:n.position.clone(),q:n.quaternion.clone(),s:n.scale.clone()})});
 // The steel stirrup centres are exact original authored physical geometry:
 // source rest x +/-0.29919,y=0.89163536 sole,z=0.0175. Socket world rest
 // y=1.57760138,z=.015. All source stirrup vertices rigid skin spine_2,
 // same actual joint as socket; therefore contact point remains exact.
 const hip=named(rider,'Hips');
 const feet=['L','R'].map(side=>({side,foot:named(rider,'Foot_'+side),upper:named(rider,'UpperLeg_'+side),lower:named(rider,'LowerLeg_'+side),shoeVertices:weightedVertexIndices(body,'Foot_'+side,.4)}));
 const hands=['L','R'].map(side=>({side,hand:named(rider,'Hand_'+side),upper:named(rider,'UpperArm_'+side),lower:named(rider,'LowerArm_'+side)}));
 const lance=src.lance.clone(true),grip=new T.Group();socket.add(grip);grip.rotation.y=Math.PI;grip.add(lance);const realIdle=src.native.animations.find(a=>a.name==='idle');C(realIdle,'actual native lance clip');const ltrack=realIdle.tracks.filter(t=>t.name.startsWith(lance.name+'.'));C(ltrack.length===3,'actual native lance channels');const lm=new T.AnimationMixer(lance);lm.clipAction(new T.AnimationClip('native-lance-idle',realIdle.duration,ltrack.map(t=>t.clone()))).play();lm.setTime(realIdle.duration*.25);
 const mixer=new T.AnimationMixer(horse);const clips={idle:src.horse.animations.find(x=>x.name==='Idle'),move:src.horse.animations.find(x=>x.name==='Walk')};let mode=null,phase=0;
 function fit(){
 for(const b of bind){b.n.position.copy(b.p);b.n.quaternion.copy(b.q);b.n.scale.copy(b.s)}
 rider.position.set(0,0,0);root.updateMatrixWorld(true);
 const targetPelvis=V(0,.121,.02);rider.position.add(targetPelvis.clone().sub(socket.worldToLocal(boneWorld(hip))));root.updateMatrixWorld(true);
 const checks=[];for(const f of feet){const sign=Math.sign(socket.worldToLocal(boneWorld(f.upper)).x),restQuat=f.foot.getWorldQuaternion(new T.Quaternion()),restSole=skinPoints(body,f.shoeVertices),off=boneWorld(f.foot).y-Math.min(...restSole.map(p=>p.y));C(off>.005&&off<.1,'actual source boot sole offset');const floor=V(sign*.29919237,.89163536-1.57760138,.0025),pos=socket.localToWorld(floor.clone());const up=V(0,1,0).transformDirection(socket.matrixWorld);pos.addScaledVector(up,off+.004);const e=solve(f.upper,f.lower,f.foot,pos,V(sign*1.0,0,.13).transformDirection(socket.matrixWorld));setWorldOrientation(f.foot,restQuat);root.updateMatrixWorld(true);const low=Math.min(...skinPoints(body,f.shoeVertices).map(p=>socket.worldToLocal(p).y));const sole=Math.abs(low-floor.y-.004/.62);C(sole<.05,'actual physical ring sole clearance '+sole);checks.push({side:f.side,ik_error:e,sole_error:sole});}
 for(const h of hands){const sign=Math.sign(socket.worldToLocal(boneWorld(h.upper)).x),p=V(sign*(h.side==='R'?.34:.16),.26,.38);solve(h.upper,h.lower,h.hand,socket.localToWorld(p.clone()),V(sign,-.5,0).transformDirection(socket.matrixWorld));}
 const right=named(rider,'Hand_R');grip.position.copy(socket.worldToLocal(boneWorld(right)));root.updateMatrixWorld(true);
 const gp=grip.getWorldPosition(V());C(gp.distanceTo(boneWorld(right))<.002,'actual right native source lance registered');
 const pts=skinPoints(body,src.roles[team].derivative.weapon);let far=0,A,B;for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){const d=pts[i].distanceToSquared(pts[j]);if(d>far){far=d;A=pts[i];B=pts[j];}}C(far>.1,'actual source former weapon long axis');const axis=B.clone().sub(A).normalize(),nativeAxis=V(0,0,-1).transformDirection(lance.matrixWorld);if(axis.dot(nativeAxis)<0)axis.negate();const off=gp.clone().sub(A),dist=off.clone().addScaledVector(axis,-off.dot(axis)).length();C(dist<.06,'actual native rider hand grip source axis');setWorldOrientation(right,new T.Quaternion().setFromUnitVectors(axis,nativeAxis).multiply(right.getWorldQuaternion(new T.Quaternion())));root.updateMatrixWorld(true);
 const lp=[];lance.traverse(n=>{if(n.isMesh){for(let i=0;i<n.geometry.attributes.position.count;i++)lp.push(n.localToWorld(n.getVertexPosition(i,V())))}});
 let low=Infinity,high=-Infinity,side=Infinity;for(const p of lp){const v=p.clone().sub(gp),t=v.dot(nativeAxis);low=Math.min(low,t);high=Math.max(high,t);side=Math.min(side,v.clone().addScaledVector(nativeAxis,-t).length());}
 C(low<.05&&high>-.05&&side<.065,'actual native shaft bounds include hand '+[low,high,side]);
 return{actual_authority_actor_id:id,actual_source_foot_contact:checks,actual_saddle_pelvis_error:boneWorld(hip).distanceTo(socket.localToWorld(targetPelvis.clone())),actual_hand_handle_registration:gp.distanceTo(boneWorld(right)),actual_native_weapon_axis:{low,high,radial_min:side,original_hand_weapon_axis:dist},actual_native_gameplay_mutation:false,actual_original_cc0_horse_source:true};
 }
 function update(s,a,dt){exactCurrentActor(s,a,id,team);C(['idle','move'].includes(a.mode),'no hypothetical mounted combat');root.position.fromArray(a.world);root.rotation.y=a.yaw;if(mode!==a.mode){mixer.stopAllAction();mixer.clipAction(clips[a.mode]).play();mode=a.mode;phase=0}if(!s.paused&&s.input_allowed&&Number.isFinite(dt))phase=(phase+Math.max(0,Math.min(dt,.1))/clips[mode].duration)%1;mixer.setTime(clips[mode].duration*phase);return fit();}
 const actual=update(snapshot,actor,0);return{root,update,actual,dispose(){mixer.stopAllAction();lm.stopAllAction();root.removeFromParent()}};
}
/** Exact original native core comparison, not a proxy or native game capture.
 * The separate selection ring is owned by the shared current renderer; no
 * native 24-triangle external cloth was in the original reusable export. */
export function createOriginalNativeHorseCore(src,{snapshot,actor,enable=false}){
 C(enable&&src.actualPublicSafeSource,'explicit comparison');const id=actor.id,team=actor.team;exactCurrentActor(snapshot,actor,id,team);C(team===0,'actual qualified original Warden core only');
 const root=src.native.scene.clone(true);C(triangles(root).triangles===4178,'actual exact original native core triangles');
 const mix=new T.AnimationMixer(root),clips={idle:src.native.animations.find(x=>x.name==='idle'),move:src.native.animations.find(x=>x.name==='walk')};C(clips.idle?.tracks.length===102&&clips.move?.tracks.length===102,'actual native core exact source clips');
 let mode=null,phase=0;
 function update(s,a,dt){exactCurrentActor(s,a,id,team);C(['idle','move'].includes(a.mode),'actual original core current idle/walk only');root.position.fromArray(a.world);root.rotation.y=a.yaw;if(mode!==a.mode){mix.stopAllAction();mix.clipAction(clips[a.mode]).play();mode=a.mode;phase=0;}if(!s.paused&&s.input_allowed&&Number.isFinite(dt))phase=(phase+Math.max(0,Math.min(dt,.1))/clips[mode].duration)%1;mix.setTime(clips[mode].duration*phase);root.updateMatrixWorld(true);return{actual_authority_actor_id:id,actual_original_native_core:true,actual_current_source_clip:clips[mode].name,actual_visual_source_phase:phase,actual_native_core_triangles:4178,actual_native_external_cloth_not_in_reusable_source:true,actual_native_gameplay_mutation:false};}
 return{root,actual:update(snapshot,actor,0),update,dispose(){mix.stopAllAction();root.removeFromParent()}};
}
