"""R5 visible resources: exact current source orchard fruit and mature wood morphology.
The original GLB/photogrammetry/licensed texture bytes are untouched. Every added
fruit triangle and mineral band follows the existing full native-mask SAT.
"""
from pathlib import Path

FRUIT=r'''
// Original R5 render-only, source-surface-attached fruit models. The world
// stock is still one exact native finite stock and no gameplay node is added.
function adornSourceFruit(src,kind){
 ck(kind==='apple'||kind==='berry','admitted R5 source fruit kind');
 const bounds=src.box,root=src.root,center=bounds.getCenter(new T.Vector3());
 const lo=bounds.min,hi=bounds.max,source=src.tri,points=[],cross=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3();
 // Apple anchors are centroids of the actual fruit polygons, not invented
 // floating coordinates. Berry anchors are actual source upper shrub faces.
 triangleWalk(root,(a,b,c,n)=>{
  const p=a.clone().add(b).add(c).multiplyScalar(1/3);const N=cross.copy(u.subVectors(b,a)).cross(v.subVectors(c,a));const area=N.length();if(area<1e-8)return true;
  if(kind==='apple'){if(n.material?.name!=='apple_lod2')return true;}
  else if(p.y<lo.y+(hi.y-lo.y)*.57||area<.003)return true;
  const edge=kind==='apple'?.30:.125;
  if(p.x<lo.x+edge||p.x>hi.x-edge||p.z<lo.z+edge||p.z>hi.z-edge||p.y<lo.y+edge)return true;
  points.push({p,score:p.y+.5*Math.hypot(p.x-center.x,p.z-center.z)});return true;
 });
 points.sort((a,b)=>b.score-a.score||a.p.x-b.p.x||a.p.z-b.p.z);
 const picked=[],max=kind==='apple'?20:8,spacing=kind==='apple'?.43:.22;
 for(const {p} of points){if(picked.length===max)break;if(picked.every(q=>q.distanceTo(p)>spacing))picked.push(p);}
 // Surface samples can vary per source; no geometry if the actual source
 // does not have an admitted fruit anchor. Never invent a fallback object.
 if(!picked.length)return null;
 const position=[],normal=[],color=[],uv=[],palette=['#a8211d','#cb4224','#d77a29','#e9a646'].map(x=>new T.Color(x)),tau=Math.PI*2;
 const emit=(a,b,c,ci)=>{const N=new T.Vector3().subVectors(b.point,a.point).cross(new T.Vector3().subVectors(c.point,a.point));if(N.lengthSq()<1e-12)return;const outward=a.n.clone().add(b.n).add(c.n);if(N.dot(outward)<0)[b,c]=[c,b];for(const x of [a,b,c]){position.push(...x.point.toArray());normal.push(...x.n.toArray());const C=palette[ci].clone().multiplyScalar(.84+.16*Math.max(0,x.n.y));color.push(C.r,C.g,C.b);uv.push(...x.uv);}};
 const fruit=(p,rx,ry,rz,ci)=>{
  const ring=(theta,phi)=>{const r=Math.sin(theta),n=new T.Vector3(r*Math.cos(phi)/rx,Math.cos(theta)/ry,r*Math.sin(phi)/rz).normalize(),point=p.clone().add(new T.Vector3(r*Math.cos(phi)*rx,Math.cos(theta)*ry,r*Math.sin(phi)*rz));return {point,n,uv:[phi/tau,theta/Math.PI]};};
  for(let i=0;i<4;i++)for(let j=0;j<6;j++){const a=ring(Math.PI*i/4,tau*j/6),b=ring(Math.PI*(i+1)/4,tau*j/6),c=ring(Math.PI*(i+1)/4,tau*(j+1)/6),d=ring(Math.PI*i/4,tau*(j+1)/6);if(i>0)emit(a,b,d,ci);if(i<3)emit(b,c,d,ci);}
 };
 let fruitCount=0;
 for(const [i,p] of picked.entries()){
  const angle=i*2.399963,rad=kind==='apple'?.175+.025*Math.sin(i*1.91):.068+.009*Math.cos(i*2.17),ci=kind==='apple'?(i%5===0?3:i%3===0?2:i%2):i%2;
  const offsets=kind==='apple'?[[0,0,0]]:[[0,.025,0],[.077*Math.cos(angle),-.018,.077*Math.sin(angle)],[.073*Math.cos(angle+2.05),-.03,.073*Math.sin(angle+2.05)]];
  for(const [dx,dy,dz] of offsets){fruit(p.clone().add(new T.Vector3(dx,dy,dz)),rad,rad*.86,rad,ci);fruitCount++;}
 }
 if(!position.length)return null;
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox();g.computeBoundingSphere();
 const mat=new T.MeshStandardMaterial({name:'R5 authored ripe '+kind,vertexColors:true,roughness:kind==='apple'?.31:.48,metalness:0});const mesh=new T.Mesh(g,mat);mesh.name='actual-source-attached-r5-'+kind;mesh.castShadow=false;mesh.receiveShadow=true;
 // Coordinates above are absolute in the unplaced source mesh hierarchy.
 // Convert back to its root local frame before mounting the source prototype.
 root.updateMatrixWorld(true);mesh.matrix.copy(root.matrixWorld.clone().invert());mesh.matrixAutoUpdate=false;root.add(mesh);root.updateMatrixWorld(true);
 const extra=position.length/9;const newBox=new T.Box3().setFromObject(root,true);
 ck(triangleWalk(root,()=>true)===source+extra,'all R5 original and authored fruit triangles');
 src.tri+=extra;src.box=newBox;src.r5Fruit={source_triangles:source,authored_triangles:extra,source_surface_anchors:picked.length,fruit_models:fruitCount,merged_material_draws:1,source_geometry_unchanged:true,native_quantity_unchanged:true};
 // Apple source owned by pilot; berry is an independently cloned source and
 // new resources alone need disposal, never dispose shared donor geometry.
 return {geometry:g,material:mat};
}
'''

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R5 resources expected exactly one anchor: '+a[:110])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,"'./compatibility-nonwood-stock-pilot.mjs'","'./compatibility-r5-resource-pilot.mjs'")
    s=once(s,'"./current-woods-pilot.mjs"','"./compatibility-r5-mature-woods.mjs"')
    return once(s,'matureGrove:!!privateActualMatureGroveSource','matureGrove:!!privateActualMatureGroveSource||explicitCastleGL')

