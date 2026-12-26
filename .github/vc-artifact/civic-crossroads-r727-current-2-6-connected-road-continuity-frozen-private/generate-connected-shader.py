from pathlib import Path
import sys,hashlib
base,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=base.read_bytes();assert H(b)=='c134e48ea22ea5520aacfca5f06bb0ef240aad17344c25a30c6f7e0c0370d9df';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R("import {sampleCenters,SUPPORT} from './same-cell-detail.mjs';","import {sampleCenters,SUPPORT} from './same-cell-detail.mjs';\nimport {buildCurrentRoadContinuity,roadPolygonLocal,ROAD_BOUNDARY_STRIDE} from './current-physical-connected-road-continuity.mjs';")
R('positionWorld,uniform,vec2,vec3,float,','positionWorld,uniform,vec2,vec3,vec4,float,dFdx,dFdy,')
R('const design=dataTex(N,true),auth=dataTex(N,true),road=dataTex(N*3,true),court=dataTex(N*3,true);','''const design=dataTex(N,true),auth=dataTex(N,true),road=dataTex(N*3,true),court=dataTex(N*3,true);
 const boundary=new T.DataTexture(new Uint8Array(N*N*ROAD_BOUNDARY_STRIDE*4),N*ROAD_BOUNDARY_STRIDE,N,T.RGBAFormat,T.UnsignedByteType);
 boundary.wrapS=boundary.wrapT=T.ClampToEdgeWrapping;boundary.colorSpace=T.NoColorSpace;boundary.flipY=false;boundary.generateMipmaps=false;boundary.minFilter=boundary.magFilter=T.NearestFilter;boundary.needsUpdate=true;''')
R('R=R.div(total.max(.000001)).mul(inside);C=C.div(total.max(.000001)).mul(inside);','''// Existing original same-cell photo atlas remains authoritative in the
 // interior. The boundary is a shared CPU value from adjacent genuine
 // current native occupied road source cells (never a GPU neighbor read).
 const nativeRoad=R.div(total.max(.000001));const physicalLocal=vec2(x,z),poly=roadPolygonLocal(hex);
 let radial=float(0),edgeValue=vec4(0);
 const contactSample=i=>texture(boundary,vec2(base.x.mul(ROAD_BOUNDARY_STRIDE).add(i+.5).div(N*ROAD_BOUNDARY_STRIDE),base.y.add(.5).div(N)));
 for(let i=0;i<poly.length;i++){
  const a=poly[i],b=poly[(i+1)%poly.length],tx=b[0]-a[0],tz=b[1]-a[1],edgeLen2=tx*tx+tz*tz;
  const nx=(a[0]+b[0])*.5,nz=(a[1]+b[1])*.5,nn=Math.hypot(nx,nz),face=dot(physicalLocal,vec2(nx/nn,nz/nn)).div(.5);
  const hit=physicalLocal.div(face.max(.000001)),u=clamp(dot(hit.sub(vec2(...a)),vec2(tx,tz)).div(edgeLen2),0,1);
  const va=contactSample(2*i),vm=contactSample(2*i+1),vb=contactSample(2*((i+1)%poly.length)),left=mix(va,vm,clamp(u.mul(2),0,1)),right=mix(vm,vb,clamp(u.mul(2).sub(1),0,1)),value=mix(left,right,step(.5,u));
  const take=step(radial,face);edgeValue=mix(edgeValue,value,take);radial=radial.max(face);
 }
 // At a real common edge the shared midpoint/vertex interpolation is exact;
 // at an exterior edge it is zero. Only the existing current cell polygon
 // is drawn, with a numerical tolerance of two parts per million for its
 // mathematically shared edge. Courts retain their old independent mask.
 R=mix(nativeRoad,edgeValue,smoothstep(.64,1,radial)).mul(step(radial,1.000002));C=C.div(total.max(.000001)).mul(inside);''')
R('const grassN=texture(grassNorm,P.mul(.87)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight),finalN=mix(interiorN,texture(norm,sUV).xyz,stoneWeight);','''const grassN=texture(grassNorm,P.mul(.87)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);
 // Fragment derivative of the continuous current-only physical road profile;
 // invert the screen-to-world XZ Jacobian rather than treating axial axes as
 // metres. Exact admitted 4P height coefficients, explicitly bounded bump,
 // no displacement/collision or neighbor model reads.
 const rel=dot(R,vec4(.040,-.029,.012,-.036)).mul(reserved).mul(valid),dx=dFdx(P),dy=dFdy(P),hx=dFdx(rel),hy=dFdy(rel),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)),den=det.abs().max(.000001).mul(step(0,det).mul(2).sub(1));
 const slopeX=clamp(hx.mul(dy.y).sub(hy.mul(dx.y)).div(den),-.18,.18),slopeZ=clamp(dx.x.mul(hy).sub(dy.x.mul(hx)).div(den),-.18,.18);
 const reliefWeight=valid.mul(reserved).mul(bedCore.max(sideCov)).mul(float(1).sub(stoneWeight.max(earthWeight)));
 const shapedN=vec3(clamp(interiorN.x.sub(slopeX.mul(.48).mul(reliefWeight)),0,1),clamp(interiorN.y.sub(slopeZ.mul(.48).mul(reliefWeight)),0,1),interiorN.z);
 const finalN=mix(shapedN,texture(norm,sUV).xyz,stoneWeight);''')
R("name:'VC_R215_COUNT_CONTINUOUS_PHOTO_CHROMA_PASTURE'","name:'VC_CURRENT_PHYSICAL_CONNECTED_ROAD_CONTINUITY'")
R('let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null;','let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null,roadContinuity=null;')
R('lastUploadArt=null;}\n  if(s?.sequence<=lastSequence)','lastUploadArt=null;roadContinuity=null;}\n  if(s?.sequence<=lastSequence)')
R('upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;','upload(court,q.c,q.w,q.h,3);const built=buildCurrentRoadContinuity(q);boundary.image.data.set(built.data);boundary.needsUpdate=true;roadContinuity=built.receipt;lastUploadArt=delta?currentArt:null;')
R("return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',","return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',actualConnectedRoadContinuity:true,roadContinuity,actualRoadSourceGrainOriginal:true,")
R('lastUploadArt=null;return {status:', 'lastUploadArt=null;roadContinuity=null;return {status:')
R('earthNorm,design,auth,road,court])t.dispose()','earthNorm,design,auth,road,court,boundary])t.dispose()')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
