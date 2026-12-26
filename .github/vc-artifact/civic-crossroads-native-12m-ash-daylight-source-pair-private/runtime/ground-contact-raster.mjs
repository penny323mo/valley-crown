/** Dynamic truthful architectural contact signal, not a new map or shadow
 * simulation. Source triangles clipped to physical near-ground plane. */
const H=.40,R=.47,F=4,N=112;
export const CONTACT=Object.freeze({height:H,radius:R,samplesPerCell:F,atlasSide:N*F,maxNearTriangles:60000,maxSamples:14000000});
const eq=(a,b)=>Math.abs(a-b)<1e-10;
export function clipGround(tri){
 if(!Array.isArray(tri)||tri.length!==3||tri.some(p=>p.length!==3||p.some(x=>!Number.isFinite(x))))throw Error('actual contact finite source triangle');
 let out=[];for(let i=0;i<3;i++){const a=tri[i],b=tri[(i+1)%3],da=a[1]<=H,db=b[1]<=H;if(da)out.push([a[0],a[2]]);if(da!==db){const q=(H-a[1])/(b[1]-a[1]);out.push([a[0]+(b[0]-a[0])*q,a[2]+(b[2]-a[2])*q]);}}
 out=out.filter((p,i)=>!i||!eq(p[0],out[i-1][0])||!eq(p[1],out[i-1][1]));if(out.length>1&&eq(out[0][0],out.at(-1)[0])&&eq(out[0][1],out.at(-1)[1]))out.pop();
 return out;
}
function distance(p,poly){let inside=false,best=Infinity;
 for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],delta=[b[0]-a[0],b[1]-a[1]],L=delta[0]**2+delta[1]**2,t=L?Math.max(0,Math.min(1,((p[0]-a[0])*delta[0]+(p[1]-a[1])*delta[1])/L)):0;best=Math.min(best,(a[0]+t*delta[0]-p[0])**2+(a[1]+t*delta[1]-p[1])**2);if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;}
 return inside?0:Math.sqrt(best);
}
export function rasterGroundContact({origin,size,cell_m,authority,polygons}){
 const [ox,oz]=origin,[w,h]=size,side=CONTACT.atlasSide,step=cell_m/F; if(![ox,oz,w,h].every(Number.isSafeInteger)||w<1||h<1||w>N||h>N||Math.abs(cell_m-.85)>1e-6||authority.length!==w*h*4||!Array.isArray(polygons)||polygons.length>CONTACT.maxNearTriangles)throw Error('HOLD actual bounded contact inputs');
 const pixels=new Uint8Array(side*side);let visits=0;
 for(const poly of polygons){if(!poly.length)continue;const xs=poly.map(x=>x[0]),zs=poly.map(x=>x[1]),xp=x=>Math.floor((x/cell_m-ox+.5)*F),zp=z=>Math.floor((z/cell_m-oz+.5)*F);const x0=Math.max(0,xp(Math.min(...xs)-R)),x1=Math.min(w*F-1,xp(Math.max(...xs)+R)),z0=Math.max(0,zp(Math.min(...zs)-R)),z1=Math.min(h*F-1,zp(Math.max(...zs)+R));
  for(let y=z0;y<=z1;y++)for(let x=x0;x<=x1;x++){if(++visits>CONTACT.maxSamples)throw Error('HOLD bounded contact raster cost');const ai=(Math.floor(y/F)*w+Math.floor(x/F))*4;if(authority[ai]!==255)continue;const q=[(ox-.5)*cell_m+(x+.5)*step,(oz-.5)*cell_m+(y+.5)*step],d=distance(q,poly);if(d>=R)continue;const k=Math.max(0,1-d/R),v=Math.round(255*k*k*(3-2*k)),i=y*side+x;pixels[i]=Math.max(pixels[i],v);}
 }
 let changed=0,noncurrent=0;for(let y=0;y<side;y++)for(let x=0;x<side;x++){const v=pixels[y*side+x];if(v){if(x>=w*F||y>=h*F||authority[(Math.floor(y/F)*w+Math.floor(x/F))*4]!==255)noncurrent++;changed++;}}if(noncurrent)throw Error('HOLD noncurrent contact');return{pixels,changed,noncurrent,visits,sourcePolygons:polygons.length};
}
