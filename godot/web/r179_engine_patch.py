"""Exact archived R179 generated-engine patch, copied verbatim. No runtime execution."""
import hashlib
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
