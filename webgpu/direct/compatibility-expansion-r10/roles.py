"""R10 source-only orchard treatment: distinct ripe fruits, merged decoration,
and a native current-footprint-bounded orchard floor. R9 role rigs unchanged."""
BASE='runtime/compatibility-r5-resource-pilot-host-r6.mjs'
OUT='runtime/compatibility-r10-resource-pilot.mjs'

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R10 stock anchor mismatch: "+a[:80])
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,"from './compatibility-r5-resource-pilot-host-r6.mjs';", "from './compatibility-r10-resource-pilot.mjs';")

FRUIT=r'''
 // Fruit geometry remains attached only to admitted source triangle centroids.
 // Variety is pigment (russet/golden-green ripe apples, dark crimson berries),
 // not a native stock count or a claim about individual gathered fruit.
 const position=[],normal=[],color=[],uv=[],palette=(kind==='apple'?
 ['#9e3026','#ba402b','#b46b36','#a39b4e','#d19b48','#8b3027']:
 ['#82343c','#a23738','#692c39','#a85b50','#5b2732','#be6958']).map(x=>new T.Color(x)),
 stems=new T.Color('#62412a'),leaves=new T.Color('#536d31'),tau=Math.PI*2;
 const emit=(a,b,c,paint)=>{
  const N=new T.Vector3().subVectors(b.point,a.point).cross(new T.Vector3().subVectors(c.point,a.point));
  if(N.lengthSq()<1e-12)return;const outward=a.n.clone().add(b.n).add(c.n);
  if(N.dot(outward)<0)[b,c]=[c,b];
  for(const x of [a,b,c]){position.push(...x.point.toArray());normal.push(...x.n.toArray());const C=paint(x);color.push(C.r,C.g,C.b);uv.push(...x.uv);}
 };
 const fruit=(p,rx,ry,rz,ci,phase)=>{
  const ring=(theta,phi)=>{
   const t=Math.cos(theta),r=Math.sin(theta),angle=phi+phase;
   // Real apple shoulders and tapered calyx; shallow polar dimples and
   // naturally irregular radial lobes. Berries stay near-round, not apples.
   const shoulders=kind==='apple'?1+.11*Math.cos(5*angle)*r+.11*t:1+.035*Math.cos(3*angle)*r;
   const dimple=kind==='apple'?.20*Math.pow(Math.abs(t),8):.04*Math.pow(Math.abs(t),6);
   const y=t*(1-dimple),x=r*Math.cos(phi)*shoulders,z=r*Math.sin(phi)*shoulders;
   const n=new T.Vector3(x/rx,t/ry,z/rz).normalize(),point=p.clone().add(new T.Vector3(x*rx,y*ry,z*rz));
   return {point,n,uv:[phi/tau,theta/Math.PI],angle,t};
  };
  const paint=x=>{
   const pole=x.t,blush=.5+.5*Math.cos(2*x.angle+phase),fleck=.5+.5*Math.sin(17*x.angle+pole*25+phase);
   return palette[ci].clone().lerp(palette[(ci+2)%palette.length],kind==='apple'?.14*blush:.10*blush)
    .multiplyScalar(.84+.13*Math.max(0,pole)+.09*fleck);
  };
  const rings=4,sectors=7;
  for(let i=0;i<rings;i++)for(let j=0;j<sectors;j++){
   const a=ring(Math.PI*i/rings,tau*j/sectors),b=ring(Math.PI*(i+1)/rings,tau*j/sectors),
    c=ring(Math.PI*(i+1)/rings,tau*(j+1)/sectors),d=ring(Math.PI*i/rings,tau*(j+1)/sectors);
   if(i>0)emit(a,b,d,paint);if(i<rings-1)emit(b,c,d,paint);
  }
  if(kind==='apple'){
   // Short natural stalk and a single thin curved leaf on some apples. No
   // overhead markers or extra object/draw; stays in the same source envelope.
   const y=p.y+ry*.77,dx=Math.cos(phase)*rx*.12,dz=Math.sin(phase)*rz*.12;
   const stemPoint=(j,top)=>{
    const a=tau*j/4,r=rx*(top?.045:.061),h=top?ry*.23:0;
    return {point:new T.Vector3(p.x+Math.cos(a)*r+(top?dx:0),y+h,p.z+Math.sin(a)*r+(top?dz:0)),n:new T.Vector3(Math.cos(a),.1,Math.sin(a)).normalize(),uv:[.5,.84]};
   };
   const shade=x=>stems.clone().multiplyScalar(.84+.10*x.n.y);
   for(let j=0;j<4;j++){emit(stemPoint(j,false),stemPoint(j,true),stemPoint(j+1,false),shade);emit(stemPoint(j,true),stemPoint(j+1,true),stemPoint(j+1,false),shade);}
   if(ci%2===0){
    const point=(u,v,h)=>({point:new T.Vector3(p.x+dx+rx*(u*Math.cos(phase)-v*Math.sin(phase)),y+ry*h,p.z+dz+rz*(u*Math.sin(phase)+v*Math.cos(phase))),n:new T.Vector3(0,1,0),uv:[.5,.9]});
    const a=point(0,0,.20),b=point(.64,.22,.25),c=point(1.01,0,.11),d=point(.64,-.22,.22),e=point(.60,0,.31);
    const shade=x=>leaves.clone().multiplyScalar(.89+.12*(x.point.y-y)/ry);
    emit(a,b,e,shade);emit(b,c,e,shade);emit(c,d,e,shade);emit(d,a,e,shade);
   }
  }
 };
 let fruitCount=0;
 for(const [i,p] of picked.entries()){
  const angle=i*2.399963,rad=kind==='apple'?.154+.021*Math.sin(i*1.91):.058+.007*Math.cos(i*2.17),ci=(i*7+(i>>1))%palette.length;
  const offsets=kind==='apple'?[[0,0,0]]:[[0,.022,0],[.065*Math.cos(angle),-.016,.065*Math.sin(angle)],[.064*Math.cos(angle+2.05),-.026,.064*Math.sin(angle+2.05)]];
  for(const [j,[dx,dy,dz]] of offsets.entries()){fruit(p.clone().add(new T.Vector3(dx,dy,dz)),rad,rad*(kind==='apple'?.91:.94),rad*.97,ci,angle+j*.4);fruitCount++;}
 }
'''

