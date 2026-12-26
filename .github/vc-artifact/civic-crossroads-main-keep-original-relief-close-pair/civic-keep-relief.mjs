/** Original raised masonry courses/arch surrounds; exact donor support only. */
const O=Object.freeze({native:'8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f',ringSegments:16,archSegments:6,sourceCourseAO:200.39316239316238/255});
const sub=(a,b)=>a.map((x,i)=>x-b[i]),add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,k)=>a.map(x=>x*k),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
const C=(v,s)=>{if(!v)throw Error('HOLD actual civic keep masonry relief '+s)};
const F=[{n:[0,0,1],u:[1,0,0],label:'front'},{n:[0,0,-1],u:[1,0,0],label:'rear'},{n:[1,0,0],u:[0,0,1],label:'right'},{n:[-1,0,0],u:[0,0,1],label:'left'}];
export function buildCivicKeepRelief({ringSample,archSample}){
 const p=[],norm=[],uv=[],colors=[],parts=[];let sourceRays=0;
 function face(a,b,c,out,ao){let n=cross(sub(b,a),sub(c,a));if(dot(n,out)<0){[b,c]=[c,b];n=cross(sub(b,a),sub(c,a));}const l=Math.hypot(...n);C(l>1e-9,'degenerate relief');n=mul(n,1/l);const k=n.map(Math.abs),m=k.indexOf(Math.max(...k));for(const x of [a,b,c]){p.push(...x);norm.push(...n);uv.push(...(m===1?[x[0]/.65,x[2]/.65]:m===0?[x[2]/.65,x[1]/.65]:[x[0]/.65,x[1]/.65]));colors.push(ao,ao,ao)}}
 const quad=(a,b,c,d,out,ao)=>{face(a,b,c,out,ao);face(a,c,d,out,ao)};
 const R=[[-.006,0], [.045,.04],[.075,.10],[.045,.16],[-.006,.20]];
 for(const cx of [-1.2585,1.2585])for(const cz of [-2.3265,.1905])for(const bottom of [2.51,4.70]){
  const start=p.length,theta=Math.atan2(cz+1.068,cx),rows=[];
  for(const [delta,dy] of R){const row=[];for(let k=0;k<=O.ringSegments;k++){const a=theta+(-65+130*k/O.ringSegments)*Math.PI/180,r=ringSample(cx,cz,bottom+dy,a);sourceRays++;C(Number.isFinite(r)&&r>=.465&&r<=.505,'actual turret surface radius');const taper=Math.min(1,k/2,(O.ringSegments-k)/2),d=r+(delta>0?delta*taper-.006*(1-taper):delta);row.push([cx+Math.cos(a)*d,bottom+dy,cz+Math.sin(a)*d]);}rows.push(row)}
  for(let j=0;j<rows.length-1;j++)for(let k=0;k<O.ringSegments;k++){const a=theta+(-65+130*(k+.5)/O.ringSegments)*Math.PI/180,dy=R[j+1][1]-R[j][1],dr=R[j+1][0]-R[j][0];quad(rows[j][k],rows[j][k+1],rows[j+1][k+1],rows[j+1][k],[Math.cos(a)*dy,-dr,Math.sin(a)*dy],j===0?156/255:O.sourceCourseAO)}
  parts.push({type:'turret-string-course',cx,cz,bottom,triangles:(p.length-start)/9});
 }
 const center=[0,0,-1.068];
 for(const f of F)for(const [c,upper] of [[-.4492,false],[.4492,false],[0,true]]){
  if(f.label==='front'&&!upper)continue; // hidden behind exact original front tower
  const start=p.length,bottom=upper?3.66:2.57,sp=upper?3.9242:2.8849,ir=upper?.088:.106,or=upper?.128:.147,ih=upper?.102:.124,oh=upper?.152:.173;
  // Verify actual dressed face vertices and midpoint support, not guessed arch.
  for(const side of [-1,1])for(const y of [bottom,(bottom+sp)/2,sp])for(const x of [ir,(ir+or)/2,or]){archSample(f,c+side*x,y);sourceRays++}
  for(let k=0;k<=12;k++){const a=Math.PI*k/12;for(const t of [0,.5,1]){archSample(f,c+Math.cos(a)*(ir+(or-ir)*t),sp+Math.sin(a)*(ih+(oh-ih)*t));sourceRays++}}
  const points=[[[c-ir,bottom],[c-or,bottom]]];
  for(let k=0;k<=O.archSegments;k++){const a=Math.PI*(1-k/O.archSegments);points.push([[c+Math.cos(a)*ir,sp+Math.sin(a)*ih],[c+Math.cos(a)*or,sp+Math.sin(a)*oh]])}
  points.push([[c+ir,bottom],[c+or,bottom]]);
  const rows=points.map(q=>q.map(([u,y])=>{const d=archSample(f,u,y);sourceRays++;C(Number.isFinite(d)&&d>1.24&&d<1.30,'actual dressed face depth');const v=add(center,mul(f.u,u));v[1]=y;return [add(v,mul(f.n,d-.004)),add(v,mul(f.n,d+.045))]}));
  for(let j=0;j<rows.length-1;j++){
   const a=rows[j],b=rows[j+1],outer=sub(a[1][1],a[0][1]),inner=mul(outer,-1);
   quad(a[0][1],a[1][1],b[1][1],b[0][1],f.n,O.sourceCourseAO);
   quad(a[0][0],a[0][1],b[0][1],b[0][0],inner,156/255);
   quad(a[1][0],b[1][0],b[1][1],a[1][1],outer,156/255);
  }
  for(const a of [rows[0],rows.at(-1)])quad(a[0][0],a[1][0],a[1][1],a[0][1],[0,-1,0],156/255);
  parts.push({type:'raised-original-window-surround',face:f.label,upper,center:c,triangles:(p.length-start)/9});
 }
 C(parts.filter(x=>x.type==='turret-string-course').length===8&&parts.filter(x=>x.type==='raised-original-window-surround').length===10&&p.length/9===1544&&sourceRays===1430,'complete measured relief budget');
 return {positions:p,normals:norm,uv,colors,parts,triangles:p.length/9,sourceRays,sourceAssetSha:O.native};
}

