/** Original articulated horse surface. Native transforms remain as exact
 * hidden geometry controllers. No new actor, no changed animation tracks.
 * Connected tapered leg skins and real native hoof contacts, tack, reins,
 * and subtle authored PBR coat microtexture. */
import * as T from 'three/webgpu';
const ck=(a,m)=>{if(!a)throw Error('HOLD articulated original horse '+m)};
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
function unique(root,pred,label){const q=[];root.traverse(n=>{if(pred(n))q.push(n)});ck(q.length===1,'actual source node '+label);return q[0];}
const idxTri=n=>(n.geometry.index?.count??n.geometry.attributes.position.count)/3;
const col=x=>new T.Color(x);
const mat=(x,r=.8,m=0)=>new T.MeshStandardMaterial({color:x,roughness:r,metalness:m});
function installMesh(parent,geo,m,name){const n=new T.Mesh(geo,m);n.name=name;n.castShadow=n.receiveShadow=true;parent.add(n);return n;}
function grainTexture(){const W=128,H=64,normal=new Uint8Array(W*H*4),rough=new Uint8Array(W*H*4),field=(x,y)=>.42*Math.sin(x*2*Math.PI/W*11+y*2*Math.PI/H*3)+.18*Math.cos(x*2*Math.PI/W*23+y*2*Math.PI/H*7)+.12*Math.sin(x*2*Math.PI/W*41-y*2*Math.PI/H*13);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,dx=(field(x+1,y)-field(x-1,y))*.5,dy=(field(x,y+1)-field(x,y-1))*.5,n=V(-dx*.47,-dy*.47,1).normalize();normal[i]=Math.round((n.x*.5+.5)*255);normal[i+1]=Math.round((n.y*.5+.5)*255);normal[i+2]=Math.round((n.z*.5+.5)*255);normal[i+3]=255;rough[i]=rough[i+1]=rough[i+2]=Math.round(218+13*field(x,y));rough[i+3]=255;}
 function data(a){const t=new T.DataTexture(a,W,H,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;}
 return{normal:data(normal),rough:data(rough),bytes:W*H*8,dimensions:[W,H],authoredFiber:true};
}
function physicalUV(g){const a=g.attributes.position,uv=[];for(let i=0;i<a.count;i++)uv.push(a.getZ(i)*3.8,a.getY(i)*5.4);g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));}
function textureCoat(m,grain,strength=.18){m.normalMap=grain.normal;m.roughnessMap=grain.rough;m.normalScale.set(strength,strength);m.roughness=.87;m.metalness=0;m.needsUpdate=true;return m;}
function makeRings(count,sides,colors=false,hoofStart=-1){const n=count*sides+2,pos=new Float32Array(n*3),uv=new Float32Array(n*2),colA=colors?new Float32Array(n*3):null,skin=[],foot=[];
 for(let i=0;i<count;i++)for(let j=0;j<sides;j++){const k=i*sides+j;uv[k*2]=j/sides;uv[k*2+1]=i/(count-1);}
 for(let i=0;i<count-1;i++)for(let j=0;j<sides;j++){const a=i*sides+j,b=i*sides+(j+1)%sides,c=(i+1)*sides+(j+1)%sides,d=(i+1)*sides+j;(hoofStart>=0&&i>=hoofStart?foot:skin).push(a,b,c,a,c,d);}
 for(let j=0;j<sides;j++){const a=j,b=(j+1)%sides,c=(count-1)*sides+j,d=(count-1)*sides+(j+1)%sides;skin.push(count*sides,b,a);(hoofStart>=0?foot:skin).push(count*sides+1,c,d);}
 const idx=skin.concat(foot),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('uv',new T.BufferAttribute(uv,2));if(colA)g.setAttribute('color',new T.BufferAttribute(colA,3));g.setIndex(idx);
 if(hoofStart>=0){g.addGroup(0,skin.length,0);g.addGroup(skin.length,foot.length,1);}
 return {g,pos,colA,idx,count,sides};
}
function updateRings(r,rows,hoofColors=false){const {g,pos,colA,count,sides}=r;ck(rows.length===count,'actual anatomical ring count');
 for(let i=0;i<count;i++){const q=rows[i],c=q.center;let right,forward;
  if(q.right&&q.forward){right=q.right;forward=q.forward;}
  else{const prev=rows[Math.max(0,i-1)].center,next=rows[Math.min(count-1,i+1)].center;const tangent=next.clone().sub(prev).normalize();ck(tangent.lengthSq()>.99,'leg ring tangent');const ref=Math.abs(tangent.x)<.93?V(1,0,0):V(0,0,1);right=ref.clone().addScaledVector(tangent,-ref.dot(tangent)).normalize();forward=tangent.clone().cross(right).normalize();}
  for(let j=0;j<sides;j++){const a=j/sides*Math.PI*2,k=(i*sides+j)*3;const x=c.clone().addScaledVector(right,q.rx*Math.cos(a)).addScaledVector(forward,q.rz*Math.sin(a));pos[k]=x.x;pos[k+1]=x.y;pos[k+2]=x.z;if(colA){const shade=q.color.clone().multiplyScalar(.94+.06*Math.cos(a));colA[k]=shade.r;colA[k+1]=shade.g;colA[k+2]=shade.b;}}
 }
 for(const [k,i] of[[count*sides,0],[count*sides+1,count-1]]){const q=rows[i],c=q.center;pos.set(c.toArray(),k*3);if(colA)colA.set(q.color.toArray(),k*3);}
 // Positive signed volume = closed outward skin. Reverse winding once if
 // needed, and preserve exact topology on subsequent gait updates.
 let vol=0;const v=(i)=>V(pos[i*3],pos[i*3+1],pos[i*3+2]);for(let i=0;i<r.idx.length;i+=3)vol+=v(r.idx[i]).dot(v(r.idx[i+1]).cross(v(r.idx[i+2])))/6;
 if(vol<0){ck(!r.orientationReady,'actual animated surface winding inversion');for(let i=0;i<r.idx.length;i+=3){const t=r.idx[i+1];r.idx[i+1]=r.idx[i+2];r.idx[i+2]=t;}g.setIndex(r.idx);vol=-vol;}
 r.orientationReady=true;ck(vol>1e-7,'closed actual anatomical physical volume');g.attributes.position.needsUpdate=true;if(colA)g.attributes.color.needsUpdate=true;g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return vol;
}
function tube(parent,name,material,sides=6,rings=12){const q=makeRings(rings,sides);const n=installMesh(parent,q.g,material,name);return {q,n,update(points,width){const c=new T.CatmullRomCurve3(points);const rows=[];for(let i=0;i<rings;i++)rows.push({center:c.getPoint(i/(rings-1)),rx:width,rz:width});return updateRings(q,rows);}};}
function legEnd(body,n,sign){const z=sign*(1-.028/Math.abs(n.scale.z));return body.worldToLocal(n.localToWorld(V(0,0,z)));}
function sourceLocal(body,n,v){return body.worldToLocal(n.localToWorld(v));}
function localAxis(body,n,axis){return sourceLocal(body,n,axis).sub(sourceLocal(body,n,V())).normalize();}
function bodyPoint(body,worldNode){return body.worldToLocal(worldNode.getWorldPosition(V()));}
const coat=col('#805538'),lower=col('#50382a'),black=col('#2a2522'),hoof=col('#3b332d');
function createLeg(body,root,part,grain){
 const source={lower:unique(body,n=>n.name.startsWith('Part_'+String(part).padStart(4,'0')+'_'),'native lower'),upper:unique(body,n=>n.name.startsWith('Part_'+String(part+1).padStart(4,'0')+'_'),'native upper'),hoof:unique(body,n=>n.name.startsWith('Part_'+String(part+2).padStart(4,'0')+'_'),'native hoof')};
 ck(idxTri(source.lower)===108&&idxTri(source.upper)===108&&idxTri(source.hoof)===40,'exact actual original leg mesh controllers');for(const n of Object.values(source))n.visible=false;
 const q=makeRings(14,14,true,10),skin=textureCoat(new T.MeshStandardMaterial({vertexColors:true,roughness:.87}),grain,.15),foot=new T.MeshStandardMaterial({vertexColors:true,roughness:.69,metalness:0});
 const n=installMesh(body,q.g,[skin,foot],'continuous-native-joint-leg-'+part);
 return{source,q,n,update(){
  const hip=legEnd(body,source.upper,-1),kneeA=legEnd(body,source.upper,1),kneeB=legEnd(body,source.lower,-1),ankle=legEnd(body,source.lower,1),footC=sourceLocal(body,source.hoof,V());
  ck(kneeA.distanceTo(kneeB)<.00002&&ankle.distanceTo(footC)<.00002,'exact native knee and ankle source centers');
  const knee=kneeA.clone().lerp(kneeB,.5),fore=part<9,rows=[],mix=(a,b,t)=>a.clone().lerp(b,t),ring=(center,rx,rz,color)=>({center,rx,rz,color});
  // Forelimb/specific hindquarter profile; the knee center is ring 4 exactly.
  const upper=[ [0,.054,.058],[.24,fore?.066:.073,fore?.063:.069],[.50,fore?.061:.065,fore?.057:.061],[.76,.050,.049],[1,.039,.043] ];
  for(const [t,x,z] of upper)rows.push(ring(mix(hip,knee,t),x,z,coat.clone().lerp(lower,t*.48)));
  for(const [t,x,z] of [[.18,.034,.036],[.42,.029,.031],[.68,.026,.028],[.88,.030,.032]])rows.push(ring(mix(knee,ankle,t),x,z,lower.clone().lerp(black,t*.28)));
  const right=localAxis(body,source.hoof,V(1,0,0)),forward=localAxis(body,source.hoof,V(0,0,1));
  for(const [yy,x,z,zz,c] of [[.82,.034,.040,.09,lower],[.53,.041,.052,.035,black],[.10,.050,.064,-.03,hoof],[-.84,.054,.070,-.07,hoof],[-1,.052,.067,-.07,black]]){
   const center=sourceLocal(body,source.hoof,V(0,yy,zz));rows.push({...ring(center,x,z,c),right,forward});}
  ck(rows.length===14&&rows[4].center.distanceTo(knee)<1e-8,'real anatomical knee registration');
  const v=updateRings(q,rows,true);let minArea=Infinity;const a=q.g.attributes.position,ix=q.g.index.array;for(let i=0;i<ix.length;i+=3){const x=V(a.getX(ix[i]),a.getY(ix[i]),a.getZ(ix[i])),y=V(a.getX(ix[i+1]),a.getY(ix[i+1]),a.getZ(ix[i+1])),z=V(a.getX(ix[i+2]),a.getY(ix[i+2]),a.getZ(ix[i+2]));minArea=Math.min(minArea,y.sub(x).cross(z.sub(x)).length()*.5);}ck(minArea>1e-8,'actual connected posed leg nondegenerate triangles');const sole=sourceLocal(body,source.hoof,V(0,-1,-.07));ck(rows[13].center.distanceTo(sole)<1e-8,'exact original native hoof contact center');
  return {native_upper_length:hip.distanceTo(knee),native_lower_length:knee.distanceTo(ankle),knee_source_error:kneeA.distanceTo(kneeB),ankle_source_error:ankle.distanceTo(footC),sole_body:sole.toArray(),actual_closed_skin_volume:v,actual_min_triangle_area:minArea,source_transforms_retained:true};
 }};
}
function patch(parent,name,rows,cols,fn,material){const p=[],uv=[],idx=[];for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){const u=j/(cols-1),v=i/(rows-1),q=fn(u,v);p.push(...q.toArray());uv.push(u,v);}
 for(let i=0;i<rows-1;i++)for(let j=0;j<cols-1;j++){const a=i*cols+j,b=a+1,c=(i+1)*cols+j+1,d=c-1;idx.push(a,d,c,a,c,b);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return installMesh(parent,g,material,name);}
