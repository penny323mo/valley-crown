from pathlib import Path
import hashlib,json,re
D=Path(__file__).parent;O=D/'overlay/runtime';B=Path('/tmp/vc-r93-prep/optional-current-residency/overlay/runtime');S=Path('/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-private-stage/runtime')
original={}
def read(n):
 p=B/n if (B/n).exists() else S/n
 original[n]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'base':'R93' if p.parent==B else 'R87'}
 return p.read_text()
def c(s,a,b):
 assert s.count(a)==1,(s.count(a),a[:150]);return s.replace(a,b,1)
def save(n,s):(O/n).write_text(s)
# Exact preflight visible art scope: current native identity and full mask,
# not forced camera/rows/old screenshot. Source factories only if meaningful.
n='r58-four-hd-scene.mjs';s=read(n);s='import {createCurrentCourtTexturePool} from "./r94-private-art-ownership.mjs";\n'+s
a=' const initialFlagFamily=actualFlagFamilyCatalog(catalog.statics);'
b=""" function currentArtDemand(s){
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const near=(p,margin)=>{const v=s.view,[,,w,h]=v.logical_rect,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),d=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0);return Math.abs(dot(v.basis[0]))<=height*w/h/2+margin&&Math.abs(dot(v.basis[1]))<=height/2+margin;};
  const full=cells=>Array.isArray(cells)&&cells.length>0&&new Set(cells.map(c=>c.join(","))).size===cells.length&&cells.every(c=>visible(s,c));
  const k=s.settlement_authority,keep=s.keeps.find(x=>x.id===0&&x.team===0&&x.alive),kr=k?.rows?.find(x=>x.key==="keep:0"&&x.kind==="town_center"&&x.id===0&&x.team===0&&x.complete);
  const keepAdmitted=k?.schema==="vc-r183-settlement-authority/1"&&k.eligible===true&&!!keep&&!!kr&&kr.cells?.length===81&&full(kr.cells)&&same(keep.cell,kr.cell)&&same(keep.world,kr.pose?.world)&&near(keep.world,5);
  const woods=s.stock_art_current,nonwood=s.nonwood_stock_art_current;
  const rows=(bucket,kinds,margin)=>Array.isArray(bucket?.rows)?bucket.rows.filter(r=>{const a=s.stocks.find(x=>x.id===r.id);return kinds.includes(r.kind)&&a&&a.kind===r.kind&&a.owner===r.owner&&a.left===r.left&&r.left>0&&same(a.cell,r.cell)&&same(a.world,r.world)&&full(r.cells)&&visible(s,r.cell)&&near(r.world,margin);}).map(r=>r.id):[];
  const groves=woods?.schema==="vc-r188-current-stock-art/1"?rows(woods,[1],5):[],resources=nonwood?.schema==="vc-r210-current-nonwood-stock-art/1"?rows(nonwood,[0,2],4):[];
  return {ready:keepAdmitted&&groves.length>0&&resources.length>0,keepAdmitted,actualCurrentNearGroves:groves,actualCurrentNearNonwood:resources};
 }
 const firstArtDemand=currentArtDemand(initialNativeSnapshot);
 onStartupStage({stage:"r94_current_visible_architecture_woodland_demand",...firstArtDemand});
 if(!firstArtDemand.ready)throw Error("R94 no current visible complete keep/woodland/resource demand; retain native without optional prewarm");
"""+a
s=c(s,a,b)
s=c(s,'const next=makeCurrentRolePlan(s);const unresolved=','const demand=currentArtDemand(s);if(!demand.ready)throw Error("R94 current visible art demand changed; retain native");const next=makeCurrentRolePlan(s);const unresolved=')
a=' const [meadow,earth]=await timed("pinned_ground_base_textures_serial",()=>settledTextures(assetBase,catalog.textures));'
s=c(s,a,a+'\n const sharedCourtPool=createCurrentCourtTexturePool(T,{assetBase:terrainAssetBase,emit:v=>onStartupStage({stage:"r94_shared_court_textures",...v})});rollback.own("shared court source map owner",()=>sharedCourtPool.dispose());')
s=c(s,'createTevySettlementPilot({renderer,r93VisiblePaidKinds:initialPaidKinds,','createTevySettlementPilot({renderer,sharedCourtPool,r93VisiblePaidKinds:initialPaidKinds,')
s=c(s,'createR193Terrain:createCurrentTerrainPbr)({renderer,r58HDMode,','createR193Terrain:createCurrentTerrainPbr)({renderer,sharedCourtPool,r58HDMode,')
s=c(s,'  task("cargo support",()=>r35CargoSupport.dispose());','  task("shared court source map owner",()=>sharedCourtPool.dispose());task("cargo support",()=>r35CargoSupport.dispose());')
save(n,s)
# Pass scene-local pool to keep owner via settlement/fortress.
n='r58-four-hd-settlement.mjs';s=read(n);s=c(s,'createTevySettlementPilot({renderer,r93VisiblePaidKinds=null,','createTevySettlementPilot({renderer,sharedCourtPool=null,r93VisiblePaidKinds=null,')
s=c(s,'{catalog,r58HDMode,hdAssetBase,keepTemplate:templates.get("town_center"),','{catalog,sharedCourtPool,r58HDMode,hdAssetBase,keepTemplate:templates.get("town_center"),');save(n,s)
# Shared court owner and isolated returned base. Serial textures, precise partial cleanup.
n='keep-court-architecture.mjs';s=read(n);s='import {makeStartupRollback,sequentialOwned} from "./r93-startup-lifetime.mjs";\n'+s
s=c(s,'createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase})','createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase,sharedCourtPool=null})')
a=' const [ward,service,...tx]=await Promise.all([catalog.get(\'timber-frame-house\',2),catalog.get(\'bakers-awning-stall\',2),...Object.entries(TEX).map(([n,p])=>exactTex(terrainAssetBase,n,p))]);'
b=""" const rollback=makeStartupRollback();try{
 const ward=await catalog.get('timber-frame-house',2),service=await catalog.get('bakers-awning-stall',2);
 const leases=await sequentialOwned(Object.entries(TEX).map(([n,p])=>async()=>{if(sharedCourtPool)return sharedCourtPool.acquire({name:n+".png",sha:p[0],bytes:p[1],color:p[2],load:()=>exactTex(terrainAssetBase,n,p)});const texture=await exactTex(terrainAssetBase,n,p);return {texture,release:()=>texture.dispose()};}),x=>x.release());
 rollback.own("exact court texture leases",()=>{for(const x of leases)x.release();});const tx=leases.map(x=>x.texture);"""
