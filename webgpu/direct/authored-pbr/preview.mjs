import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {openTradeArchitectureGeometry,retainedMarketComponents,transformMarketPoint,sourceZeroTriangle,OPEN_TRADE} from '/runtime/r285-market-exchange-clerestory.mjs';
import {ensureAuthoredVertexColor as colorHouse} from '/runtime/mature-house-frontage-dormer.mjs';
import {ensureAuthoredVertexColor as colorMarket} from '/runtime/r285-market-exchange-clerestory.mjs';
import {ensureAuthoredVertexColor as colorBarracks} from '/runtime/mature-garrison-frontage-precinct.mjs';
import {matureHouseFrontageGeometry} from '/runtime/mature-house-frontage-geometry-dormer.mjs';
import {matureGarrisonGeometry} from '/runtime/mature-garrison-geometry-precinct.mjs';
const scene=new T.Scene(), renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
const size=[880,720];renderer.setSize(...size);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.16;document.body.appendChild(renderer.domElement);
scene.background=new T.Color('#233330');const camera=new T.OrthographicCamera(-4.15,4.15,3.4,-3.4,.1,100);camera.position.set(8,8.8,11);camera.lookAt(0,1.5,0);
scene.add(new T.HemisphereLight(0xffefce,0x5b7068,2.2));
const sun=new T.DirectionalLight(0xffe5bc,3.05);sun.position.set(-6,11,7);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:.1,far:30});sun.shadow.normalBias=.014;scene.add(sun);
const ktx=new KTX2Loader().setTranscoderPath('/assets/tevy-decoders/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);
const [house,stall]=await Promise.all(['/assets/tevy/timber-frame-house-lod1.glb','/assets/tevy/bakers-awning-stall-lod1.glb'].map(x=>loader.loadAsync(x)));
const materials=new Map();house.scene.traverse(o=>{if(o.isMesh){for(const m of Array.isArray(o.material)?o.material:[o.material]) if(['daub_l1','oak_l1','wood_l1','shingle_l1','dark_l1'].includes(m.name))materials.set(m.name.slice(0,-3),m)}});
if(materials.size!==5)throw Error('actual donor material set mismatch '+materials.size);
const tl=new T.TextureLoader(),names=['d76b47bdbc1cebdab9f3d4e0a2702e605aca74cb95fe6d3dad813354b76c0604','c9b06df201760153718e835cc8dae7bbd66089b81cd752309b386cbcd70756b9','eb2cd73e6842f6fb832abb31c9e1c50c8a3498824d026e07ffab791eb8f65749'];
const [d,n,a]=await Promise.all(names.map(x=>tl.loadAsync('/assets/barracks/texture-512x512-'+x+'.png')));
for(const x of [d,n,a]){x.flipY=false;x.wrapS=x.wrapT=T.RepeatWrapping;x.anisotropy=4}d.colorSpace=T.SRGBColorSpace;
materials.set('stone',new T.MeshStandardMaterial({map:d,normalMap:n,aoMap:a,roughnessMap:a,roughness:1,normalScale:new T.Vector2(.56,.56)}));
function geom(r){const g=new T.BufferGeometry();for(const [key,values,n]of [['position',r.positions,3],['normal',r.normals,3],['uv',r.uv,2],['uv1',r.uv,2],['color',r.colors,3]])if(values)g.setAttribute(key,new T.Float32BufferAttribute(values,n));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();return g;}
const base=openTradeArchitectureGeometry(),houseArt=matureHouseFrontageGeometry(),barracks=matureGarrisonGeometry();let meshes=[];stall.scene.traverse(o=>{if(o.isMesh)meshes.push(o)});if(meshes.length!==1)throw Error('stall count');
const m=meshes[0],g=m.geometry,p=g.getAttribute('position'),norm=g.getAttribute('normal'),uv=g.getAttribute('uv'),color=g.getAttribute('color'),parts=retainedMarketComponents(p,g.index),r={positions:[],normals:[],uv:[],colors:[],indices:[]};
for(const part of parts.kept)for(const i of part.triangles){const ids=parts.ids.slice(i*3,i*3+3);if(sourceZeroTriangle(...ids.map(j=>parts.v[j])))continue;for(const j of ids){const q=transformMarketPoint(part.kind,parts.v[j]),normal=[norm.getX(j),norm.getY(j),norm.getZ(j)].map((x,k)=>x/OPEN_TRADE[part.kind].scale[k]),len=Math.hypot(...normal);r.indices.push(r.positions.length/3);r.positions.push(...q);r.normals.push(...normal.map(x=>x/len));r.uv.push(uv.getX(j),uv.getY(j));r.colors.push(color.getX(j),color.getY(j),color.getZ(j));}}
if(r.indices.length/3!==1680)throw Error('retained source triangles changed');
const kept=new T.Mesh(geom(r),m.material);kept.castShadow=kept.receiveShadow=true;scene.add(kept);const ashlar=materials.get('stone').clone();ashlar.normalScale=new T.Vector2(.37,.37);ashlar.color.setRGB(1.055,1.025,.985);materials.set('ashlar',ashlar);materials.set('wardenCloth',new T.MeshStandardMaterial({vertexColors:true,color:0xffffff,roughness:.97,metalness:0,side:T.DoubleSide}));
let group;const floor=new T.Mesh(new T.PlaneGeometry(50,50),new T.MeshStandardMaterial({color:0x586442,roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.02;floor.receiveShadow=true;scene.add(floor);
const models={house:{data:houseArt,ensure:colorHouse,retain:0},barracks:{data:barracks,ensure:colorBarracks,retain:0},market:{data:base,ensure:colorMarket,retain:1680}};
const facts={};
for(const [name,{data,ensure,retain}] of Object.entries(models)){
 const byMaterial={};let triangles=retain;
 for(const [k,row]of Object.entries(data.rows)){
  const g=geom(row),mat=materials.get(k);if(!mat)throw Error('missing material '+k);
  const original=g.getAttribute('color'),position=g.getAttribute('position'),index=g.index;
  const action=ensure(g,mat),color=g.getAttribute('color');
  if(action==='neutral-added'&&(!color||color.count!==position.count||!color.array.every(v=>v===1)))throw Error('neutral exact');
  if(action==='preserved'&&color!==original)throw Error('authored color identity changed');
  if(g.getAttribute('position')!==position||g.index!==index)throw Error('topology changed');
  if(mat.vertexColors&&(!color||color.count!==position.count))throw Error('color omitted');
  if(action==='not-required'&&color!==original)throw Error('nonvertex material changed');
  const count=index.count/3;triangles+=count;byMaterial[k]={action,vertices:position.count,triangles:count};g.dispose();
 }
 facts[name]={triangles,materials:Object.keys(data.rows).length+(retain?1:0),byMaterial};
}
for(const [_,{ensure}] of Object.entries(models)){
 const g=new T.BufferGeometry(),p=new T.Float32BufferAttribute([0,0,0,1,0,0,0,1,0],3);g.setAttribute('position',p);
 g.setAttribute('color',new T.Float32BufferAttribute([1,1,1],3));let rejected=false;
 try{ensure(g,{vertexColors:true})}catch{rejected=true}if(!rejected)throw Error('invalid existing count accepted');
 g.setAttribute('color',new T.Float32BufferAttribute([1,1,1,1,NaN,1,1,1,1],3));rejected=false;
 try{ensure(g,{vertexColors:true})}catch{rejected=true}if(!rejected)throw Error('nonfinite color accepted');
}
window.drawVariant=(name,variant)=>{const {data,ensure}=models[name];if(group){scene.remove(group);group.traverse(x=>{if(x.isMesh)x.geometry.dispose()});}group=new T.Group();kept.visible=name==='market';for(const [k,row]of Object.entries(data.rows)){const geometry=geom(row),material=materials.get(k);if(variant==='new')ensure(geometry,material);const mesh=new T.Mesh(geometry,material);mesh.castShadow=mesh.receiveShadow=true;group.add(mesh);}scene.add(group);renderer.render(scene,camera);return {draws:renderer.info.render.calls,triangles:renderer.info.render.triangles};};
window.receipt={models:facts,renderer:renderer.getContext().getParameter(renderer.getContext().VERSION),invalidColorRejections:6,topologyIdentityPreserved:true,retainedSourceColorsUnmodified:true};
window.drawVariant('house','old');window.ready=true;
