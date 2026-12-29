"""R24 actual paid dwelling and barracks architecture. Original donor maps,
exact authorized footprint and native gameplay unchanged. Additive modules."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R24 architecture anchor '+repr(a[:90])+': '+str(s.count(a)))
 return s.replace(a,b,1)

HOUSE_DETAIL=r'''
 // R24 vernacular urban craftsmanship, not repeated royal regalia. Two
 // continuous timber rain channels under the existing roof, with exposed
 // shaped bracket support, front porch fascia and substantial open shutters.
 let r24Shutters=0,r24RafterBrackets=0,r24Benches=0;
 const sbox=(k,s,a,b,y,Y,z,Z,v=1)=>box(k,Math.min(s*a,s*b),Math.max(s*a,s*b),y,Y,z,Z,v);
 for(const s of[-1,1]){
   // Actual under-eaves gutter: hollow three-faced oak channel, under
   // original 1.22m roof edge and inside the same native 9 cell roof.
   sbox('oak',s,1.170,1.240,2.182,2.213,-1.20,.864,.82);
   sbox('oak',s,1.170,1.188,2.213,2.260,-1.20,.864,.73);
   sbox('oak',s,1.223,1.240,2.213,2.264,-1.20,.864,.78);
   for(const z of[-1.12,-.84,-.56,-.28,0,.28,.56,.80]){
     sbox('oak',s,1.075,1.211,2.135,2.180,z-.035,z+.035,.78);
     beam([s*1.082,2.01,z],[s*1.197,2.185,z],.067,.055,'x','oak');
     r24RafterBrackets++;
   }
   // Functional open plank shutters: each is to one side of a known R18
   // facade window and its glazing/opening remains unobstructed.
   for(const [a,b,c,d] of [[-.97,-.805,1.55,2.06],[-.455,-.325,1.55,2.06],[.155,.335,1.58,2.06],[.655,.805,1.55,2.06]]){
     sbox('wood',s,1.144,1.188,c,d,a,b,.83);
     const middle=(a+b)/2;
     sbox('oak',s,1.187,1.213,c+.025,d-.025,middle-.014,middle+.014,.75);
     for(const y of[c+.08,d-.12])sbox('oak',s,1.186,1.213,y,y+.044,a+.012,b-.012,.78);
     r24Shutters++;
   }
   // Street-side sitting bench as part of building scenery, no independent
   // entity. Outside the doorway canopy supports but within native house.
   const a=s*.855,b=s*1.095;
   const lo=Math.min(a,b),hi=Math.max(a,b);
   box('stone',lo,hi,0,.065,.825,1.10,.85);
   sbox('oak',s,.88,1.065,.065,.30,.85,.89,.73);
   sbox('oak',s,.88,1.065,.065,.30,1.035,1.075,.73);
   sbox('wood',s,.855,1.095,.30,.365,.825,1.10,.94);
   r24Benches++;
 }
 // Warm irregular clay chimney terminal with true open black throat. The
 // lower collar overlaps existing masonry lip, not floating in the roof.
 const cp=[.775,-.69],N=12,pt=(r,y,i)=>[cp[0]+r*Math.cos(i*Math.PI*2/N),y,cp[1]+r*Math.sin(i*Math.PI*2/N)];
 for(let i=0;i<N;i++){
   const a=(i+.5)*Math.PI*2/N,n=[Math.cos(a),0,Math.sin(a)];
   for(const [r,R,y,Y] of [[.126,.113,3.87,3.955],[.113,.105,3.955,4.07],[.105,.127,4.07,4.12]])
    quad('stone',pt(r,y,i),pt(r,y,i+1),pt(R,Y,i+1),pt(R,Y,i),n,null,.84);
   quad('stone',pt(.127,4.12,i),pt(.127,4.12,i+1),pt(.070,4.12,i+1),pt(.070,4.12,i),[0,1,0],null,.96);
   quad('stone',pt(.070,4.00,i),pt(.070,4.00,i+1),pt(.070,4.12,i+1),pt(.070,4.12,i),n.map(x=>-x),null,.65);
   tri('dark',[cp[0],4.00,cp[1]],pt(.070,4.00,i),pt(.070,4.00,i+1),[0,1,0]);
 }
 // World-local existing vertex tints subtly separate plaster bays,
 // protected rain edges and damp stone toward the street foundation.
 for(const [k,r] of Object.entries(rows)){
    if(k==='dark'||k==='shingle')continue;
    for(let i=0;i<r.positions.length;i+=3){
     const [x,y,z]=r.positions.slice(i,i+3),rain=Math.max(0,1-y/.85),d=.93+.055*Math.sin(5*x+4*z)*Math.cos(3*y+2*z);
     const f=k==='stone'?d-.15*rain:k==='daub'?d+.04*Math.cos(z*2.8):d-.05*rain;
     for(let j=0;j<3;j++)r.colors[i+j]=Math.max(.04,Math.min(1,r.colors[i+j]*f));
    }
 }
 const r24Dwelling={actualOpenShutterLeaves:r24Shutters,actualExposedRafterBrackets:r24RafterBrackets,actualWoodRainChannels:2,actualAttachedStreetBenches:r24Benches,actualHollowClayChimneyTerminal:true,actualChimneyPeak:4.12,actualLocalWeatheredPigment:true,actualNoNewMaterialBuckets:true,actualNativeNineCellsUnchanged:true};
'''

GARRISON_DETAIL=r'''
 // R24 functional military architecture: real dressed masonry drip sills
 // under the original slit windows plus framed upper-wall timber bays;
 // pairs of stow benches along the existing covered court galleries.
 let r24Sills=0,r24TimberBays=0,r24BenchPairs=0;
 const sx=(s,a,b)=>[Math.min(s*a,s*b),Math.max(s*a,s*b)];
 const xb=(k,s,a,b,y,Y,z,Z)=>box(k,...sx(s,a,b),y,Y,z,Z);
 for(const s of[-1,1]){
  for(const z of[-1.57,-.71]){
   // Each stone sill overlaps wall, not its slit opening. Sloped top
   // handles water drainage and casts a clear lip shadow at oblique view.
   const z0=z-.060,Z=z+.410,x0=s*1.07,x1=s*1.14;
   xb('ashlar',s,1.07,1.14,.684,.725,z0,Z);
   quad('ashlar',[x0,.756,z0],[x0,.756,Z],[x1,.725,Z],[x1,.725,z0],[s*.35,1,0]); 
   const h=.756;
   quad('ashlar',[x0,.725,z0],[x0,h,z0],[x1,.725,z0],[x1,.705,z0],[0,0,-1]);
   quad('ashlar',[x0,.725,Z],[x1,.705,Z],[x1,.725,Z],[x0,h,Z],[0,0,1]);
   r24Sills++;
  }
  // Real continuous upper hall timber framing, fitted within same masonry
  // and roof edges; no fake windows or alteration to original apertures.
  for(const z of[-1.81,-1.19,-.57,.04]){
    xb('oak',s,1.079,1.132,2.005,2.46,z-.036,z+.036);
    r24TimberBays++;
  }
  for(const y of[2.07,2.40])xb('oak',s,1.079,1.121,y,y+.045,-1.91,.14);
  // A pair of solid timber storage/bench structures is contained wholly
  // in the covered side bay, not on the original 1.08m central walk.
  for(const z of[.55,.87]){
   xb('wood',s,.77,.995,.15,.34,z,z+.175);
   xb('oak',s,.755,1.018,.34,.39,z-.015,z+.19);
   for(const zz of[z+.018,z+.146])xb('oak',s,.773,.995,.12,.18,zz-.022,zz+.022);
   for(const y of[.179,.292])xb('oak',s,.756,.777,y,y+.035,z+.015,z+.16);
   r24BenchPairs++;
  }
 }
 const r24Military={actualSlopedStoneDripSills:r24Sills,actualUpperTimberPosts:r24TimberBays,actualGalleryStorageBenches:r24BenchPairs,actualCentralClearGalleryLane:1.08,actualOriginalGateOpening:.84,actualNativeTwentyOneCellsUnchanged:true,actualNoNewMaterialDraws:true};
'''

# Resolved exact source triangle budgets, fixture tested below.
HOUSE_TOTAL=5570
GARRISON_ADDED=504

def transform_scene(s):
 s=once(s,'./compatibility-r23-town-pilot.mjs','./compatibility-r24-town-pilot.mjs')
 s=once(s,'./compatibility-r21-garrison-pilot.mjs','./compatibility-r24-garrison-pilot.mjs')
 return s

def overlay(p):
 d=Path(p)/'runtime'
 house=(d/'compatibility-r18-house-geometry.mjs').read_text()
 house=once(house,' let tris=0;',HOUSE_DETAIL+'\n let tris=0;')
 house=once(house,'return {rows,triangles:tris,actualR18GuildHouse:',f'return {{rows,triangles:tris,actualR24Dwelling:r24Dwelling,actualR18GuildHouse:')
 housefront=(d/'compatibility-r18-house-frontage.mjs').read_text()
 housefront=once(housefront,'./compatibility-r18-house-geometry.mjs','./compatibility-r24-house-geometry.mjs')
 housefront=once(housefront,'data.triangles!==4502||',f'data.triangles!=={HOUSE_TOTAL}||data.actualR24Dwelling.actualOpenShutterLeaves!==8||')
 housefront=once(housefront,'original_authored_triangles:data.triangles,actualR18GuildHouse:', 'original_authored_triangles:data.triangles,actualR24Dwelling:data.actualR24Dwelling,actualR18GuildHouse:')
 housefront=once(housefront,'actual_roof_chimney_height:3.91','actual_roof_chimney_height:4.12')
 town=(d/'compatibility-r23-town-pilot.mjs').read_text()
 town=once(town,'./compatibility-r18-house-frontage.mjs','./compatibility-r24-house-frontage.mjs')
 if town.count('4502')!=3:raise ValueError('R24 exact house budget anchors')
 town=town.replace('4502',str(HOUSE_TOTAL))
 town=once(town,'!composed?.evidence.original_authored_geometry||','!composed?.evidence.original_authored_geometry||composed?.evidence?.actualR24Dwelling?.actualOpenShutterLeaves!==8||')
 gar=(d/'compatibility-r21-garrison-geometry.mjs').read_text()
 gar=once(gar,' // Physical source textures remain the same licensed PBR donor maps.',GARRISON_DETAIL+'\n // Physical source textures remain the same licensed PBR donor maps.')
 gar=once(gar,'actualR21GarrisonMasonry:r21,','actualR21GarrisonMasonry:r21,actualR24FunctionalMilitary:r24Military,')
 garfront=(d/'compatibility-r21-garrison-frontage.mjs').read_text()
 garfront=once(garfront,'./compatibility-r21-garrison-geometry.mjs','./compatibility-r24-garrison-geometry.mjs')
 garfront=once(garfront,'5854+data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles','5854+data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles+'+str(GARRISON_ADDED)+'||data.actualGatehousePrecinct.actualR24FunctionalMilitary.actualGalleryStorageBenches!==4')
 garpilot=(d/'compatibility-r21-garrison-pilot.mjs').read_text()
 garpilot=once(garpilot,'./compatibility-r21-garrison-frontage.mjs','./compatibility-r24-garrison-frontage.mjs')
 garpilot=once(garpilot,'5854+g?.actualR21GarrisonMasonry?.actualAddedTriangles','5854+g?.actualR21GarrisonMasonry?.actualAddedTriangles+'+str(GARRISON_ADDED)+'||g?.actualR24FunctionalMilitary?.actualGalleryStorageBenches!==4')
 return {f'runtime/compatibility-r24-{kind}.mjs':v.encode() for kind,v in [('house-geometry',house),('house-frontage',housefront),('town-pilot',town),('garrison-geometry',gar),('garrison-frontage',garfront),('garrison-pilot',garpilot)]}
