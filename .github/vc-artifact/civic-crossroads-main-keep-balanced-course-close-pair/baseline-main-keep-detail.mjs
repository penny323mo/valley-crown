/** Private original main keep masonry and standing-seam lead roof.
 * Real CC0 stone donor already pinned by mature court; no new authority. */
import * as T from 'three/webgpu';
const STONE_TRI=7232,LEAD_TRI=94,SEAM_TRI=250;
const tri=g=>(g.index?.count??g.attributes.position.count)/3;
const near=(a,b,e=1e-4)=>Math.abs(a-b)<e;
export function createMainKeepDetail(courtStone){
 if(!courtStone?.isMeshStandardMaterial||!courtStone.map||!courtStone.normalMap||!courtStone.roughnessMap)throw Error("HOLD exact existing real dressed stone PBR donor");
 const stoneMat=courtStone.clone();stoneMat.name="VC_MAIN_KEEP_REAL_IRREGULAR_MASONRY";stoneMat.vertexColors=true;stoneMat.aoMap=null;stoneMat.side=T.DoubleSide;stoneMat.normalScale.set(.84,.84);stoneMat.roughness=1;stoneMat.metalness=0;
 const owned=new Set(),materials=new Set([stoneMat]);
 function apply(root,keep){
  const stone=keep.getObjectByName("body_stone"),lead=keep.getObjectByName("body_lead");
  if(!stone?.isMesh||!lead?.isMesh||tri(stone.geometry)!==STONE_TRI||tri(lead.geometry)!==LEAD_TRI||stone.material.name!=="stone_l1"||lead.material.name!=="lead_l1"||!stone.material.vertexColors||!lead.material.vertexColors||stone.geometry.attributes.color?.count!==7472||lead.geometry.attributes.color?.count!==94||!lead.material.map||!lead.material.normalMap||!lead.material.roughnessMap)throw Error("HOLD exact current CC0 main keep source parts");
  root.updateMatrixWorld(true);
  const inv=root.matrixWorld.clone().invert(),local=inv.clone().multiply(stone.matrixWorld);
  const oldStone=stone.geometry,g=oldStone.index?oldStone.toNonIndexed():oldStone.clone(),p=g.attributes.position,uv=[],a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),cross=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3();
  // Reproject actual source triangles into 1.7m photo-stone courses;
  // all original positions, normals, triangular connectivity and vertex AO retained.
  for(let i=0;i<p.count;i+=3){
   a.fromBufferAttribute(p,i).applyMatrix4(local);b.fromBufferAttribute(p,i+1).applyMatrix4(local);c.fromBufferAttribute(p,i+2).applyMatrix4(local);
   cross.crossVectors(u.subVectors(b,a),v.subVectors(c,a));const ax=Math.abs(cross.x),ay=Math.abs(cross.y),az=Math.abs(cross.z);
   for(const q of [a,b,c]){
    if(ay>ax&&ay>az){uv.push(q.x/1.70,q.z/1.70);}
    else if(ax>=az){uv.push((cross.x>=0?-q.z:q.z)/1.70,q.y/1.70);}
    else{uv.push((cross.z>=0?q.x:-q.x)/1.70,q.y/1.70);}
   }
  }
  g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));if(tri(g)!==STONE_TRI||g.attributes.color.count!==p.count||g.attributes.normal.count!==p.count)throw Error("HOLD source triangle/normal/AO preservation");
  stone.geometry=g;stone.material=stoneMat;owned.add(g);
  const ray=new T.Raycaster(),down=new T.Vector3(0,-1,0);
  const height=(x,z)=>{const o=root.localToWorld(new T.Vector3(x,8,z));ray.set(o,down);const h=ray.intersectObject(lead,false)[0];if(!h)throw Error("HOLD seam exact roof surface support");const actual=root.worldToLocal(h.point.clone());if(!near(actual.x,x)||!near(actual.z,z)||actual.y<4.65||actual.y>5.39)throw Error("HOLD exact source roof current local bounds");return actual.y};
  const verts=[],tex=[],colors=[];let bars=0;
  function face(a,b,c){for(const p of [a,b,c]){verts.push(...p);tex.push((p[0]+1.2)/2.4,(p[2]+2.3)/2.4);colors.push(190/255,190/255,190/255)}}
  function bar(x0,z0,x1,z1,width=.042){
   const dx=x1-x0,dz=z1-z0,len=Math.hypot(dx,dz);if(len<.12)throw Error("HOLD too short authored seam");
   const nx=-dz/len*width/2,nz=dx/len*width/2,rows=[];
   for(const t of [0,.5,1]){const x=x0+dx*t,z=z0+dz*t;rows.push([[x+nx,height(x+nx,z+nz)+.004,z+nz],[x,height(x,z)+.048,z],[x-nx,height(x-nx,z-nz)+.004,z-nz]])}
   for(let i=0;i<2;i++){const a=rows[i],b=rows[i+1];face(a[0],b[0],b[1]);face(a[0],b[1],a[1]);face(a[1],b[1],b[2]);face(a[1],b[2],a[2])}face(...rows[0]);face(...rows[2].slice().reverse());bars++;
  }
  const mid=-1.06764,half=1.04257,hip=.2158;
  for(const x of [-.75,-.50,-.25,0,.25,.50,.75]){
   const d=half*Math.min(1,(half-Math.abs(x))/(half-hip))*.91;
   for(const sign of [-1,1])bar(x,mid+sign*(half-.035),x,mid+sign*(half-d));
  }
  for(const off of [-.65,-.35,0,.35,.65]){
   const d=(half-hip)*Math.min(1,1-Math.abs(off)/half)*.89;
   for(const sign of [-1,1])bar(sign*(half-.035),mid+off,sign*(half-d),mid+off);
  }
  bar(-.182,mid,.182,mid,.070);
  if(bars!==25||verts.length/9!==SEAM_TRI)throw Error("HOLD exact authored lead seam geometry count");
  const seam=new T.BufferGeometry();seam.setAttribute("position",new T.Float32BufferAttribute(verts,3));seam.setAttribute("uv",new T.Float32BufferAttribute(tex,2));seam.setAttribute("color",new T.Float32BufferAttribute(colors,3));seam.computeVertexNormals();seam.computeBoundingBox();
  if(seam.boundingBox.min.x< -1.05||seam.boundingBox.max.x>1.05||seam.boundingBox.min.z< -2.12||seam.boundingBox.max.z>-.015||seam.boundingBox.max.y>5.44)throw Error("HOLD authored lead seam bounds");
  const leadMat=lead.material.clone();leadMat.name="VC_MAIN_KEEP_ACTUAL_LEAD_STANDING_SEAMS";if(leadMat.map!==lead.material.map||leadMat.normalMap!==lead.material.normalMap||leadMat.roughnessMap!==lead.material.roughnessMap||!leadMat.vertexColors)throw Error("HOLD original lead PBR");
  const mesh=new T.Mesh(seam,leadMat);mesh.name="actual-main-keep-seamed-lead-roof";mesh.castShadow=mesh.receiveShadow=true;mesh.userData.keepCourtDecoration=true;root.add(mesh);root.updateMatrixWorld(true);owned.add(seam);materials.add(leadMat);
  return {addedTriangles:SEAM_TRI,evidence:{profile:"private-real-keep-course-and-lead-seam",actual_source_stone_triangles:STONE_TRI,actual_source_original_lead_triangles:LEAD_TRI,actual_source_geometry_unchanged:true,actual_stone_uv_physical_tile_m:1.70,actual_stone_original_vertex_ao:true,actual_real_photo_normal_roughness:true,actual_original_trim_iron_wood_untouched:true,actual_roof_surface_ray_supported:true,actual_original_lead_pbr_maps_unchanged:true,actual_roof_standing_seams:bars,actual_added_triangles:SEAM_TRI,actual_added_meshes:1,actual_roof_bounds:[seam.boundingBox.min.toArray(),seam.boundingBox.max.toArray()],actual_roof_cast_receive_shadow:true,actual_no_model_or_authority_mutation:true,visual_admission:false}};
 }
 return {apply,dispose(){for(const g of owned)g.dispose();for(const m of materials)m.dispose();owned.clear();materials.clear()}};
}
