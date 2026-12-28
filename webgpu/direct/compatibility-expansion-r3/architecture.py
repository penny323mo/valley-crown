"""R3 private compatibility-only completed trade/storage architecture.
No change to native state, existing proof-pinned routes, or asset bytes.
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError("architecture exact hook missing: "+a[:90])
    return s.replace(a,b,1)

STORE_DETAIL=r'''
// Original granary additions, measured against the audited CC-BY 4.0 source
// mesh (GranaryBody local units). Roof courses follow both actual roof planes;
// low apron/loading crates stay inside the original full 25-cell native mask.
// Each surface bucket shares its corresponding existing PBR source material.
function buildStorageDetail(body,materialByName,team){
 const rows=new Map(),counts={roofTiles:0,ridgeCaps:0,porchSupports:0,loadingCrates:0};
 function row(k){if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[]});return rows.get(k)}
 function quad(k,pts,n){const q=row(k),a=pts[0],b=pts[1],c=pts[2];const cross=new T.Vector3().subVectors(new T.Vector3(...b),new T.Vector3(...a)).cross(new T.Vector3().subVectors(new T.Vector3(...c),new T.Vector3(...a)));if(cross.dot(new T.Vector3(...n))<0)pts=[pts[0],pts[3],pts[2],pts[1]];for(const i of [0,1,2,0,2,3]){const v=pts[i];q.position.push(...v);q.normal.push(...n);q.uv.push(...(Math.abs(n[1])>.7?[v[0]*.55,v[2]*.55]:Math.abs(n[0])>.7?[v[2]*.55,v[1]*.55]:[v[0]*.55,v[1]*.55]));}}
 function prism(k,p){const faces=[[[0,1,2,3],null],[[4,7,6,5],null],[[0,4,5,1],null],[[1,5,6,2],null],[[2,6,7,3],null],[[3,7,4,0],null]]; const center=p.reduce((a,x)=>a.map((v,i)=>v+x[i]/8),[0,0,0]);for(const [ids] of faces){const pts=ids.map(i=>p[i]),a=new T.Vector3(...pts[0]),b=new T.Vector3(...pts[1]),c=new T.Vector3(...pts[2]);const n=b.clone().sub(a).cross(c.clone().sub(a)).normalize(),fc=pts.reduce((z,x)=>z.map((v,i)=>v+x[i]/4),[0,0,0]);if(n.dot(new T.Vector3(...fc).sub(new T.Vector3(...center)))<0)n.negate();quad(k,pts,n.toArray());}}
 function box(k,x0,x1,y0,y1,z0,z1){prism(k,[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]]);}
 function timberBrace(k,x0,y0,x1,y1,z,w,d){const l=Math.hypot(x1-x0,y1-y0),u=-(y1-y0)/l*w/2,v=(x1-x0)/l*w/2;prism(k,[[x0+u,y0+v,z-d],[x1+u,y1+v,z-d],[x1-u,y1-v,z-d],[x0-u,y0-v,z-d],[x0+u,y0+v,z+d],[x1+u,y1+v,z+d],[x1-u,y1-v,z+d],[x0-u,y0-v,z+d]])}
 // Measured upper profile y=5.169-1.065|z|, not a new independent structure.
 const roof=(z)=>5.169-1.065*Math.abs(z);
 for(const sign of [-1,1])for(let course=0;course<6;course++){
 const a=.12+course*.292,b=Math.min(1.86,a+.34);
 const xstart=-2.25+(course%2?.10:0);
 for(let i=0;i<11;i++){const x0=xstart+.41*i,x1=Math.min(2.25,x0+.39);if(x1-x0<.11)continue;
 const z0=sign*a,z1=sign*b,ya=roof(z0)+.035,yb=roof(z1)+.075;prism('Tile_Red',[[x0,ya-.025,z0],[x1,ya-.025,z0],[x1,yb-.025,z1],[x0,yb-.025,z1],[x0,ya+.025,z0],[x1,ya+.025,z0],[x1,yb+.025,z1],[x0,yb+.025,z1]]);counts.roofTiles++;
 }}
 for(let i=0;i<12;i++){const x0=-2.25+.375*i,x1=x0+.36;prism('Tile_Red',[[x0,5.065,-.13],[x1,5.065,-.13],[x1,5.065,.13],[x0,5.065,.13],[x0,5.27,-.08],[x1,5.27,-.08],[x1,5.27,.08],[x0,5.27,.08]]);counts.ridgeCaps++;}
 // Functional-looking loading apron, cut stone treads, oak posts & diagonal
 // joinery, shutter frame and two strapped grain crates. Decorative only.
 for(const x of [-1.56,1.56]){box('Stone_Trim',x-.15,x+.15,0,.24,1.92,2.22);box('Timber',x-.065,x+.065,.24,3.12,1.98,2.14);counts.porchSupports++;}
 box('Timber',-1.65,1.65,2.98,3.15,1.98,2.14);
 for(const sign of [-1,1])timberBrace('Timber',sign*1.55,2.4,sign*.98,3.02,2.05,.11,.075);
 for(let i=0;i<8;i++){const x=-1.53+i*.40;box('Boards',x,x+.36,.09,.16,1.53,2.51);}
 for(const z of [1.74,2.35]){box('Stone_Trim',-1.68,1.68,.015,.08,z,z+.10);}
 for(const x of [-1.08,-.54]){
 box('Boards',x,x+.42,.16,.71,2.10,2.49);
 for(const t of [.19,.62])box('Timber',x-.015,x+.435,t,t+.06,2.085,2.505);
 for(const t of [x+.055,x+.31])box('Iron',t,t+.027,.20,.69,2.49,2.515);counts.loadingCrates++;}
 // A readable faction-coloured inset pennant, mounted flat to the apron beam.
 const bannerMat=new T.MeshStandardMaterial({name:'original-granary-house-colour',color:team===0?0x387780:0x8b453b,roughness:.96,metalness:0});materialByName.set('banner',bannerMat);
 box('banner',-.22,.22,2.57,3.06,2.15,2.178);
 box('Timber',-.27,.27,3.055,3.095,2.14,2.19);
 let triangles=0;const geometries=[];
 for(const [key,q] of rows){const m=materialByName.get(key);ck(m?.isMeshStandardMaterial,'licensed source or original detail material '+key);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(q.position,3));g.setAttribute('normal',new T.Float32BufferAttribute(q.normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(q.uv,2)); if(m.vertexColors)g.setAttribute('color',new T.Float32BufferAttribute(new Float32Array(q.position.length).fill(1),3));g.computeBoundingBox();g.computeBoundingSphere();const mesh=new T.Mesh(g,m);mesh.name='r3-granary:'+key;mesh.castShadow=mesh.receiveShadow=true;body.add(mesh);triangles+=q.position.length/9;geometries.push(g);}
 return {...counts,triangles,materialBuckets:rows.size,originalSourceGeometryUnchanged:true};
}
'''

def transform_storehouse(s):
    s=once(s, "renderer?.backend?.isWebGPUBackend===true&&manifestPin", "renderer?.backend?.isWebGLBackend===true&&['127.0.0.1','localhost'].includes(location.hostname)&&manifestPin")
    s=once(s,"export async function loadCurrentCompletedStorehouse",STORE_DETAIL+"\nexport async function loadCurrentCompletedStorehouse")
    s=once(s,"templates.set(p.team,{scene,row,p});","const body=scene.getObjectByName('GranaryBody');ck(body,'actual source local body');const byMaterial=new Map(meshes.map(n=>[n.material.name,n.material]));const detail=buildStorageDetail(body,byMaterial,p.team);templates.set(p.team,{scene,row,p,detail});")
    s=once(s,"ck(triangles===2428,'all actual native source triangles supported')","ck(triangles===2428+t.detail.triangles,'all original and authored storehouse triangles supported')")
    s=once(s,"actual_source_geometry_preserved:true,actual_model_mutation:false","actual_source_geometry_preserved:true,actual_authored_storage_detail:t.detail,actual_rendered_triangles:triangles,actual_model_mutation:true")
    return s

def transform_scene(s):
    s=once(s,"'./current-completed-storehouse.mjs'","'./compatibility-r3-storehouse.mjs'")
    s=once(s,"!completedStorehouseManifestPin||expectedBackend!==\"webgpu\"","!completedStorehouseManifestPin||!explicitCastleGL||expectedBackend!==\"webgl2\"")
    s=once(s,"const storehouseSource=candidateCompletedStorehouse?await loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin}):null;", "let storehouseSource=null,storehouseSourceFailure=null;if(candidateCompletedStorehouse){try{storehouseSource=await loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin});}catch(e){storehouseSourceFailure=String(e)}}")
    # A failure to load the optional model cannot strand the entire opening;
    # the prior original template remains available, and the report says HOLD.
    s=once(s,"lastEvidence={status:", "lastEvidence={actualR3StorehouseSource:{loaded:!!storehouseSource,error:storehouseSourceFailure,scope:'4P Timber complete/current only',fallback:storehouseSourceFailure?'existing unmodified baseline path only':null},status:")
    return s

def transform_launch(s):
    return once(s,"candidateNativeConstructionProgressArt:true,nativeConstructionStageBase",'''candidateNativeConstructionProgressArt:true,candidateCompletedStorehouse:true,completedStorehouseBase:local("completed-storehouse/"),completedStorehouseManifestPin:{file:"storehouse-source-manifest.json",bytes:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].bytes,sha256:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].sha256},nativeConstructionStageBase''')

def overlay(package):
    return {"runtime/compatibility-r3-storehouse.mjs":transform_storehouse((package/"runtime/current-completed-storehouse.mjs").read_text()).encode()}
