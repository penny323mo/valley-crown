/** Actual transformed launcher recovery UI control flow; mock DOM/authoritative packet, not a physical/browser run. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const q=readFileSync(process.argv[2]||'/tmp/vc-r30-work/resume-launch-test.js','utf8');
const a=q.indexOf("const r30RecoveryVerifier="),b=q.indexOf("function createNativeDrawLease(",a),c=q.indexOf("let r30ResumePending="),d=q.indexOf("const titleState=()=>",c);assert(a>=0&&b>a&&c>b&&d>c);
const PROFILE="r29-viewport-safe-resume-v1",held={active:true,paused:true,input_allowed:false,session:8,tick:44,sequence:100,hud:{lifecycle_state:"paused",lifecycle_commands:[{action:"resume_external_renderer",token:"lifecycle:7:generation:2"}]},native_viewport_recovery:{profile:PROFILE,hold:true,actual_paused:true,actual_tick:44,actual_hold_tick:44,actual_native_battle_attached:true,actual_viewport_disable_3d:true,actual_old_battle_fallback_forbidden:true,automatic_save:false,automatic_return:false,actual_model_identity:"-123",generation:2,challenge_sequence:98,resume_ready:true}};
const receipt={generation:2,session:8,model_identity:"-123",tick:44,sequence:99,heartbeat:3};
const make=()=>({style:{},dataset:{},hidden:false,disabled:false,events:{},setAttribute(){},append(){},addEventListener(type,fn){this.events[type]=fn}});
const doc={visibilityState:"visible",body:make(),createElement:make,addEventListener(){}},badge=make();
const host={native_draw_state:"presented",native_draw_heartbeat:3};let current=held,release=0,nativeMenu=0,calls=[];
const client={get snapshot(){return current;},lifecycle(token){calls.push(token);return 11;}};
const game={heldRecoveryState:{active:true,generation:2,session:8,model_identity:"-123",tick:44,challenge_sequence:98},
resumeAfterActualNative({reply,token,generation}){assert.equal(reply.request_id,11);assert.equal(token,"lifecycle:7:generation:2");assert.equal(generation,2);release++;return true;},
showNativeRecoveryMenu(gesture){assert.equal(gesture.isTrusted,true);nativeMenu++;return true;}};
const drawLease={recoveryReceipt:()=>receipt};const logs=[],requests=[];
const body=q.slice(a,b)+"\n"+q.slice(c,d)+"\nreturn {r30Panel,r30ResumeButton,r30NativeMenuButton,r30PaintResume,r30ReadRecovery,r30OnResumeReply,r30ClearResumePending};";
const f=new Function("document","client","game","drawLease","host","nativeMenuBadge","requests","log","bounded","overlay","error","fail","revealSafe","setTimeout","clearTimeout", "let r30RecoveryOptIn=true,fatal=false,gameSession=8,nativeMenuPending=false,nativeMenuSawPaused=false;"+body);
const ui=f(doc,client,game,drawLease,host,badge,requests,(...x)=>logs.push(x),(a,x)=>a.push(x),()=>{},()=>{},()=>{throw Error("unexpected failure")},()=>{},()=>15,()=>{});
let n=0;const check=(x,msg)=>{assert(x,msg);n++};
ui.r30PaintResume();check(ui.r30ReadRecovery().ready&&!ui.r30ResumeButton.hidden,"native exact ready+receipt yields visible action");
ui.r30ResumeButton.events.click({isTrusted:false});check(calls.length===0,"untrusted click no transport");
ui.r30ResumeButton.events.click({isTrusted:true});check(calls.length===1&&calls[0]==="lifecycle:7:generation:2","trusted click exact one transport");
ui.r30ResumeButton.events.click({isTrusted:true});check(calls.length===1&&ui.r30ReadRecovery().pending?.request_id===11,"pending prevents duplicate sends");
ui.r30NativeMenuButton.events.click({isTrusted:true});check(nativeMenu===0,"pending cannot leave native menu while dispatching");
ui.r30OnResumeReply({request_id:12,session:8,accepted:true});check(release===0&&ui.r30ReadRecovery().pending,"wrong request cannot release");
current={...held,sequence:101,paused:false,input_allowed:true,hud:{...held.hud,lifecycle_state:"battle"},native_viewport_recovery:{...held.native_viewport_recovery,hold:false,actual_paused:false}};
ui.r30OnResumeReply({request_id:11,session:8,accepted:true,reason:"same_native_renderer_resume",snapshot:current});check(release===1&&ui.r30ReadRecovery().lastAck?.rendererReleased===true&&ui.r30ReadRecovery().lastAck?.heldTick===44&&!ui.r30ReadRecovery().pending,"accepted native reply calls exact renderer re-admission");
ui.r30OnResumeReply({request_id:11,session:8,accepted:true,reason:"same_native_renderer_resume",snapshot:current});check(release===1,"duplicate acknowledgement cannot call release");
current=held;ui.r30PaintResume();ui.r30NativeMenuButton.events.click({isTrusted:false});check(nativeMenu===0,"untrusted native menu blocked");ui.r30NativeMenuButton.events.click({isTrusted:true});check(nativeMenu===1&&ui.r30Panel.hidden,"trusted fallback opens native menu, no lifecycle transport");
console.log(JSON.stringify({checks:n,failures:0,fixture:"R30 transformed recovery UI control flow; mock DOM/native packets only"}));
