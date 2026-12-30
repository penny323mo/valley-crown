/** Detached CPU geometry fixture only: arbitrary synthetic current cells,
 * synthetic texture metadata with no decoded image. No actual native,
 * browser, GPU draw, asset admission or visual evidence. */
import assert from 'node:assert/strict';
import * as T from '../vendor/three/build/three.webgpu.js';
import {createSixEnvironmentTufts} from './parallel-current-meadow-tufts-r78.mjs';
const scene=new T.Scene(),map=new T.Texture({width:2048,height:2048});
const set={pins:[{role:'meadow_diff',sha256:'8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113',officialSha256:'8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113',derived:false,width:2048,height:2048,license:'CC0 1.0'}],textures:[map],proof:{profile:'vc-r54-real-cc0-photo-hd/1',preset:'full',kind:'ground',actualRuntimeDecoded:true,actualExactByteIdentity:true,actualSourceDimensionsVerified:true,higherResolutionMapSourceNotUpscaled:true}};
const t={hex:true,radius:168,width:337,cell_m:.85,current:new Uint8Array(113569).fill(1),explored:new Uint8Array(113569).fill(1),known:new Uint8Array(113569).fill(1),current_b64:'fixture',explored_b64:'fixture',known_terrain_b64:'fixture'};
const road=new Uint8Array(113569);
for(let q=20;q<70;q++)road[(-110+168)*337+q+168]=1;
const a={active:true,session:1,proof:{profile:'vc-r46-parallel-fronts-six/1',currentOnlyEntities:true,nativeMutation:false},terrain:t,road:{bytes:road,b64:'fixture'},view:{logical_rect:[0,0,1168,540],keep_aspect:1,orthographic_size:31,near:.05,far:360,position:[-36.7879486,37,-58.4910354],basis:[[.707106828,0,.707106828],[.50000006,.70710677,-.50000006],[-.49999997,.70710689,.49999997]]},rows:{keeps:[],sites:[],flags:[],stocks:[{id:1,kind:1,left:100,cell:[45,-115]}]},masks:new Map([['stock:1',[[45,-115]]]])};
const effect=createSixEnvironmentTufts(T,{scene,hdGround:set}),receipt=effect.update(a,[{id:'stock:1',stockFit:{ok:true}}]);
assert(receipt.actualTufts>0&&receipt.actualTufts<=384&&receipt.actualTriangles===receipt.actualTufts*24);
assert(receipt.minCurrentHexClearanceM>.01&&receipt.maximumActualHeightM<.4&&receipt.additionalTextureObjects===0&&receipt.actualSharedOriginalTextureIdentity===true);
assert(effect.update(a,[{id:'stock:1',stockFit:{ok:true}}]).reused===true);
effect.clear();assert(scene.children[0].count===0);effect.dispose();assert(scene.children.length===0);
console.log('detached CPU instance geometry budget/clearance/cache policy PASS; synthetic fixture, no native/browser/asset admission or image');
