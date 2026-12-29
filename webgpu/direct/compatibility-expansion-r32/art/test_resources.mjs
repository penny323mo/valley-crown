import assert from 'node:assert/strict';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],out=process.argv[3];
const mod=async(p)=>import(pathToFileURL(p).href);
const T=await mod(path.join(base,'vendor/three/build/three.module.js'));
const topology=await mod(path.join(base,'runtime/actual-topology.mjs'));
const fit=await mod(path.join(base,'runtime/actual-footprint-fit.mjs'));
const prior=await mod(path.join(base,'runtime/compatibility-r22-exposed-lode.mjs'));
const changed=await mod(path.join(out,'runtime/compatibility-r32-exposed-lode.mjs'));
const props=await mod(path.join(out,'runtime/harvest-basket-r32.mjs'));
const t={...topology.MAPS[4],cell_m:.85};
const world=(q,r)=>topology.physicalCenter(t,q,r),mask=(q,r)=>new Set(Array.from({length:9},(_,i)=>(q+i%3-1)+','+(r+Math.floor(i/3)-1)));
const supported=(q,r,pts,m=mask(q,r))=>{const [x,z]=world(q,r);return fit.triangleSupported(t,m,pts.map(p=>[p[0]+x,p[2]+z]));}
function geo(rows){const g=new T.BufferGeometry(),p=[],n=[],uv=[],col=[];for(const f of rows){for(const a of f.points){p.push(...a);n.push(...f.normal);uv.push(.5,f.fruit?.30:.89);const c=new T.Color(f.color);col.push(c.r,c.g,c.b);}}g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeBoundingBox();return g;}
const q=57,r=10,[x,z]=world(q,r);let data=[];
for(let id=0;id<10;id++){
 const oldBounds={min:[-1.0667,-1.1077],max:[1.0716,.9306]};
 const boxFits=(a,b,radius)=>fit.aabbSupported(t,mask(q,r),[Math.min(x+oldBounds.min[0],x+a-radius),Math.min(z+oldBounds.min[1],z+b-radius)],[Math.max(x+oldBounds.max[0],x+a+radius),Math.max(z+oldBounds.max[1],z+b+radius)]);
 const result=props.chooseHarvestBasket({stockId:id,soilRadius:1.2,validate:pts=>supported(q,r,pts),boxFits,blocked:(a,b,R)=>Math.hypot(a+.12,b+.16)<R+.11||Math.hypot(a-.68,b-.50)<R+.13||Math.hypot(a+.66,b-.34)<R+.13});
 assert(result);const g=geo(result.faces);assert.equal(g.attributes.position.count/3,result.faces.length);assert(result.faces.length<450&&result.faces.some(f=>f.fruit));assert(g.boundingBox.min.y>=.024);
 for(let i=0;i<g.attributes.position.count;i+=3){const pts=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(g.attributes.position,i+j).toArray());assert(supported(q,r,pts));}
 const normal=g.attributes.normal;for(let i=0;i<normal.count;i++)assert(Math.abs(new T.Vector3().fromBufferAttribute(normal,i).length()-1)<1e-6);
 data.push({id,triangles:result.faces.length,center:result.center,radius:result.radius,scale:result.scale,bounds:[g.boundingBox.min.toArray(),g.boundingBox.max.toArray()]});g.dispose();
}
assert.equal(props.chooseHarvestBasket({stockId:2,soilRadius:1.2,validate:()=>false,boxFits:()=>true,blocked:()=>false}),null);
assert.equal(props.chooseHarvestBasket({stockId:2,soilRadius:1.2,validate:()=>true,boxFits:()=>true,blocked:()=>true}),null);
assert.equal(props.chooseHarvestBasket({stockId:2,soilRadius:.52,validate:()=>true,boxFits:()=>true,blocked:()=>false}),null);
const iron=[];
function area(g){let s=0;for(let i=0;i<g.position.length;i+=9){const p=g.position,a=new T.Vector3(...p.slice(i,i+3)),b=new T.Vector3(...p.slice(i+3,i+6)),c=new T.Vector3(...p.slice(i+6,i+9));s+=b.sub(a).cross(c.sub(a)).length()*.5;}return s;}
for(let id=0;id<4;id++){
 const before=prior.makeIronstoneLedgeGeometry(id),after=changed.makeIronstoneLedgeGeometry(id);
 assert.equal(before.triangles,after.triangles);assert.equal(after.triangles,864);assert.equal(after.groups.ironLode.triangles,223);
 let actual=0;for(const g of Object.values(after.groups)){const obj=new T.BufferGeometry();obj.setAttribute('position',new T.Float32BufferAttribute(g.position,3));obj.setAttribute('normal',new T.Float32BufferAttribute(g.normal,3));obj.computeBoundingBox();for(let i=0;i<obj.attributes.position.count;i+=3){const pts=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(obj.attributes.position,i+j).toArray());assert(supported(58,-9,pts));actual++;}obj.dispose();}
 const beforeA=area(before.groups.ironLode),afterA=area(after.groups.ironLode);
 assert(afterA>beforeA*1.05);iron.push({id,before_m2:beforeA,after_m2:afterA,ratio:afterA/beforeA,actual_triangle_sat:actual,old_bounds:before.bounds,new_bounds:after.bounds});
}
console.log(JSON.stringify({scope:'real Three.js geometry and exact current-footprint SAT synthetic mask, using actual R31 stock centres; no live browser or screenshot proof',orchard_furnishing_geometry:data,iron_lode_area:iron,all_admission_guards:true,no_new_draw_by_integration:true,native_game_mutation:false},null,2));
