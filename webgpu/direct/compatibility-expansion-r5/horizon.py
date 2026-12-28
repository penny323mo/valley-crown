"""Additive R5 atmosphere, current-visible renderer only.

No map/model changes, no confidential terrain samples, no new render batches.
The outer mist is an opaque presentation surface based solely on known/current masks.
"""

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R5 horizon expected unique anchor: '+a[:120])
    return s.replace(a,b,1)


def transform_scene(s):
    s=once(s,'from "./current-fog-veil.mjs"','from "./compatibility-atmosphere-r5.mjs"')
    return once(s,'from "./live-directed-daylight.mjs"','from "./compatibility-daylight-r5.mjs"')


def fog(s):
    # Extend the same mask texture's B channel OUTSIDE the known region solely
    # to distinguish near opaque cloud bank from distant opaque cloud. Never
    # encode a terrain attribute from the hidden cells.
    s=once(s,'for(let z=0;z<N;z++)for(let x=0;x<N;x++){const i=z*N+x,j=i*4;bytes[j]=known[i]*255;bytes[j+1]=cur[i]*255;bytes[j+2]=known[i]?distance(known,x,z):0;bytes[j+3]=cur[i]?distance(cur,x,z):0;}return{knownCount,currentCount,unknownCount:N*N-knownCount};}', '''// Outward soft color bank uses only the already disclosed mask, with a fixed
 // four-cell radius. No terrain identity, object or hidden current position is read.
 const nearestKnown=new Uint8Array(N*N);nearestKnown.fill(16);
 for(let z=0;z<N;z++)for(let x=0;x<N;x++)if(known[z*N+x]){
  for(let dz=-4;dz<=4;dz++)for(let dx=-4;dx<=4;dx++){
   const d2=dx*dx+dz*dz,xx=x+dx,zz=z+dz;
   if(d2>=16||xx<0||zz<0||xx>=N||zz>=N)continue;
   const i=zz*N+xx;if(!known[i]&&d2<nearestKnown[i])nearestKnown[i]=d2;
  }
 }
 for(let z=0;z<N;z++)for(let x=0;x<N;x++){
  const i=z*N+x,j=i*4;bytes[j]=known[i]*255;bytes[j+1]=cur[i]*255;
  bytes[j+2]=known[i]?distance(known,x,z):Math.round(255*Math.min(3,Math.max(0,Math.sqrt(nearestKnown[i])-.5))/3);
  bytes[j+3]=cur[i]?distance(cur,x,z):0;
 }
 return{knownCount,currentCount,unknownCount:N*N-knownCount};}''')
    s=once(s,'''const active=uniform(0),P=positionWorld.xz,U=P.div(.85).add(128.5).div(N),A=texture(auth,U),Q=texture(dist,U);''','''const active=uniform(0),worldFocus=uniform(new T.Vector2()),farDir=uniform(new T.Vector2(0,-1)),farSpan=uniform(1);
 const P=positionWorld.xz,U=P.div(.85).add(128.5).div(N),A=texture(auth,U),Q=texture(dist,U);''')
    s=once(s,'''const edge=float(1).sub(smoothstep(.37,1.95,Q.b.mul(2.55))),fringe=float(1).sub(smoothstep(.25,1.55,Q.a.mul(2.55))).mul(.27);
 const fogAlpha=float(1).sub(known).max(edge.mul(known)).max(fringe.mul(known)).max(float(1).sub(current).mul(.24).mul(known));
 const cloud=sin(P.x.mul(.135).add(cos(P.y.mul(.18)).mul(1.7))).mul(cos(P.y.mul(.096).sub(sin(P.x.mul(.10))))),micro=sin(P.x.mul(.43).add(P.y.mul(.31))).mul(cos(P.y.mul(.41).sub(P.x.mul(.23))));
 const f=clamp(float(.5).add(cloud.mul(.32)).add(micro.mul(.06)),0,1),dark=color(new T.Color(0x202a30)),light=color(new T.Color(0x4a565b));''','''// World-anchored multi-scale domain warp: cloud banks follow no hidden feature.
 // Large rolling lobes, smaller breaking eddies and fine airy wisps create a
 // natural irregular seam instead of a uniform dark band or a repeated tile.
 const warp=sin(P.x.mul(.091).add(P.y.mul(.128))).mul(1.52).add(cos(P.x.mul(.047).sub(P.y.mul(.071))).mul(1.06));
 const roll=sin(P.x.mul(.103).add(P.y.mul(.069)).add(warp)).mul(cos(P.y.mul(.117).sub(P.x.mul(.058)).sub(warp.mul(.73))));
 const billows=sin(P.x.mul(.32).sub(P.y.mul(.21)).add(roll.mul(1.85))).mul(cos(P.y.mul(.28).add(P.x.mul(.13)).add(warp.mul(.52))));
 const wisp=sin(P.x.mul(.68).add(P.y.mul(.31)).add(billows.mul(1.34))).mul(cos(P.y.mul(.49).sub(P.x.mul(.17))));
 const clouds=clamp(float(.5).add(roll.mul(.32)).add(billows.mul(.15)).add(wisp.mul(.065)),0,1);
 const localEdge=smoothstep(.1,.92,clouds);
 // Vary inward mist penetration solely inside the disclosed mask. The
 // authoritative nearest texture hard-gates opacity, even at the boundary.
 const inward=float(1).sub(smoothstep(.24,float(1.58).add(localEdge.mul(1.14)),Q.b.mul(2.55)));
 const currentSoft=float(1).sub(smoothstep(.25,float(1.36).add(localEdge.mul(.54)),Q.a.mul(2.55))).mul(.24);
 const rel=P.sub(worldFocus),depth=rel.x.mul(farDir.x).add(rel.y.mul(farDir.y)).div(farSpan);
 const groundHaze=smoothstep(.06,.96,depth).mul(float(.036).add(clouds.mul(.055))).mul(current).mul(known);
 const fogAlpha=float(1).sub(known).max(inward.mul(known)).max(currentSoft.mul(known)).max(float(1).sub(current).mul(.28).mul(known)).max(groundHaze);
 // High-density opaque distant clouds contrasted with a lighter near-edge
 // fringe; colors only, never transparency into unknown. Fine dust detail
 // avoids the impression of a flat ocean/black void around the actual map.
 const dark=color(new T.Color(0x19292e)),storm=color(new T.Color(0x4b5c65)),pale=color(new T.Color(0x81928f));
 const baseMist=mix(dark,storm,smoothstep(.08,.94,clouds));
 const bank=float(1).sub(smoothstep(.12,2.45,Q.b.mul(2.55))).mul(inside);
 const fogColor=mix(baseMist,pale,bank.mul(float(.32).add(billows.mul(.08))).mul(.77)).mul(float(.90).add(wisp.mul(.035)).add(clouds.mul(.10)));''')
    s=once(s,'mat.colorNode=mix(dark,light,f);mat.opacityNode=fogAlpha.mul(active);','mat.colorNode=fogColor;mat.opacityNode=fogAlpha.mul(active);')
    s=once(s,'''plane.scale.set(size.x,size.y,1);plane.position.set(mid.x,.012,mid.y);plane.visible=true;active.value=1;return{status:'PRIVATE_ACTUAL_NEUTRAL_FOG',...counts,unknown_alpha_exact_one:true,neutral_unknown_veil_rendered:true,unknown_geography_rendered:false,source_visibility_unchanged:true,opacity_fades_inward_only:true,changed,ground_only:true};''','''plane.scale.set(size.x,size.y,1);plane.position.set(mid.x,.012,mid.y);
 // Real camera direction determines only the presentation haze gradient.
 const viewDir=new T.Vector3();cam.getWorldDirection(viewDir);const len=Math.hypot(viewDir.x,viewDir.z);
 ck(Number.isFinite(len)&&len>1e-6,'nondegenerate actual RTS view direction');
 const focus=s.view?.focus;ck(Array.isArray(focus)&&focus.length===3&&focus.every(Number.isFinite),'actual live focus');
 worldFocus.value.set(focus[0],focus[2]);farDir.value.set(viewDir.x/len,viewDir.z/len);farSpan.value=Math.max(2,(Math.abs(farDir.value.x)*size.x+Math.abs(farDir.value.y)*size.y)*.5);
 plane.visible=true;active.value=1;return{status:'PRIVATE_ACTUAL_NEUTRAL_FOG',...counts,unknown_alpha_exact_one:true,neutral_unknown_veil_rendered:true,unknown_geography_rendered:false,source_visibility_unchanged:true,opacity_fades_inward_only:true,changed,ground_only:true,actualR5Atmosphere:{cloudLayers:3,disclosedMaskOnly:true,unknownColorBankUsesOnlyActualKnownMask:true,unknownOpaque:true,knownGroundHazeCap:.091,worldAnchoredNoise:true,drawBatchesUnchanged:true,samplersUnchanged:true,cameraUnchanged:true}};''')
    return s


