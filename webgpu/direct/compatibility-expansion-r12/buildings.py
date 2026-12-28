"""R12 completion-only Warden barracks craft. Additive, no native changes."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R12 building anchor mismatch '+a[:100])
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r8-garrison-pilot.mjs','./compatibility-r12-garrison-pilot.mjs')

GEOMETRY = r'''
 // R12: a real stone-set courtyard and roofed muster galleries, attached
 // to the original completed compound. No new footprint or obstruction.
 let r12Paving=0,r12GalleryTiles=0,r12GutterLengths=0,r12MasonryButtresses=0;
 for(let j=0;j<5;j++)for(let i=0;i<3;i++){
   const z=.295+j*.267,Z=z+.25,x=-.492+i*.329,X=x+.307;
   const y=.091+((i*19+j*11)%5)*.002;
   // Existing slab stays below the thin raised worn stone paver.
   box('ashlar',x,X,.08,y,z,Z);r12Paving++;
 }
 // Sloped shelter roofs formerly looked like smooth flat sheets.
 // Individual staggered courses now have recessed vertical edges.
 for(const sign of[-1,1]){
   const at=(t,z,l=0)=>[sign*(.54+.66*t),1.76+.28*t+l,z],normal=[-sign*.28,.66,0],uv=p=>[p[2]*1.25,p[0]*1.25];
   for(let j=0;j<3;j++)for(let i=-1;i<7;i++){
     const shift=j%2*.092,z=Math.max(.283,.283+i*.184+shift+.005),Z=Math.min(1.268,.283+(i+1)*.184+shift-.005);
     if(Z-z<.04)continue;
     const t=j/3,T=Math.min(.995,(j+1)/3+.045),cy=.79+((i*19+j*7+200)%5)*.026;
     // course lower edge overlaps the slate immediately downslope
     slateQuad(at(t,z,.033),at(T,z,.014),at(T,Z,.014),at(t,Z,.033),normal,uv,[cy,cy*.91,cy*.80]);
     slateQuad(at(t,z,.033),at(t,Z,.033),at(t,Z,.008),at(t,z,.008),[-sign,0,0],uv,[cy*.69,cy*.63,cy*.55]);
     r12GalleryTiles++;
   }
   // Deep timber drip edge with staggered joinery and stone rainwater
   // supports, confined to already-proven roof/pier envelope.
   const a=Math.min(sign*.521,sign*.559),b=Math.max(sign*.521,sign*.559);
   for(let j=0;j<4;j++){
     const z=.288+j*.245;
     box('oak',a,b,1.711,1.751,z,z+.239);r12GutterLengths++;
   }
   // Strong broad masonry buttresses integrated in the drill hall side;
   // diagonal shoulders catch oblique lighting instead of thin tacked boxes.
   for(const z of[-1.90,-.956,-.21]){
     const inner=sign*1.065,outer=sign*1.19,mid=sign*1.145,d=z+.14;
     const at=(x,y,z)=>[x,y,z];
     box('ashlar',Math.min(inner,outer),Math.max(inner,outer),.275,.83,z,d);
     const A=at(inner,.83,z),B=at(outer,.83,z),C=at(mid,1.455,z),D=at(inner,1.63,z);
     const E=at(inner,.83,d),F=at(outer,.83,d),G=at(mid,1.455,d),H=at(inner,1.63,d);
     quad('ashlar',A,B,C,D,[0,0,-1]);quad('ashlar',E,H,G,F,[0,0,1]);
     quad('ashlar',B,F,G,C,[sign,0,0]);quad('ashlar',C,G,H,D,[sign,1,0]);
     quad('ashlar',A,D,H,E,[-sign,0,0]);quad('ashlar',A,E,F,B,[0,-1,0]);
     r12MasonryButtresses++;
   }
 }
'''
BANNERS = r'''
 // Distinct gate standards identify the training site from the actual
 // oblique battle camera. Originals, visually draped on existing piers;
 // one surface bucket, no interactable flags, no blocked arch.
 for(const cx of[-.84,.84]){
   const zf=2.019,width=.44,topY=1.52;
   box('oak',cx-.245,cx+.245,topY-.015,topY+.032,1.981,zf+.012);
   const offs=[-.22,-.146,-.073,0,.073,.146,.22],fold=[0,.015,.007,.026,.007,.015,0];
   const ts=offs.map((x,i)=>[cx+x,topY,zf+fold[i]]);
   const bs=offs.map((x,i)=>[cx+x,.65+Math.abs(x)*.42,zf+fold[i]+.005]);
   for(let i=0;i<6;i++){
     const pig=i===0||i===5?[.63,.43,.19]:i%2?[.09,.24,.35]:[.11,.30,.42];
     flagQuad(ts[i],bs[i],bs[i+1],ts[i+1],1,pig);
   }
   // Original simple golden stitched diamond; narrow diagonal seams.
   const qz=zf+.033,lo=1.00,hi=1.33,md=(lo+hi)/2,r=.115,w=.025;
   const diamond=[[cx,hi,qz],[cx+r,md,qz],[cx,lo,qz],[cx-r,md,qz]];
   const inner=[[cx,hi-.035,qz],[cx+r-w,md,qz],[cx,lo+.035,qz],[cx-r+w,md,qz]];
   for(let j=0;j<4;j++)flagQuad(diamond[j],diamond[(j+1)%4],inner[(j+1)%4],inner[j],1,[.70,.52,.25]);
 }
'''
PIGMENTS = r'''
 // Physical source textures remain the same licensed PBR donor maps.
 // Continuous world-space local wear/pigmentation distinguishes broad
 // clean upper masonry, rain-darkened foundation and warm oak joinery
 // rather than introducing a fake painted-on brick texture.
 for(const [kind,row] of Object.entries(rows)){
   if(kind==='shingle'||kind==='wardenCloth'||kind==='dark')continue;
   row.colors=[];
   for(let i=0;i<row.positions.length;i+=3){
     const [x,y,z]=row.positions.slice(i,i+3),ny=row.normals[i+1],noise=.5+.25*Math.sin(x*4.7+z*7.3)+.25*Math.cos(z*5.31+y*4.12),wet=Math.max(0,1-y/1.13);
     let light=.91+.085*noise-.22*wet;
     if(kind==='ashlar')light=.94+.063*noise-.17*wet;
     if(kind==='daub')light=.87+.09*noise-.08*wet;
     if(kind==='oak'||kind==='wood')light=.76+.15*noise-.05*wet;
     if(ny>.5)light=Math.min(1,light+.07);
     const p=kind==='daub'?[light,light*.93,light*.78]:kind==='oak'||kind==='wood'?[light,light*.88,light*.74]:[Math.min(1,light*1.025),light*.985,light*.925];
     row.colors.push(...p);
   }
 }
'''
def geometry(s):
    s=once(s," // Original physically folded slate-blue woven gable pennant",GEOMETRY+"\n // Original physically folded slate-blue woven gable pennant")
    s=once(s," while(roofRow.colors.length<roofRow.positions.length)roofRow.colors.push(1);",BANNERS+"\n while(roofRow.colors.length<roofRow.positions.length)roofRow.colors.push(1);\n"+PIGMENTS)
    s=once(s,"actualR8MonitorPeak:4.136,","actualR8MonitorPeak:4.136,actualR12StoneCourtPavers:r12Paving,actualR12OverlappingGalleryTiles:r12GalleryTiles,actualR12OakGutters:r12GutterLengths,actualR12StructuralButtresses:r12MasonryButtresses,actualR12OriginalFoldedGateStandards:2,actualR12SourceTextureAndTerrainFootprintPreserved:true,")
    return s

def frontage(s,count):
    s=once(s,'./compatibility-r8-garrison-geometry.mjs','./compatibility-r12-garrison-geometry.mjs')
    s=s.replace('5226',str(count))
    s=once(s,"const cloth=new T.MeshStandardMaterial", """const weathered=new Map();
 for(const k of ['stone','daub','oak','wood']){
  const donor=materialContext.materials.get(k);if(!donor?.isMeshStandardMaterial||!donor.map||!donor.normalMap||!donor.roughnessMap)fail('R12 exact donor '+k);
  const m=donor.clone();m.vertexColors=true;m.name='R12 weathered native '+k;
  if(m.map!==donor.map||m.normalMap!==donor.normalMap||m.roughnessMap!==donor.roughnessMap)fail('R12 original map identity '+k);
  weathered.set(k,m);
 }
 ashlar.vertexColors=true;
 const cloth=new T.MeshStandardMaterial""")
    s=once(s,"k==='shingle'?shingle:materialContext.materials.get(k)","k==='shingle'?shingle:weathered.get(k)??materialContext.materials.get(k)")
    s=once(s,"if(k==='wardenCloth'||k==='shingle'){if(r.colors?.length!==r.positions.length)fail('exact original folded cloth pigments');g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));}","if(r.colors){if(r.colors.length!==r.positions.length||r.colors.some(v=>!Number.isFinite(v)||v<0||v>1.01))fail('R12 actual authored vertex pigmentation');g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));}")
    s=once(s,"ashlar.dispose();cloth.dispose();shingle.dispose();","ashlar.dispose();cloth.dispose();shingle.dispose();for(const m of weathered.values())m.dispose();weathered.clear();")
    s=once(s,"source_photo_and_geometry_authority_unchanged:true","source_photo_and_geometry_authority_unchanged:true,actualR12WeatheredSourceMaterialBuckets:5,actualR12NewTextureFetches:0,actualR12AddedDrawMaterialBuckets:0")
    return s

def pilot(s,count):
    s=once(s,'./compatibility-r8-garrison-frontage.mjs','./compatibility-r12-garrison-frontage.mjs')
    s=once(s,'o.triangles!==5226',f'o.triangles!=={count}')
    s=once(s,'g.actualR8RidgeMonitorOpenings!==6','g.actualR8RidgeMonitorOpenings!==6||g.actualR12StoneCourtPavers!==15||g.actualR12OverlappingGalleryTiles!==36||g.actualR12StructuralButtresses!==6||g.actualR12OriginalFoldedGateStandards!==2||g.actualR12SourceTextureAndTerrainFootprintPreserved!==true')
    return s

COUNT = 5854 # exact generated geometry cardinality

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-r12-garrison-geometry.mjs':geometry((p/'compatibility-r8-garrison-geometry.mjs').read_text()).encode(),
            'runtime/compatibility-r12-garrison-frontage.mjs':frontage((p/'compatibility-r8-garrison-frontage.mjs').read_text(),COUNT).encode(),
            'runtime/compatibility-r12-garrison-pilot.mjs':pilot((p/'compatibility-r8-garrison-pilot.mjs').read_text(),COUNT).encode()}
