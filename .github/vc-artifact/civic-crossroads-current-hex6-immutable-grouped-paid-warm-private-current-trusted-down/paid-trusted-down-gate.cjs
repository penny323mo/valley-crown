"use strict";
function exactPaidTrustedDownGate(p,x,ev,down,elapsed){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),identity=z=>[z.mode,z.id,z.session,z.model,z.view,z.point,z.logical,z.world,z.cell,z.footprint,z.selected,z.pending,z.facility,z.knownSiteIds,z.requestCount,z.paidAuthority];
 if(!p||!x||!ev.trusted||ev.pointerType!=="touch"||!ev.primary||!ev.canvas||!Number.isFinite(ev.distance)||ev.distance>2||!eq(identity(x),identity(p))||x.paidAuthority?.fee?.join()!=="0,70,0"||x.paidAuthority.nativeDisplayedExact!==true||x.paidAuthority.drawCurrentExact!==true||!Array.isArray(x.bank)||x.bank.length!==3||!x.bank.every(Number.isSafeInteger)||x.bank[1]<70||x.sequence<p.sequence||x.tick<p.tick)return false;
 if(ev.type==="pointerdown")return !down&&elapsed>=0&&elapsed<=20000;
 if(ev.type==="pointerup")return !!down&&down.pointerId===ev.pointerId&&elapsed>=0&&elapsed<=1000&&eq(identity(x),identity(down.current))&&eq(x.bank,down.current.bank)&&eq(x.paidWorker,down.current.paidWorker)&&x.sequence>=down.current.sequence&&x.tick>=down.current.tick;
 return false;
}
module.exports={exactPaidTrustedDownGate};
