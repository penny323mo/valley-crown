import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
import * as T from 'three/webgpu';
import {positionWorld,texture,vec2,vec3,float,mix,sin} from 'three/tsl';
import {decodeStageArtPrototypes,sourceArtInstance} from './native-construction-source-art-contract.mjs';
import {buildProgressGeometry,validateProgressGeometry} from './compatibility-construction-progress-geometry.mjs';
const ck=(x,m)=>{if(!x)throw Error('HOLD actual native construction stage '+m)},HEX=/^[0-9a-f]{64}$/;
const SOURCE={soil:'res://art/civic/civic_earth.png',boards:'res://art/settlement/barracks_boards.jpg',ashlar:'res://art/settlement/barracks_ashlar.jpg'};
async function exact(base,row){ck(row&&typeof row.file==='string'&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&row.bytes<16000000&&HEX.test(row.sha256),'asset pin');const u=new URL(row.file,base);ck(u.origin===location.origin,'same-origin asset');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'actual native source image');const b=await r.arrayBuffer();ck(b.byteLength===row.bytes&&Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('')===row.sha256,'exact native source bytes');return b;}
export async function createNativeConstructionSourceArt({renderer,base,manifestPin,prototypePin,progressArt=false}){ck(typeof progressArt==="boolean","explicit progression opt-in");ck(renderer?.backend?.isWebGLBackend===true&&(isSpacingRendererHostAdmitted(window))&&progressArt===true,'explicit actual loopback WebGL2 work progression scope');const manifest=JSON.parse(new TextDecoder().decode(await exact(base,manifestPin)));ck(manifest.schema==='vc-native-construction-stage-textures/1'&&manifest.actual_native_texture_audit===true&&manifest.public===false&&HEX.test(manifest.actual_native_receipt_sha256)&&Object.keys(manifest.textures??{}).sort().join(',')==='ashlar,boards,soil','actual native stage texture manifest');const images=new Map(),maps=new Map(),mats=new Map(),families=['soil','boards','ashlar'];
 // All independent source bytes, exact pins and image dimensions validated
 // concurrently. No deferred stage rendering: every map and prototype still
 // ready and validated before returning the all-phase construction factory.
 for(const family of families){const q=manifest.textures[family];ck(q.source_path===SOURCE[family]&&HEX.test(q.decoded_rgba_sha256)&&Number.isSafeInteger(q.width)&&Number.isSafeInteger(q.height)&&q.width>0&&q.height>0,'actual source texture identity');}
 const results=await Promise.allSettled([exact(base,prototypePin),...families.map(async family=>{const q=manifest.textures[family];const image=await createImageBitmap(new Blob([await exact(base,q)],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(image.width!==q.width||image.height!==q.height){image.close();ck(false,'actual dimensions');}return image;})]);
 const rejected=results.find(q=>q.status==='rejected');if(rejected){for(const r of results.slice(1))if(r.status==='fulfilled')r.value.close();throw rejected.reason;}
 const prototypeBytes=results[0].value;
 for(let j=0;j<families.length;j++){const family=families[j],image=results[j+1].value;images.set(family,image);const t=new T.Texture(image);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=family==='soil'?4:1;t.needsUpdate=true;maps.set(family,t);}
 const hash=p=>sin(p.dot(vec2(89.15,44.73))).mul(47915.9).fract();
 const broad=p=>{const i=p.floor(),f=p.fract(),w=f.mul(f).mul(float(3).sub(f.mul(2)));return mix(mix(hash(i),hash(i.add(vec2(1,0))),w.x),mix(hash(i.add(vec2(0,1))),hash(i.add(vec2(1,1))),w.x),w.y);};
 function material(r){const key=r.family+':'+JSON.stringify(r);if(mats.has(key))return mats.get(key);let m;if(r.family==='soil'){m=new T.MeshStandardMaterial({name:'VC source earth construction compatibility',side:T.DoubleSide,roughness:.97,metalness:0,color:0xc6b49a,map:maps.get('soil')});}
 else{const color=new T.Color().setRGB(...r.srgb.slice(0,3),T.SRGBColorSpace);m=new T.MeshStandardMaterial({name:'VC actual source stage '+r.family,side:T.FrontSide,color,roughness:r.roughness,metalness:0,map:maps.get(r.family)});}
 mats.set(key,m);return m;}

 const prototypes=decodeStageArtPrototypes(new Uint8Array(prototypeBytes)),geometryCache=new Map(),progressCache=new Map();
 for(const [kind,p] of prototypes){const layers=[];for(const l of p.layers){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(l.pos,3));g.setAttribute('normal',new T.BufferAttribute(l.norm,3));g.setAttribute('tangent',new T.BufferAttribute(l.tan,4));g.setAttribute('uv',new T.BufferAttribute(l.uv,2));g.setIndex(new T.BufferAttribute(l.indices,1));g.computeBoundingBox();g.computeBoundingSphere();ck(g.getIndex().count===l.triangles*3,'actual source geometry cache');layers.push({name:l.name,geometry:g,material:material(l.material),triangles:l.triangles});}geometryCache.set(kind,layers);}

 if(progressArt)for(const [kind,p]of prototypes){for(let phase=0;phase<4;phase++){
  const src=buildProgressGeometry(kind,phase),batches=[];
  for(const l of src){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(l.pos,3));g.setAttribute('normal',new T.BufferAttribute(l.norm,3));g.setAttribute('uv',new T.BufferAttribute(l.uv,2));g.setIndex(new T.BufferAttribute(l.indices,1));g.computeBoundingBox();g.computeBoundingSphere();ck(g.getIndex().count===l.triangles*3,'new authored source-art geometry exact');const source=p.layers.find(x=>x.material.family===l.family);ck(source,'actual material role');batches.push({geometry:g,material:material(source.material),family:l.family,triangles:l.triangles});}
  progressCache.set(kind+':'+phase,{src,batches});
 }}
 function create(s,a){const proof=sourceArtInstance(s,a,prototypes),layers=geometryCache.get(a.kind);ck(layers?.length===3,'actual source kind cache');
  const phase=a.construction_art_pose?.construction_progress?.phase;
  if(!progressArt)ck(phase===undefined,'unadmitted native progress profile');
  const extra=progressArt?progressCache.get(a.kind+':'+phase):null;
  if(progressArt)ck(!!extra,'missing actual native progress phase cache');
  const progressProof=extra?validateProgressGeometry(s,a,proof,extra.src):null;
  const node=new T.Group();node.name='VC actual native current construction source art '+a.id;
  for(const l of layers){const mesh=new T.Mesh(l.geometry,l.material);mesh.name=l.name;mesh.position.fromArray(proof.origin);mesh.castShadow=false;mesh.receiveShadow=true;node.add(mesh);}
  const count=node.children.reduce((sum,m)=>sum+m.geometry.getIndex().count/3,0);ck(count===proof.prototype.source_triangles,'actual source instance triangle inventory');
  if(extra)for(const l of extra.batches){const mesh=new T.Mesh(l.geometry,l.material);mesh.name='VC original authored progress '+l.family;mesh.position.fromArray(proof.origin);mesh.castShadow=true;mesh.receiveShadow=true;node.add(mesh);}
  const total=node.children.reduce((sum,m)=>sum+m.geometry.getIndex().count/3,0);ck(total===count+(progressProof?.actual_new_authored_triangles??0),'new authored stage total triangles');
  let disposed=false;return {node,proof,evidence:{...proof.evidence,actual_three_instantiated_source_triangles:count,actual_three_mesh_count:node.children.length,actual_source_geometry_shared_per_kind:true,actual_material_source_manifest_sha256:manifestPin.sha256,actual_geometry_source_manifest_sha256:prototypePin.sha256,...(progressProof?{actual_progress_art_v3:progressProof,actual_total_stage_triangles:total,actual_progress_new_geometry_shared_per_kind_phase:true,actual_progress_cast_shadow:extra.batches.length>0,actual_not_final_complete_art:true,actual_three_backend:'webgl2',full_shader_equivalence:false}:{})},dispose(){if(disposed)return;disposed=true;node.removeFromParent();}};
 }
 function canReuse(s,a,r){const proof=sourceArtInstance(s,a,prototypes,r.proof);const phase=a.construction_art_pose?.construction_progress?.phase;if(!progressArt)ck(phase===undefined,"unadmitted native progress profile");return r.proof.instanceKey===proof.instanceKey&&(!progressArt||r.evidence.actual_progress_art_v3?.phase===phase);}
 return {create,canReuse,dispose(){for(const layers of geometryCache.values())for(const l of layers)l.geometry.dispose();for(const x of progressCache.values())for(const l of x.batches)l.geometry.dispose();for(const m of mats.values())m.dispose();for(const t of maps.values())t.dispose();for(const i of images.values())i.close();}};
}
