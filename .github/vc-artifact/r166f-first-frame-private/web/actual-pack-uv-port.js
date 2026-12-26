import * as T from "three/webgpu";
export function applyActualPackUV(model,source){
 const material=source.materials.find(x=>x.id==="VCMat_023"),p=material?.pbr_actual;
 if(!p||p.albedo_texture?.resource_path!=="res://art/frontier_donor/r133c-weathered-reed.png"||p.normal_texture?.resource_path!=="res://art/settlement/stable_hay_normal.jpg"||p.uv1_scale.some(x=>Math.abs(x-2.4)>1e-5)||p.uv1_offset.some(x=>x!==0))throw Error("exact authentic woven pack source material different");
 const eligible=source.nodes.filter(n=>n.source_path.endsWith("/RoundedWovenWorkPack")&&n.material_ids.length===1&&n.material_ids[0]===material.id&&n.surface_geometry[0].has_uv===false&&n.surface_geometry[0].vertices===484&&n.surface_geometry[0].triangles===312);
 if(eligible.length!==7)throw Error("exact seven actual woven pack meshes required");
 const report=[];
 for(const n of eligible){
  const mesh=model.getObjectByName(n.name);
  if(!mesh?.isMesh||mesh.geometry.getAttribute("uv"))throw Error("actual eligible no-UV source mesh not found "+n.name);
  const g=mesh.geometry.clone(),pos=g.getAttribute("position"),normal=g.getAttribute("normal");
  if(pos.count!==484||normal?.count!==pos.count||((g.index?.count??pos.count)/3)!==312)throw Error("actual woven mesh geometry changed "+n.name);
  const uv=new Float32Array(pos.count*2);
  for(let i=0;i<pos.count;i++){
   const x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i),nx=Math.abs(normal.getX(i)),ny=Math.abs(normal.getY(i)),nz=Math.abs(normal.getZ(i));
   // Exact official authored local triplanar scale 2.4; dominant-axis
   // approximation shared static browser path, not original blend equivalence.
   const pair=ny>=Math.max(nx,nz)?[x,z]:nx>=nz?[z,y]:[x,y];
   uv[i*2]=pair[0]*p.uv1_scale[0];uv[i*2+1]=pair[1]*p.uv1_scale[1];
  }
  g.setAttribute("uv",new T.BufferAttribute(uv,2));mesh.geometry=g;
  for(const m of Array.isArray(mesh.material)?mesh.material:[mesh.material])for(const key of ["map","normalMap"]){if(m[key]){m[key].wrapS=T.RepeatWrapping;m[key].wrapT=T.RepeatWrapping;m[key].needsUpdate=true}}
  report.push({node:n.name,vertices:pos.count,triangles:312,original_uv_absent:true,authored_scale:2.4});
 }
 return {scope:"exact official source local triplanar approximation for seven actual woven worker packs only",official_source_sha:"4ea65d26293a0320f8e2fb2804e40afd370cce9a01ab5fb2a48a7d6d8ac3cb2f",rows:report,no_position_index_change:true};
}
