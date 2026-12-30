#!/usr/bin/env python3
"""Exact private R177 implementation overlay; no Godot/runtime or network."""
import pathlib,hashlib,json,re
W=pathlib.Path('/workspace/scratch/539b1a9434de')
O=pathlib.Path(__file__).resolve().parent
J=W/'vc-r177-native-only-stage/frontier-r177-native-playable-private.js'
B=W/'vc-r177-progressive-private-web-prep/native-only-boot.template.mjs'
PCK=W/'vc-r177-native-only-export/output/frontier-r177-native-playable-private.pck'
OLD_JS='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981'
OLD_BOOT='8964d34cf3a93f19c1ad3c80be2b6814e6abec916f4043e3730dd96585afcbc0'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def exact_replace(t,a,b):
 need(t.count(a)==1,'unique exact anchor: '+a[:100])
 return t.replace(a,b,1)
def patch_js(s):
 # Ordinary preload/drag/drop path remains IDENTICAL except for an opt-in
 # branch. Fresh exact private counterpart only; no global canOwn setting.
 old='copy_to_fs:function(path,buffer){const idx=path.lastIndexOf("/");let dir="/";if(idx>0){dir=path.slice(0,idx)}try{FS.stat(dir)}catch(e){if(e.errno!==GodotFS.ENOENT){GodotRuntime.error(e)}FS.mkdirTree(dir)}FS.writeFile(path,new Uint8Array(buffer))}'
 new='''copy_to_fs:function(path,buffer,privateVerifiedPack){if(privateVerifiedPack!==undefined){if(GodotFS._vc179Adopted||!privateVerifiedPack||privateVerifiedPack.schema!=="vc-r179-exclusive-verified-mainpack/1"||!/^frontier-r[0-9]+-native-playable-private-[a-f0-9]{64}\\.pck$/.test(path)||!path.endsWith("-"+privateVerifiedPack.sha256+".pck")||!/^[a-f0-9]{64}$/.test(privateVerifiedPack.sha256)||!(buffer instanceof ArrayBuffer)||buffer.resizable===true||!Number.isSafeInteger(privateVerifiedPack.bytes)||privateVerifiedPack.bytes<=0||buffer.byteLength!==privateVerifiedPack.bytes||FS.cwd()!=="/"||FS.analyzePath(path).exists){throw new Error("R179 verified pack adoption scope")}const bytes=new Uint8Array(buffer);FS.writeFile(path,bytes,{canOwn:true,flags:193});const node=FS.lookupPath(path,{follow:true}).node;const actual=!!node&&node.usedBytes===buffer.byteLength&&node.contents instanceof Uint8Array&&node.contents.buffer===buffer&&node.contents.byteOffset===0&&node.contents.byteLength===buffer.byteLength;if(!actual){throw new Error("R179 actual MEMFS exclusive pack alias not bound")}GodotFS._vc179Adopted=true;return {schema:privateVerifiedPack.schema,actualBytes:node.usedBytes,actualSameBackingBuffer:true,actualExternalRefDropped:false,actualPath:path}}const idx=path.lastIndexOf("/");let dir="/";if(idx>0){dir=path.slice(0,idx)}try{FS.stat(dir)}catch(e){if(e.errno!==GodotFS.ENOENT){GodotRuntime.error(e)}FS.mkdirTree(dir)}FS.writeFile(path,new Uint8Array(buffer))}'''
 s=exact_replace(s,old,new)
 old="""copyToFS: function (path, buffer) {
				if (this.rtenv == null) {
					throw new Error('Engine must be inited before copying files');
				}
				this.rtenv['copyToFS'](path, buffer);
			},"""
 new="""copyToFS: function (path, buffer, privateVerifiedPack) {
				if (this.rtenv == null) {
					throw new Error('Engine must be inited before copying files');
				}
				return this.rtenv['copyToFS'](path, buffer, privateVerifiedPack);
			},"""
 return exact_replace(s,old,new)
