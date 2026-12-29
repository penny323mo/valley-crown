"""R21 exact-source medieval field kit. Military leather/wool material grade
and source-bound pigment, civilian pannier bands. No actor or native animation
rewrites, no additional draws; only exact admitted template meshes."""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R21 role source mismatch: '+a[:120])
    return s.replace(a,b,1)
def transform_scene(s):
    s=once(s,'import {dressR20NativeWorkwear,disposeR20NativeWorkwear} from "./compatibility-native-worker-workwear-r20.mjs";','import {dressR20NativeWorkwear,disposeR20NativeWorkwear} from "./compatibility-native-worker-workwear-r20.mjs";\nimport {dressR21FieldKit,disposeR21FieldKit} from "./compatibility-native-field-kit-r21.mjs";')
    s=once(s,'const r20Workwear=dressR20NativeWorkwear(model,role,sha);','const r20Workwear=dressR20NativeWorkwear(model,role,sha);\n const r21FieldKit=dressR21FieldKit(model,role,sha);')
    s=once(s,'actualR20Workwear:r20Workwear,added_draws:','actualR20Workwear:r20Workwear,actualR21FieldKit:r21FieldKit,added_draws:')
    s=once(s,'disposeR20NativeWorkwear();renderer.dispose();','disposeR20NativeWorkwear();disposeR21FieldKit();renderer.dispose();')
    return s
