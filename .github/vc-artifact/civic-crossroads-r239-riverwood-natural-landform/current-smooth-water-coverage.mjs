/** Presentation-only smooth actual-water signed occupancy. No terrain mutation.
 * Integrate a Gaussian over each square cell, ignoring unknown cells rather
 * than treating exploration boundaries as dry. Draw remains inside original
 * water union, dry shoulder is only visual and does not alter collision. */
import {cellIndex} from './actual-topology.mjs';
const sig=.29,m=.85,cap=1.6;
function erf(x){const s=Math.sign(x),z=Math.abs(x),t=1/(1+.3275911*z);return s*(1-(((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t)*Math.exp(-z*z));}
function mass(x,c){const d=Math.SQRT2*sig;return .5*(erf((c+m*.5-x)/d)-erf((c-m*.5-x)/d));}
export function smoothActualWaterCoverage(t,data){
 if(t.hex||t.count!==4||Math.abs(t.cell_m-m)>1e-6)throw Error('HOLD exact Riverwood square authority');
 const out=new Float32Array(data.position.length/3);let count=0,interior=0,shoulder=0,min=1,max=0;
 for(let i=0;i<out.length;i++){
  const q=data.vcCell[2*i],r=data.vcCell[2*i+1],j=cellIndex(t,q,r);
  if(j<0||!t.current[j]||!t.explored[j]||t.known[j]!==2)continue;
  const x=data.position[3*i],z=data.position[3*i+2];let wet=0,known=0;
  for(let v=r-2;v<=r+2;v++)for(let u=q-2;u<=q+2;u++){
   const k=cellIndex(t,u,v);if(k<0||!t.current[k]||!t.explored[k]||![1,2,3].includes(t.known[k]))continue;
   const w=mass(x,u*m)*mass(z,v*m);known+=w;if(t.known[k]===2)wet+=w;
  }
  if(known<=0)throw Error('HOLD no actual current water support');
  const support=wet/known,d=data.waterBank[i];
  // Exact distance to shared dry shoreline limits material at source edge;
  // Gaussian support rounds interior concave/convex grid corners.
  const border=Math.min(1,d/.15),v=Math.max(0,Math.min(1,support*border));
  out[i]=v;count++;if(v>.79)interior++;if(v<.67)shoulder++;min=Math.min(v,min);max=Math.max(v,max);
 }
 if(count!==data.currentWaterVertices)throw Error('HOLD exact actual wet vertex inventory');
 return {values:out,actualCurrentWaterVertices:count,actualShoreInteriorVertices:interior,actualVisualShoulderVertices:shoulder,supportMin:count?min:0,supportMax:max,gaussianSigma:.29,unknownNotDry:true,noNewWaterCells:true};
}
