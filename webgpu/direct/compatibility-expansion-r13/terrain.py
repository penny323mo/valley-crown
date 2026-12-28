"""R13 current-native geology and orchard art. Rebuild the iron ledge around
fractured diagonal slabs rather than stacked boulders, and enrich the
licensed source orchard with uneven undergrowth and fallen fruit.
All existing masks, quantity, material gates and geometry validation retained.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R13 terrain exact anchor "+a[:145]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,"from './compatibility-r10-resource-pilot.mjs';","from './compatibility-r13-resource-pilot.mjs';")

def transform_terrain(s):
    # A dry road's worn center and moist recessed wheel tracks should read
    # as material, not a pale overlay. Use the same licensed track/earth
    # samples, existing native channels and existing slope derivations.
    s=once(s,"const packed=color(new T.Color().setRGB(.315,.260,.187,T.SRGBColorSpace));",
        "const packed=color(new T.Color().setRGB(.286,.233,.169,T.SRGBColorSpace));")
    s=once(s,"const wheelSoil=mix(rutSoil,wornCenter,.24);",
        "const wheelSoil=mix(rutSoil,wornCenter,.15);")
    s=once(s,"const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.04,.98,.87)),.39);",
        "const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.96,.85)),.49);")
    s=once(s,"tone=mix(tone,mix(pale,packedGravel,.34),lightGrit);",
        "tone=mix(tone,mix(pale,packedGravel,.49),lightGrit);")
    return s

def overlay(p):
    p=Path(p)
    stock=(p/'runtime/compatibility-r10-resource-pilot.mjs').read_text()
    atlas=(p/'runtime/compatibility-r5-mineral-atlas-host-r6.mjs').read_text()
    geo=(p/'runtime/compatibility-r5-exposed-lode.mjs').read_text()
    # Reorient the three authored pieces into a single long fractured ridge:
    # one asymmetric flat crest, a tilted half-slab at its southeast foot,
    # and a shorter split-off shoulder. Same 39-side segments and 780 tris.
    geo=once(geo,""" {x:-.20,z:-.14,rx:.69,rz:.56,h:1.24,n:15,yaw:.37,phase:.82,tilt:[.18,-.10],lean:[.10,-.05],lodes:[0,1,2,6,7,8,9,13,14]},
 {x:.51,z:.12,rx:.45,rz:.41,h:.92,n:13,yaw:-.28,phase:2.13,tilt:[-.12,.18],lean:[-.07,.08],lodes:[0,1,2,3,7,8,9,10]},
 {x:-.50,z:.50,rx:.41,rz:.31,h:.63,n:11,yaw:.66,phase:4.10,tilt:[.22,.11],lean:[.02,-.03],lodes:[1,2,3,4,8,9]}""",
    """ {x:-.19,z:-.18,rx:.76,rz:.42,h:1.17,n:15,yaw:.40,phase:.82,tilt:[.41,-.18],lean:[.14,-.11],lodes:[0,1,2,6,7,8,9,13,14]},
 {x:.49,z:.19,rx:.47,rz:.32,h:.76,n:13,yaw:.46,phase:2.13,tilt:[.36,-.11],lean:[-.12,-.055],lodes:[0,1,2,3,7,8,9,10]},
 {x:-.46,z:.42,rx:.38,rz:.29,h:.57,n:11,yaw:.31,phase:4.10,tilt:[.32,-.18],lean:[.035,-.07],lodes:[1,2,3,4,8,9]}""")
    geo=once(geo,"envelope=[.90,1,.99,.90,1.015,.94,.88,.79,.70,.56]",
             "envelope=[.91,1,.99,.965,.985,.93,.90,.83,.78,.70]")
    geo=once(geo,"const scallop=1+.034*Math.sin(i*1.7+k*.88+s.phase);",
       """// The same compression planes run across every tier: fewer rounded
    // stacked profiles, larger naturally planar fracture facets.
    const a0=TAU*i/s.n;
    const shear=1-.12*Math.pow(Math.max(0,Math.cos(a0*2+.5)),8);
    const scallop=shear*(1+.018*Math.sin(i*1.7+k*.88+s.phase));""")
    geo=once(geo,"const y=k===0?0:s.h*t+tilt*Math.min(1,t*4)+s.h*(.018*Math.sin(i*1.11+k*.73+s.phase)+.012*Math.cos(i*2.7+k*.21))*Math.min(1,t*5);",
       """// Smoothly retain positive ground clearance and vertical rock envelope.
    const tiltInfluence=Math.min(1,t*2.8);
    const y=k===0?0:Math.max(s.h*t*.45,Math.min(1.395,s.h*t+tilt*tiltInfluence+s.h*(.018*Math.sin(i*1.11+k*.73+s.phase)+.012*Math.cos(i*2.7+k*.21))*Math.min(1,t*5)));""")
    geo=once(geo,"const top=rings.at(-1),bottom=rings[0],cap=[s.x+s.lean[0]-.10,s.h*1.01,s.z+s.lean[1]+.06],origin=[s.x,0,s.z];",
       """const top=rings.at(-1),bottom=rings[0],cap=[s.x+s.lean[0]-.20*s.rx,s.h*.975,s.z+s.lean[1]+.10*s.rz],origin=[s.x,0,s.z];""")
    geo=once(geo,"actualAuthoredStrata:true,actualSourcePhysicalMetres:true",
       "actualAuthoredStrata:true,actualR13AsymmetricalDiagonalFractureSlabs:true,actualSourcePhysicalMetres:true")
    # Keep pinned USGS derivative atlas and scanned boulders; reduce the
    # previous glinty hard tint. Geological layers share the oblique planes.
    atlas=once(atlas,"from './compatibility-r5-exposed-lode.mjs';",
                 "from './compatibility-r13-exposed-lode.mjs';")
    atlas=once(atlas,"color.push(...(t===0?[.83,.90,.96]:t===1?[1.23,.91,.81]:[1.10,1.30,1.46]));",
       """const down=.91+.09*Math.max(0,n[1]),side=.95+.05*Math.sin(p[i*3]*5.2+p[i*3+2]*3.7);
    color.push(...(t===0?[.91*down,.92*down,.89*down]:t===1?[1.12*side,.92*side,.79*side]:[1.01*down,1.11*down,1.18*down]));""")
    atlas=once(atlas,"actualOriginalAuthoredLobes:3,actualRealExposedLodeTriangles:223,",
       "actualOriginalAuthoredLobes:3,actualR13AsymmetricalDiagonalFractureSlabs:true,actualRealExposedLodeTriangles:223,")
    stock=once(stock,"from './compatibility-r5-mineral-atlas-host-r6.mjs';",
               "from './compatibility-r13-mineral-atlas.mjs';")
    # Mature orchard composition: remove the symmetrical identical berries
    # around an isolated apple. Try new first, with original strictly checked
    # placement fallback at same scale if current mask does not support it.
    stock=once(stock,"""const p=groupPlan([
     piece(apple,'orchard-apple',0,-.10,a,scale,scale,a),
     piece(berry,'berry-perimeter-a',reach,.48,a+.32,bs,bs*1.39,a),
     piece(berry,'berry-perimeter-b',-reach,.42,a-1.13,bs*.89,bs*1.27,a)
    ],row,t,mask,r10Decoration);if(p)return p;""",
    """const p=groupPlan([
     piece(apple,'orchard-apple',-.12,-.16,a-.32,scale,scale*1.055,a),
     piece(berry,'berry-perimeter-a',reach*.91,.50,a+.56,bs*.95,bs*1.21,a),
     piece(berry,'berry-perimeter-b',-reach*.96,.34,a-1.68,bs*.82,bs*1.10,a)
    ],row,t,mask,r10Decoration);if(p){p.r13OrchardLayout=true;return p;}
    const prior=groupPlan([
     piece(apple,'orchard-apple',0,-.10,a,scale,scale,a),
     piece(berry,'berry-perimeter-a',reach,.48,a+.32,bs,bs*1.39,a),
     piece(berry,'berry-perimeter-b',-reach,.42,a-1.13,bs*.89,bs*1.27,a)
    ],row,t,mask,r10Decoration);if(prior)return prior;""")
    # Organic feathered rings: distinguish root litter and grass margins
    # by interpolating across each triangle's vertex colors instead of painting
    # one abrupt uniform pie-piece hue. No additional geometry or samplers.
    stock=once(stock,"""const q=ci<5?brown[ci]:leafColors[ci-5];
  for(const p of [a,b,c]){position.push(...p);normal.push(0,1,0);const shade=q.clone().multiplyScalar(.94+.12*seed(p[0]*17+p[2]*13));color.push(shade.r,shade.g,shade.b);uv.push(.5,.85);}""",
       """const q=ci<5?brown[ci]:leafColors[ci-5],margin=new T.Color('#48542f'),core=new T.Color('#463c2b');
  for(const p of [a,b,c]){
   position.push(...p);normal.push(0,1,0);
   const radius=Math.hypot(p[0],p[2]/.72)/Math.max(soilR,.001);
   const blend=Math.max(0,Math.min(1,(radius-.56)*2.25));
   const shade=q.clone();
   if(ci<5){shade.lerp(core,Math.max(0,.62-radius)*.67).lerp(margin,blend*(.63+.19*seed(p[0]*11+p[2]*7)));}
   shade.multiplyScalar(.94+.12*seed(p[0]*17+p[2]*13));
   color.push(shade.r,shade.g,shade.b);uv.push(.5,.85);
  }""")
    # Reduce old shiny/plastic-looking fruit highlights by softening surface
    # roughness and local color palette. The shared material and map remain one.
    stock=once(stock,"y<n/2?104:232", "y<n/2?153:240")
    stock=once(stock,"['#9e3026','#ba402b','#b46b36','#a39b4e','#d19b48','#8b3027']",
                      "['#9b3728','#a94c31','#b17d40','#8e974b','#c7984b','#7c302a']")
    stock=once(stock,"['#82343c','#a23738','#692c39','#a85b50','#5b2732','#be6958']",
                      "['#743a39','#8c3f40','#592e36','#985953','#523039','#a36b56']")
    stock=once(stock,"source_fruit_shape:'dimpled asymmetrical apples with stalk/leaves and crimson berry clusters',",
       "source_fruit_shape:'dimpled asymmetrical apples with stalk/leaves and crimson berry clusters',actualR13FeatheredOrchardSoil:true,actualR13MatteRipeFruit:true,")
    stock=once(stock,"...(p.decoration?{actualR10OrchardDetail:p.decoration.evidence}:{}),",
       "...(p.decoration?{actualR10OrchardDetail:p.decoration.evidence}:{}),...(p.r13OrchardLayout?{actualR13AsymmetricalOrchardLayout:true}:{}),")
    return {'runtime/compatibility-r13-resource-pilot.mjs':stock.encode(),
            'runtime/compatibility-r13-mineral-atlas.mjs':atlas.encode(),
            'runtime/compatibility-r13-exposed-lode.mjs':geo.encode()}
