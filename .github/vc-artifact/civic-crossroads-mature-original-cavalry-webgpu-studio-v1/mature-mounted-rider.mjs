/** Prospective original horse + genuine licensed armour rider, not currently
 * a playable role. Exact existing horse source clip and source rig required;
 * no arbitrary mesh or pose fallback. Mounted art pose is newly authored. */
import * as T from 'three/webgpu';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
import {sculptMatureOriginalHorse} from './mature-original-horse.mjs';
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
export function poseMountedMatureHorse({horse,horseClips,horseActualReceipt,licensedRider,licensedRiderRow,team}){
 ck(horse?.isObject3D&&licensedRider?.isObject3D&&[0,1].includes(team),'actual original licensed source objects');
 ck(horseActualReceipt?.actual_original_factory_audited&&horseActualReceipt.source_node_paths?.mount_rider&&horseActualReceipt.original_authored_sculpture&&!horseActualReceipt.licensed_external_horse_used,'actual original source factory receipt');
 ck(licensedRiderRow?.source_sha256==='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'&&licensedRiderRow.source_triangles===6199&&licensedRiderRow.exact_source_mesh_accessors_skin_animation,'exact actual Vinish licensed source');
 const root=horse.clone(true);const riderSocket=unique(root,pathLast(horseActualReceipt.source_node_paths.mount_rider));
 const removed=new Set();for(const child of riderSocket.children)child.traverse(n=>{ck(!removed.has(n.name),'actual source original toy subtree unique names');removed.add(n.name);});ck(removed.size>0,'actual previous toy rider source scope');
 // Preserve exact source original native grip and lance geometry/transform
 const grip0=unique(root,pathLast(horseActualReceipt.source_node_paths.mount_grip)),lance0=unique(root,pathLast(horseActualReceipt.source_node_paths.mount_lance));
 const grip=grip0.clone(false),lance=lance0.clone(true);grip.add(lance);
 let lanceTriangles=0;lance.traverse(n=>{if(n.isMesh){lanceTriangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;}});ck(lanceTriangles===280,'exact genuine native lance geometry');
 const keepRoot=riderSocket.name;removed.delete(grip0.name);lance0.traverse(n=>removed.delete(n.name));riderSocket.clear();riderSocket.add(grip);
 const rider=cloneSkeleton(licensedRider);rider.name='actual-licensed-mounted-rider';
 // Authentic source mesh contains a separate long Hand_R weapon. Four
 // exact contiguous disconnected rigid source components independently
 // audited in the real original GLB. Remove those ONLY from derivative
 // index to avoid one actor carrying two overlapping weapons.
 let rigMesh; rider.traverse(n=>{if(n.isSkinnedMesh){ck(!rigMesh,'one exact source skin');rigMesh=n;}});
 ck(rigMesh?.geometry.index.count===18597&&rigMesh.geometry.attributes.skinIndex&&rigMesh.geometry.attributes.skinWeight,'exact licensed source topology');
 const sourceIndex=rigMesh.geometry.index.array,fn=(i)=>i>=3265&&i<=3422||i>=6151&&i<=6198;
 const kept=[],removedFaces=[],sourceGripAxisVertices=new Set();for(let i=0;i<6199;i++){const t=[sourceIndex[i*3],sourceIndex[i*3+1],sourceIndex[i*3+2]];
  if(fn(i)){for(const v of t){const j=rigMesh.geometry.attributes.skinIndex,w=rigMesh.geometry.attributes.skinWeight;ck(j.getX(v)===10&&Math.abs(w.getX(v)-1)<1e-5&&Math.abs(w.getY(v))+Math.abs(w.getZ(v))+Math.abs(w.getW(v))<1e-5,'actual rigid right-hand weapon component');}removedFaces.push(i);if(i>=6151&&i<=6198)for(const v of t)sourceGripAxisVertices.add(v);}
  else kept.push(...t);
 }
 ck(removedFaces.length===206&&kept.length===5993*3,'exact weapon-only index derivative');rigMesh.geometry=rigMesh.geometry.clone();rigMesh.geometry.setIndex(kept);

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
  const gripLocal=grip.position.clone();const handTarget=riderSocket.localToWorld(sign>0?gripLocal:V(-.132,.160,-.282)),armBend=V(sign*.7,-.65,.3).transformDirection(riderSocket.matrixWorld);
  evidence.arms.push(twoBone(shoulder,elbow,hand,handTarget,armBend));
 }
 root.updateMatrixWorld(true);const right=unique(rider,'Hand_R');
 const gripPos=grip.getWorldPosition(V(0,0,0)),rightPos=right.getWorldPosition(V(0,0,0));ck(rightPos.distanceTo(gripPos)<=.004,'actual source Hand_R seated original lance socket');
 // Source original long weapon component supplies its true hand-relative
 // grip axis. It is retained in source vertex attributes but not rendered.
 // Orient the licensed fist to the exact original native lance axis.
 rigMesh.skeleton.update();const pts=[...sourceGripAxisVertices].map(i=>rigMesh.localToWorld(rigMesh.getVertexPosition(i,V(0,0,0))));
 let far=0,A,B;for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){const d=pts[i].distanceToSquared(pts[j]);if(d>far){far=d;A=pts[i];B=pts[j];}}
 ck(far>.45,'actual original licensed long weapon axis source');
 const axis=B.clone().sub(A).normalize(),nativeAxis=V(0,0,-1).transformDirection(lance.matrixWorld);if(axis.dot(nativeAxis)<0)axis.negate();
 const offset=rightPos.clone().sub(A);const gripAxisDistance=offset.clone().sub(axis.clone().multiplyScalar(offset.dot(axis))).length();ck(gripAxisDistance<.075,'actual source closed-hand original grip-axis proximity');
 const rq=right.getWorldQuaternion(new T.Quaternion()),delta=new T.Quaternion().setFromUnitVectors(axis,nativeAxis),parentQ=right.parent.getWorldQuaternion(new T.Quaternion()).invert();right.quaternion.copy(parentQ.multiply(delta.multiply(rq)));root.updateMatrixWorld(true);rigMesh.skeleton.update();
 ck(right.getWorldPosition(V(0,0,0)).distanceTo(gripPos)<=.004,'actual right hand remains exact native grip after rotation');
 const sculpture=sculptMatureOriginalHorse(root,horseActualReceipt);
 const clips=horseClips.map(c=>{
  let removedCount=0;const tracks=c.tracks.filter(t=>{const n=T.PropertyBinding.parseTrackName(t.name).nodeName;if(removed.has(n)){removedCount++;return false;}return true;});
  ck(removedCount>0&&tracks.some(t=>T.PropertyBinding.parseTrackName(t.name).nodeName===keepRoot),'actual preserved source horse motion/root pose');
  return new T.AnimationClip(c.name,c.duration,tracks.map(t=>t.clone()),c.blendMode);
 });
 root.updateMatrixWorld(true);rider.traverse(n=>{if(n.isMesh){n.castShadow=n.receiveShadow=true;}});let tri=0,skins=0;rider.traverse(n=>{if(n.isMesh){tri+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;if(n.isSkinnedMesh){skins++;n.skeleton.update();}}});ck(tri===5993&&skins===1,'all exact source rider geometry except actual weapon-only components');
 return{node:root,animations:clips,evidence:{actual_original_horse_body_retained:true,actual_original_horse_gait_clip_retained:true,actual_original_toy_rider_replaced:true,actual_licensed_source_triangles:6199,actual_retained_licensed_rider_triangles:tri,actual_licensed_source_skins:skins,actual_licensed_source_sha256:licensedRiderRow.source_sha256,authored_new_seated_pose:evidence,actual_removed_licensed_weapon_only_faces:removedFaces.length,actual_original_native_lance_triangles:lanceTriangles,actual_hand_r_grip_position_error:rightPos.distanceTo(gripPos),actual_original_lance_source_tracks_retained:true,actual_licensed_source_hand_axis_aligned_to_native_lance:true,actual_source_original_weapon_grip_axis_distance:gripAxisDistance,sculpture,source_licensed_weapon_visual_not_extra_actor:true,actual_pose_native_equivalence:false,not_public:true}};
}
