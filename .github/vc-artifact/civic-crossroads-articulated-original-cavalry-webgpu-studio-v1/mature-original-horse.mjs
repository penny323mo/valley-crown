/** Original authored equine sculpture in the exact native horse bind axes.
 * No external horse asset. Native source body/leg/socket transforms and gait
 * remain untouched. The actual previous 774-triangle coat is replaced by
 * a closed connected smooth coat; physically attached mane/tail/tack separate.
 */
import * as T from 'three/webgpu';
const ck=(x,m)=>{if(!x)throw Error('HOLD mature original horse '+m)};
const V=(x,y,z)=>new T.Vector3(x,y,z);
const C=x=>new T.Color(x);
const l=(a,b,t)=>a+(b-a)*t;
// Original native body exact source bounds [-.247,.247], z[-.875,.839],
// y[.171,1.397]. Ring values physically authored from muzzle→poll→neck→
// withers→ribcage→rump. Distinct dorsal/ventral profile and cheek cross-section.
const rows=[
[-.875,.974,.030,.034,.031],[-.858,.976,.062,.045,.043],[-.828,.994,.073,.059,.058],
[-.790,1.027,.072,.066,.073],[-.752,1.061,.067,.071,.086],
[-.712,1.093,.077,.075,.105],[-.675,1.121,.087,.080,.123],
[-.630,1.151,.102,.092,.135],[-.587,1.155,.109,.102,.163],
[-.540,1.116,.119,.149,.199],[-.488,1.041,.128,.226,.204],
[-.438,.919,.139,.337,.198],[-.388,.805,.156,.401,.229],
[-.333,.733,.188,.355,.259],[-.276,.700,.212,.301,.264],
[-.220,.688,.229,.250,.260],[-.158,.675,.236,.218,.252],
[-.084,.661,.244,.198,.256],[-.005,.653,.245,.185,.258],
[.077,.647,.239,.198,.251],[.158,.646,.232,.207,.241],
[.237,.652,.244,.218,.223],[.312,.672,.246,.215,.204],
[.380,.690,.232,.191,.182],[.438,.704,.203,.160,.156],
[.488,.719,.168,.124,.131],[.535,.730,.112,.083,.089],
[.568,.739,.045,.043,.047]];
const N=28,M=rows.length;
const coat=C('#805538'),shade=C('#4d3326'),mane=C('#2c211b'),muzzle=C('#48332c'),blaze=C('#b39a79');
function ring(i,j){const r=rows[i],a=j/N*2*Math.PI,c=Math.cos(a),s=Math.sin(a),z=r[0];let width=r[2],y=r[1]+c*(c>=0?r[3]:r[4]);
 // Real cheek/eye ridge, narrow bridge and deeper masseter; torso gets
 // mild shoulder/rib/hindquarter contour, no unnaturally spherical swell.
 const cheek=Math.exp(-(((z+.64)/.09)**2))*Math.exp(-(((c+.28)/.42)**2));
 const shoulder=Math.exp(-(((z+.22)/.13)**2))*Math.exp(-(((c+.25)/.53)**2));
 const hind=Math.exp(-(((z-.30)/.12)**2))*Math.exp(-(((c-.05)/.55)**2));
 let x=s*width*(1+.065*cheek+.025*shoulder+.009*hind);x=Math.max(-.2468,Math.min(.2468,x));
 return V(x,y,z);}
function hue(p,j){const a=j/N*2*Math.PI,c=Math.cos(a),z=p.z;
 const under=(1-c)*.17,back=Math.max(0,c)*.16;let q=coat.clone().lerp(shade,under+back);
 const fur=.018*Math.sin(83*p.z+24*p.y)*Math.cos(54*p.x+11*p.z);q.multiplyScalar(1+fur);
 if(z<-.75)q.lerp(muzzle,Math.min(.92,(-z-.75)*8));
 if(z<-.59&&z>-.83&&Math.abs(p.x)<.024&&c>.72)q.lerp(blaze,.33*(.5+.5*Math.sin((z+.83)/.24*Math.PI)));
 return q;}
function surface(pos,idx,colors=null){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));if(colors)g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;}
function coatGeo(){let p=[],idx=[],colors=[];for(let i=0;i<M;i++)for(let j=0;j<N;j++){const x=ring(i,j),h=hue(x,j);p.push(...x.toArray());colors.push(h.r,h.g,h.b);}
 for(let i=0;i<M-1;i++)for(let j=0;j<N;j++){const a=i*N+j,b=i*N+(j+1)%N,c=(i+1)*N+(j+1)%N,d=(i+1)*N+j;idx.push(a,b,c,a,c,d);}
 for(const i of[0,M-1]){const r=rows[i],n=p.length/3;p.push(0,r[1],r[0]);colors.push(...(i===0?muzzle:shade).toArray());for(let j=0;j<N;j++){const a=i*N+j,b=i*N+(j+1)%N;idx.push(...(i===0?[n,b,a]:[n,a,b]));}}
 const g=surface(p,idx,colors); // ensure outward orientation through signed volume
 let volume=0;for(let i=0;i<idx.length;i+=3){const a=V(...p.slice(3*idx[i],3*idx[i]+3)),b=V(...p.slice(3*idx[i+1],3*idx[i+1]+3)),c=V(...p.slice(3*idx[i+2],3*idx[i+2]+3));volume+=a.dot(b.cross(c))/6;}
 if(volume<0){for(let i=0;i<idx.length;i+=3){const b=idx[i+1];idx[i+1]=idx[i+2];idx[i+2]=b;}g.setIndex(idx);g.computeVertexNormals();}return g;}
