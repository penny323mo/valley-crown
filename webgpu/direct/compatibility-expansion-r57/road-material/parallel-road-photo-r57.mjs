/** Exact current-road fan photo cross-fade. Presentation only, no native mutation. */
import {cellIndex} from './actual-topology.mjs';
import {hdPins} from './hd-material-sources-r54.mjs';
import {attribute,texture,uv,mix,smoothstep,float,vec2,normalMap} from 'three/tsl';
const need=(v,m)=>{if(!v)throw Error('HOLD_R57_ROAD_PHOTO '+m)};
export const R57_ROAD_PROFILE='r57-hd-path-photographic-feather/1';
const mapsExact=(set)=>{
 if(!set?.proof?.actualRuntimeDecoded||!set.proof.actualExactByteIdentity||!set.proof.actualSourceDimensionsVerified||set.proof.preset!=='full'||set.proof.kind!=='ground'||set.pins?.length!==4||set.textures?.length!==4)return false;
 const pins=hdPins('ground','full');return pins.every((p,i)=>set.pins[i]?.sha256===p.sha256&&set.pins[i]?.file===p.file&&set.pins[i]?.role===p.role&&set.textures[i]?.image?.width===2048&&set.textures[i]?.image?.height===2048);
};
export function createRoadPhotoMaterialR57(T,set){
 if(!mapsExact(set))return {enabled:false,reason:'original R53 pigment; full exact verified R54 ground photo set unavailable'};
 let m=null;try{
  const [meadow,track,grassN,trackN]=set.textures;
  // Restrict the extra photo and normal taps to road group 6. Edge weight 0
  // exactly retains prior meadow map, normal strength, roughness and vertex tint.
  const w=smoothstep(0,1,attribute('vcRoadPhotoWeight','float')),u=uv();
  m=new T.MeshStandardNodeMaterial({name:'VC_R57_EXACT_CURRENT_HD_GRASS_PATH',vertexColors:true,roughness:.94,metalness:0,map:meadow,normalMap:grassN,normalScale:new T.Vector2(.34,.34)});
  const meadowColor=texture(meadow,u).rgb,pathColor=texture(track,u).rgb;
  const meadowNormal=texture(grassN,u).xyz,pathNormal=texture(trackN,u).xyz;
  const colorNode=mix(meadowColor,pathColor,w),strength=mix(float(.34),float(.40),w),normalNode=normalMap(mix(meadowNormal,pathNormal,w),vec2(strength,strength)),roughnessNode=mix(float(.94),float(.89),w);
  m.colorNode=colorNode;m.normalNode=normalNode;m.roughnessNode=roughnessNode;
  const source={meadow,track,grassN,trackN};
  return {enabled:true,material:m,source,read(ground,groundArt){
   const live=ground?.material?.[6]===m&&m.map===meadow&&m.normalMap===grassN&&m.colorNode===colorNode&&m.normalNode===normalNode&&m.roughnessNode===roughnessNode&&ground?.geometry?.getAttribute('vcRoadPhotoWeight')?.count===ground?.geometry?.getAttribute('position')?.count;
   const n=ground?.geometry?.groups?.find(g=>g.materialIndex===6)?.count??0;
   return {profile:R57_ROAD_PROFILE,actualMaterialObjectBound:!!live,actualRoadGroupIndexCount:n,actualRoadFans:n/18,actualSourcePins:set.pins.map(p=>({role:p.role,sha256:p.sha256,bytes:p.bytes,width:p.width,height:p.height})),actualDecodedDimensions:set.textures.map(t=>[t.image.width,t.image.height]),actualPathPhotoAndNormalNodeInputs:!!live&&n>0,actualGroundScope:groundArt?.actualR57RoadFan??null,onlyNativeCurrentRoadFaces:true,addedDrawGroups:n?1:0,addedTriangles:0,newTextureBytes:0,extraSamplesPerRoadFragment:2,physicalGPUFrameNotYetQualified:true};
  }};
 }catch(e){m?.dispose?.();return {enabled:false,reason:'original R53 pigment; unsupported road node setup '+String(e)};}
}
/** Regroup the exact material-0 fan index sequence; only the road fans move
 * to an additive group. No changes to actual index triplets, vertices/UV or
 * source arrays (same count, winding, world geometry). */
export function regroupRoadPhotoR57(a,g,weights){
 const n=g.position.length/3;
 need(weights instanceof Float32Array&&weights.length===n&&g.index instanceof Uint32Array&&g.index.length===a.terrain.knownCells*18&&g.index.length===g.triangles*3,'exact fan index/weight types');
 const t=a.terrain,src=g.index,idx=new Uint32Array(src.length),groupRows=[],roadOffsets=[],seen=new Uint8Array(a.terrain.knownCells);let wr=0,expectedStart=0;
 for(const group of g.groups){
  need(group.start===expectedStart&&group.count%18===0&&group.materialIndex>=0&&group.materialIndex<6,'old material group closure');expectedStart+=group.count;const start=wr;
  for(let o=group.start;o<group.start+group.count;o+=18){
   const v=src[o],f=v/7;need(Number.isInteger(f)&&f>=0&&f<seen.length&&!seen[f],'exact unique fan base');seen[f]=1;
   const q=g.vcCell[v*2],r=g.vcCell[v*2+1],i=cellIndex(t,q,r),nativeRoad=i>=0&&a.road.bytes[i]===1;
   need(i>=0&&t.explored[i]&&group.materialIndex===t.known[i]-1+(t.current[i]?0:3),'exact same native material class');
   for(let j=0;j<6;j++)need(src[o+j*3]===v&&src[o+j*3+1]===v+1+j&&src[o+j*3+2]===v+1+(j+1)%6,'original fan winding');
   if(nativeRoad){need(group.materialIndex===0&&t.current[i]&&t.known[i]===1&&weights[v]>0,'current native plain road only');roadOffsets.push(o);}
   else {for(let j=0;j<7;j++)need(weights[v+j]===0,'road weight outside native road fan');idx.set(src.subarray(o,o+18),wr);wr+=18;}
  }
  if(wr>start)groupRows.push({start,count:wr-start,materialIndex:group.materialIndex});
 }
 need(expectedStart===src.length&&seen.every(v=>v===1)&&roadOffsets.length===a.road.count,'exact original fan closure');
 const start=wr;for(const o of roadOffsets){idx.set(src.subarray(o,o+18),wr);wr+=18;}if(wr>start)groupRows.push({start,count:wr-start,materialIndex:6});
 need(wr===src.length,'exact regroup index closure');
 return {index:idx,groups:groupRows,receipt:{profile:R57_ROAD_PROFILE,actualNativeCurrentRoadFans:roadOffsets.length,actualRoadTriangles:roadOffsets.length*6,exactFanIndexTripletsAndWinding:true,nativeUnknownOrFogRoadFaces:0,originalTotalTriangles:g.triangles,addedTriangles:0,addedDrawGroups:roadOffsets.length?1:0,extraWeightBytes:weights.byteLength,actualRoadUVExistingR53WorldWarp:true,resourceStockAndCollisionMutation:false}};
}
