// Private map readability enhancement -- current-only, no game mutation.
export const RESOURCE_MARKERS=Object.freeze([
 Object.freeze({key:'food',color:'#f8dc75',shape:'circle',label:'糧食'}),
 Object.freeze({key:'wood',color:'#88cfa2',shape:'triangle',label:'木材'}),
 Object.freeze({key:'iron',color:'#a2dcfb',shape:'diamond',label:'鐵礦'})
]);
export function stockSymbolMap(s,current){
 const out=new Map();
 for(const stock of s.stocks??[]){
  if(!Number.isInteger(stock.id)||!Number.isInteger(stock.kind)||!RESOURCE_MARKERS[stock.kind]||stock.left<=0||!current(s.terrain,stock.cell)) continue;
  out.set(stock.id,RESOURCE_MARKERS[stock.kind]);
 }
 return out;
}
export function drawResourceStock(c,x,y,marker,scale=1){
 if(!marker)return;
 const r=3.7*scale;
 c.save();c.fillStyle=marker.color;c.strokeStyle='#182720';c.lineWidth=1.35*scale;
 c.beginPath();
 if(marker.shape==='circle')c.arc(x,y,r,0,Math.PI*2);
 else if(marker.shape==='triangle'){c.moveTo(x,y-r);c.lineTo(x+r,y+r*.8);c.lineTo(x-r,y+r*.8);c.closePath();}
 else{c.moveTo(x,y-r);c.lineTo(x+r,y);c.lineTo(x,y+r);c.lineTo(x-r,y);c.closePath();}
 c.fill();c.stroke();c.restore();
}
