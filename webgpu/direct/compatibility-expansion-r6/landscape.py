"""R6 native-current landscape: actual road-adjacent clumps + stronger PBR field composition.
Pure additive overlay. No native data, visibility, collision or authority changes.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R6 landscape anchor '+a[:160])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'from "./compatibility-terrain-meadow-r4.mjs"','from "./compatibility-terrain-meadow-r6.mjs"')

def transform_terrain(s):
 s=once(s,"const darkGrass=color(new T.Color().setRGB(.164,.292,.155,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.311,.453,.227,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.587,.524,.301,T.SRGBColorSpace));",
 """// R6: temper the isolated yellow patches into natural mown/grazed pasture.
  // Keep native wet/fallow precedence; all appearance remains in the existing gate.
  const darkGrass=color(new T.Color().setRGB(.168,.292,.157,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.330,.464,.237,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.523,.514,.326,T.SRGBColorSpace));""")
 s=once(s,"pasture=mix(pasture,photoHue,.36);","pasture=mix(pasture,photoHue,.46);")
 s=once(s,"pasture=pasture.mul(float(1).add(grain.mul(.52)).add(clumpDetail.mul(.91)).add(fineDetail.mul(.64)));",
 """pasture=pasture.mul(float(1).add(grain.mul(.44)).add(clumpDetail.mul(1.18)).add(fineDetail.mul(.77)));
  // Darker miniature hummocks and intermittent pale seed-matted grass. The
  // low- and mid-scale fields already sampled in R5 drive both materials;
  // the signed photo grain prevents a regular checkerboard from emerging.
  const thatchCov=smoothstep(.42,.75,smallWet.mul(.50).add(dryCore.mul(.36)).add(clumpDetail.mul(.44)));
  const hummockCov=smoothstep(.40,.78,midWet.mul(.52).add(lushPatch.mul(.38)).sub(photoEdge.mul(.49)));
  pasture=mix(pasture,pasture.mul(vec3(1.15,1.08,.88)),thatchCov.mul(.31));
  pasture=mix(pasture,pasture.mul(vec3(.79,.86,.71)),hummockCov.mul(.28));""")
 s=once(s,"tone=mix(tone,dustyRim,rimCov.mul(float(.44).add(raggedness.mul(.23))));",
 """// Native cart shoulders degrade into rough intermittent light gravel and
 // root-side grass. Photo grains interrupt the painted edge without moving it.
 const rimBreak=smoothstep(.06,.35,shoulderLum.mul(.56).add(roadLum.mul(.44)));
 tone=mix(tone,dustyRim,rimCov.mul(float(.24).add(raggedness.mul(.27)).add(rimBreak.mul(.13))));""")
 s=once(s,"tone=mix(tone,wheelSoil,wheelCov.mul(.91));","tone=mix(tone,wheelSoil,wheelCov.mul(float(.70).add(raggedness.mul(.18))));")
 s=once(s,"actualPhotoWeight:.36","actualPhotoWeight:.46,actualR6Landscape:{actualPBRGroundChroma:true,actualPhotoDrivenThatchAndHummocks:true,actualCartRutShoulderBlend:true,actualTerrainAuthorityUnchanged:true,noAddedSampler:true}")
 return s

def overlay(p):
 p=Path(p)
 old=(p/'runtime/compatibility-terrain-meadow-r4.mjs').read_text()
 # Keep the exact original current-only gate/block/footprint and validated
 # native crop. Replace shape and placement with a compact, varied verge.
 start=old.index('function geom()')
 end=old.index('function curr(')
 old=old[:start]+GEOMETRY+'\n'+old[end:]
 old=once(old,'const CAP=720,','const CAP=650,VERGE_CAP=180,')
 old=once(old,"scene.add(mesh);let lastArt=null","scene.add(mesh);const vg=vergeGeom(),vm=mat.clone(),verge=new T.InstancedMesh(vg,vm,VERGE_CAP);verge.count=0;verge.frustumCulled=false;verge.castShadow=false;verge.receiveShadow=true;verge.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(verge);let lastArt=null")
 old=once(old,"mesh.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS'};","mesh.count=verge.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS'};")
 old=once(old,"A=decoded(p.authority_b64),D=decoded(p.design_b64);if(A.length!==w*h*4||D.length!==A.length)throw Error('actual current crop');const list=[];let allowed=0;",
 "A=decoded(p.authority_b64),D=decoded(p.design_b64),R=decoded(p.road_b64);if(A.length!==w*h*4||D.length!==A.length||R.length!==w*h*36)throw Error('actual current crop');const list=[],vergeRows=[];let allowed=0;")
 old=once(old,"const road=(x,z)=>x>=0&&z>=0&&x<w&&z<h&&A[(z*w+x)*4]===255&&A[(z*w+x)*4+1]===255;",
 """// Only painted native road cells qualify as shoulders: an authority bit
  // alone is not a road (e.g. unpainted district reservations).
  const road=(x,z)=>{if(x<0||z<0||x>=w||z>=h||A[(z*w+x)*4]!==255||A[(z*w+x)*4+1]!==255)return false;for(let yy=0;yy<3;yy++)for(let xx=0;xx<3;xx++){const k=((z*3+yy)*w*3+x*3+xx)*4;if(R[k]>24||R[k+1]>24||R[k+2]>24||R[k+3]>24)return true;}return false;};""")
 old=once(old,"if(score>=chance)continue;list.push({cx,cz,side,score});",
 """const roadDirection=road(x-1,z)?[-1,0]:road(x+1,z)?[1,0]:road(x,z-1)?[0,-1]:road(x,z+1)?[0,1]:null;
  if(side&&rnd(H(cx,cz)^0x632be59b)<.47){vergeRows.push({cx,cz,side,score,roadDirection});continue;}
  if(score>=chance)continue;list.push({cx,cz,side,score});""")
 old=once(old,"scale=.78+rnd(h^0xff1234aa)*.45","scale=.72+rnd(h^0xff1234aa)*.62")
 old=once(old,"mesh.instanceMatrix.needsUpdate=true;last={status:",
 """mesh.instanceMatrix.needsUpdate=true;
  vergeRows.sort((a,b)=>a.score-b.score||a.cz-b.cz||a.cx-b.cx);
  verge.count=0;
  for(const c of vergeRows.slice(0,VERGE_CAP)){
   const h=H(c.cx,c.cz),m=t.cell_m,d=c.roadDirection??[0,0];
   const p=new T.Vector3(c.cx*m+d[0]*.035,.016,c.cz*m+d[1]*.035),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),rnd(h^0xac73af81)*Math.PI*2),k=.80+rnd(h^0x5922d9e1)*.38,M=new T.Matrix4().compose(p,q,new T.Vector3(k,k,k));
   const b=vg.boundingBox.clone().applyMatrix4(M);
   if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual roadside detail outside current cell');
   verge.setMatrixAt(verge.count++,M);
  }
  verge.instanceMatrix.needsUpdate=true;last={status:""")
 old=once(old,"actualTufts:mesh.count,actualShoulderTufts:shoulder,actualTriangles:mesh.count*30,drawBatches:mesh.count?1:0,actualR4OrganicMeadowGeometry:true,actualMaxInstances:CAP,","actualTufts:mesh.count,actualShoulderTufts:shoulder,actualRoadsideMixedClumps:verge.count,actualTriangles:(mesh.count*g.index.count+verge.count*vg.index.count)/3,drawBatches:Number(mesh.count>0)+Number(verge.count>0),actualR6MixedMeadowGeometry:true,actualR6RoadsideActualPaintOnly:true,actualMaxInstances:CAP+VERGE_CAP,")
 old=once(old,"mesh.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS',error:String(e)};","mesh.count=verge.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS',error:String(e)};")
 old=once(old,"hide(){mesh.count=0;lastArt=null;},dispose(){mesh.removeFromParent();mesh.dispose();g.dispose();mat.dispose();}","hide(){mesh.count=verge.count=0;lastArt=null;},dispose(){mesh.removeFromParent();verge.removeFromParent();mesh.dispose();verge.dispose();g.dispose();vg.dispose();mat.dispose();vm.dispose();}")
 return {'runtime/compatibility-terrain-meadow-r6.mjs':old.encode()}

GEOMETRY=r"""
function foliageGeometry(roadside){
 const pos=[],cols=[],tri=[];
 const shades=[0x354f29,0x687f36,0x7e9250,0xc3b87b,0xa59b58,0xd9d4a0,0x615f53,0x9a9480].map(v=>new T.Color(v));
 const vertex=(p,c)=>{const i=pos.length/3;pos.push(...p);cols.push(c.r,c.g,c.b);return i;};
 function blade(anchor,yaw,h,w,bend,col){
  const s=Math.sin(yaw),c=Math.cos(yaw),p=(d,y,u)=>[anchor[0]+s*d+c*u,y,anchor[1]+c*d-s*u];
  const n=vertex(p(0,.003,-w),shades[0]);vertex(p(0,.003,w),shades[0]);vertex(p(bend*.42,h*.48,-w*.57),shades[col]);vertex(p(bend*.42,h*.48,w*.57),shades[col]);vertex(p(bend,h,0),shades[col===3?4:2]);
  tri.push(n,n+1,n+2,n+1,n+3,n+2,n+2,n+3,n+4);
 }
 function seed(anchor,yaw,h){
  const s=Math.sin(yaw),c=Math.cos(yaw),u=[c*.015,-s*.015],v=[s*.022,c*.022],x=anchor[0],z=anchor[1],q=(dx,y,dz)=>[x+dx,y,z+dz];
  const n=vertex(q(-u[0],.003,-u[1]),shades[0]);vertex(q(u[0],.003,u[1]),shades[0]);vertex(q(v[0]+u[0]*.4,h,v[1]+u[1]*.4),shades[4]);vertex(q(v[0]-u[0]*.4,h,v[1]-u[1]*.4),shades[4]);tri.push(n,n+1,n+2,n,n+2,n+3);
  const b=vertex(q(v[0]-u[0]*1.65,h-.035,v[1]-u[1]*1.65),shades[4]);vertex(q(v[0]+u[0]*1.65,h-.018,v[1]+u[1]*1.65),shades[5]);vertex(q(v[0]*1.6,h+.026,v[1]*1.6),shades[5]);tri.push(b,b+1,b+2);
 }
 function stone(x,z,r,h){
  const points=[[-r,0,-r*.44],[r*.56,0,-r*.74],[r,0,r*.36],[-r*.38,0,r*.85],[0,h,0]].map(([dx,y,dz])=>[x+dx,y+.002,z+dz]);
  const n=vertex(points[0],shades[6]);vertex(points[1],shades[6]);vertex(points[2],shades[7]);vertex(points[3],shades[6]);vertex(points[4],shades[7]);tri.push(n,n+1,n+4,n+1,n+2,n+4,n+2,n+3,n+4,n+3,n,n+4);
 }
 if(roadside){
  for(let i=0;i<6;i++){const a=i*2.399963+.54,r=.045+.020*(i%3);blade([Math.sin(a)*r,Math.cos(a)*r],a+.35,.21+.031*(i%4),.026+.003*(i%2),.054+.010*(i%2),i%3===0?3:1);}
  seed([-.065,.025],.61,.30);seed([.057,-.043],2.1,.28);
  stone(.13,.04,.047,.033);stone(-.115,-.074,.035,.025);
 }else{
  for(let i=0;i<10;i++){const a=i*2.399963+.21,r=.045+.014*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a,.17+.044*(i%5),.025+.006*(i%2),.036+.015*(i%3),i%4===0?3:i%2?1:2);}
  seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.27);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.setIndex(tri);g.computeVertexNormals();g.computeBoundingBox();return g;
}
function geom(){return foliageGeometry(false);}
function vergeGeom(){return foliageGeometry(true);}
"""
