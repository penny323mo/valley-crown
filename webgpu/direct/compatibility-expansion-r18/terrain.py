"""R18 exact finite food and iron resource art, retaining native current masks,
identity/quantity, collision, source texture licences and existing material draws."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R18 terrain exact anchor "+a[:130]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r13-resource-pilot.mjs','./compatibility-r18-resource-pilot.mjs')

def lode(s):
    for a,b in (
      ("groups=['countryRock','ironLode'];","groups=['countryRock','ironLode','talus'];"),
      ("{x:-.19,z:-.18,rx:.76,rz:.42,h:1.17,n:15,yaw:.40,phase:.82,tilt:[.41,-.18],lean:[.14,-.11]", "{x:-.19,z:-.15,rx:.81,rz:.42,h:1.26,n:15,yaw:.33,phase:.82,tilt:[.46,-.24],lean:[.13,-.10]"),
      ("{x:.49,z:.19,rx:.47,rz:.32,h:.76,n:13,yaw:.46,phase:2.13,tilt:[.36,-.11],lean:[-.12,-.055]","{x:.48,z:.22,rx:.49,rz:.31,h:.85,n:13,yaw:.55,phase:2.13,tilt:[.42,-.15],lean:[-.13,-.07]"),
      ("{x:-.46,z:.42,rx:.38,rz:.29,h:.57,n:11,yaw:.31,phase:4.10,tilt:[.32,-.18],lean:[.035,-.07]","{x:-.48,z:.42,rx:.37,rz:.30,h:.57,n:11,yaw:.24,phase:4.10,tilt:[.38,-.19],lean:[.04,-.08]"),
      ("envelope=[.91,1,.99,.965,.985,.93,.90,.83,.78,.70]","envelope=[.95,1,.99,.90,.99,.86,.93,.79,.75,.63]"),
      ("1+.084*Math.sin(3*a+p)+.058*Math.cos(5*a-p*.8)+.026*Math.sin(7*a+p*.43)","1+.10*Math.sin(3*a+p)+.065*Math.cos(5*a-p*.8)+.036*Math.sin(7*a+p*.43)"),
      ("const shear=1-.12*Math.pow(Math.max(0,Math.cos(a0*2+.5)),8);","const shear=1-.18*Math.pow(Math.max(0,Math.cos(a0*2+.5)),6);"),
      ("s.h*(.018*Math.sin(i*1.11+k*.73+s.phase)+.012*Math.cos(i*2.7+k*.21))","s.h*(.025*Math.sin(i*1.11+k*.73+s.phase)+.015*Math.cos(i*2.7+k*.21))"),
      ("const top=rings.at(-1),bottom=rings[0],cap=[s.x+s.lean[0]-.20*s.rx,s.h*.975,s.z+s.lean[1]+.10*s.rz]","const top=rings.at(-1),bottom=rings[0],cap=[s.x+s.lean[0]-.25*s.rx,Math.min(1.395,s.h*1.015),s.z+s.lean[1]+.12*s.rz]"),
      ("const bounds={min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};",'''// Irregular local weathered host-rock scree around the *same* stock.
 // The apron touches the existing ground without raised collars or encroachment.
 // Six fractured fragments are part of this exact ore presentation, not new stocks.
 const n=18,f=(i,p=0)=>1+.09*Math.sin(i*1.7+p)+.035*Math.cos(i*2.3-p);
 const ring=(r,i,y)=>[r*Math.cos(i/n*TAU)*f(i),y,r*.86*Math.sin(i/n*TAU)*f(i)];
 for(let i=0;i<n;i++){
  const j=(i+1)%n,a=ring(.58,i,.019),b=ring(.58,j,.019),c=ring(1.01,j,.004),d=ring(1.01,i,.004);
  emit('talus',[0,.023,0],b,a);emit('talus',a,b,d);emit('talus',b,c,d);
 }
 for(let k=0;k<6;k++){
  const a=(k+.23)*TAU/6,r=.78+.10*Math.sin(k*2.61),x=r*Math.cos(a),z=.83*r*Math.sin(a),w=.09+.026*Math.sin(k*1.19+1),h=.055+.044*Math.sin(k*2.05+.8);
  const pts=Array.from({length:5},(_,i)=>{const t=i*TAU/5+a;return[x+w*Math.cos(t),.008,z+w*.71*Math.sin(t)]});
  const hi=[x+.019*Math.cos(a),.015+Math.abs(h),z-.021*Math.sin(a)];
  for(let i=0;i<5;i++)emit('talus',pts[i],hi,pts[(i+1)%5]);
 }
 const bounds={min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};'''),
      ("count!==780||out.ironLode.triangles!==223","count!==864||out.ironLode.triangles!==223||out.talus.triangles!==84"),
      ("actualR13AsymmetricalDiagonalFractureSlabs:true,actualSourcePhysicalMetres:true","actualR13AsymmetricalDiagonalFractureSlabs:true,actualR18WeatheredAngularFaultPlanes:true,actualR18GroundTalusTriangles:84,actualR18FracturedGroundFragments:6,actualSourcePhysicalMetres:true")
    ):s=once(s,a,b)
    return s

def atlas(s):
    for a,b in (
      ("./compatibility-r13-exposed-lode.mjs","./compatibility-r18-exposed-lode.mjs"),
      ("t=name==='countryRock'?0:","t=name==='countryRock'||name==='talus'?0:"),
      ("color.push(...(t===0?[.91*down,.92*down,.89*down]:t===1?[1.12*side,.92*side,.79*side]:[1.01*down,1.11*down,1.18*down]));","""const talus=name==='talus',feather=talus?Math.min(1,Math.hypot(p[i*3],p[i*3+2]/.86)):.0;
    color.push(...(talus?[.76+.08*feather,.72+.10*feather,.59+.06*feather]:t===0?[.79*down,.81*down,.78*down]:t===1?[1.13*side,.84*side,.62*side]:[.95*down,1.08*down,1.18*down]));"""),
      ("tileTri[0]===557","tileTri[0]===641"),
      ("triangles===4860&&meshes===2","triangles===4944&&meshes===2"),
      ("triangles:780,actualLodeSurfaceTriangles:223","triangles:864,actualLodeSurfaceTriangles:223,actualR18TalusTriangles:84"),
      ("actualR13AsymmetricalDiagonalFractureSlabs:true,actualRealExposedLodeTriangles","actualR13AsymmetricalDiagonalFractureSlabs:true,actualR18AngularFaultPlanes:true,actualR18ScreeGroundContactTriangles:84,actualR18GroundFragments:6,actualRealExposedLodeTriangles")
    ):s=once(s,a,b)
    return s

def resource(s):
    for a,b in (
      ('./compatibility-r13-mineral-atlas.mjs','./compatibility-r18-mineral-atlas.mjs'),
      ("['#9b3728','#a94c31','#b17d40','#8e974b','#c7984b','#7c302a']", "['#bd3d27','#c95828','#d0a24b','#9ca543','#d2b453','#a23525']"),
      ("['#743a39','#8c3f40','#592e36','#985953','#523039','#a36b56']","['#99512f','#b34237','#802f3b','#b45a47','#672333','#a36b56']"),
      ("rad=kind==='apple'?.154+.021*Math.sin(i*1.91):.058+.007*Math.cos(i*2.17)","rad=kind==='apple'?.177+.022*Math.sin(i*1.91):.071+.007*Math.cos(i*2.17)"),
      ("['#5a4c32','#6d5d38','#796540','#806c45','#74623c']","['#50422c','#645039','#735b38','#86734b','#665635']"),
      ("for(const r of [1.16,.99,.85,.68,.52])","for(const r of [1.20,1.10,.99,.85,.68,.52])"),
      ("for(let i=0;i<28;i++)","for(let i=0;i<36;i++)"),
      ("l=.030+.055*seed(i+450)","l=.052+.062*seed(i+450)"),
      ("soil=rows;soilR=r;break;","""// Exposed tapering roots originate at actual low bark triangle
  // centroids on the existing orchard render, never at an inferred stock center.
  const tree=root.getObjectByName('nonwood-art:orchard-apple');const bark=[];
  if(tree)triangleWalk(tree,(a,b,c,n)=>{
   if(n.material?.name!=='apple_bark_lod2')return true;
   const p=a.clone().add(b).add(c).multiplyScalar(1/3).applyMatrix4(inv);
   if(p.y>=.003&&p.y<=.19&&Math.hypot(p.x-tree.position.x,p.z-tree.position.z)<.44)bark.push(p);
   return true;
  });
  const roots=[];
  if(bark.length){
   const cx=bark.reduce((s,p)=>s+p.x,0)/bark.length,cz=bark.reduce((s,p)=>s+p.z,0)/bark.length;
   for(let k=0;k<5;k++){
    const a=k*2*Math.PI/5+angle,dx=Math.cos(a),dz=Math.sin(a),near=bark.reduce((p,q)=>(q.x-cx)*dx+(q.z-cz)*dz>(p.x-cx)*dx+(p.z-cz)*dz?q:p);
    const d=.28+.07*seed(k+430),w=.045+.018*seed(k+530),x=near.x,z=near.z,y=Math.max(.025,Math.min(.10,near.y));
    const A=[x-dz*w,.019,z+dx*w],B=[x,y,z],C=[x+dz*w,.019,z-dx*w],E=[x+dx*d,.018,z+dz*d],F=[x+dx*d*.53,.043,z+dz*d*.53];
    const ts=[[A,B,F,8],[B,C,F,8],[A,F,E,8],[F,C,E,8]];
    // Same native triangle SAT; no root that enters a neighboring cell.
    if(ts.every(q=>validate(q.slice(0,3))))roots.push(...ts);
   }
  }
  rows.push(...roots);
  soil=rows;soilR=r;break;"""),
      ("const leafColors=['#a48245','#8f7039','#636037']","const leafColors=['#ad884c','#9c7541','#696037','#554023']"),
      ("for(const p of [a,b,c]){\n   position.push(...p);normal.push(0,1,0);","""const rootFace=ci===8,N=rootFace?new T.Vector3().fromArray(b).sub(new T.Vector3().fromArray(a)).cross(new T.Vector3().fromArray(c).sub(new T.Vector3().fromArray(a))).normalize():null;
  const flip=rootFace&&N.y<0;
  if(flip)N.negate();
  for(const p of flip?[a,c,b]:[a,b,c]){
   position.push(...p);normal.push(...(N?N.toArray():[0,1,0]));"""),

      ("actualR13MatteRipeFruit:true,actual_finite_stock_mask:true","actualR13MatteRipeFruit:true,actualR18SourceBarkGroundRoots:soil.filter(q=>q[3]===8).length/4,actualR18NaturalRipeFruitColors:true,actualR18OrganicGroundLitter:true,actual_finite_stock_mask:true"),
      ("piece(apple,'orchard-apple',-.12,-.16,a-.32,scale,scale*1.055,a)","piece(apple,'orchard-apple',-.12,-.16,a-.32,scale,scale*1.29,a)"),
      ("bs*.95,bs*1.21,a)","bs*.95,bs*1.31,a)"),
      ("bs*.82,bs*1.10,a)","bs*.82,bs*1.18,a)"),
      ("if(p){p.r13OrchardLayout=true;return p;}","if(p){p.r13OrchardLayout=true;p.r18OrchardLayout=true;return p;}"),
      ("...(p.r13OrchardLayout?{actualR13AsymmetricalOrchardLayout:true}:{}),","...(p.r13OrchardLayout?{actualR13AsymmetricalOrchardLayout:true}:{}),...(p.r18OrchardLayout?{actualR18TallerRecognizableOrchardCanopy:true}:{}),")
    ):s=once(s,a,b)
    return s

def overlay(p):
    p=Path(p)/'runtime'
    return {
      'runtime/compatibility-r18-exposed-lode.mjs':lode((p/'compatibility-r13-exposed-lode.mjs').read_text()).encode(),
      'runtime/compatibility-r18-mineral-atlas.mjs':atlas((p/'compatibility-r13-mineral-atlas.mjs').read_text()).encode(),
      'runtime/compatibility-r18-resource-pilot.mjs':resource((p/'compatibility-r13-resource-pilot.mjs').read_text()).encode(),
    }