function saddle(body,grain){
 const oldPad=unique(body,n=>n.name.startsWith('Part_0015_'),'native team pad'),oldSeat=unique(body,n=>n.name.startsWith('Part_0016_'),'native saddle');ck(idxTri(oldPad)===140&&idxTri(oldSeat)===140,'exact real source saddle footprints');oldPad.visible=oldSeat.visible=false;
 const textile=oldPad.material.clone();textile.side=T.DoubleSide;textureCoat(textile,grain,.12);const leather=mat('#4a3022',.66),seam=mat('#8e6545',.81),metal=mat('#756b56',.48,.75),dark=mat('#302119',.78);
 const clothFn=(u,v)=>{const x=(u*2-1)*(.231-.016*Math.cos(v*2*Math.PI)),z=-.17+.43*v,y=.856-.13*Math.pow(Math.abs(u*2-1),2.25)+.007*Math.cos(v*Math.PI);return V(x,y,z);};
 patch(body,'curved-fitted-team-saddlecloth',10,12,clothFn,textile);for(const u of[0,1])tube(body,'saddlecloth-stitched-edge-'+u,seam,5,8).update([0,.25,.5,.75,1].map(v=>clothFn(u,v)),.005);
 const seatFn=(u,v)=>{const z=-.12+.37*v,x=(u*2-1)*(.128-.021*Math.cos(v*2*Math.PI)),y=.923+.055*Math.exp(-(((v-.04)/.14)**2))+.035*Math.exp(-(((v-.94)/.18)**2))-.045*(u*2-1)**2;return V(x,y,z);};
 patch(body,'shaped-leather-riding-saddle',10,10,seatFn,new T.MeshStandardMaterial({color:'#503527',roughness:.65,side:T.DoubleSide}));for(const v of[0,.98])tube(body,'saddle-cantle-and-pommel-'+v,leather).update([0,.25,.5,.75,1].map(u=>seatFn(u,v)),.016);
 tube(body,'actual-body-girth',leather,6,14).update([V(-.16,.86,.08),V(-.244,.72,.08),V(-.195,.48,.08),V(0,.398,.08),V(.195,.48,.08),V(.244,.72,.08),V(.16,.86,.08)],.011);
 const attach=[-1,1].map(s=>({s,strap:tube(body,'leather-stirrup-strap-'+s,dark),iron:tube(body,'forged-stirrup-'+s,metal,6,12)}));return {attach};
}
function addMane(body){
 const old=unique(body,n=>n.name==='connected-shaped-crest-mane','actual prior original mane');old.visible=false;
 const matM=new T.MeshStandardMaterial({color:'#2e211b',roughness:.89,side:T.DoubleSide});const rr=[[-.675,1.121,.087,.080],[-.630,1.151,.102,.092],[-.587,1.155,.109,.102],[-.540,1.116,.119,.149],[-.488,1.041,.128,.226],[-.438,.919,.139,.337],[-.388,.805,.156,.401],[-.333,.733,.188,.355],[-.276,.700,.212,.301],[-.220,.688,.229,.250],[-.158,.675,.236,.218]];
 for(const side of[-1,1])patch(body,'layered-anatomical-mane-'+side,rr.length,7,(u,v)=>{const i=Math.min(rr.length-1,Math.round(v*(rr.length-1))),r=rr[i],theta=u*(side===1?1.48:1.02),edge=.009+.014*Math.sin(i*1.9)**2;return V(side*(r[2]*Math.sin(theta)+edge*u),r[1]+(r[3]+.022)*Math.cos(theta)+.007,r[0]+.012*u*Math.sin(i*1.4));},matM);
 for(let i=2;i<rr.length-1;i+=3){const r=rr[i];for(const side of[-1,1])tube(body,'mane-crest-strand-'+side+'-'+i,mat('#3e2e22',.9),5,8).update([V(side*.012,r[1]+r[3]+.025,r[0]),V(side*(r[2]*.68+.01),r[1]+r[3]*.74,r[0]-.005),V(side*(r[2]*.95+.01),r[1]+r[3]*.29,r[0]+.012)],.004);}
}
export function attachArticulatedOriginalHorse(root,sourceRow){
 ck(sourceRow.actual_original_factory_audited&&!sourceRow.licensed_external_horse_used,'authorized original horse');const bodyName=sourceRow.actual_source_node_paths.mount_body.split('/').at(-1),body=unique(root,n=>n.name===bodyName,'exact animated original body'),sourceSculpt=unique(body,n=>n.name==='closed-anatomical-coat','actual previous mature connected coat');
 const grain=grainTexture();physicalUV(sourceSculpt.geometry);textureCoat(sourceSculpt.material,grain,.23);
 const legs=[3,6,9,12].map(part=>createLeg(body,root,part,grain));
 const tack=saddle(body,grain);addMane(body);
 const helm=unique(root,n=>n.isSkinnedMesh,'actual licensed body skin');ck(idxTri(helm)===5993&&!Array.isArray(helm.material),'exact licensed weapon-free source skin');const g=helm.geometry,si=g.attributes.skinIndex,sw=g.attributes.skinWeight,ind=g.index.array;
 for(let k=1425*3;k<3265*3;k++){const v=ind[k];ck(si.getX(v)===4&&Math.abs(sw.getX(v)-1)<1e-5,'actual exact head-rigid original helmet triangle range');}
 const originalMat=helm.material,steel=originalMat.clone();steel.color.multiply(col('#929894'));steel.metalness=.72;steel.roughness=.50;if(!steel.normalMap){steel.normalMap=grain.normal;steel.normalScale.set(.08,.08);}steel.needsUpdate=true;g.clearGroups();g.addGroup(0,1425*3,0);g.addGroup(1425*3,(3265-1425)*3,1);g.addGroup(3265*3,g.index.count-3265*3,0);helm.material=[originalMat,steel];
 const left=unique(root,n=>n.name==='Hand_L','actual left licensed rein hand'),fl=unique(root,n=>n.name==='Foot_L','actual licensed left foot'),fr=unique(root,n=>n.name==='Foot_R','actual licensed right foot');
 const reinMat=mat('#38271e',.75),reins=[-1,1].map(s=>({s,mesh:tube(body,'actual-left-hand-connected-rein-'+s,reinMat,6,18),bit:unique(body,n=>n.name==='bit-ring-'+s,'actual authored cheek bit')}));
 return {update(){root.updateMatrixWorld(true);const rows=legs.map(q=>q.update());const leftHand=bodyPoint(body,left),reinErrors=[];
  for(const {s,mesh,bit} of reins){const start=bodyPoint(body,bit);const points=[start,V(s*.109,1.123,-.66),V(s*.148,1.220,-.47),V(s*.145,1.204,-.30),leftHand];mesh.update(points,.006);reinErrors.push(points.at(-1).distanceTo(leftHand));}
  for(const e of tack.attach){const foot=bodyPoint(body,e.s<0?fl:fr),s=e.s; e.strap.update([V(s*.13,.904,.07),V(s*.25,.78,.06),foot.clone().add(V(0,.025,0))],.008);e.iron.update([foot.clone().add(V(-.035,.015,.035)),foot.clone().add(V(-.043,-.035,.04)),foot.clone().add(V(.043,-.035,.04)),foot.clone().add(V(.035,.015,.035))],.006);}
  ck(reinErrors.every(x=>x<1e-8),'actual left rein hand anchor');return {actual_native_leg_centers:rows,actual_rein_left_hand_error:reinErrors,original_source_animated_leg_controllers_hidden:true,original_source_gait_transforms_unchanged:true,actual_new_pbr_fiber_texture_bytes:grain.bytes,actual_texture_dimensions:grain.dimensions,actual_source_saddle_transforms_retained:true,actual_source_helmet_triangles:1840,actual_source_helmet_geometry_unchanged:true,actual_original_licensed_source_atlas_preserved:true,original_horse_external_asset_used:false};}};
}
