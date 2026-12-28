"""R4 original field attire on exact native-visible worker, bow and spear rigs.

One merged PBR costume mesh parented to one existing bone per role template.
No actor instances are made here, no animation or position/model authority is
changed, no new game objects or ability identities; ordinary actual renderer
clones of these already hash-verified GLTFs retain their source poses.
"""

ATTIRE = r'''
// Original role silhouettes: linen working coif, archer's heavy wool mantle,
// overlapped spearman shoulder harness. Attach to one exact source rig bone;
// new costume geometry inherits the existing native animation, not a guessed
// simulation pose. All units continue through the existing current-fog gate.
const fieldAttireResources=new Set();
function fieldAttireMesh(role,team){
 const vertices=[],colors=[],indices=[];
 const palette=team===0?{wool:0x3c7378,deep:0x24444a,edge:0xc7a86b,linen:0xe0c09a}:
                        {wool:0x9c5546,deep:0x542e2b,edge:0xc7a86b,linen:0xcdb694};
 const steel=0x8c9896,steelEdge=0xc3c7b4,hide=0x504537;
 const color=(n,f=1)=>new T.Color(n).multiplyScalar(f);
 const v=(x,y,z,col,f=1)=>{let i=vertices.length/3;vertices.push(x,y,z);const c=color(col,f);colors.push(c.r,c.g,c.b);return i};
 const tri=(a,b,c)=>indices.push(a,b,c);
 const quad=(a,b,c,d)=>{tri(a,b,c);tri(a,c,d);};
 function join(a,b,wrap){
   for(let j=0;j<(wrap?a.length:a.length-1);j++){const k=(j+1)%a.length;quad(a[j],b[j],b[k],a[k])}
 }
 function ring(y,rx,rz,cz,col,n=28,phase=0){
   return Array.from({length:n},(_,i)=>{const a=2*Math.PI*i/n+phase;return v(Math.sin(a)*rx,y,cz+Math.cos(a)*rz,col,.94+.06*Math.cos(4*a+phase))});
 }
 function top(row,x,y,z,col){
   const p=v(x,y,z,col);for(let i=0;i<row.length;i++)tri(row[i],p,row[(i+1)%row.length]);
 }
 if(role==="worker"){
   // Head-local linen cap; crown sits outside original hair, brim stops above
   // the eyes. Narrow warm band and six low gores read against the dark woods.
   const rows=[
     ring(.104,.151,.134,.006,hide),ring(.125,.157,.140,.006,palette.edge),
     ring(.147,.147,.131,.006,palette.linen),ring(.224,.139,.123,.008,palette.linen),
     ring(.274,.104,.094,.008,palette.linen),ring(.294,.041,.039,.008,palette.linen)];
   for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i],true);
   top(rows.at(-1),0,.300,.008,palette.linen);
 }else{
   // Spine-local cloak wraps the rear and outside shoulders but leaves the
   // face, weapon side and hands alone. Folds radiate from a real narrow
   // neckline; broad low-frequency wool color remains visible at RTS scale.
   const spear=role==="spear",N=18;
   function mantle(y,rx,rz,cz,col,fold=0){
     return Array.from({length:N+1},(_,i)=>{const a=(62+236*i/N)*Math.PI/180;
       const ripple=fold*Math.sin(a*7),x=Math.sin(a)*(rx+ripple),z=Math.cos(a)*(rz+ripple)+cz;
       const dy=(i===0||i===N)?.035:Math.cos(a*4)*.018;
       return v(x,y+dy,z,col,.88+.12*Math.cos(a*7));
     });
   }
   const rows=[
     mantle(.246,.132,.133,-.005,palette.edge),
     mantle(.207,.229,.179,-.025,palette.wool,.009),
     mantle(.140,.242,.197,-.035,palette.wool,.011),
     mantle(spear?-.064:-.235,spear?.185:.232,spear?.191:.247,-.043,palette.wool,.019),
     mantle(spear?-.090:-.268,spear?.180:.227,spear?.188:.246,-.044,palette.edge,.019),
     mantle(spear?-.108:-.282,spear?.175:.222,spear?.184:.242,-.045,palette.deep,.017)
   ];
   for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i],false);
   if(spear){
     // Shoulder lamellae: curved overlapping steel petals taper back toward
     // existing harness. Not a box-shaped shoulder or a new source skeleton.
     for(const sign of [-1,1])for(let layer=0;layer<3;layer++){
       const a=[],b=[],x=sign*(.106+.042*layer),n=10;
       for(let i=0;i<=n;i++){const t=-Math.PI*.49+Math.PI*.98*i/n,arch=.074*Math.cos(t);
         const y=.190-.017*layer+arch,z=.145*Math.sin(t)-.002;
         a.push(v(x,y,z,steel,.82+.18*Math.cos(t)));
         b.push(v(x+sign*.064,y-.022,z*.97,steelEdge,.83+.17*Math.cos(t)));
       }
       for(let i=0;i<n;i++)quad(a[i],b[i],b[i+1],a[i+1]);
     }
   }
 }
 const geo=new T.BufferGeometry();geo.setAttribute("position",new T.Float32BufferAttribute(vertices,3));geo.setAttribute("color",new T.Float32BufferAttribute(colors,3));geo.setIndex(indices);
 geo.computeVertexNormals();geo.computeBoundingSphere();
 const mat=new T.MeshStandardMaterial({name:"VC_R4_ORIGINAL_FIELD_ATTIRE",vertexColors:true,side:T.DoubleSide,roughness:role==="spear"?.79:.94,metalness:role==="spear"?.09:0});
 const mesh=new T.Mesh(geo,mat);mesh.name="vc-r4-field-attire-"+role;mesh.castShadow=true;mesh.receiveShadow=true;
 fieldAttireResources.add(geo);fieldAttireResources.add(mat);
 return {mesh,triangles:indices.length/3,vertices:vertices.length/3};
}
function dressActualFieldRole(model,key){
 const m=/^actor:(worker|spear|bow):([01])$/.exec(key);
 if(!m)return null;
 const role=m[1],team=Number(m[2]),expected=role==="worker"?[576,9240]:role==="spear"?[192,4102]:[96,6170];
 const skinCounts=[];model.traverse(n=>{if(n.isSkinnedMesh)skinCounts.push(n.geometry.getAttribute("position")?.count)});
 const identity=model.getObjectByName("ReusableRole_"+role+"_"+team),bone=model.getObjectByName(role==="worker"?"Head":"spine_03");
 if(!identity||!bone?.isBone||JSON.stringify(skinCounts.sort((a,b)=>a-b))!==JSON.stringify(expected))return {status:"HOLD_R4_SOURCE_RIG_IDENTITY",bone:bone?.name??null,source_counts:skinCounts,added_draws:0};
 const dressed=fieldAttireMesh(role,team);
 bone.add(dressed.mesh);
 let packRestyled=false;
 if(role==="worker"){
   const pack=model.getObjectByName("RoundedWovenWorkPack");
   if(pack?.isMesh&&pack.geometry.getAttribute("position")?.count===484&&pack.material?.isMeshStandardMaterial&&!Array.isArray(pack.material)){
     const p=pack.material.clone();p.color.set(team===0?0xd9c8a3:0xbfa388);p.roughness=.94;p.metalness=0;p.needsUpdate=true;pack.material=p;fieldAttireResources.add(p);packRestyled=true;
   }
 }
 return {status:"ACTUAL_R4_ORIGINAL_FIELD_ATTIRE",role,team,bone:bone.name,triangles:dressed.triangles,vertices:dressed.vertices,added_draws:1,
   attire:role==="worker"?"linen cap and preserved source woven work pack":role==="bow"?"layered faction wool shoulder cloak":"curved shoulder lamellae over faction wool mantle",
   source_rig_unchanged:true,source_skin_unchanged:true,source_native_animation_unchanged:true,pack_restyle:packRestyled,simulation_mutated:false};
}
'''
def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError(f"R4 FORCE source anchor {a[:120]} count={s.count(a)}")
    return s.replace(a,b,1)

def transform(s):
    s=once(s,'function unitSurfaceDetail(model,role){',ATTIRE+'\nfunction unitSurfaceDetail(model,role){')
    s=once(s,'const heraldicShield=applyActualShieldArt(model,role);\n return {source_materials:', 'const heraldicShield=applyActualShieldArt(model,role);\n const fieldAttire=dressActualFieldRole(model,role);\n return {source_materials:')
    s=once(s,'heraldic_shield:heraldicShield,added_draws:0};','heraldic_shield:heraldicShield,r4_field_attire:fieldAttire,added_draws:fieldAttire?.added_draws??0};')
    s=once(s,'heraldicShieldMaterials.clear();renderer.dispose();','heraldicShieldMaterials.clear();for(const resource of fieldAttireResources)resource.dispose();fieldAttireResources.clear();renderer.dispose();')
    return s

def overlay(package):
    return {}
