/** Prospective original horse + genuine licensed armour rider, not currently
 * a playable role. Exact existing horse source clip and source rig required;
 * no arbitrary mesh or pose fallback. Mounted art pose is newly authored. */
import * as T from 'three/webgpu';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
const ck=(q,m)=>{if(!q)throw Error('HOLD actual mounted rider '+m)};
const V=(x,y,z)=>new T.Vector3(x,y,z);
function unique(root,name){const n=[];root.traverse(x=>{if(x.name===name)n.push(x)});ck(n.length===1,'unique source node '+name);return n[0];}
function pathLast(p){ck(typeof p==='string'&&p.length,'actual source path');return p.split('/').at(-1);}
function directionForBone(b,c,target){
 const start=b.getWorldPosition(new T.Vector3()),end=c.getWorldPosition(new T.Vector3());
 const q0=b.getWorldQuaternion(new T.Quaternion()),rot=new T.Quaternion().setFromUnitVectors(end.sub(start).normalize(),target.clone().sub(start).normalize());
 const world=rot.multiply(q0),parent=b.parent.getWorldQuaternion(new T.Quaternion()).invert();b.quaternion.copy(parent.multiply(world));b.updateMatrixWorld(true);
}
function twoBone(b,c,e,target,bend){
 const a0=b.getWorldPosition(new T.Vector3()),b0=c.getWorldPosition(new T.Vector3()),c0=e.getWorldPosition(new T.Vector3());
 const L1=a0.distanceTo(b0),L2=b0.distanceTo(c0),delta=target.clone().sub(a0),d=delta.length();
 ck(L1>0&&L2>0&&d>Math.abs(L1-L2)+.005&&d<L1+L2-.005,'actual rig reachable articulated target');
 const axis=delta.normalize(),h=(L1*L1-L2*L2+d*d)/(2*d),off=Math.sqrt(Math.max(0,L1*L1-h*h));
 const tangent=bend.clone().sub(axis.clone().multiplyScalar(bend.dot(axis))).normalize();ck(tangent.lengthSq()>.9,'actual joint bend plane');
 const knee=a0.clone().addScaledVector(axis,h).addScaledVector(tangent,off);directionForBone(b,c,knee);directionForBone(c,e,target);
 const error=e.getWorldPosition(new T.Vector3()).distanceTo(target);ck(error<=.003,'real mounted source bone target');
 return {sourceLengths:[L1,L2],target:target.toArray(),actualEnd:e.getWorldPosition(new T.Vector3()).toArray(),error};
}
export function poseMountedOriginalHorse({horse,horseClips,horseActualReceipt,licensedRider,licensedRiderRow,team}){
 ck(horse?.isObject3D&&licensedRider?.isObject3D&&[0,1].includes(team),'actual original licensed source objects');
 ck(horseActualReceipt?.actual_original_factory_audited&&horseActualReceipt.source_node_paths?.mount_rider&&horseActualReceipt.original_authored_sculpture&&!horseActualReceipt.licensed_external_horse_used,'actual original source factory receipt');
 ck(licensedRiderRow?.source_sha256==='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'&&licensedRiderRow.source_triangles===6199&&licensedRiderRow.exact_source_mesh_accessors_skin_animation,'exact actual Vinish licensed source');
 const root=horse.clone(true);const riderSocket=unique(root,pathLast(horseActualReceipt.source_node_paths.mount_rider));
 const removed=new Set();for(const child of riderSocket.children)child.traverse(n=>{ck(!removed.has(n.name),'actual source original toy subtree unique names');removed.add(n.name);});ck(removed.size>0,'actual previous toy rider source scope');
 const keepRoot=riderSocket.name;riderSocket.clear();const rider=cloneSkeleton(licensedRider);rider.name='actual-licensed-mounted-rider';
 const scale=unique(rider,'ActualNativeRoleScale');ck(Math.abs(scale.scale.x-.78)<1e-6&&scale.scale.x===scale.scale.y&&scale.scale.x===scale.scale.z,'exact original licence native scale');rider.scale.setScalar(.95);rider.rotation.y=Math.PI;
 riderSocket.add(rider);root.updateMatrixWorld(true);
 const hips=unique(rider,'Hips');ck(hips.isBone,'actual source rig hips');
 const desired=riderSocket.localToWorld(V(0,.045,.018));const localCurrent=riderSocket.worldToLocal(hips.getWorldPosition(V(0,0,0)));const localDesired=riderSocket.worldToLocal(desired.clone());rider.position.add(localDesired.sub(localCurrent));root.updateMatrixWorld(true);
 const hipError=hips.getWorldPosition(V(0,0,0)).distanceTo(desired);ck(hipError<=.002,'actual source pelvis saddle anchor');
 const evidence={hipsAnchorError:hipError,legs:[],arms:[]};
 for(const suffix of ['L','R']){
  const upper=unique(rider,'UpperLeg_'+suffix),lower=unique(rider,'LowerLeg_'+suffix),foot=unique(rider,'Foot_'+suffix);
  const x=riderSocket.worldToLocal(upper.getWorldPosition(V(0,0,0))).x,sign=Math.sign(x);ck(sign!==0,'actual source left/right projected physical side');
  const target=riderSocket.localToWorld(V(sign*.306,-.438,.063)),bend=V(sign*.9,0,-.75).transformDirection(riderSocket.matrixWorld);
  evidence.legs.push(twoBone(upper,lower,foot,target,bend));
  const shoulder=unique(rider,'UpperArm_'+suffix),elbow=unique(rider,'LowerArm_'+suffix),hand=unique(rider,'Hand_'+suffix);
  const handTarget=riderSocket.localToWorld(V(sign*.162,.155,-.255)),armBend=V(sign*.7,-.65,.3).transformDirection(riderSocket.matrixWorld);
  evidence.arms.push(twoBone(shoulder,elbow,hand,handTarget,armBend));
 }
 const clips=horseClips.map(c=>{
  let removedCount=0;const tracks=c.tracks.filter(t=>{const n=T.PropertyBinding.parseTrackName(t.name).nodeName;if(removed.has(n)){removedCount++;return false;}return true;});
  ck(removedCount>0&&tracks.some(t=>T.PropertyBinding.parseTrackName(t.name).nodeName===keepRoot),'actual preserved source horse motion/root pose');
  return new T.AnimationClip(c.name,c.duration,tracks.map(t=>t.clone()),c.blendMode);
 });
 root.updateMatrixWorld(true);rider.traverse(n=>{if(n.isMesh){n.castShadow=n.receiveShadow=true;}});let tri=0,skins=0;rider.traverse(n=>{if(n.isMesh){tri+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;if(n.isSkinnedMesh){skins++;n.skeleton.update();}}});ck(tri===6199&&skins>0,'all genuine mounted source geometry and skin');
 return{node:root,animations:clips,evidence:{actual_original_horse_body_retained:true,actual_original_horse_gait_clip_retained:true,actual_original_toy_rider_replaced:true,actual_licensed_source_triangles:tri,actual_licensed_source_skins:skins,actual_licensed_source_sha256:licensedRiderRow.source_sha256,authored_new_seated_pose:evidence,source_licensed_weapon_visual_not_extra_actor:true,actual_pose_native_equivalence:false,not_public:true}};
}