MERGE=r'''
// One merged decorative mesh per blueprinted native stock. The old R5 source
// fruit meshes are renderer-owned overlays, so baking them into the stock
// local coordinates changes neither the admitted donor nor its material/UVs.
function createR10OrchardMaterial(){
 const n=16,bytes=new Uint8Array(n*n*4);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=4*(y*n+x);bytes[i]=255;bytes[i+1]=y<n/2?104:232;bytes[i+2]=0;bytes[i+3]=255;}
 const rough=new T.DataTexture(bytes,n,n,T.RGBAFormat,T.UnsignedByteType);
 rough.wrapS=rough.wrapT=T.ClampToEdgeWrapping;rough.magFilter=rough.minFilter=T.NearestFilter;rough.needsUpdate=true;
 return {map:rough,material:new T.MeshStandardMaterial({name:'VC_R10_SOURCE_FRUIT_AND_ORCHARD_EARTH',vertexColors:true,roughness:1,roughnessMap:rough,metalness:0,side:T.DoubleSide})};
}
function mergeR10FoodDetails(root,row,t,mask,decor){
 const pieces=[];root.traverse(n=>{if(n.isMesh&&/^actual-source-attached-r5-(apple|berry)$/.test(n.name))pieces.push(n);});
 if(!pieces.length)return null;
 const position=[],normal=[],color=[],uv=[],P=new T.Vector3(),N=new T.Vector3();
 const inv=root.matrixWorld.clone().invert(),brown=['#5a4c32','#6d5d38','#796540','#806c45','#74623c'].map(x=>new T.Color(x));
 let fruitTri=0;
 for(const n of pieces){
  const g=n.geometry,p=g.getAttribute('position'),no=g.getAttribute('normal'),c=g.getAttribute('color'),u=g.getAttribute('uv'),idx=g.index;
  ck(p&&no&&c&&u&&(!idx||idx.count%3===0),'exact original authored fruit merge attributes');
  const mat=inv.clone().multiply(n.matrixWorld),nm=new T.Matrix3().getNormalMatrix(mat),length=idx?.count??p.count;
  for(let i=0;i<length;i++){const j=idx?idx.getX(i):i;P.fromBufferAttribute(p,j).applyMatrix4(mat);N.fromBufferAttribute(no,j).applyNormalMatrix(nm);
   position.push(...P.toArray());normal.push(...N.toArray());color.push(c.getX(j),c.getY(j),c.getZ(j));uv.push(u.getX(j),.08+.35*u.getY(j));
  }fruitTri+=length/3;
 }
 // Quiet irregular earth and fallen leaf flecks around the orchard trunk.
 // Not a decal across neighboring cells: every triangle and combined AABB
 // must pass the existing strict SAT support before geometry is admitted.
 const count=19,angle=row.id*.71,seed=x=>{const v=Math.sin(x*127.1+row.id*19.71)*43758.5453;return v-Math.floor(v)};
 const rings=r=>Array.from({length:count},(_,j)=>{const a=j/count*Math.PI*2+angle,w=.84+.13*Math.sin(j*2.4+angle)+.05*seed(j);
   return [Math.cos(a)*r*w,.014+.002*seed(j+99),Math.sin(a)*r*w*.72];});
 const center=[0,.018,-.04];let soil=[],soilR=0;
 const validate=pts=>triangleSupported(t,mask,pts.map(([x,y,z])=>[x+row.world[0],z+row.world[2]]));
 const donorBounds=new T.Box3().setFromObject(root,true);
 for(const r of [1.16,.99,.85,.68,.52]){
  const inner=rings(r*.57),outer=rings(r);const rows=[];
  for(let j=0;j<count;j++){
   const k=(j+1)%count,pattern=(j+row.id)%brown.length;
   rows.push([center,inner[k],inner[j],0],[inner[j],inner[k],outer[j],pattern],[inner[k],outer[k],outer[j],(pattern+1)%brown.length]);
  }
  const a=outer.map(p=>p[0]+row.world[0]),b=outer.map(p=>p[2]+row.world[2]),
   min=[Math.min(donorBounds.min.x,...a),Math.min(donorBounds.min.z,...b)],max=[Math.max(donorBounds.max.x,...a),Math.max(donorBounds.max.z,...b)];
  if(!aabbSupported(t,mask,min,max)||!rows.every(q=>validate(q.slice(0,3))))continue;
  // Dozens of low, mottled fallen brown and ochre leaf fragments add organic
  // detail. Color changes only; they do not represent individual resources.
  for(let i=0;i<28;i++){
    const a=seed(i+150)*Math.PI*2,d=r*(.24+.57*seed(i+250)),x=Math.cos(a)*d,z=Math.sin(a)*d*.68,rot=seed(i+350)*Math.PI*2,l=.030+.055*seed(i+450);
    const A=[x-Math.cos(rot)*l,.022,z-Math.sin(rot)*l],B=[x+Math.sin(rot)*l*.49,.028,z-Math.cos(rot)*l*.49],C=[x+Math.cos(rot)*l,.022,z+Math.sin(rot)*l],
     D=[x-Math.sin(rot)*l*.42,.023,z+Math.cos(rot)*l*.42];
    if(validate([A,B,C])&&validate([A,C,D]))rows.push([A,B,C,5+i%3],[A,C,D,5+(i+1)%3]);
  }
  soil=rows;soilR=r;break;
 }
 const leafColors=['#a48245','#8f7039','#636037'].map(x=>new T.Color(x));
 for(const [a,b,c,ci] of soil){
  const q=ci<5?brown[ci]:leafColors[ci-5];
  for(const p of [a,b,c]){position.push(...p);normal.push(0,1,0);const shade=q.clone().multiplyScalar(.94+.12*seed(p[0]*17+p[2]*13));color.push(shade.r,shade.g,shade.b);uv.push(.5,.85);}
 }
 // Donors retain exact original meshes / material instances; only our
 // previously authored fruit geometry is flattened. No donor disposed here.
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeBoundingBox();g.computeBoundingSphere();
 // Float32 baking may nudge a triangle toward a strict cell edge. Recheck
 // actual final float32 positions *before* touching source scene children;
 // if a decorated result is not admissible, retain original licensed donor
 // scene and the independent source-attached fruit rather than hiding stock.
 const pos=g.getAttribute('position'),corners=[new T.Vector3(),new T.Vector3(),new T.Vector3()];
 for(let i=0;i<pos.count;i+=3){
   const xz=corners.map((v,j)=>{v.fromBufferAttribute(pos,i+j).applyMatrix4(root.matrixWorld);return [v.x,v.z]});
   if(!triangleSupported(t,mask,xz)){g.dispose();return null;}
 }
 const mergedWorld=g.boundingBox.clone().applyMatrix4(root.matrixWorld).union(donorBounds);
 if(!aabbSupported(t,mask,[mergedWorld.min.x,mergedWorld.min.z],[mergedWorld.max.x,mergedWorld.max.z])){g.dispose();return null;}
 const combined=new T.Mesh(g,decor.material);combined.name='actual-r10-stock-fruit-and-earth';combined.castShadow=false;combined.receiveShadow=true;
 for(const n of pieces)n.removeFromParent();root.add(combined);root.updateMatrixWorld(true);
 return {geometry:g,evidence:{status:'ACTUAL_R10_SOURCE_ORCHARD_DETAIL',source_attached_fruit_triangles:fruitTri,merged_prior_fruit_draws:pieces.length,actual_decoration_draws:1,fallen_leaf_earth_triangles:soil.length,earth_nominal_radius:soilR,source_fruit_shape:'dimpled asymmetrical apples with stalk/leaves and crimson berry clusters',actual_finite_stock_mask:true,native_quantity_unchanged:true,source_geometry_materials_unchanged:true}};
}
'''

