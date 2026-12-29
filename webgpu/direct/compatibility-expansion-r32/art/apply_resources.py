"""R32 private additive orchard furnishing and exposed iron seam detail.
No new draws, textures, native stocks, collision, current authorization or
map mutation. Exact R22 source anchors and pins are required."""
from pathlib import Path
import hashlib
DIR=Path(__file__).parent
PINS={
 'compatibility-r22-resource-pilot.mjs':'ab7b90559646e4a74c47ff9009ad53f78751ce05a51d072c289845953eb29b9d',
 'compatibility-r22-mineral-atlas.mjs':'f5f4c2345f641fb92222bb999c039cb0e9e30470d7e2696e3fc78a985ed031e6',
 'compatibility-r22-exposed-lode.mjs':'cd60aae6b21b91dbd079615a2d8108d5eda9897850a7763d9a7b1ceb9f2fe0af',
}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R32 resources anchor '+a[:100]+': '+str(s.count(a)))
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r22-resource-pilot.mjs','./compatibility-r32-resource-pilot.mjs')

def resource(s):
 s=once(s,"./compatibility-r22-mineral-atlas.mjs';","./compatibility-r32-mineral-atlas.mjs';\nimport {chooseHarvestBasket} from './harvest-basket-r32.mjs';")
 # Preserve the independently validated donor geometry and never obscure a
 # trunk or berry bush at ground level. Check the real low triangles only;
 # canopy can shelter the prop but no fake clearance is asserted.
 s=once(s,' // Donors retain exact original meshes / material instances;',r''' // R32: fit one small medieval willow hamper in genuine current orchard.
 // It merges into the established fruit/earth draw, not a resource object.
 const low=[];
 if(soilR>=.85)triangleWalk(root,(a,b,c,n)=>{
  if(/^actual-source-attached-r5-(apple|berry)$/.test(n.name))return true;
  const ps=[a,b,c].map(v=>v.clone().applyMatrix4(inv));
  if(Math.min(...ps.map(v=>v.y))>.35||Math.max(...ps.map(v=>v.y))<.025)return true;
  low.push([Math.min(...ps.map(v=>v.x)),Math.max(...ps.map(v=>v.x)),Math.min(...ps.map(v=>v.z)),Math.max(...ps.map(v=>v.z))]);return true;
 });
 const blocked=(x,z,r)=>low.some(([a,b,c,d])=>x+r+.025>a&&x-r-.025<b&&z+r+.025>c&&z-r-.025<d);
 const boxFits=(x,z,r)=>aabbSupported(t,mask,[Math.min(donorBounds.min.x,row.world[0]+x-r),Math.min(donorBounds.min.z,row.world[2]+z-r)],
   [Math.max(donorBounds.max.x,row.world[0]+x+r),Math.max(donorBounds.max.z,row.world[2]+z+r)]);
 const hamper=chooseHarvestBasket({stockId:row.id,soilRadius:soilR,blocked,boxFits,validate:pts=>triangleSupported(t,mask,pts.map(([x,y,z])=>[x+row.world[0],z+row.world[2]]))});
 if(hamper)for(const f of hamper.faces){
  const C=new T.Color(f.color);
  for(const v of f.points){position.push(...v);normal.push(...f.normal);color.push(C.r,C.g,C.b);uv.push(.5,f.fruit?.30:.89);}
 }
 // Donors retain exact original meshes / material instances;''')
 # All existing final Float32 SAT checks and the AABB proof still run after
 # the new geometry, before touching any scene children.
 s=once(s,'fallen_leaf_earth_triangles:soil.length,earth_nominal_radius:soilR,','fallen_leaf_earth_triangles:soil.length,actualR32HarvestBasket:hamper?{actual_model:true,actual_triangles:hamper.faces.length,actual_center:hamper.center,actual_radius:hamper.radius,actual_scale:hamper.scale,shared_orchard_draw:true,scenery_not_quantity:true}:null,earth_nominal_radius:soilR,')
 return once(s,'expected+decoration.evidence.fallen_leaf_earth_triangles','expected+decoration.evidence.fallen_leaf_earth_triangles+(decoration.evidence.actualR32HarvestBasket?.actual_triangles??0)')

def ore(s):
 # Expose the continuous dark metal-bearing geology across a larger surface
 # instead of little thin metal flecks. Same triangles, topology and source
 # geometry envelope; strict original footprint proof remains downstream.
 s=once(s,'levels=[0,.075,.22,.30,.43,.55,.69,.79,.91,1],envelope=[.95,1,.94,.84,1,.88,.96,.70,.77,.55]',
   'levels=[0,.075,.19,.255,.47,.515,.735,.765,.91,1],envelope=[.95,1,.94,.81,1,.86,.96,.69,.77,.55]')
 return once(s,'actualR22AsymmetricCleftAndMineralLedges:true,','actualR32BroadVisibleIronBands:true,actualR22AsymmetricCleftAndMineralLedges:true,')

def atlas(s):
 s=once(s,'./compatibility-r22-exposed-lode.mjs','./compatibility-r32-exposed-lode.mjs')
 # The same original licensed albedo, normals and roughness texture atlas.
 # Set dark blue-black ore contrast against the warm fractured earth; don't
 # use a bright metal shader or new texture that looks like a plastic gem.
 s=once(s,'[.74*down,.79*down,.80*down]:t===1?[1.03*side,.85*side,.70*side]:[1.10*down,1.15*down,1.23*down]',
   '[.85*down,.80*down,.72*down]:t===1?[1.12*side,.77*side,.59*side]:[.90*down,1.02*down,1.17*down]')
 return once(s,'actualR22MutedOxideAndCoolMetalFaceColors:true,','actualR32BroadVisibleIronBands:true,actualR32DarkSpeculariteWarmHostContrast:true,actualR22MutedOxideAndCoolMetalFaceColors:true,')

def overlay(p):
 src=Path(p)/'runtime'
 def get(n):
  b=(src/n).read_bytes()
  if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R32 exact resource source mismatch '+n)
  return b.decode()
 return {'runtime/compatibility-r32-resource-pilot.mjs':resource(get('compatibility-r22-resource-pilot.mjs')).encode(),
         'runtime/compatibility-r32-mineral-atlas.mjs':atlas(get('compatibility-r22-mineral-atlas.mjs')).encode(),
         'runtime/compatibility-r32-exposed-lode.mjs':ore(get('compatibility-r22-exposed-lode.mjs')).encode(),
         'runtime/harvest-basket-r32.mjs':(DIR/'harvest-basket-r32.mjs').read_bytes()}
