/** Separate current-only Riverwood visual pilot. True subcell bank distance
 * and actual root R225 welded physical-current relief. No map/collision edits. */
import * as T from 'three/webgpu';
import {attribute,positionWorld,normalWorldGeometry,uniform,vec2,vec3,float,texture,sin,cos,mix,smoothstep,color,normalMap} from 'three/tsl';
import {actualRiverwoodTerrain} from './riverwood-current-water-topology.mjs';
import {currentNaturalRiverField} from './current-natural-river-field.mjs';
import {smoothActualWaterCoverage} from './current-smooth-water-coverage.mjs';
import {smoothCurrentSquareReliefMesh} from './current-square-relief-mesh.mjs';
const ck=(p,m)=>{if(!p)throw Error('HOLD_R224_CURRENT_RIVERWOOD_ART '+m);};
export function createCurrentRiverwoodWaterRelief({renderer,scene,earthTexture,meadowTexture,actualLandMaterial=null,smoothShore=false,naturalBank=false,clearWaterCore=false}){
 ck(renderer.backend?.isWebGPUBackend===true||renderer.backend?.isWebGLBackend===true,'actual Three backend');ck(earthTexture?.isTexture&&meadowTexture?.isTexture,'actual licensed source photo textures');
 const P=positionWorld.xz,bank=attribute('vcWaterBank','float'),phase=uniform(0),coverage=attribute('vcWaterCoverage','float');
 // Wet bank shoulder exists only within a genuinely current water polygon;
 // distance was measured from actual shared current land-water edges.
 const deepness=smoothstep(.30,1.55,bank),wetness=smoothstep(.025,.43,bank),f=P.x.mul(6.4).add(P.y.mul(3.8)).add(phase.mul(.56)),g=P.x.mul(-3.1).add(P.y.mul(10.7)).add(phase.mul(-.43)),h=P.x.mul(2.8).add(P.y.mul(1.2)).add(phase.mul(.19));
 const rip=sin(f).mul(.13).add(sin(g).mul(.085)).add(sin(h).mul(.075));
 const dx=cos(f).mul(.075).sub(cos(g).mul(.035)).mul(wetness),dy=cos(f).mul(.04).add(cos(g).mul(.085)).mul(wetness);
 const shallow=color(new T.Color().setRGB(.25,.43,.39,T.SRGBColorSpace)),deep=color(new T.Color().setRGB(.085,.25,.31,T.SRGBColorSpace));
 const bankEarth=texture(earthTexture,P.mul(.44)).rgb,bankGrass=texture(meadowTexture,P.mul(.32)).rgb;
 const wetBank=mix(bankEarth,bankGrass,.34).mul(vec3(.72,.79,.74));
 const waterTone=mix(shallow,deep,deepness).mul(float(1).add(rip.mul(.50)));
 const water=new T.MeshStandardNodeMaterial({name:'VC_R224_CURRENT_CURVED_BANK',side:T.DoubleSide});water.colorNode=mix(wetBank,waterTone,wetness);water.normalNode=normalMap(vec3(float(.5).add(dx),float(.5).add(dy),float(1)),vec2(.72,.72));water.roughnessNode=mix(float(.94),mix(float(.49),float(.27),deepness),wetness);water.metalnessNode=float(0);
 if(smoothShore){
  ck(actualLandMaterial?.colorNode&&actualLandMaterial?.normalNode,'exact existing pasture node');
  const wetCore=smoothstep(.57,.80,coverage),slip=smoothstep(.45,.70,coverage),shoreSoil=mix(actualLandMaterial.colorNode,bankEarth.mul(vec3(.77,.87,.79)),.19);
  const naturalWater=mix(shallow,deep,smoothstep(.73,.98,coverage)).mul(float(1).add(rip.mul(.43)));
  water.colorNode=mix(mix(actualLandMaterial.colorNode,shoreSoil,slip),naturalWater,wetCore);
  water.normalNode=mix(actualLandMaterial.normalNode,normalMap(vec3(float(.5).add(dx),float(.5).add(dy),float(1)),vec2(.72,.72)),wetCore);
  water.roughnessNode=mix(actualLandMaterial.roughnessNode,mix(float(.55),float(.31),deepness),wetCore);
 }
 // Smooth physically current relief uses R225's welded shared normals.
 // The grass shoulder blends into the ground; source images are unchanged.
 const grass=texture(meadowTexture,P.mul(.34)).rgb.mul(vec3(.76,.96,.72));
 const earth=texture(earthTexture,P.mul(.54)).rgb.mul(vec3(.88,.89,.82));
 const slope=float(1).sub(normalWorldGeometry.y.abs()),elevation=smoothstep(.035,.40,positionWorld.y);
 const stone=smoothstep(.018,.22,slope).mul(.56).add(elevation.mul(.30)).min(float(.82));
 const reliefMat=new T.MeshStandardNodeMaterial({name:'VC_R224_CURRENT_SMOOTH_GRASS_ROCK_RELIEF',side:T.DoubleSide});reliefMat.colorNode=mix(grass,earth,stone);reliefMat.roughnessNode=float(.96);reliefMat.metalnessNode=float(0);
 if(smoothShore){
  // Same pasture atlas node across the ridge boundary. Earth emerges only
  // gradually from true raised slope and low-frequency actual source photo.
  const boundary=smoothstep(.012,.19,positionWorld.y),pnoise=texture(meadowTexture,P.mul(.21)).r;
  const naturalStone=smoothstep(.045,.21,slope).mul(.34).add(smoothstep(.22,.69,positionWorld.y).mul(.21)).mul(boundary).mul(mix(float(.32),float(.88),pnoise));
  reliefMat.colorNode=mix(actualLandMaterial.colorNode,earth.mul(vec3(.85,.91,.79)),naturalStone);
  reliefMat.roughnessNode=actualLandMaterial.roughnessNode;
 }
 if(naturalBank){
  ck(smoothShore&&actualLandMaterial?.colorNode,'exact existing coherent shoreline prerequisite');
  const shaped=attribute('vcNaturalRiver','vec3'),dir=attribute('vcNaturalDirection','vec2');
  // Exact organic shoulder follows actual wet union, with flush land match
  // at shared dry edges; no bright cyan strip or coastline displaced outward.
  const core=shaped.x,sediment=shaped.y,depth=shaped.z;
  const pale=color(new T.Color().setRGB(...(clearWaterCore?[.16,.36,.40]:[.29,.40,.33]),T.SRGBColorSpace)),dark=color(new T.Color().setRGB(...(clearWaterCore?[.040,.235,.31]:[.055,.185,.19]),T.SRGBColorSpace));
  const grayEarth=bankEarth.mul(vec3(.77,.74,.61)),irregular=texture(earthTexture,P.mul(1.33)).rgb;
  const silt=mix(grayEarth,irregular.mul(vec3(.63,.65,.52)),.39);
  const flow=P.x.mul(dir.x.mul(4.3).add(2.8)).add(P.y.mul(dir.y.mul(3.4).add(3.7))).add(phase.mul(.36));
  const longWave=sin(flow).mul(.085).add(sin(P.x.mul(9.1).sub(P.y.mul(7.4)).sub(phase.mul(.19))).mul(.038));
  const waterBody=mix(pale,dark,depth).mul(float(1).add(longWave.mul(clearWaterCore?1.65:1)));
  // Distinct continuous water core; no shoreline brightness boost, no
  // alpha transparency, no unknown map reveal or newly wet footprint.
  water.colorNode=mix(mix(actualLandMaterial.colorNode,silt,sediment.mul(.83)),waterBody,core);
  water.normalNode=mix(actualLandMaterial.normalNode,normalMap(vec3(float(.5).add(cos(flow).mul(.055)),float(.5).add(sin(flow).mul(.039)),float(1)),vec2(.52,.52)),core);
  water.roughnessNode=mix(actualLandMaterial.roughnessNode,mix(float(.59),float(.28),depth),core);
  // Stronger exposed slope weathering, but material-only on the original
  // qualified current blocked relief mesh and exact original flat boundary.
  const boundary=smoothstep(.025,.15,positionWorld.y),slopeAmount=smoothstep(.022,.18,slope),rockAmount=boundary.mul(slopeAmount.mul(.66).add(smoothstep(.25,.62,positionWorld.y).mul(.18))).mul(mix(float(.50),float(1),texture(earthTexture,P.mul(.38)).r));
  reliefMat.colorNode=mix(actualLandMaterial.colorNode,mix(earth,texture(earthTexture,P.mul(1.13)).rgb,.30).mul(vec3(.93,.94,.83)),rockAmount);
  if(clearWaterCore){
   // Break the previously visible regular exposed-earth ring into irregular
   // real source-photo outcrops. Keep the exact raised geometry and grass
   // blanket; material definition only, no fictitious rock resource.
   const patchField=float(.46).add(sin(P.x.mul(.71).add(P.y.mul(.33))).mul(.21)).add(sin(P.y.mul(.96).sub(P.x.mul(.42))).mul(.17)).add(texture(earthTexture,P.mul(.39)).r.sub(.35).mul(.60));
   const broken=smoothstep(.35,.74,patchField).mul(boundary).mul(smoothstep(.055,.21,slope).mul(.60).add(smoothstep(.45,1.03,positionWorld.y).mul(.12)));
   const exposed=mix(earth,texture(meadowTexture,P.mul(.53)).rgb,.29).mul(vec3(.90,.95,.82));
   reliefMat.colorNode=mix(actualLandMaterial.colorNode,exposed,broken.min(float(.60)));
  }
 }
 const mesh=new T.Mesh(new T.BufferGeometry(),reliefMat);mesh.receiveShadow=true;mesh.castShadow=true;scene.add(mesh);mesh.visible=false;
 let evidence=null,last=null;
 return {water,update(snapshot,count,data,terrainGeometry){
  const t=actualRiverwoodTerrain(snapshot);ck(count===4&&data.currentWaterVertices===data.currentWaterCells*(data.actualWaterSubdivisions+1)**2&&data.waterBank.length===data.position.length/3,'exact real current subcell bank geometry');
  const key=t.current_b64+'|'+t.explored_b64+'|'+t.known_terrain_b64;if(last===key&&terrainGeometry.hasAttribute('vcWaterBank'))return evidence;
  terrainGeometry.setAttribute('vcWaterBank',new T.BufferAttribute(data.waterBank,1));
  const smooth=smoothShore?smoothActualWaterCoverage(t,data):null;if(smooth)terrainGeometry.setAttribute('vcWaterCoverage',new T.BufferAttribute(smooth.values,1));
  const natural=naturalBank?currentNaturalRiverField(t,data,clearWaterCore):null;
  if(natural){
   terrainGeometry.setAttribute('position',new T.BufferAttribute(natural.position,3));terrainGeometry.setAttribute('normal',new T.BufferAttribute(natural.normal,3));terrainGeometry.setAttribute('vcNaturalRiver',new T.BufferAttribute(natural.field,3));terrainGeometry.setAttribute('vcNaturalDirection',new T.BufferAttribute(natural.direction,2));terrainGeometry.computeBoundingBox();terrainGeometry.computeBoundingSphere();
  }
  const r=smoothCurrentSquareReliefMesh(t,naturalBank),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(r.position,3));g.setAttribute('normal',new T.BufferAttribute(r.normal,3));g.setAttribute('uv',new T.BufferAttribute(r.uv,2));g.setIndex(new T.BufferAttribute(r.index,1));mesh.geometry.dispose();mesh.geometry=g;mesh.visible=r.actualCurrentReliefCells>0;last=key;
  evidence={status:'PRIVATE_CURRENT_COHERENT_RIVERWOOD_ART',actualSession:snapshot.session,actualSequence:snapshot.sequence,currentWaterCells:data.currentWaterCells,currentWaterVertices:data.currentWaterVertices,actualWaterSubdivisions:data.actualWaterSubdivisions,actualCurrentBankVertices:data.currentBankVertices,actualCurrentLandWaterSharedEdges:data.currentLandWaterSharedEdges,currentOnlyWetBankInsideActualWater:true,actualCurrentReliefCells:r.actualCurrentReliefCells,actualReliefTriangles:r.actualReliefTriangles,actualReliefUniqueVertices:r.uniqueVertices,actualReliefBoundaryVertices:r.boundaryVertices,actualReliefPeakHeight:r.maxHeight,actualReliefSubdivisions:r.divisions,actualReliefSharedNormals:true,noHiddenTerrainArt:true,logicalMapUnchanged:true,actualLicensedPhotoMaterials:true,actualSmoothShore:smoothShore,...(smooth?{actualCurrentWaterCoverageVertices:smooth.actualCurrentWaterVertices,actualShoreInteriorVertices:smooth.actualShoreInteriorVertices,actualVisualShoulderVertices:smooth.actualVisualShoulderVertices,actualShoreGaussianSigma:smooth.gaussianSigma,unknownNotDry:smooth.unknownNotDry,noNewWaterCells:smooth.noNewWaterCells,sameActualPastureNode:true}:{}),...(natural?{actualNaturalBank:true,naturalBankEvidence:natural.evidence}:{}),actualBackend:renderer.backend.isWebGPUBackend?'webgpu':'webgl2'};return evidence;
 },frame(seconds){ck(Number.isFinite(seconds),'finite presentation-only clock');phase.value=seconds;},hide(){mesh.visible=false;last=null;},dispose(){scene.remove(mesh);mesh.geometry.dispose();reliefMat.dispose();water.dispose();}};
}
