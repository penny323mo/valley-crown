import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createMeasuredRasterBudget as make} from './compatibility-measured-raster-r43.mjs';
const profile={software:true,pixelRatio:.5};
const hw={software:false,pixelRatio:1};
const gate=(n,t,pending=false)=>({actualCompletedFences:n,actualGpuSubmissions:n+Number(pending),actualFencePending:pending,lastActualFenceCompleteWallMs:t});
function stub(){let changes=[];return {changes,setPixelRatio:n=>changes.push(n)}}
let checks=0;const check=(fn)=>{fn();checks++};
check(()=>{const r=stub(),b=make(hw,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,3000),3000);b.beforeDraw(r,gate(2,6500),6500,true);assert.equal(b.effectiveRatio(),1);assert.deepEqual(r.changes,[])});
check(()=>{const r=stub(),b=make(profile,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,2200),2200);assert.equal(b.effectiveRatio(),.375);b.beforeDraw(r,gate(2,3600),3600);assert.equal(b.effectiveRatio(),.375);b.beforeDraw(r,gate(3,5450),5450);assert.equal(b.effectiveRatio(),.3125);assert.deepEqual(r.changes,[.375,.3125]);const p=b.receipt(null);assert.equal(p.actualSevereRasterReductions,1);assert.equal(p.actualLastObservedDrawRatio,.375)});
check(()=>{const r=stub(),b=make(profile,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,2200),2200);b.beforeDraw(r,gate(1,2200,true),6000);assert.equal(b.effectiveRatio(),.375);b.beforeDraw(r,gate(2,6500),6500);assert.equal(b.effectiveRatio(),.375);assert.equal(b.receipt(null).actualSevereRasterReductions,0)});
check(()=>{const r=stub(),b=make(profile,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,2200),2200);b.beforeDraw(r,gate(2,4400),4400,true);assert.equal(b.effectiveRatio(),.3125);for(let n=3;n<34;n++)b.beforeDraw(r,gate(n,4400+(n-2)*200),4400+(n-2)*200,true);assert.equal(b.effectiveRatio(),.3125);assert.equal(b.receipt(null).actualPromotions,0)});
check(()=>{const r=stub(),b=make(profile,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,2200),2200);b.beforeDraw(r,gate(2,4400),4400);for(let n=3;n<=26;n++)b.beforeDraw(r,gate(n,4400+(n-2)*200),4400+(n-2)*200);assert.equal(b.effectiveRatio(),.375);assert.equal(b.receipt(null).actualPromotions,1)});
check(()=>{const r=stub(),b=make(profile,1);b.beforeDraw(r,gate(0,0),0);b.beforeDraw(r,gate(1,2200),2200);b.beforeDraw(r,gate(2,4000),4000);b.beforeDraw(r,gate(3,5900),5900);assert.equal(b.effectiveRatio(),.3125);assert.equal(b.receipt(null).actualSevereRasterReductions,1)});
// R42 trace observed wall replay, *not live*; initial floor replay setup
// models the real observed .375 ratio before these retained trace rows.
const v=JSON.parse(readFileSync(process.argv[2]||'/tmp/vc-r42-four-smoke/receipt.json','utf8')),rows=v.frame_trace.lastHold.rows;
const p=rows.filter(r=>r[1]==='gpu-poll-result'&&r[10]==='ready');const q=rows.filter(r=>r[1]==='render-call-enter');const r=stub(),b=make(profile,1);
b.beforeDraw(r,gate(45,122000),122000);b.beforeDraw(r,gate(46,124466.5),124499.70000000298);
const replay=[];
for(const e of q){const a=p.find(x=>x[2]===e[2]);if(!a||a[11]===46)continue;b.beforeDraw(r,gate(a[11],a[0]),e[0]);replay.push({frame:e[2],sequence:e[5],completedFence:a[11],observedDrawWall:e[0],ratio:b.effectiveRatio(),observedPriorFenceWallMs:b.receipt(null).lastObservedFenceLatencyMs,reason:b.receipt(null).lastReason})}
check(()=>{let x=replay.find(x=>x.completedFence===60);assert(x);assert.equal(x.frame,104);assert.equal(x.ratio,.3125);assert(x.observedPriorFenceWallMs>1700);assert.equal(replay.find(x=>x.completedFence===59).ratio,.375)});
console.log(JSON.stringify({detached:true,realBrowser:false,exactChecks:checks,observedSourceTraceReplayCounterfactual:replay,nominalFramebufferAreaReductionAtSoftwareFloor:1-(.3125/.375)**2,noHardwareChange:true,noNativeMutation:true,noLeaseOrSchedulingChange:true},null,2));