SOURCE=r"""import * as T from 'three/webgpu';
const pins=Object.freeze({
 'actor:worker:0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7',
 'actor:worker:1':'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66',
 'actor:spear:0':'10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293',
 'actor:spear:1':'738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1',
 'actor:bow:0':'4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075',
 'actor:bow:1':'886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f'
});
const resources=new Set(),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
function smooth(a,b,x){x=clamp((x-a)/(b-a));return x*x*(3-2*x);}
function mix(a,b,t){return a+(b-a)*clamp(t);}
const region=(u,v)=>u<.5&&u>=0&&v>=.5&&v<=1;
const expected={spear:[4102,14943,2165,2529],bow:[6170,16128,4095,3554]};
// Source admitted lower-left chart only. The other three quadrants are
// faces, exposed skin, hair, eyes or weapon surfaces and are byte-exact.
// Broad skin-space treatment replaces flat uniform brown with leather
// greave weathering and shadowed underarm seams while all joints/clips remain.
export function restPigment(role,team,x,y,z){
 const ax=Math.abs(x),fold=.5+.5*Math.sin(22*y+17*z+9*x);
 const dust=1-smooth(.075,.45,y);
 const upper=smooth(.96,1.12,y)*(1-smooth(1.34,1.52,y))*(1-smooth(.22,.42,ax));
 const mid=smooth(.52,.69,y)*(1-smooth(.90,1.03,y))*(1-smooth(.21,.47,ax));
 const seam=smooth(.15,.26,ax)*(1-smooth(.27,.39,ax))*smooth(.77,1.16,y);
 // The original material remains the authority for textile and armor color.
 // Restrained linear multipliers provide actual geometric form contrast.
 const shadow=clamp(.98-.13*upper-.08*seam+.024*fold,.72,1);
 const ground=[.85,.78,.67],cold=[.96,.99,1],warm=[1,.91,.84];
 const tunic=team===0?cold:warm;
 return [0,1,2].map(i=>clamp(mix(shadow,mix(shadow*tunic[i],shadow*ground[i],dust*.64),.8)*mix(1,role==='bow'?.89:.94,mid),.60,1));
}
export function gradeMilitaryGeometry(source,role,team){
 const e=expected[role],p=source.getAttribute('position'),idx=source.index,uv=source.getAttribute('uv'),col=source.getAttribute('color'),j=source.getAttribute('skinIndex'),w=source.getAttribute('skinWeight'),n=source.getAttribute('normal');
 if(!e||![0,1].includes(team)||p?.count!==e[0]||idx?.count!==e[1]||uv?.count!==e[0]||col?.count!==e[0]||col.itemSize!==4||col.normalized||j?.count!==e[0]||w?.count!==e[0]||n?.count!==e[0])throw Error('HOLD R21 exact military chart');
 const g=source.clone(),c=g.getAttribute('color'),mask=new Uint8Array(p.count);let vertices=0,faces=0,changed=0;
 for(let i=0;i<p.count;i++){
  if(!region(uv.getX(i),uv.getY(i)))continue;
  mask[i]=1;vertices++;const v=restPigment(role,team,p.getX(i),p.getY(i),p.getZ(i));
  const a=[col.getX(i),col.getY(i),col.getZ(i),col.getW(i)],b=a.slice();
  for(let k=0;k<3;k++)b[k]*=v[k];
  if(b.some((x,k)=>Math.abs(x-a[k])>1e-6))changed++;
  c.setXYZW(i,...b);
 }
 for(let i=0;i<idx.count;i+=3){const a=mask[idx.getX(i)],b=mask[idx.getX(i+1)],c=mask[idx.getX(i+2)];if(a!==b||a!==c)throw Error('HOLD R21 mixed body chart triangle');faces+=a;}
 if(vertices!==e[2]||faces!==e[3]||changed<vertices*.9)throw Error('HOLD R21 source chart count');
 c.needsUpdate=true;return {geometry:g,vertices,faces,changed};
}
// Only admitted equipment pixels. Color grade differentiates hard polished
// leather from soft dyed wool in the original existing atlas; no fake metal,
// skin or weapon paint. Generate physically meaningful packed roughness
// channel while keeping source alpha and the actual relief normal object.
export function coatPixel(role,team,u,v,r,g,b){
 if(!region(u,v))return null;
 const l=.2126*r+.7152*g+.0722*b;
 const warm=smooth(5,24,r-b)*smooth(1,15,r-g)*smooth(15,48,l)*(1-smooth(156,218,l));
 const cool=smooth(5,22,g-r)*smooth(2,18,g-b)*smooth(18,54,l);
 const grain=.5+.5*Math.sin(148*u+4*Math.sin(93*v))*Math.cos(159*v+7*Math.sin(71*u));
 const wax=.63+.19*(1-grain)+.13*(1-smooth(25,137,l));
 // Preserve luma differences, lighter warm leather broad highlights in
 // body atlas rather than overpainting buckles, white or black edges.
 const source=[r,g,b],pigment=team===0?[110,157,167]:[182,112,84];
 const woolScale=.53+l/255*1.11;
 const rgb=source.map((x,i)=>{
  const brown=(x*(1+.23*warm)+[11,8,5][i]*warm)*(1+.030*(grain-.5)*warm);
  const wool=mix(brown,pigment[i]*woolScale,cool*.64);
  return Math.round(clamp(wool,0,255));
 });
 return {rgb,rough:clamp(mix(.90,wax,warm*.90)+.035*cool,.60,.97),warm,cool};
}
function canvasGrade(map,role,team){
 if(!map?.isTexture||map.flipY!==false||map.image?.width!==1024||map.image?.height!==1024)throw Error('HOLD R21 atlas dimension');
 const canvas=document.createElement('canvas');canvas.width=canvas.height=1024;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});if(!ctx)throw Error('HOLD R21 2D atlas');
 ctx.drawImage(map.image,0,0,1024,1024);
 const img=ctx.getImageData(0,0,1024,1024),data=img.data;
 // Half-resolution roughness atlas: one texture per admitted role/team
 // template, shared by native spawned actors. Neutral outside body quadrant.
 const size=512,packed=new Uint8Array(size*size*4);let albedoPixels=0,roughPixels=0;
 for(let yy=0;yy<1024;yy++)for(let xx=0;xx<1024;xx++){
  if(xx>=512||yy<512)continue;
  const i=(yy*1024+xx)*4,q=coatPixel(role,team,(xx+.5)/1024,(yy+.5)/1024,data[i],data[i+1],data[i+2]);
  if(!q)continue;
  if(q.rgb.some((c,k)=>c!==data[i+k]))albedoPixels++;
  if(!(xx%2||yy%2)){
   const pi=((yy/2)*size+xx/2)*4;packed[pi+1]=Math.round(q.rough*255);roughPixels++;
  }
  for(let k=0;k<3;k++)data[i+k]=q.rgb[k];
 }
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){const i=(y*size+x)*4;packed[i]=255;if(x>=size/2||y<size/2)packed[i+1]=219;packed[i+2]=0;packed[i+3]=255;}
 ctx.putImageData(img,0,0);
 const albedo=map.clone();albedo.source=new (T.TextureSource??T.Source)(canvas);albedo.needsUpdate=true;
 const rough=new T.DataTexture(packed,size,size,T.RGBAFormat,T.UnsignedByteType);
 // GLTF map flipY false and data rows match original canonically.
 rough.flipY=false;rough.colorSpace=T.NoColorSpace;rough.generateMipmaps=true;rough.minFilter=T.LinearMipmapLinearFilter;rough.magFilter=T.LinearFilter;rough.anisotropy=4;rough.needsUpdate=true;
 return {albedo,rough,albedoPixels,roughPixels};
}
function military(model,role,team,sha){
 const candidates=[];model.traverse(o=>{if(o.isSkinnedMesh&&!Array.isArray(o.material)&&o.material?.name==='field_textured'&&o.geometry.getAttribute('position')?.count===expected[role][0])candidates.push(o);});
 const o=candidates[0],mat=o?.material;
 if(!model.getObjectByName('ReusableRole_'+role+'_'+team)||candidates.length!==1||!o.skeleton?.bones?.length||!mat.isMeshStandardMaterial||!mat.map?.isTexture||!mat.normalMap?.isTexture||!mat.vertexColors)
  return {status:'HOLD_R21_MILITARY_RIG_PBR',added_draws:0};
 let row,atlas;
 try{row=gradeMilitaryGeometry(o.geometry,role,team);atlas=canvasGrade(mat.map,role,team);}catch(e){row?.geometry.dispose();return {status:'HOLD_R21_MILITARY_CHART',reason:String(e.message),added_draws:0};}
 const m=mat.clone();m.map=atlas.albedo;m.roughnessMap=atlas.rough;m.roughness=1;m.metalness=0;m.needsUpdate=true;
 o.geometry=row.geometry;o.material=m;for(const q of [row.geometry,m,atlas.albedo,atlas.rough])resources.add(q);
 return {status:'ACTUAL_R21_NATIVE_MILITARY_FIELD_KIT',role,team,source_sha256:sha,
  garment_vertices:row.vertices,garment_triangles:row.faces,changed_garment_vertices:row.changed,
  untouched_non_garment_vertices:expected[role][0]-row.vertices,changed_body_albedo_pixels:atlas.albedoPixels,body_roughness_pixels:atlas.roughPixels,
  original_native_geometry_position_indices_uv_skin_weights_unchanged:true,
  native_normal_map_preserved:mat.normalMap===m.normalMap,original_face_skin_weapon_chart_and_alpha_unchanged:true,
  role_description:role==='spear'?'waxed chest leather, worn greaves and deeper seam shadows':'soft dyed wool, waxed harness and dusty boot leather',
  source_native_skeleton_clips_unchanged:true,added_draws:0,simulation_mutated:false};
}
// Actual R17 replacement pannier is already source-pin verified, woven/rigid
// and bound to worker Chest. Color subtle dyed reed bands around the whole
// wicker body and make the lid/hoops sun-faded; retain straps & brass UVs.
export function gradePannierGeometry(src,team){
 const p=src.getAttribute('position'),uv=src.getAttribute('uv'),c=src.getAttribute('color'),idx=src.index;
 if(![0,1].includes(team)||!p||!uv||!c||c.itemSize!==3||!idx||p.count!==uv.count||p.count!==c.count)throw Error('HOLD R21 pannier geometry');
 const g=src.clone(),color=g.getAttribute('color'),palette=team===0?[.43,.68,.68]:[.78,.47,.35];let changed=0,excluded=0;
 for(let i=0;i<p.count;i++){
  const v=uv.getY(i),y=p.getY(i),x=p.getX(i);
  if(v>=.65){excluded++;continue;} // actual original straps and brass
  const band=smooth(-.13,-.113,y)*(1-smooth(-.066,-.048,y));
  const rim=smooth(.136,.163,y)*.13;
  const shade=clamp(.91+.07*Math.sin(y*17+x*7)+rim,.81,1);
  const q=[c.getX(i),c.getY(i),c.getZ(i)].map((a,k)=>a*shade*mix(1,palette[k],band*.79));
  if(q.some((a,k)=>Math.abs(a-[c.getX(i),c.getY(i),c.getZ(i)][k])>1e-6))changed++;
  color.setXYZ(i,...q);
 }
 if(changed<1||excluded<1)throw Error('HOLD R21 exact pannier regions');
 color.needsUpdate=true;return {geometry:g,changed,excluded};
}
function pannier(model,team,sha){
 const o=model.getObjectByName('RoundedWovenWorkPack');
 if(!model.getObjectByName('ReusableRole_worker_'+team)||!o?.isMesh||o.isSkinnedMesh||!o.parent?.isBone||o.parent.name!=='Chest'||o.material?.name!=='VC_R17_WOVEN_NATIVE_PACK'||!o.material?.map?.isTexture||!o.material?.normalMap?.isTexture)
  return {status:'HOLD_R21_PINNED_R17_PANNIER',added_draws:0};
 let r;try{r=gradePannierGeometry(o.geometry,team);}catch(e){return {status:'HOLD_R21_PANNIER_GEOMETRY',reason:String(e.message),added_draws:0};}
 o.geometry=r.geometry;resources.add(r.geometry);
 return {status:'ACTUAL_R21_NATIVE_WORKER_PANNIER_BANDING',team,source_sha256:sha,changed_wicker_vertices:r.changed,untouched_strap_brass_vertices:r.excluded,source_mesh_position_uv_indices_unchanged:true,native_chest_pbr_and_clips_unchanged:true,added_draws:0,simulation_mutated:false};
}
export function dressR21FieldKit(model,key,sha){
 const matched=/^actor:(worker|spear|bow):([01])$/.exec(key);
 if(!matched)return null;
 if(pins[key]!==sha)return {status:'HOLD_R21_FIELD_KIT_SHA',added_draws:0};
 const role=matched[1],team=Number(matched[2]);
 return role==='worker'?pannier(model,team,sha):military(model,role,team,sha);
}
export function disposeR21FieldKit(){for(const r of resources)r.dispose();resources.clear();}
"""
def overlay(_p):
    return {"runtime/compatibility-native-field-kit-r21.mjs":SOURCE.encode()}
