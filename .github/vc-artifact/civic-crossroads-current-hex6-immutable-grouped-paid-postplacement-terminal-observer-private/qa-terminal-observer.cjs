"use strict";
const fs=require("node:fs"),os=require("node:os"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto");
const {createPassiveTerminalObserver}=require("./terminal-observer.cjs");
(async()=>{const out=fs.mkdtempSync(path.join(os.tmpdir(),"count6-terminal-observer-q-")),receipt={};let reads=0,saves=0;
 const base={started:true,loading:false,fatal:false,message:"",actualNativeFallback:true,native:{session:1,sequence:620,tick:340,paused:true,input_allowed:false,sites:[{id:5,owner:0,kind:"barracks",done:false}],hud:{bank:[139,96,56]},terrain_art_current:{actual_map_count:6},native_viewport_recovery:{actual_native_battle_attached:true,hold:true,actual_hold_tick:340}},displayed:{session:1,sequence:619,tick:339,sites:[{id:5,owner:0,kind:"barracks",done:false}]},evidence:{session:1,sequence:619,tick:339,status:"HOLD",reason:"test-observed-reason",missing:[]},safeRecoveryEvidence:{actualTest:true},events:[{kind:"actual-webgpu-sync-fault",error:"test"}],requests:[],replies:[],errors:[]};
 const page={waitForTimeout:async()=>{},evaluate:async()=>{reads++;return base}};
 const o=createPassiveTerminalObserver({page,out,siteId:5,session:1,receipt,save:()=>{saves++}});for(let i=0;i<70;i++)o.observe({...base,native:{...base.native,sequence:i+1}});await o.fault(base);
 assert(reads===0&&saves===1&&receipt.actualTerminalPassiveDiagnostic.actualNoPhysicalOrBridgeAction);const f=receipt.actualTerminalPassiveDiagnostic.files;assert(f.length===11);for(const x of f){const b=fs.readFileSync(path.join(out,x.file));assert.equal(crypto.createHash("sha256").update(b).digest("hex"),x.sha256)}
 const q=JSON.parse(fs.readFileSync(path.join(out,"actual-terminal-observer-summary.json")));assert.equal(q.first.renderer.reason,"test-observed-reason");assert.equal(q.sequenceRing.length,64);assert.equal(q.first.native.sequence,620);assert.equal(q.first.displayed.sequence,619);
 console.log("Passive terminal fixture CPU ring/hash/reason proof PASS; synthetic QA only");fs.rmSync(out,{recursive:true,force:true})
})().catch(e=>{console.error(e);process.exitCode=1});
