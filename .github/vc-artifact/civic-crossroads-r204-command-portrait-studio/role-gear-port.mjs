import * as T from "three/webgpu";
import {attribute,positionLocal,float,step,mix,smoothstep,sin,cos,fwidth} from "three/tsl";
function gearMaterial(){
 const c=attribute("color","vec4"),p=positionLocal;
 const metal=step(float(.80),c.a),leather=step(float(.45),c.a).mul(float(1).sub(metal));
 const fd=fwidth(p),pixel=fd.x.max(fd.y.max(fd.z));
 const broad=sin(p.x.mul(17).add(p.y.mul(11)).add(p.z.mul(15))).mul(sin(p.y.mul(12).sub(p.z.mul(18))));
 const fine=float(1).sub(smoothstep(.009,.034,pixel));
 const linen=cos(p.x.mul(260).add(p.z.mul(190))).mul(cos(p.y.mul(270)));
 const brushed=sin(p.y.add(p.z.mul(.30)).mul(191));
 const patina=broad.mul(mix(.13,.075,metal)),weave=fine.mul(mix(linen.mul(.047),brushed.mul(.038),metal));
 const mat=new T.MeshStandardNodeMaterial({name:"VC_REUSABLE_ACTUAL_GEAR_FAMILY",side:T.DoubleSide,transparent:false,vertexColors:false});
 mat.colorNode=c.rgb.mul(float(1).add(patina).add(weave));mat.metalnessNode=metal.mul(.39);mat.roughnessNode=mix(mix(.95,.87,leather),.73,metal);mat.opacityNode=float(1);return mat;
}
function portRoleFamilies(model){
 const port=gearMaterial();let count=0;
 model.traverse(n=>{
  if(!n.isMesh)return;const ms=Array.isArray(n.material)?n.material:[n.material],next=ms.slice();
  for(let i=0;i<ms.length;i++)if(ms[i]?.name?.includes("VC_ACTUAL_GEAR_FAMILY_NORMALIZED")){
   if(n.geometry.getAttribute("color")?.itemSize!==4)throw Error("HOLD real role RGBA family attribute missing");
   next[i]=port;count++;
  }
  n.material=Array.isArray(n.material)?next:next[0];
 });
 if(!count){port.dispose();return null;}return {material:port,source_family_sha256:"2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4",applied:count,full_shader_equivalence:false};
}

export {portRoleFamilies};
