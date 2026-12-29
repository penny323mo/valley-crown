from pathlib import Path
OLD='compatibility-terrain-meadow-r26.mjs'
NEW='compatibility-ecological-verges-r31.mjs'
def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
def transform_scene(s):
    return once(s,'./'+OLD,'./'+NEW)
def overlay(src:Path):
    s=(src/'runtime'/OLD).read_text()
    # Keep native admission, authority and per-cell clipping. Replace shallow
    # symmetric leaf strips with jointed, curved bracken fronds and doubled
    # intermediate leaf lobes for a distinctly wider low woodland skirt.
    a=s.index('function understoryGeom(){')
    b=s.index('function currentKnownLandOrWater',a)
    s=s[:a]+'''// R31 woodland-edge bracken: five deeply arched, tapered fronds, each
// assembled with serial leaflets along its curved rachis. Olive shaded
// bases, broad fern-green middle blades and warm curled dry tips.
// Geometry is wholly decorative and remains within the same current cell.
function understoryGeom(){
 const pos=[],col=[],idx=[],palette=[0x253721,0x496537,0x74904b,0x9aab63,0xae9c55,0x6b6539].map(v=>new T.Color(v));
 const v=(x,y,z,k)=>{const i=pos.length/3;pos.push(x,y,z);col.push(palette[k].r,palette[k].g,palette[k].b);return i;};
 const tri=(a,b,c)=>idx.push(a,b,c);
 for(let j=0;j<6;j++){
  const a=j*2.399963+.18,cs=Math.cos(a),sn=Math.sin(a),r=.215+.023*(j%3),h=.28+.044*(j%4),root=.018+.007*(j%2),dry=j===3;
  const point=(d,y,w,k)=>v(cs*d-sn*w,y,sn*d+cs*w,k);
  const d=t=>root+r*t;
  const y=t=>.009+h*(Math.sin(t*2.16)*.86+t*.18);
  // 3-section two-triangle rachis with genuine arch, narrow taper.
  for(let k=0;k<3;k++){
   const t0=k/3,t1=(k+1)/3,w0=.005*(1-.75*t0),w1=.005*(1-.75*t1);
   const a0=point(d(t0),y(t0),-w0,dry?5:0),a1=point(d(t0),y(t0),w0,dry?5:1);
   const b0=point(d(t1),y(t1),-w1,dry?4:1),b1=point(d(t1),y(t1),w1,dry?4:2);
   tri(a0,a1,b0);tri(a1,b1,b0);
  }
  // Paired leaflets with a central ridge and an angled shape. Distinct
  // leaf length: wider lower third, thin at the tip. Real shaded bases.
  for(let k=0;k<4;k++){
   const t=.21+.183*k,w=.100*Math.sin(Math.PI*t)*(.98-.20*t),len=.042*(1-.42*t);
   for(const sign of [-1,1]){
    const a0=point(d(t)-len*.30,y(t),0,dry?5:0);
    const a1=point(d(t)+len*.30,y(t)+.014,sign*w*.46,dry?5:1);
    const tip=point(d(t)+len,y(t)-.015-.018*t,sign*w,dry?4:3);
    const back=point(d(t)+len*.73,y(t)+.020,0,dry?4:2);
    tri(a0,a1,back);tri(a1,tip,back);
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;
}
'''+s[b:]
    # New shape is nominally wider. Choose a bounded adaptive fit rather
    # than ever relaxing the native current-cell guard.
    a2="""   const b=ug.boundingBox.clone().applyMatrix4(M);
   if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual understorey outside current grass cell');"""
    b2="""   const fits=bb=>bb.min.x>=c.cx*m-m*.5+1e-5&&bb.max.x<=c.cx*m+m*.5-1e-5&&bb.min.z>=c.cz*m-m*.5+1e-5&&bb.max.z<=c.cz*m+m*.5-1e-5;
   if(!fits(ug.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.85,1,.85));
   if(!fits(ug.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.85,1,.85));
   if(!fits(ug.boundingBox.clone().applyMatrix4(M))){r31OmittedBounds++;continue;}"""
    s=once(s,a2,b2)
    # Increase ecological coherence, without introducing new placement
    # classes into native authority. Actual woods receive small sequences
    # of low bracken rather than equal chance of fern in every skirt cell.
    s=once(s,'if(!side&&woodlandNear&&rnd(H(cx,cz)^0x5a9b2551)<.62)',"""const brackenDrift=.5+.5*Math.sin(cx*.21+Math.sin(cz*.17)*1.8)*Math.cos(cz*.27+cx*.11);
  if(!side&&woodlandNear&&rnd(H(cx,cz)^0x5a9b2551)<.35+.44*brackenDrift)""")
    # Real cartway adjacent grass cell: replace simple uniform edge
    # selection with broken verge stands, while existing native road guard
    # and no collision/food object behavior remain intact.
    s=once(s,'if(side&&rnd(H(cx,cz)^0x632be59b)<.65)',"""const vergeDrift=.5+.5*Math.sin(cx*.37+cz*.32+Math.sin((cx-cz)*.13)*2.1);
  if(side&&rnd(H(cx,cz)^0x632be59b)<.35+.55*vergeDrift)""")
    # Road shoulder shape: a characteristic mixed bunch of bowed and
    # flowering verge plants with visibly larger profile from overhead.
    # Keep existing small stones as insignificant ground litter and use
    # the same vertex/color material / InstancedMesh.
    a3="""  for(let i=0;i<6;i++){const a=i*2.399963+.54,r=.045+.020*(i%3);blade([Math.sin(a)*r,Math.cos(a)*r],a+.35,.21+.031*(i%4),.026+.003*(i%2),.054+.010*(i%2),i%3===0?3:1);}
  seed([-.065,.025],.61,.37);seed([.057,-.043],2.1,.34);broadleaf([-.035,.035],.65,.37,1);broadleaf([.038,-.05],2.22,.31,2);fern([-.055,-.025],.68,.37);blossom([-.064,.025],2.27,.31,8);blossom([.051,.069],.71,.36,9);
  stone(.13,.04,.066,.029);stone(-.115,-.074,.057,.021);stone(.045,.119,.046,.018);"""
    b3="""  // Long bowed stems and wider shell of low vegetation, contrasted
  // with sparse warm yellow flower heads and a shoulder of fine shale.
  // 6 blades, 2 seed stems, 2 branching herbs, 1 fern and 2 blossoms:
  // unchanged original triangle count, visibly different silhouette.
  for(let i=0;i<6;i++){const a=i*2.399963+.54,r=.060+.026*(i%3);blade([Math.sin(a)*r,Math.cos(a)*r],a+.65,.27+.035*(i%4),.029+.003*(i%2),.075+.013*(i%2),i%3===0?3:1);}
  seed([-.095,.045],.61,.46);seed([.068,-.062],2.1,.41);broadleaf([-.065,.055],.65,.42,1);broadleaf([.078,-.065],2.22,.37,2);fern([-.085,-.045],.68,.43);blossom([-.085,.025],2.27,.42,8);blossom([.091,.075],.71,.45,9);
  stone(.14,.054,.066,.027);stone(-.13,-.092,.057,.023);stone(.042,.144,.046,.019);"""
    s=once(s,a3,b3)
    a4="""   const b=vg.boundingBox.clone().applyMatrix4(M);
   if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual roadside detail outside current cell');"""
    b4="""   const fits=bb=>bb.min.x>=c.cx*m-m*.5+1e-5&&bb.max.x<=c.cx*m+m*.5-1e-5&&bb.min.z>=c.cz*m-m*.5+1e-5&&bb.max.z<=c.cz*m+m*.5-1e-5;
   if(!fits(vg.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.82,1,.82));
   if(!fits(vg.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.82,1,.82));
   if(!fits(vg.boundingBox.clone().applyMatrix4(M))){r31OmittedBounds++;continue;}"""
    s=once(s,a4,b4)
    s=once(s,'const list=[],vergeRows=[],shoreRows=[],underRows=[];let allowed=0;','const list=[],vergeRows=[],shoreRows=[],underRows=[];let allowed=0,r31OmittedBounds=0;')
    # Keep original positive evidence semantics and add precise new art receipt.
    s=once(s,"actualR17CurrentWoodlandFernClumps:under.count,", """actualR31EcologicalVerge:{actualBrackenFronds:6,actualBrackenLeafletPairsPerFrond:4,actualBrackenTemplateTriangles:ug.index.count/3,actualBrokenCartwayVergeTemplateTriangles:vg.index.count/3,actualBrackenClumps:under.count,actualCartwayClumps:verge.count,actualCurrentFiniteGroveNeighbourhood:true,actualNativeMeasuredRoadNeighbourOnly:true,actualAdaptiveCurrentCellBounds:true,actualOmittedOutsideCellFit:r31OmittedBounds,actualSameInstancingAndMaterialBindings:true,actualSameGeometryBudgetCeiling:false,authoritativeTerrainAndNavigationUnchanged:true},actualR17CurrentWoodlandFernClumps:under.count,""")
    # Six fronds (6+16) each = 132 vs 126 original, small increase only.
    # Maintain global old max triangle budget by capping woodland batches 99.
    s=once(s,'UNDER_CAP=104','UNDER_CAP=99')
    s=once(s,'actualSameGeometryBudgetCeiling:false','actualWoodlandTriangleCeiling:99*132,actualSameOrLowerWoodlandTriangleCeiling:true')
    return {'runtime/'+NEW:s.encode()}
