"""R17 connected meadow, visibly differentiated native cart track and woodland skirt.
Adds no gameplay geometry, modifies no collision/stock/visibility authority.
Same licensed textures/texture bindings/fetches; only admitted visual surface and
bounded low cosmetic fern polygons in already-known ordinary grass cells.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R17 terrain exact anchor "+a[:90]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-terrain-meadow-r16.mjs','./compatibility-terrain-meadow-r17.mjs')

def transform_terrain(s):
    # Promote broad connected field-scale sward rather than noisy small spots.
    # Same source-authoritative wet/fallow data; no false hydrology or new paths.
    changes=[
    ("./compatibility-forest-floor-r15.mjs","./compatibility-forest-floor-r17.mjs"),
    ('const warp=vec2(n(q.mul(.118).add(vec2(7.2,3.1))),n(q.mul(.137).add(vec2(2.3,15.7)))).sub(.5).mul(3.85);','const warp=vec2(n(q.mul(.083).add(vec2(7.2,3.1))),n(q.mul(.097).add(vec2(2.3,15.7)))).sub(.5).mul(5.10);'),
    ('const broadWet=n(w.mul(.143).add(vec2(8.9,1.7)));','const broadWet=n(vec2(w.x.mul(.075),w.y.mul(.115)).add(vec2(8.9,1.7)));'),
    ('const midWet=n(w.mul(.40).add(vec2(3.3,9.1)));','const midWet=n(w.mul(.265).add(vec2(3.3,9.1)));'),
    ('const moisture=clamp(broadWet.mul(.46).add(midWet.mul(.36)).add(smallWet.mul(.18)).add(D.b.mul(.28)).sub(D.a.mul(.18)),0,1);','const moisture=clamp(broadWet.mul(.63).add(midWet.mul(.26)).add(smallWet.mul(.11)).add(D.b.mul(.28)).sub(D.a.mul(.18)),0,1);'),
    ('const damp=smoothstep(.18,.82,moisture.add(edge));','const damp=smoothstep(.27,.67,moisture.add(edge));'),
    ('const dry=smoothstep(.16,.86,float(1).sub(moisture).add(edge).add(D.a.mul(.07))).mul(float(1).sub(damp.mul(.60)));','const dry=smoothstep(.36,.82,float(1).sub(moisture).add(edge).add(D.a.mul(.07))).mul(float(1).sub(damp.mul(.77)));'),
    ('const moss=color(new T.Color().setRGB(.237,.378,.208,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.190,.334,.169,T.SRGBColorSpace));'),
    ('const graze=color(new T.Color().setRGB(.353,.468,.236,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.385,.477,.253,T.SRGBColorSpace));'),
    ('const straw=color(new T.Color().setRGB(.546,.489,.300,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.611,.528,.322,T.SRGBColorSpace));'),
    ('const marshGrass=color(new T.Color().setRGB(.282,.419,.244,T.SRGBColorSpace));','const marshGrass=color(new T.Color().setRGB(.238,.394,.208,T.SRGBColorSpace));'),
    ('const lowland=smoothstep(.38,.72,broadWet.mul(.68).add(midWet.mul(.32))).mul(damp);','const lowland=smoothstep(.38,.73,broadWet.mul(.82).add(midWet.mul(.18))).mul(damp);'),
    ('let pasture=mix(mix(graze,moss,damp.mul(.77)),straw,dry.mul(.65));','let pasture=mix(mix(graze,moss,damp.mul(.92)),straw,dry.mul(.91));'),
    ('pasture=mix(pasture,marshGrass,lowland.mul(.26));','pasture=mix(pasture,marshGrass,lowland.mul(.58));'),
    ('pasture=mix(pasture,photoHue,.38);','pasture=mix(pasture,photoHue,.30);'),
    ('pasture=mix(pasture,exposedSoil,naturalScuff.mul(.41));','pasture=mix(pasture,exposedSoil,naturalScuff.mul(.56));'),
    # Strongly differentiate genuine tread/center/edge channels, restoring
    # worn earth and occasional gravel rather than uniform brown strip.
    ('const pale=color(new T.Color().setRGB(.687,.623,.508,T.SRGBColorSpace));','const pale=color(new T.Color().setRGB(.727,.669,.537,T.SRGBColorSpace));'),
    ('const packed=color(new T.Color().setRGB(.286,.233,.169,T.SRGBColorSpace));','const packed=color(new T.Color().setRGB(.236,.196,.139,T.SRGBColorSpace));'),
    ('const wornCenter=mix(roadSurface,photoBody,.22).mul(float(1).add(fineGrit));','const wornCenter=mix(roadSurface,photoBody,.38).mul(float(1).add(fineGrit.mul(1.6)));'),
    ('const wheelSoil=mix(rutSoil,wornCenter,.15);','const wheelSoil=mix(rutSoil,wornCenter,.075);'),
    ('const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.96,.85)),.49);','const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.10,.99,.83)),.62);'),
    ('tone=mix(tone,mix(pale,wornCenter,.51),gravelCrown.mul(gritPatch).mul(.41));','tone=mix(tone,mix(pale,wornCenter,.42),gravelCrown.mul(gritPatch).mul(.73));'),
    ('tone=mix(tone,dustyRim,rimCov.mul(float(.24).add(raggedness.mul(.27)).add(rimBreak.mul(.13))));','tone=mix(tone,dustyRim,rimCov.mul(float(.36).add(raggedness.mul(.32)).add(rimBreak.mul(.17))));'),
    ('tone=mix(tone,wheelSoil,wheelCov.mul(float(.84).add(raggedness.mul(.14))));','tone=mix(tone,wheelSoil,wheelCov.mul(float(.87).add(raggedness.mul(.13))));'),
    ('const erodedMargin=sideCov.mul(float(1).sub(bedCore)).mul(smoothstep(.09,.31,shoulderLum));','const erodedMargin=sideCov.mul(float(1).sub(bedCore)).mul(smoothstep(.065,.34,shoulderLum));'),
    ('tone=mix(tone,field.mul(vec3(.81,.89,.66)),erodedMargin.mul(.56));','tone=mix(tone,field.mul(vec3(.87,.97,.62)),erodedMargin.mul(.71));'),
    # Only existing actual native cross-section elevation, relief derivative
    # still constrained by exact present neighbour authority.
    ('r.r.mul(.040).add(r.b.mul(.012)).sub(r.g.mul(.029)).sub(r.a.mul(.036))','r.r.mul(.054).add(r.b.mul(.010)).sub(r.g.mul(.035)).sub(r.a.mul(.043))'),
    # Woodland transition from rain-dark humus to patchy lush fringe.
    ('const mossFringe=woodlandShade.mul(float(1).sub(woodlandRoots)).mul(smoothstep(.06,.85,woodlandWeight));','const mossFringe=woodlandShade.mul(float(1).sub(smoothstep(.15,.70,woodlandRoots))).mul(smoothstep(.025,.58,woodlandWeight));'),
    ('const fernMoss=tone.mul(vec3(.83,.91,.71));','const fernMoss=tone.mul(vec3(.65,.85,.53));'),
    ('const litterCov=smoothstep(.04,.94,woodlandWeight).mul(.73).mul(smoothstep(.028,.25,lum(W)).mul(.47).add(.53));','const litterCov=smoothstep(.08,.91,woodlandWeight).mul(.84).mul(smoothstep(.028,.25,lum(W)).mul(.39).add(.61));'),
    ('tone=mix(tone,fernMoss,mossFringe.mul(.39));','tone=mix(tone,fernMoss,mossFringe.mul(.73));'),
    ('tone=tone.mul(float(1).sub(woodlandShade.mul(.18).mul(dapple)));','tone=tone.mul(float(1).sub(woodlandShade.mul(.26).mul(dapple)));'),
    ('actualPhotoWeight:.38,actualR16Landscape:', 'actualPhotoWeight:.30,actualR17Landscape:{actualWorldScaleConnectedSward:true,actualBroadAnisotropicFieldScales:[.075,.115],actualNativeCartGravelCrownAndCompactWheelRuts:true,actualNativeOnlyRoadRelief:true,actualConnectedRealWoodlandSkirt:true,actualSamePhotoAndNativePaintMasks:true,noNewTextureReads:true,noDisplacement:true},actualR16Landscape:'),
    ]
    for a,b in changes:s=once(s,a,b)
    return s

def floor(s):
    # Broader *material* footprint from actual rendered crowns. The exact
    # current ordinary-land support and paid/road/court/known guards remain.
    for a,b in (
      ('const wind=.08*Math.sin(dx*4.1+dz*2.9)+.09*Math.cos(dx*1.7-dz*3.1);','const wind=.13*Math.sin(dx*2.1+dz*1.6)+.07*Math.cos(dx*.8-dz*2.7);'),
      ('const shade=(1-smooth(.12,1.56,c+wind))*.78;','const shade=(1-smooth(.22,1.96,c+wind))*.84;'),
      ('const fall=(1-smooth(.18,1.62,c-wind*1.9))*.76;','const fall=(1-smooth(.23,2.03,c-wind*1.55))*.79;'),
      ('-2,hiX=Math.max(...a.cells.map(c=>c[0]))+2','-3,hiX=Math.max(...a.cells.map(c=>c[0]))+3'),
      ('-2,hiZ=Math.max(...a.cells.map(c=>c[1]))+2','-3,hiZ=Math.max(...a.cells.map(c=>c[1]))+3'),
      ('extentFeather=smooth(0,.94,extentEdge),grain=.72+.18*drift+.10*scatter','extentFeather=smooth(0,1.24,extentEdge),grain=.68+.19*drift+.13*scatter'),
      ('actualR15ExactRootAndSupportAuthorityRetained:true,','actualR15ExactRootAndSupportAuthorityRetained:true,actualR17ConnectedWoodlandSurface:true,actualR17FullCurrentCosmeticSupportOnly:true,'),
    ):s=once(s,a,b)
    return s

def meadow(s):
    # Add real 3D sparse fern/low shrub understorey exclusively next to
    # known finite wood masks. Not extra tree/stock: 0.22–0.48m high and
    # constrained within exact current ordinary grass and outside occupancy.
    s=once(s,'SHORE_CAP=72,key=','SHORE_CAP=72,UNDER_CAP=104,key=')
    s=once(s,'function currentKnownLandOrWater(t,x,z){','''function understoryGeom(){
 const pos=[],col=[],idx=[],palette=[0x294425,0x43652d,0x668843,0x849d50,0x9fba69].map(v=>new T.Color(v));
 function v(x,y,z,k){const i=pos.length/3;pos.push(x,y,z);col.push(palette[k].r,palette[k].g,palette[k].b);return i;}
 for(let j=0;j<7;j++){
  const a=j*2.399963,cs=Math.cos(a),sn=Math.sin(a),r=.10+.024*(j%4),h=.27+.025*(j%3);
  const p=(d,y,w,k)=>v(cs*d-sn*w,y,sn*d+cs*w,k);
  const b=p(0,.006,-.006,0);p(0,.006,.006,0);p(r*.74,h,.003,1);p(r*.74,h,-.003,1);idx.push(b,b+1,b+2,b,b+2,b+3);
  for(let k=0;k<4;k++){
   const f=(k+1)/5,d=r*f,y=h*Math.sin(f*1.55),leaf=.081*(1-f*.50),len=.045*(1-f*.35);
   for(const sign of [-1,1]){
    const z=p(d-.010,y,0,0);p(d,y+.024,sign*leaf*.50,2);p(d+len,y+.045,sign*leaf,3);p(d+len*.56,y+.022,0,1);idx.push(z,z+1,z+2,z,z+2,z+3);
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;
}
function currentKnownLandOrWater(t,x,z){''')
    s=once(s,"let lastArt=null,lastFog=null,lastBlock=null,lastSession=null,last=null;","""const ug=understoryGeom(),um=mat.clone(),under=new T.InstancedMesh(ug,um,UNDER_CAP);
 under.name='actual-current-woodland-skirt-fern';under.count=0;under.frustumCulled=false;under.castShadow=false;under.receiveShadow=true;under.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(under);
 let lastArt=null,lastFog=null,lastBlock=null,lastSession=null,last=null;""")
    # Include authoritative wood footprint identity in cache key (stock
    # changes without occupancy changes must invalidate).
    s=once(s,"const block=blockCells(s),blockKey=[...block].sort().join('|'),fog=","""const block=blockCells(s),woodCells=new Set();const stockRows=s.stock_art_current?.schema==='vc-r188-current-stock-art/1'?s.stock_art_current.rows??[]:[];
  // Require actual currently finite native wood stock identity and matching
  // whole-current footprint; unlike a decorative ambient forest, no unseen
  // stock positions or arbitrary resource masks can influence this geometry.
  for(const a of stockRows){const n=s.stocks.find(v=>v.id===a.id);
   if(!n||n.kind!==1||a.kind!==1||n.left!==a.left||a.left<=0||n.owner!==a.owner||!Array.isArray(a.cells)||![9,25].includes(a.cells.length)||new Set(a.cells.map(c=>Array.isArray(c)?key(...c):'')).size!==a.cells.length||!a.cells.every(c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger)&&curr(t,...c)))continue;
   if(!Array.isArray(n.cell)||!Array.isArray(a.cell)||n.cell[0]!==a.cell[0]||n.cell[1]!==a.cell[1])continue;
   for(const c of a.cells)woodCells.add(key(...c));
  }
  const woodSkirt=new Set();for(const c of woodCells){const [cx,cz]=c.split(',').map(Number);for(let zz=-3;zz<=3;zz++)for(let xx=-3;xx<=3;xx++)if(xx*xx+zz*zz<=10)woodSkirt.add(key(cx+xx,cz+zz));}
  const blockKey=[...block].sort().join('|')+';wood:'+ [...woodCells].sort().join('|'),fog=""")
    s=once(s,"const list=[],vergeRows=[],shoreRows=[];let allowed=0;","const list=[],vergeRows=[],shoreRows=[],underRows=[];let allowed=0;")
    s=once(s,"if(!interior)continue;allowed++;const side=road(x-1,z)||road(x+1,z)||road(x,z-1)||road(x,z+1),score=rnd(H(cx,cz)),lush=D[i+2]/255;","""if(!interior)continue;allowed++;const side=road(x-1,z)||road(x+1,z)||road(x,z-1)||road(x,z+1),score=rnd(H(cx,cz)),lush=D[i+2]/255;
  const woodlandNear=woodSkirt.has(key(cx,cz));
  if(!side&&woodlandNear&&rnd(H(cx,cz)^0x5a9b2551)<.62){underRows.push({cx,cz,score:rnd(H(cx,cz)^0x107e42ad)});continue;}""")
    s=once(s,"shore.instanceMatrix.needsUpdate=true;last={","""shore.instanceMatrix.needsUpdate=true;
  underRows.sort((a,b)=>a.score-b.score||a.cz-b.cz||a.cx-b.cx);under.count=0;
  for(const c of underRows.slice(0,UNDER_CAP)){
   const h=H(c.cx,c.cz),m=t.cell_m,k=.80+rnd(h^0x19c2f345)*.44,p=new T.Vector3(c.cx*m,.015,c.cz*m),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),rnd(h^0x2fdb62a1)*Math.PI*2),M=new T.Matrix4().compose(p,q,new T.Vector3(k,k,k));
   const b=ug.boundingBox.clone().applyMatrix4(M);
   if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual understorey outside current grass cell');
   under.setMatrixAt(under.count++,M);
  }
  under.instanceMatrix.needsUpdate=true;last={""")
    s=s.replace("mesh.count=verge.count=shore.count=0;lastArt=null;","mesh.count=verge.count=shore.count=under.count=0;lastArt=null;")
    s=once(s,"actualTriangles:(mesh.count*g.index.count+verge.count*vg.index.count+shore.count*sg.index.count)/3,drawBatches:Number(mesh.count>0)+Number(verge.count>0)+Number(shore.count>0),","actualR17CurrentWoodlandFernClumps:under.count,actualR17FiniteCurrentWoodlandSkirtOnly:true,actualR17SkirtNoStockOrCollision:true,actualTriangles:(mesh.count*g.index.count+verge.count*vg.index.count+shore.count*sg.index.count+under.count*ug.index.count)/3,drawBatches:Number(mesh.count>0)+Number(verge.count>0)+Number(shore.count>0)+Number(under.count>0),")
    s=once(s,"actualMaxInstances:CAP+VERGE_CAP+SHORE_CAP","actualMaxInstances:CAP+VERGE_CAP+SHORE_CAP+UNDER_CAP")
    s=once(s,"shore.removeFromParent();mesh.dispose();verge.dispose();shore.dispose();g.dispose();vg.dispose();sg.dispose();mat.dispose();vm.dispose();sm.dispose();","shore.removeFromParent();under.removeFromParent();mesh.dispose();verge.dispose();shore.dispose();under.dispose();g.dispose();vg.dispose();sg.dispose();ug.dispose();mat.dispose();vm.dispose();sm.dispose();um.dispose();")
    return s

def overlay(p):
    p=Path(p)/"runtime"
    return {
      "runtime/compatibility-terrain-meadow-r17.mjs":meadow((p/"compatibility-terrain-meadow-r16.mjs").read_text()).encode(),
      "runtime/compatibility-forest-floor-r17.mjs":floor((p/"compatibility-forest-floor-r15.mjs").read_text()).encode(),
    }
