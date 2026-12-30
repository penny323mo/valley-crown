from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
PINS={
'compatibility-r38-house-frontage.mjs':'575beb55528cd5e89269406cf82a6a0aeaa5c2622bf110c4f716c782600a683f',
'compatibility-r40-settlement-town-pilot.mjs':'273aa15775b2122076b87d9b110e6f4beeacf57877cb5ef8406ad83fe2200324',
'compatibility-r24-house-geometry.mjs':'36cef47e2c84a047987079065ac48a00cae626afd8c808bb1f30ae027ebd7ef5',
'compatibility-r37-settlement-craft.mjs':'ec439cbb3895d278347ef9430f0ca0e67b118edaf3599550325a0bff1c9c92f8',
'compatibility-r38-masons-carpenters.mjs':'7ec02d770f72a61f79cec0f11b92081e71d0602d2bff6ab797c5d18224de85e4',
'tevy-catalog-loader.mjs':'26c56ed49c6c797eca9d87ff75341a28645800a08bfcd6a71014fdd032e538a4'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError('R45 exact source occurrence '+a[:130]+f' ({s.count(a)})')
 return s.replace(a,b,1)
def transform_scene(s):
 return one(s,'"./compatibility-r40-settlement-town-pilot.mjs"','"./compatibility-r45-settlement-town-pilot.mjs"')
def overlay(src):
 rt=src/'runtime'
 for n,h in PINS.items():
  if hashlib.sha256((rt/n).read_bytes()).hexdigest()!=h:raise ValueError('R45 inherited exact source '+n)
 glb=src/'assets/tevy/timber-frame-house-lod1.glb'
 if hashlib.sha256(glb.read_bytes()).hexdigest()!='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d':raise ValueError('R45 pinned donor GLB')
 h=(rt/'compatibility-r38-house-frontage.mjs').read_text()
 h=one(h,"import {sculptDwellingR38} from './compatibility-r38-masons-carpenters.mjs';","import {sculptDwellingR38} from './compatibility-r38-masons-carpenters.mjs';\nimport {createR45ThatchRoof,houseRoofUsesThatch} from './compatibility-r45-house-thatch.mjs';")
 anchor=' // Restrained historically plausible material varieties, assigned deterministically'
 h=one(h,anchor,""" // Existing licensed GLB roof is already loaded by this exact catalog.
 const thatched=createR45ThatchRoof(T,template,data),tr=thatched.data.rows.shingle,thatchedGeom=new T.BufferGeometry();
 thatchedGeom.setAttribute('position',new T.Float32BufferAttribute(tr.positions,3));thatchedGeom.setAttribute('normal',new T.Float32BufferAttribute(tr.normals,3));thatchedGeom.setAttribute('uv',new T.Float32BufferAttribute(tr.uv,2));thatchedGeom.setAttribute('color',new T.Float32BufferAttribute(tr.colors,3));thatchedGeom.setIndex(tr.indices);thatchedGeom.computeBoundingBox();thatchedGeom.computeBoundingSphere();
 const thatchedMat=thatched.material.clone();thatchedMat.name='R45 actual Tevy thatch roof';thatchedMat.vertexColors=true;
 if(['map','normalMap','roughnessMap','metalnessMap','aoMap'].some(k=>thatchedMat[k]!==thatched.material[k]))fail('R45 exact licensed PBR texture reference');
 const thatchedEvidence={actual_source_material:'thatch_l1',basecolor:!!thatchedMat.map,normal:!!thatchedMat.normalMap,roughness:!!thatchedMat.roughnessMap,metalness_map:!!thatchedMat.metalnessMap,source_pbr_material_not_edited:true,actualLicensedThatchGeometry:true};
"""+anchor)
 h=one(h,"  const root=new T.Group();root.name='original-mature-timber-stone-house';","  const useThatch=houseRoofUsesThatch(row.id),activeData=useThatch?thatched.data:data;const root=new T.Group();root.name=useThatch?'original-mature-real-thatch-house':'original-mature-timber-stone-house';")
 h=one(h,"for(const x of meshes){const m=new T.Mesh(x.g,palette.mats.get(x.kind)??x.mat);","for(const x of meshes){const roof=useThatch&&x.kind==='shingle';const m=new T.Mesh(roof?thatchedGeom:x.g,roof?thatchedMat:(palette.mats.get(x.kind)??x.mat));")
 h=one(h,"return {node:root,triangles:data.triangles,evidence:{profile:'original late-medieval cross-dormered workshop house, genuine stone base, timber jetty, refined ashlar foundation, heavy carved gables, leaded glazing, rounded ridge caps, physical attic windows and covered three-step street entrance'","return {node:root,triangles:activeData.triangles,evidence:{profile:useThatch?'original timber-frame village house with genuine licensed rounded thatch roof geometry, structural jetty, covered porch and carved gables':'original late-medieval cross-dormered workshop house, genuine stone base, timber jetty, refined ashlar foundation, heavy carved gables, leaded glazing, rounded ridge caps, physical attic windows and covered three-step street entrance'")
 h=one(h,'actual_source_geometry_reused:false,original_authored_geometry:true,original_authored_triangles:data.triangles','actual_source_geometry_reused:useThatch,original_authored_geometry:true,original_authored_triangles:useThatch?data.triangles-thatched.report.actualRemovedRoofTriangles:data.triangles,actual_total_triangles:activeData.triangles,...(useThatch?{actualR45RoofSource:{...thatched.report,actualSiteId:row.id,actualStableRoofVariant:true}}:{actualR45RoofVariant:{actualSiteId:row.id,profile:"retained slate",actualStableRoofVariant:true}})')
 h=one(h,'actualR38DwellingFrontage:data.actualR38DwellingFrontage,actualR18GuildHouse:{...data.actualR18GuildHouse,','actualR38DwellingFrontage:useThatch?{...data.actualR38DwellingFrontage,actualRoundedRidgeCaps:0,actualR38RoofCapsSupersededByR45:9}:data.actualR38DwellingFrontage,actualR18GuildHouse:{...data.actualR18GuildHouse,...(useThatch?{actualPhysicalShingles:24,actualRoofCourses:4,actualRoofPeak:3.86,actualOriginalPrincipalRoofShinglesSuperseded:144}:{}),')
 h=one(h,'palette:palette.name},previous_house_triangles','palette:useThatch?"genuine source thatch; walls "+palette.name.split(" and ").at(-1):palette.name},previous_house_triangles')
 h=one(h,'actual_materials:materialEvidence,layout:HOUSE_FRONTAGE','actual_materials:useThatch?{...materialEvidence,shingle:thatchedEvidence}:materialEvidence,layout:HOUSE_FRONTAGE')
 h=one(h,'},dispose(){for(const palette of housePalettes)','},dispose(){thatchedGeom.dispose();thatchedMat.dispose();for(const palette of housePalettes)')
 t=(rt/'compatibility-r40-settlement-town-pilot.mjs').read_text()
 t=one(t,"import {createMatureHouseFrontage} from './compatibility-r38-house-frontage.mjs';","import {createMatureHouseFrontage} from './compatibility-r45-house-frontage.mjs';\nimport {houseRoofUsesThatch} from './compatibility-r45-house-thatch.mjs';")
 a='const matureHouse=candidateMatureHouse&&row.kind==="housing";let prebucketed=null;if(matureHouse){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});if('
 b='const matureHouse=candidateMatureHouse&&row.kind==="housing";let prebucketed=null;if(matureHouse){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});const thatch=houseRoofUsesThatch(row.id),th=composed?.evidence?.actualR45RoofSource,qualified=5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles+composed?.evidence?.actualR38DwellingFrontage?.actualAddedTriangles+(thatch?-88:0);if(thatch&&(th?.schema!=="vc-r45-actual-source-thatch-house/1"||th.actualSourceRoofTriangles!==824||th.actualRemovedRoofTriangles!==912||th.actualLicensedGeometrySourceSHA!==template.actual_source_sha||th.actualWholeHouseTriangles!==qualified||th.actualSiteId!==row.id||composed.evidence.actual_source_geometry_reused!==true)||!thatch&&(th||composed?.evidence?.actualR45RoofVariant?.profile!=="retained slate"||composed?.evidence?.actualR45RoofVariant?.actualSiteId!==row.id))throw Error("HOLD R45 exact site-dependent roof variant");if('
 t=one(t,a,b)
 t=one(t,'triangles(node)!==5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles+composed?.evidence?.actualR38DwellingFrontage?.actualAddedTriangles||composed?.evidence?.actualR38DwellingFrontage?.actualRoundedRidgeCaps!==9','triangles(node)!==qualified||composed?.evidence?.actual_total_triangles!==qualified||composed?.evidence?.actualR38DwellingFrontage?.actualRoundedRidgeCaps!==(thatch?0:9)')
 t=one(t,'actualSourceTriangles:5570+composed.evidence.actualR37DwellingWorkshop.actualAddedTriangles+composed.evidence.actualR38DwellingFrontage.actualAddedTriangles','actualSourceTriangles:qualified,actualR45RealThatch:thatch')
 t=one(t,'candidateMatureHouse?5570+o.house.actualR37DwellingWorkshop.actualAddedTriangles+o.house.actualR38DwellingFrontage.actualAddedTriangles:10982','candidateMatureHouse?o.house.actual_total_triangles:10982')
 return {'runtime/compatibility-r45-house-thatch.mjs':(HERE/'compatibility-r45-house-thatch.mjs').read_bytes(),'runtime/compatibility-r45-house-frontage.mjs':h.encode(),'runtime/compatibility-r45-settlement-town-pilot.mjs':t.encode()}
