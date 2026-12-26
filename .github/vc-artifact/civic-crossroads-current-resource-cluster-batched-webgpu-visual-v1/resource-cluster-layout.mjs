/** One native finite stock, multiple authentic visual sub-parts; no added
 * stock entity, quantity, collider, effect, or gameplay target. */
export const RESOURCE_CLUSTER=Object.freeze({
 food:[
 {name:'orchard-apple-main',source:'apple',x:-.50,z:-.20,yaw:0,scale:.27,ys:.275},
 {name:'orchard-apple-young',source:'apple',x:.57,z:.35,yaw:Math.PI*.5,scale:.22,ys:.225},
 {name:'berry-understory-left',source:'berry',x:-.42,z:.68,yaw:Math.PI*.5,scale:.49,ys:.62},
 {name:'berry-understory-right',source:'berry',x:.53,z:-.62,yaw:Math.PI,scale:.48,ys:.58}],
 iron:[
 {name:'iron-main-outcrop',source:'ore',x:-.13,z:-.04,yaw:0,scale:1.10,ys:2.0},
 {name:'iron-shoulder-vein',source:'ore',x:.79,z:.50,yaw:Math.PI*.5,scale:.46,ys:.72},
 {name:'iron-fragment-bed',source:'ore',x:.66,z:-.70,yaw:Math.PI,scale:.38,ys:.47}]
});
export function rotateCluster(kind,id){const p=kind===0?RESOURCE_CLUSTER.food:kind===2?RESOURCE_CLUSTER.iron:null;if(!p||!Number.isSafeInteger(id)||id<0)throw Error('HOLD exact finite stock type');const yaw=(id%4)*Math.PI/2,c=Math.cos(yaw),s=Math.sin(yaw);return p.map(x=>({...x,x:x.x*c+x.z*s,z:x.z*c-x.x*s,yaw:x.yaw+yaw}));}
