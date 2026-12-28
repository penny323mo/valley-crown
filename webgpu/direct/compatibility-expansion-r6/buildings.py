"""R6 actual native completed granary detail; no changes to native source pins,
gating, economic functionality, pathing, footprint, or old routes.

A pitched timber loading shelter, individual terracotta/slate courses with
restrained variation using source PBR maps, dressed masonry threshold, and
three linen grain sacks create a visibly inhabited working medieval granary.
"""
from pathlib import Path

EXTRA=r'''
 // A covered working loading bay attached to the existing granary. A timber
 // lean-to descends from the main wall at z=1.42 to its own eave at z=3.16,
 // protecting the apron without enlarging the actual occupied 25-cell mask.
 const shelterRoof=z=>3.055-.39*(z-1.42);
 for(const x of [-1.56,1.56]){
  box('Stone_Trim',x-.14,x+.14,0,.22,2.83,3.11);
  box('Timber',x-.074,x+.074,.22,2.43,2.9,3.04);
  timberBrace('Timber',x,1.91,x-Math.sign(x)*.46,2.42,2.97,.095,.071);
 }
 // Closed underside and independent courses above it prevent gaps when viewed
 // from the camera. All roof detail remains real, shadow-casting geometry.
 function roofPlate(k,x0,x1,z0,z1,thickness,raise=0){
  const y0=shelterRoof(z0)+raise,y1=shelterRoof(z1)+raise;
  prism(k,[[x0,y0-thickness,z0],[x1,y0-thickness,z0],[x1,y1-thickness,z1],[x0,y1-thickness,z1],[x0,y0,z0],[x1,y0,z0],[x1,y1,z1],[x0,y1,z1]]);
 }
 roofPlate('Boards',-1.78,1.78,1.42,3.16,.08);
 for(let i=0;i<4;i++){
  const x=-1.57+i*1.045;
  roofPlate('Timber',x-.036,x+.036,1.44,3.14,.145,-.075);
 }
 box('Timber',-1.72,1.72,2.295,2.435,2.9,3.065);
 for(let course=0;course<5;course++){
  const z0=1.46+course*.325,z1=Math.min(3.16,z0+.375);
  for(let j=0;j<10;j++){
   let x0=-1.755+j*.356-(course%2?.178:0),x1=x0+.350;
   x0=Math.max(-1.78,x0);x1=Math.min(1.78,x1);
   if(x1-x0<.055)continue;
   tint=ceramicTints[(course*13+j*7)%ceramicTints.length];
   roofPlate('Tile_Red',x0,x1,z0,z1,.043,.043+course*.002);counts.shelterTiles++;
  }
 }
 tint=[1,1,1];
 // Stone flagstones underneath the forward loading area (not a new walkway
 // or collider); door line x=+.25..+1.25 left clear of decorative sacks.
 for(let j=0;j<8;j++){
  const x=-1.58+j*.415;
  tint=stoneTints[j%stoneTints.length];
  box('Stone_Trim',x,x+.396,.015,.11,2.54,2.865);counts.loadingFlagstones++;
  box('Stone_Trim',x+.014,x+.388,.012,.08,2.88,3.13);counts.loadingFlagstones++;
 }
 tint=[1,1,1];
 // A timber sill and cleated doorway surround read in silhouette, using the
 // original source timber map; no collision or interaction geometry.
 for(const x of [.19,1.26])box('Timber',x-.032,x+.032,1.025,2.89,1.558,1.657);
 box('Timber',.11,1.35,2.87,2.99,1.548,1.665);
 box('Stone_Trim',.20,1.30,.96,1.04,1.54,1.69);
 // Linen is an authored procedural weave, not another downloaded asset.
 // The texture is deterministic, tiny (16x16 RGBA), repeating and opaque.
 const clothData=new Uint8Array(16*16*4);
 for(let z=0;z<16;z++)for(let x=0;x<16;x++){
  const b=(z*16+x)*4,v=((x^z)&1?8:-6)+((x%4===0||z%4===0)?-10:2);
  clothData[b]=194+v;clothData[b+1]=169+v;clothData[b+2]=124+v;clothData[b+3]=255;
 }
 const clothMap=new T.DataTexture(clothData,16,16,T.RGBAFormat);
 clothMap.colorSpace=T.SRGBColorSpace;clothMap.wrapS=clothMap.wrapT=T.RepeatWrapping;
 clothMap.magFilter=T.LinearFilter;clothMap.minFilter=T.LinearMipmapLinearFilter;
 clothMap.generateMipmaps=true;clothMap.repeat.set(7,7);clothMap.needsUpdate=true;
 materialByName.set('linen',new T.MeshStandardMaterial({name:'r6-handwoven-grain-sack',map:clothMap,roughness:1,metalness:0}));
 for(const [cx,cz,rot,scale] of [[1.49,2.27,.16,1],[1.43,2.61,-.20,.9],[-1.43,2.46,.35,.82]]){
  const rings=[[.09,.125],[.17,.182],[.39,.18],[.54,.111],[.58,.055]];
  const p=(i,k)=>{const [y,r]=rings[i],th=rot+k*Math.PI/5,r2=r*(k%2?.96:1);return [cx+Math.cos(th)*r2*scale,.10+y*scale,cz+Math.sin(th)*r2*.75*scale]};
  tint=[.89+scale*.11,.87+scale*.13,.85+scale*.15];
  for(let i=0;i<rings.length-1;i++)for(let k=0;k<10;k++){
   const pts=[p(i,k),p(i,k+1),p(i+1,k+1),p(i+1,k)],a=new T.Vector3(...pts[0]),b=new T.Vector3(...pts[1]),c=new T.Vector3(...pts[2]);
   const n=b.sub(a).cross(c.sub(a)).normalize(),mid=pts.reduce((v,p)=>v.add(new T.Vector3(...p)),new T.Vector3()).multiplyScalar(.25);
   if(n.dot(new T.Vector3(mid.x-cx,0,mid.z-cz))<0)n.negate();
   quad('linen',pts,n.toArray());
  }
  // Cap the tied neck without a false square silhouette.
  const crown=[cx,.10+.595*scale,cz];for(let k=0;k<10;k++){
   const a=p(4,k),b=p(4,k+1);quad('linen',[a,b,crown,crown],[0,1,0]);
  }
  tint=[.56,.43,.29];box('linen',cx-.061*scale,cx+.061*scale,.10+.555*scale,.10+.57*scale,cz-.048*scale,cz+.048*scale);
  counts.grainSacks++;
 }
 tint=[1,1,1];
'''

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R6 storehouse source anchor '+a[:100])
    return s.replace(a,b,1)

