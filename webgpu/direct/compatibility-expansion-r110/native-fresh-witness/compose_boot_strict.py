from pathlib import Path
import argparse,hashlib,json,re
p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--boot-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.boot)==a.boot_sha and not a.out.exists()
s=a.boot.read_text()
match=re.search(r"Object.defineProperty\(window,'ValleyCrownR(\d+)NativeOnlyReadback',",s);assert match
n=match[1]
old=f"Object.defineProperty(window,'ValleyCrownR{n}NativeOnlyReadback',{{value:()=>structuredClone({{schema:'vc-r{n}-native-only-private-visual-readback/1',booted,state,reason,native:summarize(latest),nativeFresh:client?.isFresh?.()??false,private:true,public:false,renderer:'native_webgl2_only'}}),writable:false,configurable:false}});"
new=f'''// Current exact host state, not the asynchronous callback copy. No fallback to
// stale `latest` on a host HOLD. Capture age before and after the real clone.
function liveNativeReadback(){{
 const began=performance.now(),frame=client?.snapshot??null,received=client?.receivedAt;
 const ageAtStart=frame&&Number.isFinite(received)?began-received:null;
 const freshAtStart=!!frame&&(client?.isFresh?.()??false)&&ageAtStart!==null&&ageAtStart>=0&&ageAtStart<=1500;
 const native=structuredClone(summarize(frame));
 const ended=performance.now(),ageAtEnd=frame&&Number.isFinite(received)?ended-received:null;
 const sameHostSnapshot=!!frame&&client?.snapshot===frame&&client?.receivedAt===received;
 const nativeFresh=freshAtStart&&sameHostSnapshot&&(client?.isFresh?.()??false)&&ageAtEnd!==null&&ageAtEnd>=0&&ageAtEnd<=1500;
 return {{schema:'vc-r{n}-native-only-private-visual-readback/1',booted,state,reason,native,nativeFresh,private:true,public:false,renderer:'native_webgl2_only',freshness:{{schema:'vc-r110-current-host-readback-age/1',thresholdMs:1500,hostSnapshotAvailable:!!frame,actualHostReceivedAtMs:Number.isFinite(received)?received:null,actualReadStartedMs:began,actualReadCompletedMs:ended,actualAgeBeforeCloneMs:ageAtStart,actualAgeAfterCloneMs:ageAtEnd,actualCloneDurationMs:ended-began,sameHostSnapshot,actualHostFrameSession:frame?.session??null,actualHostFrameSequence:frame?.sequence??null,actualHostFrameTick:frame?.tick??null,callbackCopySameSnapshot:latest===frame,lastHostHoldReason:reason}}}};
}}
Object.defineProperty(window,'ValleyCrownR{n}NativeOnlyReadback',{{value:liveNativeReadback,writable:false,configurable:false}});'''
assert s.count(old)==1;s=s.replace(old,new,1)
old=f"Object.defineProperty(window,'ValleyCrownR{n}NativeScope',{{value:()=>({{fresh:client?.isFresh?.()??false,active:!!latest?.active,session:latest?.session,model:latest?.presentation_lease?.offer?.model_instance,lease:latest?.presentation_lease?.state,transition:latest?.startup_transition?.state}}),writable:false,configurable:false}});"
new=f'''Object.defineProperty(window,'ValleyCrownR{n}NativeScope',{{value:()=>{{const frame=client?.snapshot??null;const received=client?.receivedAt;const age=frame&&Number.isFinite(received)?performance.now()-received:null;return {{fresh:!!frame&&(client?.isFresh?.()??false)&&age!==null&&age>=0&&age<=1500,active:!!frame?.active,session:frame?.session,model:frame?.presentation_lease?.offer?.model_instance,lease:frame?.presentation_lease?.state,transition:frame?.startup_transition?.state,actualAgeMs:age,actualHostReceivedAtMs:Number.isFinite(received)?received:null}};}},writable:false,configurable:false}});'''
assert s.count(old)==1;s=s.replace(old,new,1)
# Preserve original engine loading/host install, public API and strict 1500ms.
a.out.mkdir();b=a.out/'native-only-boot.template.mjs';b.write_text(s)
q={'schema':'vc-r110-native-only-live-host-readback-source/1','original_boot_sha256':a.boot_sha,'output_boot_sha256':sha(b),'original_route_revision':int(n),'source_only':True,'host_wire_commands_freshness_unchanged':True,'actual_runtime':False,'public':False}
(a.out/'source-receipt.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(a.out/'source-receipt.json'))
