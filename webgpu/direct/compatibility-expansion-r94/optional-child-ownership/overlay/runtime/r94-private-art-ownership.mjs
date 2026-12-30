/** Per optional scene only. Decoded GLTF objects owned by exact private
 * loader output, never borrowed role donor objects. Shared source textures
 * retain independent consumer leases; no cross-renderer/global cache. */
export function exclusiveGLTFOwner(){
 const geometry=new Set(),materials=new Set(),textures=new Set(),instances=new Set();let closed=false;
 const need=()=>{if(closed)throw Error('R94 closed GLTF owner')};
 function material(m){need();if(!m?.isMaterial)throw Error('R94 invalid material');materials.add(m);for(const x of Object.values(m))if(x?.isTexture)textures.add(x);}
 function capture(root){need();root.traverse(n=>{if(n.isMesh){if(n.geometry)geometry.add(n.geometry);for(const m of Array.isArray(n.material)?n.material:[n.material])material(m);}});}
 function ownGeometry(g){need();if(!g?.isBufferGeometry)throw Error("R94 invalid owned geometry");geometry.add(g);}
 function retireGeometry(g){need();if(!geometry.delete(g))throw Error('R94 not owned original geometry');g.dispose();}
 function ownInstance(n){need();instances.add(n);}
 function dispose(){if(closed)return;closed=true;const errors=[];const call=(x,f)=>{try{f()}catch(e){errors.push(String(e))}};
  for(const n of instances)call(n,()=>{n.removeFromParent();n.dispose();});
  for(const m of materials)call(m,()=>m.dispose());
  for(const g of geometry)call(g,()=>g.dispose());
  for(const t of textures)call(t,()=>t.dispose());
  // GLTF ImageBitmap backing may be loader-cache shared; no blind close.
  instances.clear();materials.clear();geometry.clear();textures.clear();
  if(errors.length)throw Error('R94 GLTF owner release faults '+JSON.stringify(errors));
 }
 return {capture,material,ownGeometry,retireGeometry,ownInstance,dispose,receipt:()=>({geometry:geometry.size,materials:materials.size,textures:textures.size,instances:instances.size,closed,actualGpuBytesUnmeasured:true})};
}
const hex=/^[a-f0-9]{64}$/;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function sampler(t){return {colorSpace:t.colorSpace,flipY:t.flipY,wrapS:t.wrapS,wrapT:t.wrapT,anisotropy:t.anisotropy,minFilter:t.minFilter,magFilter:t.magFilter,generateMipmaps:t.generateMipmaps,channel:t.channel,offset:t.offset.toArray(),repeat:t.repeat.toArray(),center:t.center.toArray(),rotation:t.rotation,matrixAutoUpdate:t.matrixAutoUpdate,premultiplyAlpha:t.premultiplyAlpha,unpackAlignment:t.unpackAlignment};}
const pins=Object.freeze({
 'court_diff.png':{sha:'37f59cb579c4f9bc991a4be85c607cc261c8a541523ad073926fdd91edbfcede',bytes:516456,color:true},
 'court_normal.png':{sha:'4fb4c8b4df1e34fefe35865e12ffa4c8173238d5ce2196077466cddc56d833ae',bytes:534293,color:false},
 'court_arm.png':{sha:'775e83ff4dd188fa5ef6cbeeb3718ef09c954e9b9d6a4b18b55bb16b9f822e7b',bytes:373002,color:false}
});
export function createCurrentCourtTexturePool(T,{assetBase,emit=()=>{}}){
 const base=new URL(assetBase),entries=new Map();let closed=false,acquisitions=0,reuses=0,received=0;
 function report(kind,extra={}){emit({kind:'r94-court-texture-ownership',event:kind,actualSourceLoads:received,actualConsumers:acquisitions,actualReuses:reuses,entries:entries.size,liveRefs:[...entries.values()].reduce((n,x)=>n+x.refs,0),actualGpuBytesUnmeasured:true,...extra});}
 function expected(color){return {colorSpace:color?T.SRGBColorSpace:T.NoColorSpace,flipY:true,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,anisotropy:4,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true,channel:0,offset:[0,0],repeat:[1,1],center:[0,0],rotation:0,matrixAutoUpdate:true,premultiplyAlpha:false,unpackAlignment:4};}
 function assertTexture(t,p){if(!t?.isTexture||t.image?.width!==512||t.image?.height!==512||!same(sampler(t),expected(p.color)))throw Error('R94 exact shared court texture sampler/dimensions HOLD');}
 async function acquire({name,sha,bytes,color,load}){
  if(closed||!hex.test(sha)||typeof load!=='function'||!same(pins[name],{sha,bytes,color}))throw Error('R94 unauthorized source pin');
  const key=new URL(name,base).href;let x=entries.get(key);
  if(x&&x.pending)throw Error('R94 concurrent shared court parse not admitted');
  if(x){assertTexture(x.texture,pins[name]);reuses++;}
  else{
   if(entries.size>=3)throw Error('R94 bounded shared court map count');
   x={refs:0,pending:true,texture:null};entries.set(key,x);
   try{x.texture=await load();assertTexture(x.texture,pins[name]);if(closed)throw Error('R94 shared court owner closed during decode');x.pending=false;received++;}
   catch(e){x.texture?.dispose();entries.delete(key);throw e;}
  }
  x.refs++;acquisitions++;let released=false;report('acquire',{name});
  return Object.freeze({texture:x.texture,release(){if(released)return;released=true;if(closed)return;assertTexture(x.texture,pins[name]);if(--x.refs===0){x.texture.dispose();entries.delete(key);}report('release',{name});}});
 }
 function dispose(){if(closed)return;closed=true;const outstanding=[...entries.values()].reduce((n,x)=>n+x.refs,0);for(const x of entries.values())x.texture?.dispose();entries.clear();report('dispose',{outstandingConsumerRefs:outstanding});}
 return {acquire,dispose,receipt:()=>({actualSourceLoads:received,actualConsumers:acquisitions,actualReuses:reuses,entries:entries.size})};
}