def transform_storehouse(s):
    s=once(s,'function buildStorageDetail(body,materialByName,team){','export function buildStorageDetail(body,materialByName,team){')
    s=once(s,'const rows=new Map(),counts={roofTiles:0,ridgeCaps:0,porchSupports:0,loadingCrates:0};', '''const rows=new Map(),counts={roofTiles:0,ridgeCaps:0,porchSupports:0,loadingCrates:0,shelterTiles:0,loadingFlagstones:0,grainSacks:0};
 const ceramicTints=[[.83,.87,.91],[.93,.9,.86],[1,1,1],[.78,.82,.84],[.94,.96,.95],[1,.95,.89],[.89,.91,.92]],stoneTints=[[.87,.9,.93],[.97,.94,.89],[.9,.9,.88],[1,1,1]];
 let tint=[1,1,1];''')
    s=once(s,'{position:[],normal:[],uv:[]}','{position:[],normal:[],uv:[],color:[]}')
    s=once(s,'q.position.push(...v);q.normal.push(...n);','q.position.push(...v);q.normal.push(...n);q.color.push(...tint);')
    s=once(s,"const z0=sign*a,z1=sign*b,ya=roof(z0)+.035,yb=roof(z1)+.075;prism('Tile_Red'","const z0=sign*a,z1=sign*b,ya=roof(z0)+.035,yb=roof(z1)+.075;tint=ceramicTints[(course*13+i*7+(sign===1?3:0))%ceramicTints.length];prism('Tile_Red'")
    s=once(s,"for(let i=0;i<12;i++){const x0=-2.25+.375*i,x1=x0+.36;prism('Tile_Red'", "for(let i=0;i<12;i++){const x0=-2.25+.375*i,x1=x0+.36;tint=ceramicTints[i%ceramicTints.length];prism('Tile_Red'")
    s=once(s,"// Functional-looking loading apron, cut stone treads, oak posts & diagonal","tint=[1,1,1];\n // Functional-looking loading apron, cut stone treads, oak posts & diagonal")
    s=once(s,".24,3.12,1.98,2.14",".24,2.88,1.98,2.14")
    s=once(s,"2.98,3.15,1.98,2.14","2.75,2.89,1.98,2.14")
    s=once(s,"2.4,sign*.98,3.02,2.05","2.25,sign*.98,2.79,2.05")
    s=once(s,"2.57,3.06,2.15,2.178","2.36,2.77,2.15,2.178")
    s=once(s,"3.055,3.095,2.14,2.19","2.765,2.805,2.14,2.19")
    s=once(s,"let triangles=0;const geometries=[];",EXTRA+"\n let triangles=0;const geometries=[];")
    s=once(s,"const m=materialByName.get(key);ck(m?.isMeshStandardMaterial,'licensed source or original detail material '+key);","const source=materialByName.get(key);ck(source?.isMeshStandardMaterial,'licensed source or original detail material '+key);const m=['linen','banner'].includes(key)?source:source.clone();m.vertexColors=true;")
    s=once(s,"if(m.vertexColors)g.setAttribute('color',new T.Float32BufferAttribute(new Float32Array(q.position.length).fill(1),3));","g.setAttribute('color',new T.Float32BufferAttribute(q.color,3));")
    s=once(s,"mesh.name='r3-granary:'+key","mesh.name='r6-granary:'+key")
    s=once(s,"originalSourceGeometryUnchanged:true","originalSourceGeometryUnchanged:true,actualR6WorkingGranary:true,actualSourcePBRMapsRetained:true,actualPerTileVertexTint:true,actualProceduralWeaveSize:16")
    return s

def transform_scene(s):
    return once(s,"'./compatibility-r3-storehouse.mjs'","'./compatibility-r6-storehouse.mjs'")

def overlay(root:Path):
    p=Path(root)
    return {'runtime/compatibility-r6-storehouse.mjs':transform_storehouse((p/'runtime/compatibility-r3-storehouse.mjs').read_text()).encode()}

def apply(root:Path):
    p=Path(root)
    for n,b in overlay(p).items():
        out=p/n
        if out.exists():raise ValueError('already exists '+n)
        out.write_bytes(b)