def daylight(s):
    s=once(s,'renderer.toneMappingExposure=canopy?1.13:1.11;', 'renderer.toneMappingExposure=canopy?1.045:1.055;')
    s=once(s,'''sun.color.setRGB(1,.94,.83,T.SRGBColorSpace);sun.intensity=canopy?2.65:2.9;
 hemisphere.color.setRGB(.82,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.56,.45,.32,T.SRGBColorSpace);hemisphere.intensity=canopy?2.10:1.38;
 if(canopy){hemisphere.color.setRGB(.90,.95,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.67,.59,.45,T.SRGBColorSpace);}''','''// Preserve the actual directional rig while reducing the previous white
 // fill so roof planes, masonry and leaf masses acquire readable volume.
 // Balanced amber sun and cool sky shade, rather than a global orange grade.
 sun.color.setRGB(1,.925,.80,T.SRGBColorSpace);sun.intensity=canopy?2.95:3.05;
 hemisphere.color.setRGB(.80,.90,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.58,.49,.38,T.SRGBColorSpace);hemisphere.intensity=canopy?1.43:1.32;
 if(canopy){hemisphere.color.setRGB(.83,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.62,.53,.41,T.SRGBColorSpace);}''')
    s=once(s,'lighting:{sun_intensity:sun.intensity,hemisphere_intensity:hemisphere.intensity,exposure:renderer.toneMappingExposure,solar_altitude_deg:42}', 'lighting:{sun_intensity:sun.intensity,hemisphere_intensity:hemisphere.intensity,exposure:renderer.toneMappingExposure,solar_altitude_deg:42,actualR5SunSkyContrast:true,actualShadowFitPreserved:true}')
    return s


def overlay(p):
    return {"runtime/compatibility-atmosphere-r5.mjs":fog((p/"runtime/current-fog-veil.mjs").read_text()).encode(),
            "runtime/compatibility-daylight-r5.mjs":daylight((p/"runtime/live-directed-daylight.mjs").read_text()).encode()}
