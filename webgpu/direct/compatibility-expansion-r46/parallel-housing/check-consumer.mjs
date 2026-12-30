import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {PROFILE,BRIDGE,MODEL,GEOMETRY,SCHEMA,decodeParallelGroundPreview,verifyParallelPaidHousing} from './parallel-preview-consumer.mjs';
const priorPath=process.argv[2]??'/tmp/vc-r45-prep/native-review/actual-native-qualification.json',oldPath=process.argv[3]??'/tmp/vc-r44-prep/map-preview/native-qualification-result.json';
const read=(p,sha)=>{const b=fs.readFileSync(p);assert.equal(crypto.createHash('sha256').update(b).digest('hex'),sha);return JSON.parse(b)};
const prior=read(priorPath,'035d863c3d3a2e5d8cba66a8162c6857616ee4d408d9320023575ede958dea15');
const old=read(oldPath,'03f17f358322a200647671eddcf9be1551c961db0d1032d70c7647794fc27342');
// Fabricated footprint fixture: translate real old V35 offsets to actual
// V45 prior target to exercise exact-count/shape identity and stale gates.
// V45 prior receipt reports count, not actual cell list; do not treat these
// translated cells as V45 actual, new preview, or rendered evidence.
const h=prior.housing,c=h.target,worker=h.worker,oldC=old.native_result.cell;
const footprint=old.native_result.preview.footprint.map(x=>x.map((n,i)=>n-oldC[i]+c[i]));
const camera={logical_rect:[0,0,960,540],position:[1,2,3],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:30,keep_aspect:1,near:.1,far:100};
const identity={profile:BRIDGE,count:6,model:MODEL,geometry:GEOMETRY,coordinate_space:'axial_qr',native_direct_scene:true,host_native_draw_lease:false,native_current_only_art:true};
const actor={id:worker,kind:'worker',seat:0,cell:[47,-117]};
const snapshot={active:true,seat:0,session:1,sequence:11,tick:0,input_allowed:true,terrain:{hex:true,width:337,radius:168},six_authority:identity,hud:{pending:'housing',rally:false,selected:[worker],bank:h.bank_before},actors:[actor],sites:[],view:camera};
const request={model:MODEL,geometry:GEOMETRY,kind:'housing',key:'one-explicit-tap',session:1,request_id:1,view_sequence:10,worker,expectedCell:c};
const row={schema:SCHEMA,profile:PROFILE,model:MODEL,geometry:GEOMETRY,session:1,kind:'housing',sample_sequence:10,tick:0,advisory:true,model_mutated:false,payment:false,state:'allowed',reason:'clear_current_sample',worker,cell:c,footprint};
const reply={session:1,request_id:1,accepted:true,reason:'read_only_parallel_current_housing_preview',snapshot,placement_preview_current_v1:row};
const frame={snapshot,rendered:{actualFrame:true,session:1,sequence:11,tick:0,actualCamera:camera},actualMapCount:6,actualGeometry:GEOMETRY,actualModel:MODEL,now:()=>true,latestKey:request.key};
const checks={};function check(k,v){assert.ok(v,k);checks[k]=true}
const neutral=(r=reply,q=request,f=frame)=>decodeParallelGroundPreview(r,q,f).tone==='neutral';
check('exact new V45 fixture green',decodeParallelGroundPreview(reply,request,frame).tone==='green');
check('explicit native blocked reason red',decodeParallelGroundPreview({...reply,placement_preview_current_v1:{...row,state:'blocked',reason:'occupied'}},request,frame).tone==='red');
check('new source map model identity required',neutral({...reply,placement_preview_current_v1:{...row,model:'v35'}}));
check('legacy schema refused',neutral({...reply,placement_preview_current_v1:{...row,schema:'vc-current-ground-preview/1'}}));
check('legacy receipt reason refused',neutral({...reply,reason:'read_only_current_ground_preview'}));
check('wrong native geometry despite identical width refused',neutral({...reply,snapshot:{...snapshot,six_authority:{...identity,geometry:'v35'}}}));
check('wrong renderer model refused',neutral(reply,request,{...frame,actualModel:'v35'}));
check('wrong packet model refused',neutral({...reply,snapshot:{...snapshot,six_authority:{...identity,model:'v35'}}}));
check('inexact camera refused',neutral(reply,request,{...frame,rendered:{...frame.rendered,actualCamera:{...camera,orthographic_size:29}}}));
check('old render sequence refused',neutral(reply,request,{...frame,rendered:{...frame.rendered,sequence:10}}));
check('wrong pointer candidate key refused',neutral(reply,request,{...frame,latestKey:'changed'}));
check('wrong session refused',neutral({...reply,session:2}));
check('wrong request id refused',neutral({...reply,request_id:0}));
check('non-advisory or payment flag never approves',neutral({...reply,placement_preview_current_v1:{...row,payment:true}}));
check('partial visible mask is neutral',neutral(reply,request,{...frame,now:p=>p.join(',')!==footprint[0].join(',')}));
check('duplicate cells refused',neutral({...reply,placement_preview_current_v1:{...row,footprint:[...footprint.slice(0,12),footprint[0]]}}));
check('unsupported other kind refused',neutral(reply,{...request,kind:'barracks'}));
check('wrong worker refused',neutral({...reply,placement_preview_current_v1:{...row,worker:2}}));
const {worker:unused,cell:absent,footprint:unusedMask,...unknownRow}=row;
check('unknown native result stays neutral without cells',decodeParallelGroundPreview({...reply,placement_preview_current_v1:{...unknownRow,state:'unknown',reason:'not_current'}},request,frame).footprint.length===0);
const paidSite={id:1,owner:0,kind:'housing',done:false,cell:c,footprint};
const paidSnap={...snapshot,sequence:12,hud:{...snapshot.hud,pending:'',bank:h.bank_after_paid},sites:[paidSite]};
const payReply={session:1,request_id:2,accepted:true,reason:'routed_native_input',snapshot:paidSnap};
const payFrame={...frame,snapshot:paidSnap,rendered:{...frame.rendered,sequence:12}};
const payRequest={id:2,model:MODEL,geometry:GEOMETRY,session:1,sequence:11,cell:c,bank:h.bank_before,priorIds:[]};
check('separate exact new site and 45 wood native ACK',verifyParallelPaidHousing(payReply,payRequest,payFrame)?.paid===true);
check('not completed asserted',verifyParallelPaidHousing(payReply,payRequest,payFrame)?.completed===false);
check('prior site not counted',verifyParallelPaidHousing(payReply,{...payRequest,priorIds:[1]},payFrame)===null);
check('wrong price not counted',verifyParallelPaidHousing(payReply,{...payRequest,bank:[115,100,24]},payFrame)===null);
check('preview ACK is not payment',verifyParallelPaidHousing({...payReply,reason:'read_only_parallel_current_housing_preview'},payRequest,payFrame)===null);
check('partial visibility not claimed paid',verifyParallelPaidHousing(payReply,payRequest,{...payFrame,now:p=>p.join(',')!==footprint[0].join(',')})===null);
check('stale rendered ACK not counted paid',verifyParallelPaidHousing(payReply,payRequest,{...payFrame,rendered:{...payFrame.rendered,sequence:11}})===null);
check('wrong map renderer not counted paid',verifyParallelPaidHousing(payReply,payRequest,{...payFrame,actualGeometry:'v35'})===null);
console.log(JSON.stringify({schema:'r46-parallel-housing-detached-consumer/1',scope:'fabricated transport/rendered frame fixture; V45 actual prior target, count and cost plus translated old V35 offsets, NOT actual V45 footprint, bridge or browser',checks,count:Object.keys(checks).length,pass:true},null,2));
