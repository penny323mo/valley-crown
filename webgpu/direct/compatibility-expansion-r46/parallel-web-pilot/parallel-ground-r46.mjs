/** Grade actual known blocked highland ridges and present current native
 * road reservations only on existing cell vertices. No fabricated altitude,
 * new rows, added terrain, new collisions, draw calls or geometry. */
export function gradeParallelGround(a,g,base){
 if(a?.proof?.profile!=='vc-r46-parallel-fronts-six/1'||a.proof.model!=='v45_civic_parallel_fronts_6p_native_model_candidate_v1'||!a.road||base.colors.length!==g.position.length)throw Error('exact parallel ground admission');
 const {radius:R,width:W,known,current,explored}=a.terrain;
 let ridgeVertices=0,currentRidgeVertices=0,roadVertices=0;
 for(let i=0;i<g.position.length/3;i++){
  const q=g.vcCell[i*2],r=g.vcCell[i*2+1],at=(r+R)*W+q+R;
  const code=known[at],x=g.position[i*3],z=g.position[i*3+2];
  if(!explored[at]||![1,2,3].includes(code))throw Error('parallel unknown ground');
  const wave=.5+.5*Math.sin(x*.97+z*.35)*Math.sin(z*.77-x*.29);
  if(code===3){
   // Existing earth texture, a smokier mineral tone. The native wire
   // says blocked "highland", not height; keep all original Y values.
   const stone=.79+.12*wave;
   base.colors[i*3]*=stone*.94;
   base.colors[i*3+1]*=stone*.95;
   base.colors[i*3+2]*=stone*1.06;
   ridgeVertices++;
   if(current[at])currentRidgeVertices++;
  }
  if(a.road.bytes[at]===1){
   if(!current[at]||code!==1)throw Error('parallel invisible/nonland road');
   // Earth-toned grass only on exact native road reservations; no
   // fabricated neighbor lanes, width, road mesh or route smoothing.
   const t=.70+.09*wave;
   base.colors[i*3]*=1.35*t;
   base.colors[i*3+1]*=.91*t;
   base.colors[i*3+2]*=.80*t;
   roadVertices++;
  }
 }
 if(ridgeVertices!==a.road.highlands*7||currentRidgeVertices!==a.road.currentHighlands*7||roadVertices!==a.road.count*7)throw Error('parallel exact terrain vertex count');
 return {colors:base.colors,receipt:{...base.receipt,actualR46ParallelGround:{knownBlockedHighlandVertices:ridgeVertices,currentBlockedHighlandVertices:currentRidgeVertices,currentReservedRoadVertices:roadVertices,nativeHeightInvented:false,addedGeometry:0,addedDrawCalls:0,addedSamplers:0}}};
}
