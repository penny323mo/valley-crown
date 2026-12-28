"""R12 exact-current fog boundary raster and bounded independent source decode.
No altered native game state, render admission, pixel math, camera or quality.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R12 throughput anchor {a[:100]}: {s.count(a)}')
    return s.replace(a,b,1)

FOG='''// Exact bounded nearest opposite-mask distance, using only the boundary
// pixels of the source mask. For the nearest opposite pixel, at least one
// four-connected step toward the target is in the target mask (otherwise
// that step is a strictly closer opposite pixel). Thus interior source
// pixels cannot win. All original d^2 < 16 samples and edge semantics are
// retained. Out-of-map pixels affect inward distance, never outward.
const r12Disk=Object.freeze(Array.from({length:49},(_,i)=>[i%7-3,Math.floor(i/7)-3]).map(([dx,dz])=>[dx,dz,dx*dx+dz*dz]).filter(q=>q[2]>0&&q[2]<16));
const r12DistanceByte=Uint8Array.from({length:17},(_,d)=>Math.round(255*Math.min(3,Math.max(0,Math.sqrt(d)-.5))/3));
function r12BoundedDistance(mask,fromValue,toValue,edge){
 const nearest=new Uint8Array(N*N);nearest.fill(16);
 if(edge){for(let z=0;z<N;z++)for(let x=0;x<N;x++)if(mask[z*N+x]===toValue){const q=Math.min(x+1,N-x,z+1,N-z);if(q<4)nearest[z*N+x]=q*q;}}
 for(let z=0;z<N;z++)for(let x=0;x<N;x++){
  const i=z*N+x;if(mask[i]!==fromValue)continue;
  if(!((x>0&&mask[i-1]===toValue)||(x<N-1&&mask[i+1]===toValue)||(z>0&&mask[i-N]===toValue)||(z<N-1&&mask[i+N]===toValue)))continue;
  for(const [dx,dz,d2] of r12Disk){const xx=x+dx,zz=z+dz;if(xx<0||xx>=N||zz<0||zz>=N)continue;const j=zz*N+xx;if(mask[j]===toValue&&d2<nearest[j])nearest[j]=d2;}
 }
 return nearest;
}
export function actualMask(t,bytes){ck(!t.hex&&t.width===N&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6&&[t.explored,t.current,t.known].every(q=>q.length===N*N),'exact actual fog source');const known=new Uint8Array(N*N),cur=new Uint8Array(N*N);let knownCount=0,currentCount=0;for(let i=0;i<known.length;i++){known[i]=isknown(t,i)?1:0;cur[i]=known[i]&&t.current[i]>0?1:0;ck(!(t.current[i]>0&&!known[i]),'bad actual current authority');knownCount+=known[i];currentCount+=cur[i];}
 // Highly fragmented masks have many boundary pixels, where the original
 // exact cell scan is cheaper. Favor the new path only for sizeable,
 // contiguous native terrain. Both paths share the same RGBA semantics.
 let boundaries=0;for(let z=0;z<N;z++)for(let x=0;x<N;x++){const i=z*N+x; if(x>0)boundaries+= +(known[i]!==known[i-1]) + +(cur[i]!==cur[i-1]);if(z>0)boundaries+= +(known[i]!==known[i-N]) + +(cur[i]!==cur[i-N]);}
 if(knownCount+currentCount>=8000&&boundaries<=(knownCount+currentCount)/4){
  const knownIn=r12BoundedDistance(known,0,1,true),knownOut=r12BoundedDistance(known,1,0,false),curIn=r12BoundedDistance(cur,0,1,true);
  for(let i=0;i<known.length;i++){const j=i*4;bytes[j]=known[i]*255;bytes[j+1]=cur[i]*255;bytes[j+2]=r12DistanceByte[known[i]?knownIn[i]:knownOut[i]];bytes[j+3]=cur[i]?r12DistanceByte[curIn[i]]:0;}
 }else{
  const nearestKnown=new Uint8Array(N*N);nearestKnown.fill(16);
  for(let z=0;z<N;z++)for(let x=0;x<N;x++)if(known[z*N+x])for(let dz=-4;dz<=4;dz++)for(let dx=-4;dx<=4;dx++){const d2=dx*dx+dz*dz,xx=x+dx,zz=z+dz;if(d2>=16||xx<0||zz<0||xx>=N||zz>=N)continue;const i=zz*N+xx;if(!known[i]&&d2<nearestKnown[i])nearestKnown[i]=d2;}
  for(let z=0;z<N;z++)for(let x=0;x<N;x++){const i=z*N+x,j=i*4;bytes[j]=known[i]*255;bytes[j+1]=cur[i]*255;bytes[j+2]=known[i]?distance(known,x,z):r12DistanceByte[nearestKnown[i]];bytes[j+3]=cur[i]?distance(cur,x,z):0;}
 }
 return{knownCount,currentCount,unknownCount:N*N-knownCount};}
'''

def fog(s):
    start=s.index('function actualMask(t,bytes)');end=s.index('function floorBounds(cam)')
    return s[:start]+FOG+s[end:]

def storehouse(s):
    s=once(s,"const audit=JSON.parse(new TextDecoder().decode(await exact(base,m.audit))),credits=new TextDecoder().decode(await exact(base,m.credits));",
           "const [auditBytes,creditBytes]=await Promise.all([exact(base,m.audit),exact(base,m.credits)]),audit=JSON.parse(new TextDecoder().decode(auditBytes)),credits=new TextDecoder().decode(creditBytes);")
    s=once(s,"const loader=new GLTFLoader(),templates=new Map();\n for(const p of m.teams){\n  ck(p.team in PIN&&p.sha256===PIN[p.team]&&!templates.has(p.team),'actual unique team variant');",
           '''const templates=new Map(),teamKeys=new Set();
 for(const p of m.teams){ck(p.team in PIN&&p.sha256===PIN[p.team]&&!teamKeys.has(p.team),'actual unique team variant');teamKeys.add(p.team);}
 // Manifest is exact; exactly two independent pinned team variants. Separate
 // parsers keep GLTF decoder state independent, preserve original mesh checks
 // and install templates in their original order only after both succeed.
 const variants=await Promise.all(m.teams.map(async p=>{
  const loader=new GLTFLoader();''')
    s=once(s,'const detail=buildStorageDetail(body,byMaterial,p.team);templates.set(p.team,{scene,row,p,detail});\n }\n ck(templates.size===2',
           'const detail=buildStorageDetail(body,byMaterial,p.team);return {scene,row,p,detail};\n }));\n for(const t of variants)templates.set(t.p.team,t);\n ck(templates.size===2')
    return s

def stages(s):
    a="const images=new Map(),maps=new Map(),mats=new Map();for(const family of ['soil','boards','ashlar']){const q=manifest.textures[family];ck(q.source_path===SOURCE[family]&&HEX.test(q.decoded_rgba_sha256)&&Number.isSafeInteger(q.width)&&Number.isSafeInteger(q.height)&&q.width>0&&q.height>0,'actual source texture identity');const image=await createImageBitmap(new Blob([await exact(base,q)],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});ck(image.width===q.width&&image.height===q.height,'actual dimensions');images.set(family,image);"
    b="""const images=new Map(),maps=new Map(),mats=new Map(),families=['soil','boards','ashlar'];
 // All independent source bytes, exact pins and image dimensions validated
 // concurrently. No deferred stage rendering: every map and prototype still
 // ready and validated before returning the all-phase construction factory.
 for(const family of families){const q=manifest.textures[family];ck(q.source_path===SOURCE[family]&&HEX.test(q.decoded_rgba_sha256)&&Number.isSafeInteger(q.width)&&Number.isSafeInteger(q.height)&&q.width>0&&q.height>0,'actual source texture identity');}
 const results=await Promise.allSettled([exact(base,prototypePin),...families.map(async family=>{const q=manifest.textures[family];const image=await createImageBitmap(new Blob([await exact(base,q)],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(image.width!==q.width||image.height!==q.height){image.close();ck(false,'actual dimensions');}return image;})]);
 const rejected=results.find(q=>q.status==='rejected');if(rejected){for(const r of results.slice(1))if(r.status==='fulfilled')r.value.close();throw rejected.reason;}
 const prototypeBytes=results[0].value;
 for(let j=0;j<families.length;j++){const family=families[j],image=results[j+1].value;images.set(family,image);"""
    s=once(s,a,b)
    s=once(s,'decodeStageArtPrototypes(new Uint8Array(await exact(base,prototypePin)))','decodeStageArtPrototypes(new Uint8Array(prototypeBytes))')
    return s

def transform_scene(s):
    s=once(s,"./compatibility-r6-storehouse.mjs","./compatibility-r12-storehouse-parallel.mjs")
    s=once(s,"./compatibility-native-construction-art-host-r6.mjs","./compatibility-r12-stage-parallel.mjs")
    s=once(s,"./compatibility-atmosphere-r5.mjs","./compatibility-r12-atmosphere-exact.mjs")
    return s

def transform_launch(s):return s.replace('actual-r11-startup-stage','actual-r12-startup-stage')

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-r12-storehouse-parallel.mjs':storehouse((p/'compatibility-r6-storehouse.mjs').read_text()).encode(),
            'runtime/compatibility-r12-stage-parallel.mjs':stages((p/'compatibility-native-construction-art-host-r6.mjs').read_text()).encode(),
            'runtime/compatibility-r12-atmosphere-exact.mjs':fog((p/'compatibility-atmosphere-r5.mjs').read_text()).encode()}