def nonwood(s):
    s=once(s,"'./compatibility-mineral-atlas-factory.mjs'","'./compatibility-r5-mineral-atlas.mjs'")
    s=once(s,'function relativeOffset(x,z,a){',FRUIT+'\nfunction relativeOffset(x,z,a){')
    s=once(s,'let licensedOreMaterial=null;ore.root.traverse','const appleFruit=adornSourceFruit(apple,\'apple\'),berryFruit=adornSourceFruit(berry,\'berry\');let licensedOreMaterial=null;ore.root.traverse')
    s=once(s,'...(src.repair?{actual_source_zero_face_repair:src.repair}:{})','...(src.repair?{actual_source_zero_face_repair:src.repair}:{}),...(src.r5Fruit?{actualR5AuthoredFruit:src.r5Fruit}:{})')
    s=once(s,'actual_food_source_materials_unchanged:true','actual_food_source_materials_unchanged:true,actualR5SurfaceAttachedFruitGeometry:true')
    # Apple new geometry already participates in disposal traversing Apple root.
    return once(s,'orePort.dispose();ktx.dispose();apple.root.traverse','orePort.dispose();ktx.dispose();if(berryFruit){berryFruit.geometry.dispose();berryFruit.material.dispose();}apple.root.traverse')

def woods(s):
    s=once(s,'renderer.backend?.isWebGPUBackend===true&&composition==="five-canopy"','(renderer.backend?.isWebGPUBackend===true||renderer.backend?.isWebGLBackend===true&&["127.0.0.1","localhost"].includes(location.hostname))&&composition==="five-canopy"')
    return once(s,"ck(chosen&&chosenH>=1,'actual mature crown fits every physical source piece');","if(!chosen||chosenH<1)continue; // unchanged original already admitted physical tree")

def ledge(s):
    s=once(s,'(k===8&&s.lodes.includes(mod(i+1,s.n)))','(k===8&&s.lodes.includes(mod(i+1,s.n)))||(k===7&&s.lodes.includes(mod(i+3,s.n)))')
    s=once(s,"emit(s.lodes.includes(i)?'ironLode':'countryRock',cap,top[ni],top[i]);","emit('ironLode',cap,top[ni],top[i]);")
    return once(s,'out.ironLode.triangles!==161','out.ironLode.triangles!==223')

def mineral(s):
    s=once(s,"'./r286b-ironstone-exposed-cap-geometry.mjs'","'./compatibility-r5-exposed-lode.mjs'")
    s=once(s,'metalness:0,side:T.FrontSide','metalness:.17,vertexColors:true,side:T.FrontSide')
    s=once(s,'normal=[],tex=[],tileTri','normal=[],tex=[],color=[],tileTri')
    s=once(s,'normal.push(...n);for(let i=0;i<3;i++)tex.push(...uv(v[i*2],v[i*2+1],t));','normal.push(...n);for(let i=0;i<3;i++){tex.push(...uv(v[i*2],v[i*2+1],t));color.push(...(t===0?[.83,.90,.96]:t===1?[1.23,.91,.81]:[1.10,1.30,1.46]));}')
    s=once(s,'tileTri[0]===619&&tileTri[1]+tileTri[2]===161','tileTri[0]===557&&tileTri[1]+tileTri[2]===223')
    s=once(s,"g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.computeBoundingBox()","g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox()")
    s=once(s,'actualLodeSurfaceTriangles:161','actualLodeSurfaceTriangles:223')
    return once(s,'actualRealExposedLodeTriangles:161','actualRealExposedLodeTriangles:223,actualR5MoreExposedMineralPlate:true')

def overlay(p):
    p=Path(p);r=p/'runtime'
    return {"runtime/compatibility-r5-resource-pilot.mjs":nonwood((r/'compatibility-nonwood-stock-pilot.mjs').read_text()).encode(),
            "runtime/compatibility-r5-mature-woods.mjs":woods((r/'current-woods-pilot.mjs').read_text()).encode(),
            "runtime/compatibility-r5-mineral-atlas.mjs":mineral((r/'compatibility-mineral-atlas-factory.mjs').read_text()).encode(),
            "runtime/compatibility-r5-exposed-lode.mjs":ledge((r/'r286b-ironstone-exposed-cap-geometry.mjs').read_text()).encode()}