def transform_resource(s):
    # preserve original source anchor checks, source meshes and admission
    i=s.index(" const position=[],normal=[],color=[],uv=[],palette=['#a8211d'")
    j=s.index(" if(!position.length)return null;",i)
    s=s[:i]+FRUIT+s[j:]
    s=once(s,"name:'R5 authored ripe '+kind","name:'R10 authored ripe '+kind")
    s=once(s,"function relativeOffset(x,z,a)",MERGE+"\nfunction relativeOffset(x,z,a)")
    s=once(s,"function groupPlan(parts,row,t,mask)","function groupPlan(parts,row,t,mask,decor=null)")
    s=once(s,"ck(tri===expected,'all full source triangles');root.traverse", """ck(tri===expected,'all full source triangles');
 const decoration=row.kind===0&&decor?mergeR10FoodDetails(root,row,t,mask,decor):null;
 if(decoration){tri=triangleWalk(root,(a,b,c)=>triangleSupported(t,mask,[[a.x,a.z],[b.x,b.z],[c.x,c.z]]));ck(tri===expected+decoration.evidence.fallen_leaf_earth_triangles,'R10 exact donor and admitted decoration triangles');bb.setFromObject(root,true);}
 root.traverse""")
    s=once(s,"n.castShadow=true;n.receiveShadow=true;}});return{node:root,tri,parts:","n.castShadow=n.name!=='actual-r10-stock-fruit-and-earth';n.receiveShadow=true;}});return{node:root,tri,decoration,parts:")
    s=once(s,"let session=null,seq=-1,last=null;const live=new Map();const clear=id=>{const r=live.get(id);if(r){r.node.removeFromParent();live.delete(id);}};",
           "const r10Decoration=createR10OrchardMaterial();let session=null,seq=-1,last=null;const live=new Map();const clear=id=>{const r=live.get(id);if(r){r.node.removeFromParent();r.decoration?.geometry.dispose();live.delete(id);}};")
    s=once(s,"piece(berry,'berry-perimeter-b',-reach,.42,a-1.13,bs*.89,bs*1.27,a)\n    ],row,t,mask);if(p)return p;",
           "piece(berry,'berry-perimeter-b',-reach,.42,a-1.13,bs*.89,bs*1.27,a)\n    ],row,t,mask,r10Decoration);if(p)return p;")
    s=once(s,"actual_world_bounds:p.bounds,...(p.r286Evidence?", "actual_world_bounds:p.bounds,...(p.decoration?{actualR10OrchardDetail:p.decoration.evidence}:{}),...(p.r286Evidence?")
    s=once(s,"actualR5SurfaceAttachedFruitGeometry:true,","actualR5SurfaceAttachedFruitGeometry:true,actualR10ConsolidatedOrchardDetail:true,")
    s=once(s,"dispose(){reset();ironstone?.dispose();","dispose(){reset();r10Decoration.material.dispose();r10Decoration.map.dispose();ironstone?.dispose();")
    return s

def overlay(p):
    return {OUT: transform_resource((p/BASE).read_text()).encode("utf-8")}