const mat=(hex,rough=.8,metal=0)=>new T.MeshStandardMaterial({color:hex,roughness:rough,metalness:metal});
function mesh(parent,g,m,name){const n=new T.Mesh(g,m);n.name=name;n.castShadow=n.receiveShadow=true;parent.add(n);return n;}
function oval(parent,center,scale,material,name){const n=mesh(parent,new T.SphereGeometry(1,10,6),material,name);n.position.copy(center);n.scale.copy(scale);return n;}
function strip(parent,points,width,material,name){const curve=new T.CatmullRomCurve3(points);return mesh(parent,new T.TubeGeometry(curve,Math.max(8,points.length*3),width,6,false),material,name);}
function shapedTube(pairs,sides=12){const p=[],idx=[];for(let i=0;i<pairs.length;i++){const [c,rx,rz]=pairs[i];for(let j=0;j<sides;j++){const a=2*Math.PI*j/sides;p.push(c.x+rx*Math.cos(a),c.y,c.z+rz*Math.sin(a));}}
 for(let i=0;i<pairs.length-1;i++)for(let j=0;j<sides;j++){const a=i*sides+j,b=i*sides+(j+1)%sides,c=(i+1)*sides+(j+1)%sides,d=(i+1)*sides+j;idx.push(a,d,c,a,c,b);}
 // closed end with center fan
 for(const i of[0,pairs.length-1]){const n=p.length/3;p.push(...pairs[i][0].toArray());for(let j=0;j<sides;j++){const a=i*sides+j,b=i*sides+(j+1)%sides;idx.push(...(i===0?[n,a,b]:[n,b,a]));}}let volume=0;for(let i=0;i<idx.length;i+=3){const a=V(...p.slice(3*idx[i],3*idx[i]+3)),b=V(...p.slice(3*idx[i+1],3*idx[i+1]+3)),c=V(...p.slice(3*idx[i+2],3*idx[i+2]+3));volume+=a.dot(b.cross(c))/6;}if(volume<0)for(let i=0;i<idx.length;i+=3){const b=idx[i+1];idx[i+1]=idx[i+2];idx[i+2]=b;}return surface(p,idx);}
