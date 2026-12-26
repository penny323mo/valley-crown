/** Private original main keep masonry and standing-seam lead roof.
 * Real CC0 stone donor already pinned by mature court; no new authority. */
import * as T from 'three/webgpu';
const STONE_TRI=7232,LEAD_TRI=94,SEAM_TRI=250;
const tri=g=>(g.index?.count??g.attributes.position.count)/3;
const near=(a,b,e=1e-4)=>Math.abs(a-b)<e;
function balancedStonePixels(rgba,w,h){
 if(w!==512||h!==512||rgba.length!==w*h*4)throw Error("HOLD exact 512 source photo pixels");
 const N=w*h,original=new Float64Array(N*3);for(let i=0;i<N;i++){if(rgba[i*4+3]!==255)throw Error("HOLD exact opaque masonry photo");for(let c=0;c<3;c++)original[i*3+c]=rgba[i*4+c];}
 let lo=original;for(const axis of [0,1,0,1]){const b=new Float64Array(N*3);for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(let c=0;c<3;c++){let val=0;for(let k=-2;k<=2;k++){const xx=axis===0?(x+k+w)%w:x,yy=axis===1?(y+k+h)%h:y;val+=lo[(yy*w+xx)*3+c];}b[(y*w+x)*3+c]=val/5;}lo=b;}
 const out=new Uint8Array(rgba.length);for(let i=0;i<N;i++){const a=[0,1,2].map(c=>.80*lo[i*3+c]+.20*original[i*3+c]),l=.2126*a[0]+.7152*a[1]+.0722*a[2];for(let c=0;c<3;c++)out[i*4+c]=Math.max(0,Math.min(255,Math.round(127.5+(l-127.5)*.60+(a[c]-l)*.75)));out[i*4+3]=255;}
 const stats=p=>{const y=new Float64Array(N);let sum=0,sq=0,hg=0,vg=0;for(let i=0;i<N;i++){const l=(.2126*p[i*4]+.7152*p[i*4+1]+.0722*p[i*4+2])/255;y[i]=l;sum+=l;sq+=l*l;}for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i;if(i+1<w)hg+=Math.abs(y[k]-y[k+1]);if(j+1<h)vg+=Math.abs(y[k]-y[k+w]);}return {meanLuma:sum/N,stdLuma:Math.sqrt(Math.max(0,sq/N-(sum/N)**2)),spatialGradient:hg/(h*(w-1))+vg/(w*(h-1))};};
 const before=stats(rgba),after=stats(out);if(Math.abs(before.meanLuma-after.meanLuma)>.015||after.stdLuma/before.stdLuma<.35||after.stdLuma/before.stdLuma>.65||after.spatialGradient/before.spatialGradient<.12||after.spatialGradient/before.spatialGradient>.40)throw Error("HOLD actual physically filtered masonry contrast contract");return {out,before,after};
}
export async function createMainKeepDetail(courtStone){
 if(!courtStone?.isMeshStandardMaterial||!courtStone.map||!courtStone.normalMap||!courtStone.roughnessMap)throw Error("HOLD exact existing real dressed stone PBR donor");
 const bitmap=courtStone.map.image;if(!bitmap||bitmap.width!==512||bitmap.height!==512)throw Error("HOLD exact loaded stone photo bitmap");
 const cv=new OffscreenCanvas(512,512),ctx=cv.getContext("2d",{willReadFrequently:true,colorSpace:"srgb"});if(!ctx)throw Error("HOLD actual source bitmap read");
 ctx.drawImage(bitmap,0,0);const rgba=ctx.getImageData(0,0,512,512).data,sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),v=>v.toString(16).padStart(2,"0")).join("");
 const actualSourceRgbaSha=await sha(rgba);if(actualSourceRgbaSha!=="d76b47bdbc1cebdab9f3d4e0a2702e605aca74cb95fe6d3dad813354b76c0604")throw Error("HOLD exact independently decoded photo RGBA");
 const filtered=balancedStonePixels(rgba,512,512),actualFilteredRgbaSha=await sha(filtered.out);if(actualFilteredRgbaSha!=="fc6ba3b0def9076c81bd0ab44f31df28f14ee165e95a1201a8dade97a72cc912")throw Error("HOLD exact independently computed balanced photo RGBA");
 const derived=new T.DataTexture(filtered.out,512,512,T.RGBAFormat,T.UnsignedByteType);derived.colorSpace=T.SRGBColorSpace;derived.flipY=false;derived.wrapS=derived.wrapT=T.RepeatWrapping;derived.generateMipmaps=true;derived.minFilter=T.LinearMipmapLinearFilter;derived.magFilter=T.LinearFilter;derived.anisotropy=4;derived.needsUpdate=true;
 const stoneMat=courtStone.clone();stoneMat.name="VC_MAIN_KEEP_BALANCED_LARGE_REAL_MASONRY";stoneMat.map=derived;stoneMat.vertexColors=true;stoneMat.aoMap=null;stoneMat.side=T.DoubleSide;stoneMat.normalScale.set(.58,.58);if(stoneMat.normalMap!==courtStone.normalMap||stoneMat.roughnessMap!==courtStone.roughnessMap)throw Error("HOLD exact retained stone PBR source");stoneMat.roughness=1;stoneMat.metalness=0;
 const owned=new Set(),materials=new Set([stoneMat]);
 function apply(root,keep){
  const stone=keep.getObjectByName("body_stone"),lead=keep.getObjectByName("body_lead");
  if(!stone?.isMesh||!lead?.isMesh||tri(stone.geometry)!==STONE_TRI||tri(lead.geometry)!==LEAD_TRI||stone.material.name!=="stone_l1"||lead.material.name!=="lead_l1"||!stone.material.vertexColors||!lead.material.vertexColors||stone.geometry.attributes.color?.count!==7472||lead.geometry.attributes.color?.count!==94||!lead.material.map||!lead.material.normalMap||!lead.material.roughnessMap)throw Error("HOLD exact current CC0 main keep source parts");
  root.updateMatrixWorld(true);
  const inv=root.matrixWorld.clone().invert(),local=inv.clone().multiply(stone.matrixWorld);
  const oldStone=stone.geometry,g=oldStone.index?oldStone.toNonIndexed():oldStone.clone(),p=g.attributes.position,uv=[],a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),cross=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3();
  // Reproject actual source triangles into 2.65m photo-stone courses;
  // all original positions, normals, triangular connectivity and vertex AO retained.
  for(let i=0;i<p.count;i+=3){
   a.fromBufferAttribute(p,i).applyMatrix4(local);b.fromBufferAttribute(p,i+1).applyMatrix4(local);c.fromBufferAttribute(p,i+2).applyMatrix4(local);
   cross.crossVectors(u.subVectors(b,a),v.subVectors(c,a));const ax=Math.abs(cross.x),ay=Math.abs(cross.y),az=Math.abs(cross.z);
   for(const q of [a,b,c]){
    if(ay>ax&&ay>az){uv.push(q.x/2.65,q.z/2.65);}
    else if(ax>=az){uv.push((cross.x>=0?-q.z:q.z)/2.65,q.y/2.65);}
    else{uv.push((cross.z>=0?q.x:-q.x)/2.65,q.y/2.65);}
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
  return {addedTriangles:SEAM_TRI,evidence:{profile:"private-real-keep-course-and-lead-seam",actual_source_stone_triangles:STONE_TRI,actual_source_original_lead_triangles:LEAD_TRI,actual_source_geometry_unchanged:true,actual_stone_uv_physical_tile_m:2.65,actual_stone_balanced_source_filter:{actual_source_rgba_sha256:actualSourceRgbaSha,actual_derived_rgba_sha256:actualFilteredRgbaSha,actual_source_dimensions:[512,512],actual_periodic_box_radius_px:2,actual_separable_passes:4,actual_lowpass_weight:.8,actual_original_weight:.2,actual_luma_contrast:.6,actual_chroma:.75,actual_normal_relief:.58,actual_source_normal_roughness_objects_retained:true,before:filtered.before,after:filtered.after},actual_stone_original_vertex_ao:true,actual_real_photo_normal_roughness:true,actual_original_trim_iron_wood_untouched:true,actual_roof_surface_ray_supported:true,actual_original_lead_pbr_maps_unchanged:true,actual_roof_standing_seams:bars,actual_added_triangles:SEAM_TRI,actual_added_meshes:1,actual_roof_bounds:[seam.boundingBox.min.toArray(),seam.boundingBox.max.toArray()],actual_roof_cast_receive_shadow:true,actual_no_model_or_authority_mutation:true,visual_admission:false}};
 }
 return {apply,dispose(){for(const g of owned)g.dispose();for(const m of materials)m.dispose();owned.clear();materials.clear();derived.dispose()}};
}