def patch_boot(s):
 s=exact_replace(s,"let budget=null,latest=null,client=null,booted=false,state='native-loading',reason='';","let budget=null,latest=null,client=null,booted=false,state='native-loading',reason='',packAdoption=null;")
 # Passive metadata only. No underlying engine reference or pack buffer exposed.
 s=exact_replace(s,"renderer:'native_webgl2_only',freshness:","renderer:'native_webgl2_only',actualPackAdoption:packAdoption?structuredClone(packAdoption):null,freshness:")
 s=exact_replace(s,"  let pack=await bytes(p.path,p);\n  const response=await Engine.load(m.stem,m.wasm.bytes);let w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');w=null;",
 """  // Verify WASM before retaining the 251MB pack. This scoped helper ends
  // before init/pack transfer; the official loader controls its own lifetime.
  async function verifyWasm(){const response=await Engine.load(m.stem,m.wasm.bytes);const w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');}
  await verifyWasm();""")
 old="  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);await e.preloadFile(pack,p.path);pack=null;"
 new="""  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);
  ck(p.path===m.stem+'-'+p.sha256+'.pck'&&/^[a-f0-9]{64}$/.test(p.sha256)&&typeof e.copyToFS==='function','exact verified pack admission');
  // Exactly one hash check of the exact same full ArrayBuffer. No streaming
  // integrity relaxation, cache trick, second pack fetch or start retry.
  let pack=await bytes(p.path,p);
  const adopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256});
  ck(adopted?.schema==='vc-r179-exclusive-verified-mainpack/1'&&adopted.actualSameBackingBuffer===true&&adopted.actualBytes===p.bytes&&adopted.actualPath===p.path,'actual exclusive MEMFS pack adoption');
  pack=null; // no external owner; only actual engine MEMFS owns backing data
  packAdoption=Object.freeze({...adopted,actualExternalRefDropped:true,actualPackPreloadQueueUsed:false,actualWasmVerifiedBeforePack:true,actualHeapOrRSSMeasured:false});"""
 return exact_replace(s,old,new)
def main():
 js=J.read_bytes();boot=B.read_bytes()
 need(sha(js)==OLD_JS and sha(boot)==OLD_BOOT,'exact R177 stage and template')
 s=js.decode();t=boot.decode()
 for a in ('node.contents=buffer.subarray(offset,offset+length)','node.contents=buffer.slice(offset,offset+length)','FS.write(stream,data,0,data.byteLength,undefined,opts.canOwn)','preloader.preloadedFiles.length = 0; // Clear memory','me.rtenv[\'callMain\'](me.config.args)'):
  need(s.count(a)==1,'exact existing official engine ownership route '+a)
 js_new=patch_js(s).encode();boot_new=patch_boot(t).encode()
 (O/'engine.private-pack-adoption.js').write_bytes(js_new)
 (O/'native-only-boot.private-pack-adoption.template.mjs').write_bytes(boot_new)
 q={'schema':'vc-r179-native-private-pack-adoption-source/1','base_actual_stage_sha256':'baf6a8577298d07015c78b3ee6762a03f3441ac193a2274f54f4bdd866914be1','base_actual_project_source_sha256':'e9b9e7578104202bc7bb4188fd5b716a9a26e5e0f98011015fd0e14330b63e7b','base_actual_import_sha256':'d9e21091cbb4374edfa18b736796aef799b09ba6ac68f5c58417669a3cab014b','base_actual_engine_js_sha256':OLD_JS,'base_boot_template_sha256':OLD_BOOT,'overlay_engine_js_sha256':sha(js_new),'overlay_boot_template_sha256':sha(boot_new),'actual_prior_pack_bytes':PCK.stat().st_size,'prior_definite_full_memfs_copy_allocation_bytes':PCK.stat().st_size,'old_two_simultaneous_pack_payload_bytes':2*PCK.stat().st_size,'new_one_memfs_owned_pack_payload_bytes_expected':PCK.stat().st_size,'hash_snapshot_internal_memory_unmeasured':True,'actual_Godot_runtime':False,'actual_browser':False,'actual_memory_or_RSS':False,'actual_crash_cause_proven':False,'native_authority_changed':False,'PCK_or_raw_asset_resolution_changed':False,'public':False}
 (O/'source-receipt.json').write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