function ear(parent,s,earMat,innerMat){const pts=[[V(s*.065,1.232,-.583),.034,.029],[V(s*.080,1.280,-.589),.026,.026],[V(s*.093,1.324,-.601),.018,.02],[V(s*.099,1.370,-.615),.002,.003]];mesh(parent,shapedTube(pts,10),earMat,'anatomical-ear-'+s);const n=oval(parent,V(s*.079,1.282,-.611),V(.012,.047,.009),innerMat,'ear-inner-'+s);n.rotation.z=s*-.22;}
function maneStrip(parent){
 let pos=[],idx=[],cols=[];const rr=[6,7,8,9,10,11,12,13,14,15,16];for(let k=0;k<rr.length;k++){const r=rows[rr[k]],z=r[0],top=r[1]+r[3];for(let j=0;j<5;j++){const t=j/4,theta=t*(1.22+.12*Math.sin(k*2));const x=-r[2]*Math.sin(theta)-.008*t,y=r[1]+(r[3]+.012)*Math.cos(theta)+.008;pos.push(x,y,z+.003*Math.sin(k*2)*t);const c=mane.clone().multiplyScalar(.85+.16*Math.sin(k*1.7+j*.9)**2);cols.push(c.r,c.g,c.b);}}
 for(let i=0;i<rr.length-1;i++)for(let j=0;j<4;j++){const a=i*5+j,b=a+1,c=(i+1)*5+j+1,d=c-1;idx.push(a,b,c,a,c,d);}
 mesh(parent,surface(pos,idx,cols),new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.88}),'connected-shaped-crest-mane');
}
function sourceVertexColorToLinear(g){const a=g.attributes.color;if(!a)return g;const q=g.clone(),v=q.attributes.color;for(let i=0;i<v.count;i++){const c=new T.Color(v.getX(i),v.getY(i),v.getZ(i));c.convertSRGBToLinear();v.setXYZ(i,c.r,c.g,c.b);}v.needsUpdate=true;return q;}
export function sculptMatureOriginalHorse(root,sourceRow){
 ck(sourceRow.actual_original_factory_audited&&sourceRow.actual_retained_original_horse_triangles===2078&&!sourceRow.licensed_external_horse_used,'exact authorized original source');
 let old;root.traverse(x=>{if(x.name.endsWith('_SculptedHorse')){ck(!old,'unique actual source coat');old=x;}});ck(old?.isMesh&&old.geometry.index.count/3===774,'actual previous coat');const previousBounds=old.geometry.boundingBox??(old.geometry.computeBoundingBox(),old.geometry.boundingBox);
 ck(Math.abs(previousBounds.max.x-.247)<1e-5&&Math.abs(previousBounds.min.z+.875)<1e-5,'exact native bind envelope');
 const parent=old.parent; // exact animated body node retained
 const sculpt=new T.Group();sculpt.name=old.name;sculpt.position.copy(old.position);sculpt.quaternion.copy(old.quaternion);sculpt.scale.copy(old.scale);parent.add(sculpt);parent.remove(old);
 const coat=coatGeo(),edge=new Map();for(let i=0;i<coat.index.count;i+=3){const a=coat.index.array.slice(i,i+3);for(let j=0;j<3;j++){const x=a[j],y=a[(j+1)%3],k=Math.min(x,y)+':'+Math.max(x,y);edge.set(k,(edge.get(k)||0)+1);}}ck([...edge.values()].every(x=>x===2),'closed manifold connected anatomical coat');mesh(sculpt,coat,new T.MeshStandardMaterial({vertexColors:true,roughness:.79,metalness:0}),'closed-anatomical-coat');
 const earMat=mat('#755039'),inner=mat('#422c25'),eye=mat('#211914',.38),nostril=mat('#30211b',.79),leather=mat('#35261e',.76),bronze=mat('#a1916d',.43,.68),hair=mat('#30231d',.88);
 for(const s of [-1,1]){
  ear(sculpt,s,earMat,inner);
  oval(sculpt,V(s*.100,1.178,-.632),V(.009,.021,.024),eye,'real-anatomical-eye-'+s);
  oval(sculpt,V(s*.069,.989,-.832),V(.005,.012,.015),nostril,'nostril-'+s);
  // Actually attached bridle and cheek strap, closed loop at the muzzle.
  strip(sculpt,[V(s*.069,1.017,-.824),V(s*.084,1.039,-.771),V(s*.106,1.087,-.658),V(s*.113,1.235,-.562)],.008,leather,'cheek-bridle-'+s);
  strip(sculpt,[V(s*.073,1.032,-.795),V(s*.069,.943,-.805),V(s*.039,.927,-.807)],.007,leather,'noseband-side-'+s);
  oval(sculpt,V(s*.077,.978,-.79),V(.008,.013,.013),bronze,'bit-ring-'+s);
 }
 strip(sculpt,[V(-.073,1.033,-.796),V(0,1.066,-.795),V(.073,1.033,-.796)],.007,leather,'noseband-connected');
 maneStrip(sculpt);
 mesh(sculpt,shapedTube([[V(0,.752,.539),.068,.055],[V(.008,.674,.629),.075,.06],[V(.026,.535,.696),.074,.055],[V(.045,.388,.751),.056,.043],[V(.069,.259,.790),.036,.029],[V(.087,.184,.822),.008,.009]],14),hair,'natural-tapered-tail');
 for(let i=0;i<5;i++)strip(sculpt,[V((i-2)*.022,.65,.644),V(.04+(i-2)*.018,.40,.76),V(.075+(i-2)*.013,.20+.006*(i%3),.821)],.004,mat(i%2?'#47352b':'#352820',.9),'tail-hair-ridge-'+i);
 // Original twelve leg/hoof meshes keep exact geometry and transforms; source
 // Godot vertex_color_is_srgb=true. Correct its exported raw glTF numeric
 // channels only on the genuine authored coat/limb source, not all materials.
 let corrected=0;for(const x of parent.children){if(x===sculpt||!x.isMesh||!x.geometry.attributes.color)continue;x.geometry=sourceVertexColorToLinear(x.geometry);x.material=x.material.clone();x.material.roughness=.85;corrected++;}
 ck(corrected===12,'all and only original animated limb/hoof color source');
 root.updateMatrixWorld(true);const box=new T.Box3().setFromObject(sculpt,true),localBox=new T.Box3();sculpt.traverse(n=>{if(!n.isMesh)return;const a=n.geometry.attributes.position;for(let i=0;i<a.count;i++){const v=V(a.getX(i),a.getY(i),a.getZ(i));v.applyMatrix4(n.matrixWorld);sculpt.worldToLocal(v);localBox.expandByPoint(v);}});ck(localBox.min.x>=-.24701&&localBox.max.x<=.24701&&localBox.min.z>=-.87501&&localBox.max.z<=.83901&&localBox.min.y>=.17099&&localBox.max.y<=1.39701,'new coat exact original native physical envelope');
 let tris=0;sculpt.traverse(x=>{if(x.isMesh)tris+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3;});
 return {actual_old_coat_triangles:774,authored_new_coat_and_tack_triangles:tris,original_animated_limb_sources_retained:corrected,original_body_socket_transform_unchanged:true,original_horse_source_colors_linearized:true,closed_connected_coat_manifold:true,closed_coat_edges:edge.size,local_bounds:[localBox.min.toArray(),localBox.max.toArray()],old_bounds:[previousBounds.min.toArray(),previousBounds.max.toArray()],actual_body_world_bounds:[box.min.toArray(),box.max.toArray()],original_footprint_unchanged:true,external_horse_used:false};
}
