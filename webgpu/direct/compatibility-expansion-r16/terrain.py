"""R16 terrain ecology: natural sward clusters, mixed cart verges and current shore reeds.
Source assets and native terrain/fog authority remain unchanged.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R16 terrain exact anchor "+a[:95]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    for a,b in (
       ('./compatibility-terrain-meadow-r12.mjs','./compatibility-terrain-meadow-r16.mjs'),
       ('./compatibility-r14-woodland-ecology.mjs','./compatibility-r16-woodland-ecology.mjs'),
       ('./compatibility-native-water-r12.mjs','./compatibility-native-water-r16.mjs'),
    ): s=once(s,a,b)
    return s

def transform_terrain(s):
    # Replace harsh uniform grain with a physically plausible palette of green
    # turf and exposed thin dry grass. Same current-only masks, texture reads,
    # native paint and shadow/contact gates.
    for a,b in (
      ('const graze=color(new T.Color().setRGB(.376,.493,.272,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.353,.468,.236,T.SRGBColorSpace));'),
      ('const straw=color(new T.Color().setRGB(.515,.486,.303,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.546,.489,.300,T.SRGBColorSpace));'),
      ('pasture=pasture.mul(float(1).add(grain.mul(.54)).add(clumpDetail.mul(1.04)).add(fineDetail.mul(.76)));','pasture=pasture.mul(float(1).add(grain.mul(.62)).add(clumpDetail.mul(.88)).add(fineDetail.mul(.69)));'),
      ('pasture=mix(pasture,pasture.mul(vec3(1.18,1.12,.86)),grassThatch.mul(.38));','pasture=mix(pasture,pasture.mul(vec3(1.25,1.13,.79)),grassThatch.mul(.42));'),
      ('actualPhotoWeight:.38,actualR15Landscape:','actualPhotoWeight:.38,actualR16Landscape:{actualRebalancedGrassAndStraw:true,actualSameNativePaintMasksAndPhotoReads:true},actualR15Landscape:'),
    ): s=once(s,a,b)
    return s

def meadow(s):
    s=once(s,'const CAP=650,VERGE_CAP=180,key=','const CAP=650,VERGE_CAP=180,SHORE_CAP=72,key=')
    # Existing blade material: less chartreuse tips, deeper basal contact.
    s=once(s,'0x294b27,0x5c8539,0x91ae57,0xc0af6d,0xb1a161,0xe3d7ad,0x6f6a5a,0xb1a58f,0xdacf98,0xc3ad6c','0x33452a,0x607d3b,0x87a35c,0xa79b5e,0x897548,0xcab887,0x77705d,0xa49b86,0xd4c68e,0xc0a263')
    # Wider tussock silhouette and two tiers of leaves. Stay within conservative
    # old footprint: actual matrix bounds continue to enforce the current cell.
    s=once(s,'for(let i=0;i<10;i++){const a=i*2.399963+.21,r=.032+.020*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a+.39*Math.sin(i*1.78),.13+.047*(i%5),.019+.006*(i%3),.042+.021*(i%3),i%5===0?3:i%3?1:2);}','for(let i=0;i<12;i++){const a=i*2.399963+.21,r=.026+.018*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a+.39*Math.sin(i*1.78),.17+.046*(i%5),.019+.005*(i%3),.039+.017*(i%3),i%6===0?3:i%3?1:2);}')
    s=once(s,'seed([.013,-.035],1.21,.26);seed([-.052,.058],2.69,.22);broadleaf([.025,.026],1.31,.29,1);','seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.26);broadleaf([.025,.026],1.31,.30,1);')
    # New original geometry uses flattened lanceolate reed leaves and seed
    # spikes. No billboard, source fetch, extra shadow, or gameplay entity.
    s=once(s,'function vergeGeom(){return foliageGeometry(true);}', '''function vergeGeom(){return foliageGeometry(true);}
function shoreGeom(){
 const p=[],colors=[],idx=[],shade=[0x344b2b,0x59763c,0x829857,0xa6aa67,0x6c4934,0x987653].map(c=>new T.Color(c));
 const v=(x,y,z,c)=>{let k=p.length/3;p.push(x,y,z);colors.push(shade[c].r,shade[c].g,shade[c].b);return k;};
 for(let i=0;i<9;i++){
  const a=i*2.399963+.3,cs=Math.cos(a),sn=Math.sin(a),r=.035+.014*(i%3),x=cs*r,z=sn*r,h=.29+.037*(i%5),bend=.085+.009*(i%4),w=.019+.003*(i%3);
  const point=(y,d,u,c)=>v(x+cs*d-sn*u,y,z+sn*d+cs*u,c);
  const b=point(.006,0,-w,0);point(.006,0,w,0);point(h*.51,bend*.37,-w*.63,1);point(h*.51,bend*.37,w*.63,2);point(h,bend,0,3);
  idx.push(b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4);
 }
 for(let i=0;i<3;i++){
  const a=i*2.11+.9,cs=Math.cos(a),sn=Math.sin(a),x=cs*.06,z=sn*.06,h=.42+.05*i;
  for(let k=0;k<2;k++){const u=k*Math.PI*.5+a,c=Math.cos(u),s=Math.sin(u),b=v(x-c*.012,.005,z-s*.012,0);
   v(x+c*.012,.005,z+s*.012,0);v(x+cs*.045+c*.006,h,z+sn*.045+s*.006,2);v(x+cs*.045-c*.006,h,z+sn*.045-s*.006,1);idx.push(b,b+1,b+2,b,b+2,b+3);}
  const center=[x+cs*.045,z+sn*.045],rings=[[-.025,.009],[0,.017],[.045,.016],[.064,.005]];
  const st=p.length/3;
  for(let j=0;j<rings.length;j++)for(let k=0;k<5;k++){const [,rad]=rings[j],u=k*Math.PI*2/5;v(center[0]+Math.cos(u)*rad,h+rings[j][0],center[1]+Math.sin(u)*rad,j===3?5:4);}
  for(let j=0;j<3;j++)for(let k=0;k<5;k++){const b=st+j*5+k,c=st+j*5+(k+1)%5;idx.push(b,c,b+5,c,c+5,b+5);}
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;
}
function currentKnownLandOrWater(t,x,z){
 const r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return 0;
 const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i])?t.known[i]:0;
}''')
    s=once(s,'scene.add(verge);let lastArt','''scene.add(verge);
 const sg=shoreGeom(),sm=mat.clone(),shore=new T.InstancedMesh(sg,sm,SHORE_CAP);shore.name='actual-current-shore-reeds';shore.count=0;shore.frustumCulled=false;shore.castShadow=false;shore.receiveShadow=true;shore.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(shore);
 let lastArt''')
    clear='mesh.count=verge.count=0;lastArt=null;return{status:'
    if s.count(clear)!=2: raise ValueError('R16 meadow exact two failure-clears')
    s=s.replace(clear,'mesh.count=verge.count=shore.count=0;lastArt=null;return{status:')
    s=once(s,'const list=[],vergeRows=[];let allowed=0;', 'const list=[],vergeRows=[],shoreRows=[];let allowed=0;')
    s=once(s,'let interior=true;for(let dz=-1;', '''const waterDir=[[1,0],[-1,0],[0,1],[0,-1]].find(([dx,dz])=>currentKnownLandOrWater(t,cx+dx,cz+dz)===2);
  if(waterDir){
   let full=true;
   for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)if(!currentKnownLandOrWater(t,cx+dx,cz+dz))full=false;
   const h=H(cx,cz),bed=.5+.5*Math.sin(cx*.33+cz*.57);
   if(full&&rnd(h^0x63cd850a)<.32+bed*.28)shoreRows.push({cx,cz,waterDir,score:rnd(h^0x1a11cd45)});
   continue;
  }
  let interior=true;for(let dz=-1;''')
    # Organic patch density rather than isolated grass dots: wet and broad
    # clustered swards, dry patches naturally leave exposed soil.
    s=once(s,'chance=side?.88:(.055+.17*lush+.64*Math.pow(Math.max(0,(patch-.27)/.73),1.52))','chance=side?.91:(.025+.12*lush+.77*Math.pow(Math.max(0,(patch-.20)/.80),1.22))')
    s=once(s,'scale=.72+rnd(h^0xff1234aa)*.62','scale=.76+rnd(h^0xff1234aa)*.55')
    s=once(s,'scale*(.61+.49*c.lush+.43*c.patch+.20*rnd(h^0xf0f2a917))','scale*(.62+.35*c.lush+.50*c.patch+.19*rnd(h^0xf0f2a917))')
    s=once(s,'verge.instanceMatrix.needsUpdate=true;last=', '''verge.instanceMatrix.needsUpdate=true;
  shoreRows.sort((a,b)=>a.score-b.score||a.cz-b.cz||a.cx-b.cx);shore.count=0;
  for(const c of shoreRows.slice(0,SHORE_CAP)){
   const h=H(c.cx,c.cz),m=t.cell_m,d=c.waterDir,k=.82+rnd(h^0xffae38c2)*.32;
   const p=new T.Vector3(c.cx*m+d[0]*.075,.015,c.cz*m+d[1]*.075),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),rnd(h^0xe2f36b2c)*Math.PI*2),M=new T.Matrix4().compose(p,q,new T.Vector3(k,k*(.86+rnd(h^0x12cafe9d)*.22),k));
   const b=sg.boundingBox.clone().applyMatrix4(M);
   if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual reed geometry outside its revealed grass cell');
   shore.setMatrixAt(shore.count++,M);
  }
  shore.instanceMatrix.needsUpdate=true;last=''')
    s=once(s,'actualTriangles:(mesh.count*g.index.count+verge.count*vg.index.count)/3,drawBatches:Number(mesh.count>0)+Number(verge.count>0),','actualCurrentShoreReedClumps:shore.count,actualR16NativeCurrentWaterAdjacency:true,actualR16NoShoreAtFogEdge:true,actualR16ClusteredTallerMeadow:true,actualTriangles:(mesh.count*g.index.count+verge.count*vg.index.count+shore.count*sg.index.count)/3,drawBatches:Number(mesh.count>0)+Number(verge.count>0)+Number(shore.count>0),')
    s=once(s,'actualMaxInstances:CAP+VERGE_CAP','actualMaxInstances:CAP+VERGE_CAP+SHORE_CAP')
    s=once(s,'hide(){mesh.count=verge.count=0;lastArt=null;},dispose(){mesh.removeFromParent();verge.removeFromParent();mesh.dispose();verge.dispose();g.dispose();vg.dispose();mat.dispose();vm.dispose();}','hide(){mesh.count=verge.count=shore.count=0;lastArt=null;},dispose(){mesh.removeFromParent();verge.removeFromParent();shore.removeFromParent();mesh.dispose();verge.dispose();shore.dispose();g.dispose();vg.dispose();sg.dispose();mat.dispose();vm.dispose();sm.dispose();}')
    # Current fog/water status can change independently of the current bitmask,
    # so key cache on all three exact payloads (even when art identity stable).
    s=once(s,'const block=blockCells(s),blockKey=[...block].sort().join(\'|\');if(lastSession===s.session&&lastArt===p&&lastFog===t.current_b64&&lastBlock===blockKey&&last)return{...last,reused:true};lastSession=s.session;lastArt=p;lastFog=t.current_b64;','const block=blockCells(s),blockKey=[...block].sort().join(\'|\'),fog=[t.current_b64,t.explored_b64,t.known_terrain_b64];if(lastSession===s.session&&lastArt===p&&lastFog&&fog.every((v,i)=>v===lastFog[i])&&lastBlock===blockKey&&last)return{...last,reused:true};lastSession=s.session;lastArt=p;lastFog=fog;')
    return s

def woodland(s):
    # Use the same source leaf textures; adapt only the bounded subsurface
    # emission to retain deep evergreen silhouettes and warmer lit deciduous
    # tips. No altered alpha, bark, geometry, per-stock mask or draw count.
    s=once(s,'const top=smoothstep(.65,5.8,positionWorld.y);','const top=smoothstep(.40,5.2,positionWorld.y);')
    s=once(s,'const drift=sin(positionWorld.x.mul(.46).add(positionWorld.z.mul(.31))).mul(.18).add(.50);','const drift=sin(positionWorld.x.mul(.37).add(positionWorld.z.mul(.28)).add(sin(positionWorld.z.mul(.19)).mul(.70))).mul(.25).add(.50);')
    s=once(s,'const canopyTint=mix(vec3(.76,.98,.76),vec3(...p.tint),top.mul(.72).add(drift.mul(.28)));','const canopyTint=mix(vec3(.68,.86,.61),vec3(...p.tint),top.mul(.71).add(drift.mul(.29)));')
    s=once(s,'const leafLight=scatter.mul(float(.82).add(top.mul(.31)));','const leafLight=scatter.mul(float(.73).add(top.mul(.40)));')
    s=once(s,'actualR14SpeciesSpecificLeafLight:p.tint','actualR14SpeciesSpecificLeafLight:p.tint,actualR16DeepCanopyWarmSunlitTips:true,actualR16LayeredCanopyWorldPatch:true')
    return s

def water(s):
    # Physically motivated muted bank shallows and narrow gentle ripple
    # crest only in native verified shallow water; no foam painted at fog.
    s=once(s,'const deep=color(new T.Color().setRGB(.083,.246,.285,T.SRGBColorSpace));','const deep=color(new T.Color().setRGB(.076,.222,.250,T.SRGBColorSpace));')
    s=once(s,'const blueGreen=color(new T.Color().setRGB(.216,.438,.445,T.SRGBColorSpace));','const blueGreen=color(new T.Color().setRGB(.200,.406,.414,T.SRGBColorSpace));')
    s=once(s,'const shallow=color(new T.Color().setRGB(.461,.553,.389,T.SRGBColorSpace));','const shallow=color(new T.Color().setRGB(.385,.486,.326,T.SRGBColorSpace));')
    s=once(s,'const silt=float(1).sub(smoothstep(.025,.37,depth));','const silt=float(1).sub(smoothstep(.035,.48,depth)).mul(slow.mul(.38).add(.62));')
    s=once(s,'tone=mix(tone,sunlit,crest.mul(.23).add(rippleBand.mul(shoal).mul(.12)));','tone=mix(tone,sunlit,crest.mul(.18).add(rippleBand.mul(shoal).mul(.22)));')
    s=once(s,'name:\'VC_R12_CURRENT_NATIVE_SHORE_WATER\'','name:\'VC_R16_CURRENT_NATIVE_SHORE_WATER\'')
    return s

def overlay(p):
    p=Path(p)/"runtime"
    return {
      "runtime/compatibility-terrain-meadow-r16.mjs":meadow((p/"compatibility-terrain-meadow-r12.mjs").read_text()).encode(),
      "runtime/compatibility-r16-woodland-ecology.mjs":woodland((p/"compatibility-r14-woodland-ecology.mjs").read_text()).encode(),
      "runtime/compatibility-native-water-r16.mjs":water((p/"compatibility-native-water-r12.mjs").read_text()).encode(),
    }