import * as T from 'three/webgpu';
const tris=m=>(m.geometry.index?.count??m.geometry.attributes.position.count)/3;
export function addCivicKeepRelief(root,keep,sourceSha){
 C(sourceSha===O.native&&root?.isObject3D&&keep?.isObject3D,'exact licensed source');
 const stone=keep.getObjectByName('body_stone'),dressed=keep.getObjectByName('body_dressed'),dark=keep.getObjectByName('body_dark');
 C(stone?.isMesh&&dressed?.isMesh&&dark?.isMesh&&tris(stone)===7232&&tris(dressed)===6702&&tris(dark)===1260&&dressed.geometry.attributes.color?.count===12548&&dressed.material.name==='dressed_l1'&&dressed.material.vertexColors&&dressed.material.map&&dressed.material.normalMap&&dressed.material.roughnessMap,'exact actual source component material/geometry');
 root.updateMatrixWorld(true);const ray=new T.Raycaster(),rayHit=(o,target)=>{const w=root.localToWorld(o.clone()),t=root.localToWorld(target.clone());ray.set(w,t.sub(w).normalize());const h=ray.intersectObjects([stone,dressed,dark],false)[0];C(h,'actual source ray hit');return {object:h.object,q:root.worldToLocal(h.point.clone())};};
 const art=buildCivicKeepRelief({ringSample(cx,cz,y,a){const d=new T.Vector3(Math.cos(a),0,Math.sin(a)),target=new T.Vector3(cx,y,cz),h=rayHit(target.clone().addScaledVector(d,2),target);C(h.object===stone,'actual exact turret source support');return h.q.clone().sub(target).dot(d);},archSample(f,u,y){const n=new T.Vector3(...f.n),target=new T.Vector3(0,y,-1.068).addScaledVector(new T.Vector3(...f.u),u),h=rayHit(target.clone().addScaledVector(n,3.7),target);C(h.object===dressed,'actual exact original dressed arch support');return h.q.clone().sub(target).dot(n);}});
 const geometry=new T.BufferGeometry();geometry.setAttribute('position',new T.Float32BufferAttribute(art.positions,3));geometry.setAttribute('normal',new T.Float32BufferAttribute(art.normals,3));geometry.setAttribute('uv',new T.Float32BufferAttribute(art.uv,2));geometry.setAttribute('color',new T.Float32BufferAttribute(art.colors,3));geometry.computeBoundingBox();
 const b=geometry.boundingBox;C(b.min.x> -1.82&&b.max.x<1.82&&b.min.z> -2.89&&b.max.z<.76&&b.min.y>=2.5099&&b.max.y<4.901,'actual original relief physical bounds');
 const mesh=new T.Mesh(geometry,dressed.material);mesh.name='actual-civic-keep-cast-stone-string-courses-and-raised-original-arches';mesh.castShadow=mesh.receiveShadow=true;mesh.userData.keepCourtDecoration=true;root.add(mesh);root.updateMatrixWorld(true);
 return {geometry,addedTriangles:art.triangles,evidence:{schema:'vc-actual-civic-keep-relief-source-v1',actual_source_sha256:sourceSha,actual_full_source_mesh_ray_support:art.sourceRays,actual_original_source_window_openings_unchanged:true,actual_original_dressed_material_pbr_reuse:true,actual_original_course_ao_mean:O.sourceCourseAO,actual_added_triangles:art.triangles,actual_added_meshes:1,actual_parts:art.parts,actual_bounds:[b.min.toArray(),b.max.toArray()],actual_no_source_or_gameplay_mutation:true,public:false,visual_admission:false}};
}
