"""R14 original cross-gabled Warden residence. Exact R13 additive overlay."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R14 building anchor mismatch '+a[:100])
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r13-town-pilot.mjs','./compatibility-r14-town-pilot.mjs')

GEOMETRY=r'''/** Original R14 asymmetric late-medieval cross-gabled merchant dwelling.
 * True jettied structural volumes, valley-cut roofing, inset glazing and
 * connected gables. Physical metres, six existing licensed material buckets.
 * Native nine occupied cells remain the only gameplay authority. */
export const HOUSE_FRONTAGE=Object.freeze({wall:[2.08,2.03],roof:[2.44,2.44],foundation:[2.28,2.25],ridge:3.67,lowerTop:1.18,upperTop:2.48,door:[-.88,-.40,1.05],sourceMaterials:['stone','daub','oak','wood','shingle','dark']});
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureHouseFrontageGeometry(){
 const rows=Object.fromEntries(HOUSE_FRONTAGE.sourceMaterials.map(k=>[k,{positions:[],normals:[],uv:[],indices:[],colors:[]}]));
 const tint={stone:[.92,.90,.85],daub:[1,.96,.86],oak:[.80,.69,.55],wood:[.95,.82,.64],shingle:[.97,.89,.80],dark:[1,1,1]};
 function tri(k,a,b,c,out,uv=null,variation=1){let n=cross(sub(b,a),sub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=n.map(v=>-v)}const l=Math.hypot(...n);if(!(l>1e-9))throw Error('R14 degenerate house geometry');n=n.map(v=>v/l);const r=rows[k],base=r.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='shingle'?1.35:k==='stone'?.72:1.05;
 for(const p of[a,b,c]){if(Math.abs(p[0])>1.245||Math.abs(p[2])>1.245||p[1]<0||!p.every(Number.isFinite))throw Error('R14 exact authored envelope');r.positions.push(...p);r.normals.push(...n);r.uv.push(...(uv?uv(p):axis===1?[p[0]*rep,p[2]*rep]:axis===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));const varg=k==='dark'?1:variation*(.96+.04*Math.cos(p[0]*8+p[2]*13+p[1]*5));r.colors.push(...tint[k].map(v=>Math.max(.04,Math.min(1,v*varg))));}r.indices.push(base,base+1,base+2);}
 const quad=(k,a,b,c,d,n,uv=null,v=1)=>{tri(k,a,b,c,n,uv,v);tri(k,a,c,d,n,uv,v);};
 function box(k,x0,x1,y0,y1,z0,z1,v=1){if(!(x0<x1&&y0<y1&&z0<z1))throw Error('R14 solid bounds');const[a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0],null,v);quad(k,e,f,g,h,[0,1,0],null,v);quad(k,a,d,h,e,[-1,0,0],null,v);quad(k,b,c,g,f,[1,0,0],null,v);quad(k,a,b,f,e,[0,0,-1],null,v);quad(k,d,c,g,h,[0,0,1],null,v);}
 const L=1.18,U=2.48,R=3.62,cx=-.39,cz=-.36,E=.49,B=-1.21,X=1.21,left=-1.12,right=.34,F=1.22;
 // Continuous two-tier stone foundations beneath an asymmetrical L-plan,
 // with no false gameplay extension and no unsupported protruding objects.
 box('stone',-1.13,1.13,0,.13,-1.10,.48);box('stone',-1.08,.20,0,.13,.48,1.10);
 box('stone',-.96,-.28,0,.065,1.10,1.215);
 // Wall local coordinates transform front/side panels consistently. An
 // opening subtracts solid wall strips; window and doorway are deep recesses.
 function frame(axis,s,at){let a=axis==='x';return(k,u0,u1,y0,y1,inset0,inset1,v=1)=>{const q0=at+s*inset0,q1=at+s*inset1; if(a)box(k,Math.min(q0,q1),Math.max(q0,q1),y0,y1,u0,u1,v);else box(k,u0,u1,y0,y1,Math.min(q0,q1),Math.max(q0,q1),v);};}
 function facade(axis,sign,at,a,b,y0,y1,k,ops){const f=frame(axis,sign,at);let c=a;for(const [lo,hi,bot,top,type] of ops){if(lo>c)f(k,c,lo,y0,y1,-.13,0);if(bot>y0)f(k,lo,hi,y0,bot,-.13,0);if(top<y1)f(k,lo,hi,top,y1,-.13,0);c=hi;
  f('dark',lo,hi,bot,top,-.13,-.105);if(type==='door')f('wood',lo+.025,hi-.025,bot+.015,top-.025,-.103,-.077);
  const min=.047;f('oak',lo-min,lo,bot,top+.025,-.016,.04);f('oak',hi,hi+min,bot,top+.025,-.016,.04);f('oak',lo-min,hi+min,top,top+min,-.012,.04);
  if(type==='door'){for(const y of[bot+.23,top-.24])f('oak',lo+.035,hi-.035,y,y+.045,-.077,-.054);f('stone',lo-.042,hi+.042,bot-.04,bot+.005,0,.075);}
  else{f('stone',lo-.055,hi+.055,bot-.042,bot,0,.075);f('oak',(lo+hi)/2-.022,(lo+hi)/2+.022,bot,top,-.025,.026);f('oak',lo,hi,(top+bot)/2-.022,(top+bot)/2+.022,-.025,.026);f('wood',lo-.11,lo-.045,bot+.02,top-.015,.007,.033);f('wood',hi+.045,hi+.11,bot+.02,top-.015,.007,.033);}
 }if(c<b)f(k,c,b,y0,y1,-.13,0);return f;}
 // Main rectangular stone hall + projecting front workshop lower section.
 facade('z',-1,-1.01,-.99,.99,.13,L,'stone',[[-.29,.29,.59,1.04,'window']]);
 for(const s of[-1,1])facade('x',s,s*.99,-.88,.36,.13,L,'stone',[[-.44,.00,.62,1.04,'window']]);
 facade('z',1,.41,.11,.99,.13,L,'stone',[[.37,.73,.62,1.04,'window']]);
 facade('z',1,1.00,-.96,.11,.13,L,'stone',[[-.88,-.40,.13,1.05,'door']]);
 facade('x',-1,-.96,.41,.98,.13,L,'stone',[]);facade('x',1,.11,.41,.98,.13,L,'stone',[[.56,.84,.59,1.04,'window']]);
 // Wider upper storey sets a real projecting jetty over the stone base.
 box('oak',-1.11,1.11,L-.065,L+.1,-1.075,.47);box('oak',-1.045,.225,L-.065,L+.1,.47,1.075);
 function timberFace(axis,sign,at,a,b,ops){const f=facade(axis,sign,at,a,b,L+.1,U,'daub',ops);for(const q of[a,b-.07])f('oak',q,q+.065,L+.08,U+.026,-.014,.035);f('oak',a,b,U-.061,U+.012,-.01,.038);f('oak',a,b,L+.12,L+.192,-.01,.035);f('oak',a,b,1.79,1.838,-.01,.028);return f;}
 timberFace('z',-1,-1.07,-1.08,1.08,[[-.76,-.36,1.59,2.20,'window'],[.36,.76,1.59,2.20,'window']]);
 timberFace('x',-1,-1.08,-.94,.47,[[-.62,-.18,1.57,2.24,'window']]);
 timberFace('x',1,1.08,-.94,.45,[[-.64,-.16,1.57,2.24,'window']]);
 timberFace('z',1,.46,.22,1.08,[[.49,.83,1.58,2.22,'window']]);
 timberFace('z',1,1.075,-1.045,.225,[[-.84,-.50,1.61,2.26,'window'],[-.29,.055,1.61,2.26,'window']]);
 timberFace('x',-1,-1.045,.46,1.075,[]);timberFace('x',1,.225,.46,1.075,[]);
 // Exposed corbels and V braces make the projecting upper storey readable
 // even when the actual gameplay camera sees only a few dozen pixels.
 function beam(a,b,width,depth,axis){const d=sub(b,a),l=Math.hypot(...d),n=axis==='x'?[depth/2,0,0]:[0,0,depth/2],p=axis==='x'?[0,-d[2]*width/l/2,d[1]*width/l/2]:[-d[1]*width/l/2,d[0]*width/l/2,0],add=(v,u,t)=>v.map((q,i)=>q+u*p[i]+t*n[i]);const A=add(a,1,1),B=add(a,-1,1),C=add(b,-1,1),D=add(b,1,1),E=add(a,1,-1),F=add(a,-1,-1),G=add(b,-1,-1),H=add(b,1,-1);quad('oak',A,B,C,D,n);quad('oak',E,H,G,F,n.map(q=>-q));quad('oak',A,E,F,B,d.map(q=>-q));quad('oak',D,C,G,H,d);quad('oak',A,D,H,E,p);quad('oak',B,F,G,C,p.map(q=>-q));}
 for(const x of[-.94,-.56,-.15,.16])beam([x,.92,.987],[x,1.33,1.115],.06,.04,'x');
 for(const x of[-.91,-.42,.18,.91])beam([x,.95,-1.005],[x,1.32,-1.12],.061,.04,'x');
 for(const side of[-1,1]){for(const z of[-.85,.34])beam([side*.985,.94,z],[side*1.12,1.33,z],.06,.036,'z');
 const x=side*1.105;beam([x,1.37,-.88],[x,1.76,-.67],.065,.046,'x');beam([x,1.37,.39],[x,1.76,.14],.065,.046,'x');}
 // Gable triangles, king posts and half-timber diagonal framing are actual
 // building geometry; no flat impostor cards. Vertical front gable visible.
 function gable(axis,side,at,a,b,peak){const M=(u,y)=>axis==='x'?[at,u===null?U:y,u]:[u,y,at],n=axis==='x'?[side,0,0]:[0,0,side],m=(a+b)/2;tri('daub',M(a,U),M(b,U),M(m,R-.065),n);const off=at+side*.025,Q=(u,y)=>axis==='x'?[off,y,u]:[u,y,off];beam(Q(a+.035,U),Q(m,R-.075),.082,.046,axis);beam(Q(b-.035,U),Q(m,R-.075),.082,.046,axis);beam(Q(m,U+.025),Q(m,R-.08),.07,.04,axis);beam(Q(m-.28,U+.045),Q(m,R-.48),.061,.04,axis);beam(Q(m+.28,U+.045),Q(m,R-.48),.061,.04,axis);}
 gable('x',-1,-1.08,B+.11,E-.09);gable('x',1,1.08,B+.11,E-.09);gable('z',1,1.075,left+.08,right-.08);
 // Valley-cut connected roofs. Main front roof uses separate left/right
 // trapezoids around a true V-shaped cross-wing opening. Three roof ridges
 // meet at one peak point: no coplanar faces/cross roof intersection.
 const E0=U,R0=R,lerp=(a,b,t)=>a+(b-a)*t;
 function roofPoint(kind,s,t){const y=lerp(R0,E0,s);let x,z;
  if(kind==='back'){x=lerp(-X,X,t);z=lerp(cz,B,s);}
  else if(kind==='front-left'){x=lerp(-X,lerp(cx,left,s),t);z=lerp(cz,E,s);}
  else if(kind==='front-right'){x=lerp(lerp(cx,right,s),X,t);z=lerp(cz,E,s);}
  else {x=lerp(cx,kind==='cross-left'?left:right,s);z=lerp(lerp(cz,E,s),F,t);}
  return[x,y,z];}
 const kinds=['back','front-left','front-right','cross-left','cross-right'];
 let tiles=0,roofCourses=0;
 for(const kind of kinds){const n=kind==='back'?[0,1,-1.34]:kind.startsWith('front')?[0,1,1.34]:kind.endsWith('left')?[-1.56,1,0]:[1.56,1,0];const P=(s,t,h=0)=>{const q=roofPoint(kind,s,t);q[1]+=h;return q;};const uv=p=>kind.startsWith('cross')?[p[2]*1.35,p[1]*1.35]:[p[0]*1.35,p[1]*1.35];
  quad('shingle',P(0,0),P(1,0),P(1,1),P(0,1),n,uv);
  // Structural roof underside and actual lower fascia, dark under overhangs.
  quad('wood',P(0,0,-.055),P(0,1,-.055),P(1,1,-.055),P(1,0,-.055),[0,-1,0]);
  quad('oak',P(1,0),P(1,1),P(1,1,-.065),P(1,0,-.065),n);
  const num=kind==='back'?9:kind.startsWith('front')?5:7;
  for(let i=0;i<7;i++){roofCourses++;const s0=i/7,s1=(i+1)/7,steps=[0];for(let j=1;j<num;j++)steps.push((j+(i%2?.34:0))/num);steps.push(1);for(let j=0;j<steps.length-1;j++){const t0=steps[j]+(j===0?0:.003),t1=steps[j+1]-(j===steps.length-2?0:.003),v=.88+.11*((i*11+j*7+num)%9)/8;const a=P(s0,t0,.013),b=P(s1,t0,.037),c=P(s1,t1,.037),d=P(s0,t1,.013);quad('shingle',a,b,c,d,n,uv,v);quad('shingle',b,P(s1,t0,.003),P(s1,t1,.003),c,n,uv,v*.86);tiles++;}}
 }
 // A broad ridge cap and raised terracotta cross-ridge terminate at the same
 // meeting junction; physically thick overlapping tiles rather than stripes.
 for(let i=0;i<10;i++){const x=-1.185+i*.235;box('shingle',x,x+.225,R+.008,R+.057,cz-.055,cz+.055,.98);}
 for(let i=0;i<7;i++){const z=cz+i*.223;box('shingle',cx-.055,cx+.055,R+.008,R+.057,z,z+.215,.96);}
 // Solid masonry high chimney, corbelled crown and open dark flue.
 box('stone',.52,.88,2.65,3.62,-.84,-.51);box('stone',.49,.91,3.53,3.61,-.87,-.48);
 for(const [x0,x1,z0,z1] of [[.48,.55,-.88,-.47],[.85,.92,-.88,-.47],[.55,.85,-.88,-.81],[.55,.85,-.54,-.47]])box('stone',x0,x1,3.61,3.83,z0,z1);
 box('dark',.55,.85,3.59,3.61,-.81,-.54);
 let tris=0;for(const r of Object.values(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('R14 source material bucket');tris+=r.triangles;}
 return{rows,triangles:tris,actualR14CrossGabledHouse:{actualAsymmetricLPlan:true,actualStructuralJetty:true,actualContinuousValleyCutRoof:true,actualRoofSlopeSections:5,actualCrossWingGable:true,actualRecessedDoorsAndWindows:true,actualPhysicalShingles:tiles,actualRoofCourses:roofCourses,actualOpenMasonryFlue:true,actualNoNewMaterialBuckets:true,actualRoofPeak:3.677,actualChimneyPeak:3.83}};
}
'''
HOUSE_COUNT=4113

def frontage(s):
    s=once(s,'./compatibility-r13-house-geometry.mjs','./compatibility-r14-house-geometry.mjs')
    a=s.index(' if(data.triangles!==5336');b=s.index('\n for(const [k,r]',a)
    s=s[:a]+f" if(data.triangles!=={HOUSE_COUNT}||data.actualR14CrossGabledHouse.actualRoofSlopeSections!==5||data.actualR14CrossGabledHouse.actualPhysicalShingles!==231||data.actualR14CrossGabledHouse.actualRoofCourses!==35)fail('exact original R14 cross-gabled architecture budget');"+s[b:]
    s=once(s,"const paletteRows=[['weathered oak and cool slate',0xd9dbe0,0xe6d8c3,0xbeb0a1],['warm roof and pale limewash',0xf3b896,0xf1e5cc,0xe1caaa],['charcoal roof and honeyed plaster',0xb2ada4,0xe7c7a2,0xcdab89]];", "const paletteRows=[['warm terracotta roof and limewashed oak jetty',0xffb071,0xffedcd,0xe8c8a0],['weathered blue-grey tiles and aged plaster',0xaecae6,0xf1e5cc,0xe1caaa],['burnished terracotta roof and golden limewash',0xffa274,0xffe6ba,0xcdab89]];")
    a=s.index("profile:'original two-storey timber-and-stone");b=s.index('previous_house_triangles:',a)
    s=s[:a]+"profile:'original asymmetric cross-gabled late-medieval merchant house, true jettied upper storey over L-plan stone hall, connected valley-cut tile roof and large recessed framed windows',actual_source_material_donor_sha256:DONOR,actual_source_geometry_reused:false,original_authored_geometry:true,original_authored_triangles:data.triangles,actualR14CrossGabledHouse:{...data.actualR14CrossGabledHouse,actualIndependentHouseOnlyMaterialColors:true,actualSourcePbrMapsUnchanged:true,palette:palette.name},"+s[b:]
    s=once(s,'actual_roof_chimney_height:3.18','actual_roof_chimney_height:3.83')
    s=once(s,'actual_openings:{lower_door:1,lower_windows:4,upper_windows:6}','actual_openings:{lower_door:1,lower_windows:5,upper_windows:7}')
    return s

def town(s):
    s=once(s,'./compatibility-r13-house-frontage.mjs','./compatibility-r14-house-frontage.mjs')
    if s.count('5336')!=3:raise ValueError('exact R13 house budget anchors')
    return s.replace('5336',str(HOUSE_COUNT))

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-r14-house-geometry.mjs':GEOMETRY.encode(),
            'runtime/compatibility-r14-house-frontage.mjs':frontage((p/'compatibility-r13-house-frontage.mjs').read_text()).encode(),
            'runtime/compatibility-r14-town-pilot.mjs':town((p/'compatibility-r13-town-pilot.mjs').read_text()).encode()}
