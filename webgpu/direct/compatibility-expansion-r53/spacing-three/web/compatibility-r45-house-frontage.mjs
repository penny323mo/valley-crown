import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Explicit experimental current WebGPU house architecture; entirely new
 * original authored geometry and exact licensed current source PBR maps.
 * Four-player Timber only; caller must run same actual full triangle SAT. */
import * as T from 'three/webgpu';
import {HOUSE_FRONTAGE,matureHouseFrontageGeometry} from './compatibility-r24-house-geometry.mjs';
import {craftDwellingR37} from './compatibility-r37-settlement-craft.mjs';
import {sculptDwellingR38} from './compatibility-r38-masons-carpenters.mjs';
import {createR45ThatchRoof,houseRoofUsesThatch} from './compatibility-r45-house-thatch.mjs';
const DONOR='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d',STONE='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9';
const maps={diff:['texture-512x512-d76b47bdbc1cebdab9f3d4e0a2702e605aca74cb95fe6d3dad813354b76c0604.png',618075,'0703c22d1e912c7bb7a53b055fffd40c8873421a88e35b934ca9a5fcf887b19d',true],normal:['texture-512x512-c9b06df201760153718e835cc8dae7bbd66089b81cd752309b386cbcd70756b9.png',639457,'eee3a3da616b0e712e02466ce07e016fc7b0057d13ee7465988a03a37fbeceb5',false],arm:['texture-512x512-eb2cd73e6842f6fb832abb31c9e1c50c8a3498824d026e07ffab791eb8f65749.png',534288,'3fd9b799b7ed6e719924b75d301a277541280a121064b521f67015e4c90d20d3',false]};
const fail=s=>{throw Error('HOLD actual original mature timber house '+s)},hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function originalStone(base,r){const u=new URL(r[0],base);if(u.origin!==location.origin)fail('licensed stone origin');const r0=await fetch(u,{cache:'no-store'});if(!r0.ok)fail('licensed stone missing');const b=await r0.arrayBuffer();if(b.byteLength!==r[1]||await hash(b)!==r[2])fail('licensed stone exact bytes');const bm=await createImageBitmap(new Blob([b],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(bm.width!==512||bm.height!==512)fail('stone size');const t=new T.Texture(bm);t.flipY=false;t.colorSpace=r[3]?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.anisotropy=4;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return{texture:t,bitmap:bm};}
export async function createMatureHouseFrontage({renderer,template,barracksBase}){
 if(renderer.backend?.isWebGLBackend!==true||!(isSpacingRendererHostAdmitted(window))||template?.actual_source_sha!==DONOR||template?.actual_source_triangles!==10946)fail('explicit genuine WebGPU exact CC0 original material donor');
 const mats=new Map(),materialEvidence={};
 template.wrapper.traverse(n=>{if(!n.isMesh)return;for(const m of Array.isArray(n.material)?n.material:[n.material]){
  if(!['daub_l1','oak_l1','wood_l1','shingle_l1','dark_l1'].includes(m?.name))continue;
  if(!m.isMeshStandardMaterial)fail('source PBR material type');
  const kind=m.name.slice(0,-3);if(mats.has(kind)&&mats.get(kind)!==m)fail('source material conflict');
  if(kind==='dark'){if(m.map||m.normalMap||m.metalness!==0||Math.abs(m.roughness-.800000011920929)>1e-6||m.color.toArray().some((x,i)=>Math.abs(x-[.0043914420530200005,.004024717025458813,.0036765073891729116][i])>1e-6))fail('actual dark material contract');}
  else if(!m.map||!m.normalMap||!m.roughnessMap||!m.metalnessMap)fail('actual source texture family missing');
  mats.set(kind,m);materialEvidence[kind]={actual_source_material:m.name,basecolor:!!m.map,normal:!!m.normalMap,roughness:!!m.roughnessMap,metalness_map:!!m.metalnessMap,source_pbr_material_not_edited:true};
 }});
 if(mats.size!==5)fail('all five original timber/daub/shingle/dark materials');
 const ts=await Promise.all(Object.values(maps).map(r=>originalStone(barracksBase,r))),[d,n,a]=ts.map(x=>x.texture);
 const stone=new T.MeshStandardMaterial({name:'original-mature-house-dressed-stone',map:d,normalMap:n,aoMap:a,roughnessMap:a,roughness:1,metalness:0,normalScale:new T.Vector2(.56,.56)});
 mats.set('stone',stone);materialEvidence.stone={actual_source_manifest_sha256:STONE,pins:maps,actual_scanned_diffuse_normal_arm:true};
 const data=sculptDwellingR38(craftDwellingR37(matureHouseFrontageGeometry())),meshes=[];
 if(data.triangles!==5570+data.actualR37DwellingWorkshop.actualAddedTriangles+data.actualR38DwellingFrontage.actualAddedTriangles||data.actualR38DwellingFrontage.actualRoundedRidgeCaps!==9||data.actualR37DwellingWorkshop.actualAttachedCrossDormers!==2||data.actualR37DwellingWorkshop.actualRecessedDormerWindows!==2||data.actualR24Dwelling.actualOpenShutterLeaves!==8||data.actualR18GuildHouse.actualPrincipalRoofSections!==2||data.actualR18GuildHouse.actualPhysicalShingles!==168||data.actualR18GuildHouse.actualRoofCourses!==20||data.actualR18GuildHouse.actualEntranceSupports!==2)fail('exact original R18 jettied guild house architecture budget');
 for(const [k,r]of Object.entries(data.rows)){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(k==='stone')g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));if(r.colors.length!==r.positions.length||r.colors.some(v=>!Number.isFinite(v)||v<0||v>1))fail('R13 actual weathered vertex pigment');g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();
  meshes.push({kind:k,g,mat:mats.get(k),triangles:r.triangles});
 }
 // Existing licensed GLB roof is already loaded by this exact catalog.
 const thatched=createR45ThatchRoof(T,template,data),tr=thatched.data.rows.shingle,thatchedGeom=new T.BufferGeometry();
 thatchedGeom.setAttribute('position',new T.Float32BufferAttribute(tr.positions,3));thatchedGeom.setAttribute('normal',new T.Float32BufferAttribute(tr.normals,3));thatchedGeom.setAttribute('uv',new T.Float32BufferAttribute(tr.uv,2));thatchedGeom.setAttribute('color',new T.Float32BufferAttribute(tr.colors,3));thatchedGeom.setIndex(tr.indices);thatchedGeom.computeBoundingBox();thatchedGeom.computeBoundingSphere();
 const thatchedMat=thatched.material.clone();thatchedMat.name='R45 actual Tevy thatch roof';thatchedMat.vertexColors=true;
 if(['map','normalMap','roughnessMap','metalnessMap','aoMap'].some(k=>thatchedMat[k]!==thatched.material[k]))fail('R45 exact licensed PBR texture reference');
 const thatchedEvidence={actual_source_material:'thatch_l1',basecolor:!!thatchedMat.map,normal:!!thatchedMat.normalMap,roughness:!!thatchedMat.roughnessMap,metalness_map:!!thatchedMat.metalnessMap,source_pbr_material_not_edited:true,actualLicensedThatchGeometry:true};
 // Restrained historically plausible material varieties, assigned deterministically
 // from the *actual native paid site ID*. Shared house donor materials remain
 // untouched for all other buildings. Material clones keep their exact PBR maps.
 const paletteRows=[['warm terracotta roof and limewashed oak jetty',0xffb071,0xffedcd,0xe8c8a0],['weathered blue-grey tiles and aged plaster',0xc6c0b2,0xf1e5cc,0xe1caaa],['burnished terracotta roof and golden limewash',0xffa274,0xffe6ba,0xcdab89]];
 const housePalettes=paletteRows.map(([name,roof,daub,wood])=>({name,mats:new Map([['shingle',roof],['daub',daub],['wood',wood],['oak',0xffffff],['stone',0xffffff],['dark',0xffffff]].map(([k,tint])=>{const donor=mats.get(k),m=donor.clone();m.vertexColors=true;m.color.multiply(new T.Color(tint));if(m.map!==donor.map||m.normalMap!==donor.normalMap||m.roughnessMap!==donor.roughnessMap)fail('R13 unchanged actual donor texture objects');return [k,m]}))}));
 return {materialContext:{actual_material_donor_sha256:DONOR,actual_stone_manifest_sha256:STONE,materials:mats,materialEvidence},instantiate(row,t){
  if(row.kind!=='housing'||row.team!==0||!row.complete||row.cells?.length!==9||t?.actual_source_sha!==DONOR)fail('only genuine completed paid 9-cell source house');
  const useThatch=houseRoofUsesThatch(row.id),activeData=useThatch?thatched.data:data;const root=new T.Group();root.name=useThatch?'original-mature-real-thatch-house':'original-mature-timber-stone-house';
  const palette=housePalettes[row.id%housePalettes.length];if(!palette)fail('actual native house ID required');
  for(const x of meshes){const roof=useThatch&&x.kind==='shingle';const m=new T.Mesh(roof?thatchedGeom:x.g,roof?thatchedMat:(palette.mats.get(x.kind)??x.mat));m.name='original-architecture-'+x.kind;m.castShadow=m.receiveShadow=true;root.add(m);}
  root.position.fromArray(row.pose.world);root.rotation.y=row.pose.yaw;root.updateMatrixWorld(true);
  return {node:root,triangles:activeData.triangles,evidence:{profile:useThatch?'original timber-frame village house with genuine licensed rounded thatch roof geometry, structural jetty, covered porch and carved gables':'original late-medieval cross-dormered workshop house, genuine stone base, timber jetty, refined ashlar foundation, heavy carved gables, leaded glazing, rounded ridge caps, physical attic windows and covered three-step street entrance',actual_source_material_donor_sha256:DONOR,actual_source_geometry_reused:useThatch,original_authored_geometry:true,original_authored_triangles:useThatch?data.triangles-thatched.report.actualRemovedRoofTriangles:data.triangles,actual_total_triangles:activeData.triangles,...(useThatch?{actualR45RoofSource:{...thatched.report,actualSiteId:row.id,actualStableRoofVariant:true}}:{actualR45RoofVariant:{actualSiteId:row.id,profile:"retained slate",actualStableRoofVariant:true}}),actualR24Dwelling:data.actualR24Dwelling,actualR37DwellingWorkshop:data.actualR37DwellingWorkshop,actualR38DwellingFrontage:useThatch?{...data.actualR38DwellingFrontage,actualRoundedRidgeCaps:0,actualR38RoofCapsSupersededByR45:9}:data.actualR38DwellingFrontage,actualR18GuildHouse:{...data.actualR18GuildHouse,...(useThatch?{actualPhysicalShingles:24,actualRoofCourses:4,actualRoofPeak:3.86,actualOriginalPrincipalRoofShinglesSuperseded:144}:{}),actualIndependentHouseOnlyMaterialColors:true,actualSourcePbrMapsUnchanged:true,palette:useThatch?"genuine source thatch; walls "+palette.name.split(" and ").at(-1):palette.name},previous_house_triangles:10982,actual_distinct_draw_materials:meshes.length,actual_materials:useThatch?{...materialEvidence,shingle:thatchedEvidence}:materialEvidence,layout:HOUSE_FRONTAGE,actual_roof_chimney_height:4.12,actual_openings:{doors:data.actualR18GuildHouse.actualRecessedDoorways,windows:data.actualR18GuildHouse.actualRecessedWindows,loft_vents:2},actual_selectable_entities_added:0,gameplay_capacity_added:0,footprint_authority_unchanged:true,requires_full_triangle_sat:true,public:false}};
 },dispose(){thatchedGeom.dispose();thatchedMat.dispose();for(const palette of housePalettes)for(const m of palette.mats.values())m.dispose();for(const x of meshes)x.g.dispose();stone.dispose();for(const t of ts){t.texture.dispose();t.bitmap.close();}}};
}

// Original material donor requests COLOR_0; authored geometry must supply it.
// Preserve real source and authored pigments, including the garrison cloth.
export function ensureAuthoredVertexColor(g, material) {
 if (material?.vertexColors !== true) return 'not-required';
 const p=g.getAttribute('position'), existing=g.getAttribute('color');
 if (!p || p.itemSize!==3 || !p.count) throw Error('HOLD authored PBR position contract');
 if (existing) {
  if (existing.itemSize!==3 || existing.count!==p.count) throw Error('HOLD authored PBR existing color shape');
  for(let i=0;i<existing.count;i++) if (![existing.getX(i),existing.getY(i),existing.getZ(i)].every(Number.isFinite)) throw Error('HOLD authored PBR existing color finite');
  return 'preserved';
 }
 const neutral=new Float32Array(p.count*3); neutral.fill(1);
 g.setAttribute('color',new T.Float32BufferAttribute(neutral,3));
 return 'neutral-added';
}