s=c(s,a,b)
a=' const {width:w,depth:d,z,y}=COURT_LAYOUT.paving;'
s=c(s,a,' rollback.own("court material",()=>mat.dispose());\n'+a)
s=c(s,'g.setIndex([0,1,2,0,2,3]);','g.setIndex([0,1,2,0,2,3]);rollback.own("court geometry",()=>g.dispose());')
s=c(s,' return {instantiate(row){',' rollback.commit();return {instantiate(row){')
s=c(s,'},dispose(){g.dispose();mat.dispose();for(const t of tx)t.dispose()}};\n}','},dispose(){g.dispose();mat.dispose();for(const x of leases)x.release()}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
# Terrain consumer borrows only exact court images. Distinct shore/HD remain owned.
n='r58-four-hd-terrain.mjs';s=read(n);s=c(s,'createCurrentTerrainPbr({renderer,assetBase,r58HDMode,','createCurrentTerrainPbr({renderer,sharedCourtPool=null,assetBase,r58HDMode,')
a=""" const loaded=await sequentialOwned([()=>loadFourGround(T,hdAssetBase,r58HDMode),...["court_diff","court_normal","court_arm","track_photo"].map(k=>()=>realTexture(assetBase,pins[k]))],v=>v.textures?disposeHDTextures(v.textures):v.dispose());
 const [groundHD,stone,norm,orm,shoreTrack]=loaded;rollback.own("ground source photos",()=>disposeHDTextures(groundHD.textures));for(const t of [stone,norm,orm,shoreTrack])rollback.own("contact texture",()=>t.dispose());"""
b=""" const groundHD=await loadFourGround(T,hdAssetBase,r58HDMode);rollback.own("ground source photos",()=>disposeHDTextures(groundHD.textures));
 const leases=await sequentialOwned(["court_diff","court_normal","court_arm"].map(k=>async()=>{const p=pins[k];if(sharedCourtPool)return sharedCourtPool.acquire({name:p.name,sha:p.sha,bytes:p.bytes,color:p.color,load:()=>realTexture(assetBase,p)});const texture=await realTexture(assetBase,p);return {texture,release:()=>texture.dispose()};}),v=>v.release());
 rollback.own("shared court consumer leases",()=>{for(const v of leases)v.release();});
 const [stone,norm,orm]=leases.map(x=>x.texture),shoreTrack=await realTexture(assetBase,pins.track_photo);rollback.own("shore track texture",()=>shoreTrack.dispose());"""
s=c(s,a,b)
s=c(s,'for(const t of [stone,norm,orm,shoreTrack,design,auth,road,court])t.dispose();disposeHDTextures(groundHD.textures)','for(const t of [shoreTrack,design,auth,road,court])t.dispose();for(const v of leases)v.release();disposeHDTextures(groundHD.textures)')
save(n,s)
# Fortress exact original map bytes: serial independent owner and partial rollback
n='r58-four-hd-fortress.mjs';s=read(n);s='import {makeStartupRollback,sequentialOwned} from "./r93-startup-lifetime.mjs";\n'+s
s=c(s,'if(bitmap.width!==512||bitmap.height!==512)throw Error(\'HOLD actual stone dimensions\');','if(bitmap.width!==512||bitmap.height!==512){bitmap.close();throw Error(\'HOLD actual stone dimensions\');}')
s=c(s,'createMatureFortressCourt({catalog,r58HDMode,','createMatureFortressCourt({catalog,sharedCourtPool=null,r58HDMode,')
s=c(s,' const base=await createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase});',' const rollback=makeStartupRollback();try{\n const base=await createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase,sharedCourtPool});rollback.own("keep court",()=>base.dispose());')
s=c(s,'roofMat.side=T.FrontSide;','roofMat.side=T.FrontSide;rollback.own("roof material clone",()=>roofMat.dispose());')
s=c(s,' const textures=await Promise.all(Object.values(STONE).map(x=>exactTexture(barracksBase,x))),[map,normalMap,orm]=textures.map(x=>x.t),material=new T.MeshStandardMaterial(', ' const textures=await sequentialOwned(Object.values(STONE).map(x=>()=>exactTexture(barracksBase,x)),x=>{x.t.dispose();x.bitmap.close();});rollback.own("exact stone bitmaps",()=>{for(const x of textures){x.t.dispose();x.bitmap.close();}});const [map,normalMap,orm]=textures.map(x=>x.t),material=new T.MeshStandardMaterial(')
s=c(s,' const art=matureFortressGeometry(),stone=geom(art.stone),roof=geom(art.roof),pavers=paving();',' rollback.own("fortress material",()=>material.dispose());\n const art=matureFortressGeometry(),stone=geom(art.stone);rollback.own("fortress stone",()=>stone.dispose());const roof=geom(art.roof);rollback.own("fortress roof",()=>roof.dispose());const pavers=paving();rollback.own("fortress pavers",()=>pavers.dispose());')
s=c(s,'const mainDetail=candidateMainKeepDetail?await createMainKeepDetail(material):null;const original=','const mainDetail=candidateMainKeepDetail?await createMainKeepDetail(material):null;if(mainDetail)rollback.own("main detail",()=>mainDetail.dispose());const original=')
s=c(s,' return {instantiate(row){',' if(original)rollback.own("original hall",()=>original.dispose());rollback.commit();return {instantiate(row){')
s=c(s,'x.bitmap.close();}}};\n}','x.bitmap.close();}}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
# Private woodland exact GLTF resource owner. Register before source validation,
# material substitution and instancing; detach and release once on failure/close.
n='compatibility-r34-woodland-cached.mjs';s=read(n);s='import {exclusiveGLTFOwner} from "./r94-private-art-ownership.mjs";\nimport {makeStartupRollback} from "./r93-startup-lifetime.mjs";\n'+s
a="const ktx=await createVerifiedKTX2(renderer,db.href),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map(),leafCache=new Map(),leafProof=[];"
b="""const rollback=makeStartupRollback(),owner=exclusiveGLTFOwner();try{
 const ktx=await createVerifiedKTX2(renderer,db.href);rollback.own("woodland decoder",()=>ktx.dispose());rollback.own("woodland original/art GLTF resources",()=>owner.dispose());
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map(),leafCache=new Map(),leafProof=[];"""
s=c(s,a,b)
s=c(s,"'./')).scene;model.updateMatrixWorld(true);","'./')).scene;owner.capture(model);model.updateMatrixWorld(true);")
s=c(s,'n.material=Array.isArray(n.material)?n.material.map(m=>portThinLeaf(m,leafCache,leafProof)):portThinLeaf(n.material,leafCache,leafProof);const instance=','n.material=Array.isArray(n.material)?n.material.map(m=>portThinLeaf(m,leafCache,leafProof)):portThinLeaf(n.material,leafCache,leafProof);for(const m of Array.isArray(n.material)?n.material:[n.material])owner.material(m);const instance=')
s=c(s,'entityGroup.add(instance);pieces.push(','owner.ownInstance(instance);entityGroup.add(instance);pieces.push(')
s=c(s,' return{sync(s){const a=s?.stock_art_current;',' rollback.commit();let disposed=false;return{sync(s){const a=s?.stock_art_current;')
a='return last;},dispose(){clear();for(const t of proto.values())for(const p of t.pieces){p.instance.removeFromParent();p.instance.dispose();p.n.geometry.dispose();for(const m of Array.isArray(p.n.material)?p.n.material:[p.n.material])m.dispose();}for(const m of leafCache.keys())m.dispose();ktx.dispose();}};\n}'
b='return last;},dispose(){if(disposed)return;disposed=true;try{clear();owner.dispose();}finally{leafCache.clear();proto.clear();ktx.dispose();}}};\n }catch(e){rollback.rollback(e);throw e;}\n}'
s=c(s,a,b)
s=c(s,'function portThinLeaf(m,cache,proof){','function portThinLeaf(m,cache,proof,owner){')
s=c(s,' const daylight=vec3(', ' owner.material(leaf);\n const daylight=vec3(')
s=s.replace('portThinLeaf(m,leafCache,leafProof)','portThinLeaf(m,leafCache,leafProof,owner)').replace('portThinLeaf(n.material,leafCache,leafProof)','portThinLeaf(n.material,leafCache,leafProof,owner)')
save(n,s)
# Tevy loader owns only parsed GLTF outputs, not catalog borrowers or global image backing.
n='tevy-catalog-loader.mjs';s=read(n);s='import {exclusiveGLTFOwner} from "./r94-private-art-ownership.mjs";\n'+s
s=c(s,'loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),loaded=new Map();','loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),loaded=new Map(),owner=exclusiveGLTFOwner();let disposed=false;')
s=c(s,'  const root=g.scene;root.updateMatrixWorld(true);','  const root=g.scene;owner.capture(root);root.updateMatrixWorld(true);')
a='return {get,dispose(){for(const {wrapper} of loaded.values())wrapper.traverse(n=>{if(n.isMesh){n.geometry.dispose();for(const m of Array.isArray(n.material)?n.material:[n.material])m.dispose()}});ktx.dispose()}};'
b='return {get,dispose(){if(disposed)return;disposed=true;try{owner.dispose();}finally{loaded.clear();ktx.dispose()}}};'
s=c(s,a,b);save(n,s)
# Nonwood has private apple GLTF but borrowed berry/ore role clones: never capture
# borrower materials/geometries; separate explicit author resource owners.
n='compatibility-r33-sat-resource-pilot.mjs';s=read(n);s='import {exclusiveGLTFOwner} from "./r94-private-art-ownership.mjs";\nimport {makeStartupRollback} from "./r93-startup-lifetime.mjs";\nimport {createVerifiedKTX2} from "./verified-decoder-byte-pool.mjs";\n'+s
s=c(s,'function applePrototype(g){','function applePrototype(g,owner){')
s=c(s,'before.dispose();}rows.push(r);','owner.retireGeometry(before);}rows.push(r);')
# capture new geometry after prototype; all previously captured resources owned
a="for(const[n,p]of Object.entries(dec))await exactly(new URL(n,db),...p);await MeshoptDecoder.ready;const ktx=new KTX2Loader().setTranscoderPath(db.href).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);const apple=applePrototype(await loader.parseAsync(await exactly(new URL(Apple.file,ab),Apple.bytes,Apple.sha),'./')),berry=sourceTemplate(templates.get(OLD.berry.key),OLD.berry),ore=sourceTemplate(templates.get(OLD.ore.key),OLD.ore);const appleFruit=adornSourceFruit(apple,'apple'),berryFruit=adornSourceFruit(berry,'berry');"
b="""const rollback=makeStartupRollback(),owner=exclusiveGLTFOwner();try{
 const ktx=await createVerifiedKTX2(renderer,db.href);rollback.own("nonwood decoder",()=>ktx.dispose());rollback.own("private apple source",()=>owner.dispose());
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);
 const parsed=await loader.parseAsync(await exactly(new URL(Apple.file,ab),Apple.bytes,Apple.sha),'./');owner.capture(parsed.scene);let apple;
 try{apple=applePrototype(parsed,owner);}finally{owner.capture(parsed.scene);}
 const berry=sourceTemplate(templates.get(OLD.berry.key),OLD.berry),ore=sourceTemplate(templates.get(OLD.ore.key),OLD.ore);
 const appleFruit=adornSourceFruit(apple,'apple');if(appleFruit)owner.capture(apple.root);
 const berryFruit=adornSourceFruit(berry,'berry');if(berryFruit)rollback.own("separate authored berry fruit",()=>{berryFruit.geometry.dispose();berryFruit.material.dispose();});"""
s=c(s,a,b)
s=c(s,'const orePort=portIronOutcrop(ore);const ironstone=','const orePort=portIronOutcrop(ore);rollback.own("borrower iron port material only",()=>orePort.dispose());const ironstone=')
s=c(s,' const r10Decoration=createR10OrchardMaterial();',' if(ironstone)rollback.own("private mineral material",()=>ironstone.dispose());\n const r10Decoration=createR10OrchardMaterial();rollback.own("orchard decoration",()=>{r10Decoration.material.dispose();r10Decoration.map.dispose();});')
s=c(s,' return{sync(s){const a=s?.nonwood_stock_art_current,',' rollback.commit();let disposed=false;return{sync(s){const a=s?.nonwood_stock_art_current,')
a='dispose(){reset();r10Decoration.material.dispose();r10Decoration.map.dispose();ironstone?.dispose();orePort.dispose();ktx.dispose();if(berryFruit){berryFruit.geometry.dispose();berryFruit.material.dispose();}apple.root.traverse(n=>{if(n.isMesh){n.geometry.dispose();n.material.dispose();}});}};\n}'
b='dispose(){if(disposed)return;disposed=true;const errors=[],step=f=>{try{f()}catch(e){errors.push(String(e))}};step(reset);step(()=>r10Decoration.material.dispose());step(()=>r10Decoration.map.dispose());step(()=>ironstone?.dispose());step(()=>orePort.dispose());if(berryFruit){step(()=>berryFruit.geometry.dispose());step(()=>berryFruit.material.dispose());}step(()=>owner.dispose());step(()=>ktx.dispose());if(errors.length)throw Error("R94 nonwood cleanup "+JSON.stringify(errors));}};\n }catch(e){rollback.rollback(e);throw e;}\n}'
s=c(s,a,b)
s=c(s,'function portIronOutcrop(src){','function portIronOutcrop(src,onOwned){')
s=c(s,' const sample=texture(m.map).rgb',' onOwned(port);\n const sample=texture(m.map).rgb')
s=c(s,'function adornSourceFruit(src,kind){','function adornSourceFruit(src,kind,own){')
s=c(s," const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox();g.computeBoundingSphere();"," const g=new T.BufferGeometry();own.ownGeometry(g);g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox();g.computeBoundingSphere();")
s=c(s,"metalness:0});const mesh=new T.Mesh(g,mat);mesh.name='actual-source-attached-r5-'+kind;","metalness:0});own.material(mat);const mesh=new T.Mesh(g,mat);mesh.name='actual-source-attached-r5-'+kind;")
s=c(s,"const appleFruit=adornSourceFruit(apple,'apple');if(appleFruit)owner.capture(apple.root);","const appleFruit=adornSourceFruit(apple,'apple',owner);")
s=c(s,'const berryFruit=adornSourceFruit(berry,\'berry\');if(berryFruit)rollback.own("separate authored berry fruit",()=>{berryFruit.geometry.dispose();berryFruit.material.dispose();});','const berryOwner=exclusiveGLTFOwner();rollback.own("separate authored berry fruit only",()=>berryOwner.dispose());const berryFruit=adornSourceFruit(berry,\'berry\',berryOwner);')
s=c(s,'const orePort=portIronOutcrop(ore);rollback.own("borrower iron port material only",()=>orePort.dispose());','const orePort=portIronOutcrop(ore,m=>rollback.own("borrower iron port material only",()=>m.dispose()));')
s=c(s,'if(berryFruit){step(()=>berryFruit.geometry.dispose());step(()=>berryFruit.material.dispose());}step(()=>owner.dispose());','step(()=>berryOwner.dispose());step(()=>owner.dispose());')
save(n,s)
# Mineral maps serial and failure ownership; exact original source definitions unchanged.
n='compatibility-r33-sat-mineral-atlas.mjs';s=read(n);s='import {makeStartupRollback,sequentialOwned} from "./r93-startup-lifetime.mjs";\n'+s
s=c(s,"ck(im.width===1632&&im.height===544,'exact guarded atlas dimensions');","if(im.width!==1632||im.height!==544){im.close();throw Error('HOLD exact guarded atlas dimensions');}")
a=' const maps=Object.fromEntries(await Promise.all(Object.keys(pins).map(async n=>[n,await get(n)])));'
b=' const rollback=makeStartupRollback();try{\n const maps=Object.fromEntries(await sequentialOwned(Object.keys(pins).map(n=>async()=>[n,await get(n)]),x=>{x[1].tex.dispose();x[1].im.close();}));rollback.own("mineral exact image maps",()=>{for(const m of Object.values(maps)){m.tex.dispose();m.im.close();}});'
s=c(s,a,b)
s=c(s,' const geometries=new Map(),uv=',' rollback.own("mineral authored material",()=>authored.dispose());\n const geometries=new Map(),uv=')
s=c(s,' return {instantiate,dispose(){',' rollback.commit();return {instantiate,dispose(){')
s=c(s,'geometries.clear();}};\n}','geometries.clear();}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={'schema':'vc-r94-source-only-private-child-art-ownership/1','base_r93_receipt_sha256':'292b4861ee95675a5361c69f9228ce09bed719cc7c805a2a8e9eaa0810fef677','base_r87_stage_receipt_sha256':'c04f1171eb93bfe631c0ac468274375a6aef42056b8c087c114a18932a67a7cf','original_runtime':original,'overlay_files':{str(p.relative_to(D/'overlay')):sha(p) for p in sorted((D/'overlay').rglob('*')) if p.is_file()},'scope':'private optional source only, no engine/browser/raster/CI/public/crash qualification','actual_engine':False,'actual_browser':False,'public':False,'actual_crash_fixed':False}
(D/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
