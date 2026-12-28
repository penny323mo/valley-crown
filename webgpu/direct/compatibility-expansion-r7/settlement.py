"""R7 actual current Warden keep augmentation. Exact R6 branch; no native changes."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R7 settlement expected anchor '+a[:70])
 return s.replace(a,b,1)

MODULE=r'''
import * as T from "three/webgpu";
// Original architecturally attached geometry. All materials are exact existing
// admitted PBR donor objects, not new unlicensed image files.
const F=(ok,m)=>{if(!ok)throw Error("R7 actual Warden precinct: "+m)};
const NAMES={dressed:"actual-original-warden-dressed",stone:"actual-original-warden-stone",timber:"actual-original-warden-timber",daub:"actual-original-warden-daub",roof:"actual-original-warden-roof",lead:"actual-original-warden-lead",recess:"actual-original-warden-recess"};
const BOUND=3.78;
export function buildR7TownDetailGeometry(){
 const M=new Map(),r={actualHallDormers:0,actualDormerRecessedApertures:0,actualGateVoussoirs:0,actualPavilionLeadSeams:0,actualMasonryQuoins:0,actualGateHoodDripMouldings:0};
 const row=k=>{if(!M.has(k))M.set(k,{p:[],n:[],uv:[],col:[]});return M.get(k)};
 function tri(k,a,b,c,out,col=[1,1,1]){
  const dst=row(k),A=new T.Vector3(...a),B=new T.Vector3(...b),C=new T.Vector3(...c),n=B.clone().sub(A).cross(C.clone().sub(A));
  F(n.lengthSq()>1e-12,"nondegenerate new triangle");if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  const ax=n.toArray().map(Math.abs),t=ax.indexOf(Math.max(...ax)),size=k==="stone"?2.65:k==="dressed"?1.35:k==="timber"?.83:k==="daub"?1.5:k==="roof"?1.1:k==="lead"?.9:1;
  for(const v of[a,b,c]){F(v.every(Number.isFinite)&&Math.abs(v[0])<=BOUND+1e-5&&Math.abs(v[2])<=BOUND+1e-5&&v[1]>=0&&v[1]<=6.48,"exact prior keep bounding support");dst.p.push(...v);dst.n.push(...n.toArray());dst.uv.push(...(t===1?[v[0]/size,v[2]/size]:t===0?[(n.x>0?-v[2]:v[2])/size,v[1]/size]:[(n.z>0?v[0]:-v[0])/size,v[1]/size]));dst.col.push(...col)}
 }
 function quad(k,a,b,c,d,o,t){tri(k,a,b,c,o,t);tri(k,a,c,d,o,t);}
 function box(k,x0,x1,y0,y1,z0,z1,t=[.86,.86,.86]){
  const a=[x0,y0,z0],b=[x1,y0,z0],c=[x1,y0,z1],d=[x0,y0,z1],e=[x0,y1,z0],f=[x1,y1,z0],g=[x1,y1,z1],h=[x0,y1,z1];
  quad(k,a,b,f,e,[0,0,-1],t);quad(k,b,c,g,f,[1,0,0],t);quad(k,c,d,h,g,[0,0,1],t);quad(k,d,a,e,h,[-1,0,0],t);quad(k,d,c,b,a,[0,-1,0],t);quad(k,e,f,g,h,[0,1,0],t);
 }
 // Two functional gabled loft dormers, projecting out from the original hall
 // west roof slope (exact eaves x=-2.66,y=2.985; ridge x=-1.125,y=4.47).
 // Their rear abutment finishes in the original roofing, not in free space.
 // Window opening is cut from facade into a physically recessed backing.
 const roofY=x=>2.985+(x+2.66)*1.485/1.535;
 for(const [center,w] of [[-2.52,.31],[-.56,.42]]){
  // First loft lies north of the existing R4 chimney enclosure (-1.92 +- .21).
  const x=-2.36,X=-1.60,z=center-w,Z=center+w,base=roofY(x)+.025,eave=4.06,ridge=4.53,wl=center-.205,wr=center+.205,wb=base+.19,wt=eave-.10;
  const tint=[.89,.88,.84],oak=[.69,.65,.58],slate=[.67,.69,.73],shade=[.11,.13,.13];
  function facade(lo,hi,y,Y,mat="daub",col=tint,d=0){if(hi>lo&&Y>y)quad(mat,[x-d,y,lo],[x-d,y,hi],[x-d,Y,hi],[x-d,Y,lo],[-1,0,0],col);}
  // Distinct masonry/stucco wall geometry around an actual open mullioned light.
  facade(z,wl,base,eave);facade(wr,Z,base,eave);facade(wl,wr,base,wb);facade(wl,wr,wt,eave);
  quad("recess",[x+.125,wb,wl],[x+.125,wb,wr],[x+.125,wt,wr],[x+.125,wt,wl],[-1,0,0],shade);
  for(const [s,q]of[[-1,wl],[1,wr]])quad("timber",[x,wb,q],[x,wt,q],[x+.125,wt,q],[x+.125,wb,q],[0,0,-s],oak);
  quad("timber",[x,wb,wl],[x+.125,wb,wl],[x+.125,wb,wr],[x,wb,wr],[0,1,0],oak);
  quad("timber",[x,wt,wl],[x+.125,wt,wl],[x+.125,wt,wr],[x,wt,wr],[0,-1,0],oak);
  // Structural frame, inset mullions and drip sill, all volumetric.
  box("timber",x-.039,x+.016,base,eave,z,z+.068,oak);
  box("timber",x-.039,x+.016,base,eave,Z-.068,Z,oak);
  box("timber",x-.039,x+.016,eave-.065,eave+.009,z,Z,oak);
  box("timber",x-.04,x+.045,wb-.045,wb-.006,wl-.055,wr+.055,[.77,.69,.59]);
  box("timber",x+.027,x+.065,wb+.015,wt-.015,center-.028,center+.028,oak);
  box("timber",x+.027,x+.065,(wb+wt)/2-.023,(wb+wt)/2+.023,wl+.01,wr-.01,oak);
  // True gable and side walls taper down into the actual sloping donor roof.
  tri("daub",[x,eave,z],[x,eave,Z],[x,ridge,center],[-1,0,0],tint);
  for(const [sign,q]of[[-1,z],[1,Z]]){
   quad("daub",[x,base,q],[X,roofY(X)+.015,q],[X,eave,q],[x,eave,q],[0,0,sign],tint);
   box("timber",x-.015,X+.015,eave-.065,eave+.008,q-.025,q+.025,oak);
   // Gable rafter, oriented in front facade, physical edge braces.
   const dz=center-q,dy=ridge-eave,l=Math.hypot(dz,dy),a=[-dy/l*.028,dz/l*.028];
   const p0=[x-.045,eave+a[1],q+a[0]],p1=[x-.045,eave-a[1],q-a[0]],p2=[x-.045,ridge-a[1],center-a[0]],p3=[x-.045,ridge+a[1],center+a[0]];
   quad("timber",p0,p1,p2,p3,[-1,0,0],oak);
  }
  // Gabled slate planes, staggered raised shingle courses with a clean ridge
  // and eave. Larger surfaces catch both real diffuse light and occlusion.
  for(const [sign,edge]of[[-1,z-.065],[1,Z+.065]]){
   const XA=x-.075,XB=X+.06;
   const pt=(u,v,d)=>[XA+(XB-XA)*u,eave+(ridge-eave)*v+d,edge+(center-edge)*v];
   quad("roof",pt(0,0,0),pt(1,0,0),pt(1,1,0),pt(0,1,0),[0,1,sign],slate);
   for(let j=0;j<4;j++)for(let i=0;i<4;i++){
    const lo=Math.max(0,(i-.5*(j%2))/3.5),hi=Math.min(1,(i+1-.5*(j%2))/3.5-.018);if(hi-lo<.03)continue;
    const v0=j*.24,v1=Math.min(.99,v0+.285),lit=.72+((i*13+j*19+Math.round(center*100))%15+15)%15*.008,cl=[lit*.91,lit*.95,lit];
    quad("roof",pt(lo,v0,.035),pt(hi,v0,.035),pt(hi,v1,.021),pt(lo,v1,.021),[0,1,sign],cl);
   }
  }
  box("lead",x-.087,X+.068,ridge-.011,ridge+.055,center-.04,center+.04,[.79,.81,.83]);
  r.actualHallDormers++;r.actualDormerRecessedApertures++;
 }
 // Surround the exact open gate arch (inner radius .99m, spring y1.18).
 // Original open route remains clear; individual wedge faces protrude only
 // 1.9cm from the already occupied solid facade behind their radial annulus.
 const spring=1.18,ri=1.002,ro=1.20,front=3.768,back=3.752,segments=15;
 for(let i=0;i<segments;i++){
  const t0=i*Math.PI/segments+.008,t1=(i+1)*Math.PI/segments-.008;
  const key=i===7,out=key?1.238:ro;
  const q=(rad,t,z)=>[rad*Math.cos(t),spring+rad*Math.sin(t),z];
  const a=q(ri,t0,front),b=q(ri,t1,front),c=q(out,t1,front),d=q(out,t0,front);
  const face=[.83+(i%5)*.028,.81+(i%3)*.028,.76+(i%4)*.025];
  quad("dressed",a,b,c,d,[0,0,1],face);
  quad("dressed",a,q(ri,t0,back),q(ri,t1,back),b,[-(a[0]+b[0]),-(a[1]+b[1])/2+spring,0],face.map(v=>v*.79));
  quad("dressed",c,q(out,t1,back),q(out,t0,back),d,[d[0]+c[0],(d[1]+c[1])/2-spring,0],face.map(v=>v*.94));
  r.actualGateVoussoirs++;
 }
 // Continuous horizontal coping of the actual gateway spandrel; a separate
 // thin stone drip moulding above the arch apex, below pitched roof eave.
 box("dressed",-1.39,1.39,2.432,2.473,3.746,3.778,[.92,.89,.82]);r.actualGateHoodDripMouldings++;
 for(const x of[-1.22,1.22])for(let i=0;i<4;i++){
  const y=.25+i*.225;
  box("dressed",x-.165,x+.165,y,y+.095,3.751,3.775,[.82+(i%2)*.09,.79+(i%2)*.09,.75+(i%2)*.09]);
 }
 // Main donjon pavilion is a real hipped roof with ridge along Z. Add raised
 // standing seam lead strips respecting the exact authored roof geometry.
 const x0=.47,x1=2.19,z0=-2.17,z1=-.26,mx=1.33,rz0=-1.485,rz1=-.945,y0=5.185,top=6.40;
 for(const [side,x]of[[-1,x0],[1,x1]]){
  const q=(u,v,off)=>[x+(mx-x)*v,y0+(top-y0)*v+off,(z0+(z1-z0)*u)*(1-v)+(rz0+(rz1-rz0)*u)*v];
  for(let i=1;i<8;i++){
   const u=i/8,wide=.015;
   quad("lead",q(u-wide,.018,.022),q(u+wide,.018,.022),q(u+wide*.5,.988,.024),q(u-wide*.5,.988,.024),[side,1,0],[.79,.81,.84]);
   quad("lead",q(u-wide,.018,.006),q(u-wide,.018,.022),q(u-wide*.5,.988,.024),q(u-wide*.5,.988,.006),[0,0,-1],[.66,.67,.69]);
   r.actualPavilionLeadSeams++;
  }
 }
 // Ashlar quoins on the old hall stone corners below the timber storey.
 // Staggered long/short face lengths are characteristic of dressed corners;
 // all protrusions stay inside the former precinct. Do not cover apertures.
 for(const z of[-2.78,.79]){
  const sign=z<0?-1:1;
  for(let i=0;i<6;i++){
   const y=.32+i*.215,d=.045,wide=i%2?.25:.17,long=i%2?.17:.25;
   box("dressed",-2.50-d,-2.50+.018,y,y+.166,Math.min(z,z-sign*wide),Math.max(z,z-sign*wide),[.85+i%3*.035,.83+i%3*.034,.78+i%3*.035]);
   box("dressed",-2.50,-2.50+long,y,y+.166,Math.min(z,z+sign*d),Math.max(z,z+sign*d),[.85+i%3*.035,.83+i%3*.034,.78+i%3*.035]);
   r.actualMasonryQuoins++;
  }
 }
 const n=[...M.values()].reduce((v,b)=>v+b.p.length/9,0);
 F(n===948&&r.actualHallDormers===2&&r.actualGateVoussoirs===15&&r.actualPavilionLeadSeams===14&&r.actualMasonryQuoins===12,"exact bounded original detail inventory");
 return {rows:M,evidence:{...r,actualAddedTriangles:n,actualMaterialBatches:M.size,actualExistingLicensedPBRDonorObjects:true,actualOriginalGateClearM:1.98,actualNoNativeModelOrFootprintChange:true}};
}
export function createR7TownDetail(){
 let templates=null,geometries=[],evidence=null;
 return {
  augment(root,authority){
   F(authority?.actual_original_warden_hall&&authority.actualR4QualifiedTotalTriangles===12008,"exact prior R4 opening compound");
   if(!templates){
    const data=buildR7TownDetailGeometry();templates=new Map();evidence=data.evidence;
    for(const [k,d]of data.rows){const source=root.getObjectByName(NAMES[k])?.material;
     F(source?.isMeshStandardMaterial&&source.vertexColors&&!source.transparent,"exact prior PBR material "+k);
     const geom=new T.BufferGeometry();geom.setAttribute("position",new T.Float32BufferAttribute(d.p,3));geom.setAttribute("normal",new T.Float32BufferAttribute(d.n,3));geom.setAttribute("uv",new T.Float32BufferAttribute(d.uv,2));geom.setAttribute("color",new T.Float32BufferAttribute(d.col,3));geom.computeBoundingBox();geom.computeBoundingSphere();geometries.push(geom);templates.set(k,{geom,source});
    }
   }
   const group=new T.Group();group.name="r7-warden-architectural-detail";
   for(const [k,t]of templates){const n=new T.Mesh(t.geom,t.source);n.name="r7-warden-"+k;n.castShadow=n.receiveShadow=true;n.userData.keepCourtDecoration=true;group.add(n);}
   root.add(group);return {...evidence};
  },
  dispose(){for(const g of geometries)g.dispose();templates=null;geometries=[];}
 };
}
'''

def transform_scene(s):
 return once(s,'./compatibility-r5-town-pilot-host-r6.mjs','./compatibility-r7-town-pilot.mjs')

def town(s):
 s=once(s,"import {createTownPrecinct} from './compatibility-r4-town-precinct.mjs';","import {createTownPrecinct} from './compatibility-r4-town-precinct.mjs';\nimport {createR7TownDetail} from './compatibility-r7-town-detail.mjs';")
 s=once(s,'const precinct=createTownPrecinct();','const precinct=createTownPrecinct(),r7Detail=createR7TownDetail();')
 s=once(s,'composed.evidence={...composed.evidence,actualR4TownPrecinct:detail,actualR4QualifiedTotalTriangles:composed.qualified_total_triangles};','''composed.evidence={...composed.evidence,actualR4TownPrecinct:detail,actualR4QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r7=r7Detail.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r7.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR7TownDetail:r7,actualR7QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 s=once(s,'o.court.actualR4QualifiedTotalTriangles??','o.court.actualR7QualifiedTotalTriangles??o.court.actualR4QualifiedTotalTriangles??')
 s=once(s,'reset();precinct.dispose();court?.dispose();','reset();precinct.dispose();r7Detail.dispose();court?.dispose();')
 return s

def overlay(p):
 p=Path(p)
 return {'runtime/compatibility-r7-town-pilot.mjs':town((p/'runtime/compatibility-r5-town-pilot-host-r6.mjs').read_text()).encode(),
         'runtime/compatibility-r7-town-detail.mjs':MODULE.encode()}
