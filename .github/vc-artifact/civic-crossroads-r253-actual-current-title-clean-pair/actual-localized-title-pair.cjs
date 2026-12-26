// Source-only caller contract: two separate fresh disposable actual browser arms,
// exact SAME candidate official PCK/shell assets, sole difference explicit title host.
// Do not supply fabricated openArm callbacks or a fake game state.
const assert=require("node:assert/strict"),fs=require("node:fs/promises"),path=require("node:path"),crypto=require("node:crypto");
const sha=b=>crypto.createHash("sha256").update(b).digest("hex");
const {rawTitleQualification}=require("./actual-title-raw-qualification.cjs");
async function runLocalizedTitlePair({openArm,out,width,height,count,lineage,backend,expectedPck,expectedSource,originalHelperPath}){
 assert([568,844].includes(width)&&[320,390].includes(height)&&[2,4,6].includes(count)&&[2,3].includes(lineage));if(width===568)assert(lineage===3,"no original 568 Standard anchor");
 // Exact actual prior R205c original title anchor helper/catalog verified by
 // caller and via its own embedded SHA before any current real raw native touch.
 const {makeActualNativeRoute}=require(originalHelperPath);await fs.mkdir(out,{recursive:true});
 const viewport=width+"x"+height,oldOut=path.join(out,"before"),newOut=path.join(out,"after");await fs.mkdir(oldOut);await fs.mkdir(newOut);
 let old=null,modern=null;
 const result={schema:"vc-r242-actual-localized-native-title-pair/1",viewport:[width,height],count,lineage,backend,expectedPck,expectedSource,actual_pair:false,public:false,pairs:[]};
 const write=()=>fs.writeFile(path.join(out,"pair.json"),JSON.stringify(result,null,2)+"\n");
 try{
  old=await openArm({titleHost:false,viewport,backend});assert(old.page&&old.context&&typeof old.actualReadback==="function");
  const receipt={},save=()=>require("node:fs").writeFileSync(path.join(oldOut,"actual-original-native-title-receipt.json"),JSON.stringify(receipt,null,2)+"\n");
  const native=makeActualNativeRoute({page:old.page,context:old.context,out:oldOut,receipt,save,viewport,hostName:old.hostName});
  try{await native.enterMap({count,version:lineage,mode:"new"});}finally{await native.dispose();}
  result.oldReadback=await old.actualReadback();assert(result.oldReadback.actualServedPckSha256===expectedPck&&result.oldReadback.actualSourceCommit===expectedSource&&result.oldReadback.titleHostExplicit===false);
  result.actualOriginalTitleRaw=receipt.actualOriginalTitleRaw;result.beforeScreens=receipt.actualNativeTitleScreens;
  await old.close();old=null;
  modern=await openArm({titleHost:true,viewport,backend});assert(modern.page&&modern.context&&typeof modern.actualReadback==="function");
  const after=await rawTitleQualification({page:modern.page,out:newOut,width,height,backend,expectedPck,expectedSource,count,lineage,mode:"new-start"});
  result.newReadback=await modern.actualReadback();assert(result.newReadback.actualServedPckSha256===expectedPck&&result.newReadback.actualSourceCommit===expectedSource&&result.newReadback.titleHostExplicit===true);
  assert(after.complete&&after.actualTitleReleasedToNative&&after.count===count&&after.lineage===lineage);
  const names=[["primary","TitleCompactV5"],["civic","CompactV5CivicProduct"],["crossroads","OpenCrossroads"],["new"+count,"NewPockets"+count],[width===568&&count===4?"variantTimber":(lineage===3?"variantTimber":"variantStandard")+count,lineage===3?"CrossroadsNewTimber":"CrossroadsNewStandard"]];
  for(const [nativeId,modernId] of names){
   const before=receipt.actualOriginalTitleRaw.find(r=>r.id===nativeId),afterStep=after.steps.find(r=>r.name===modernId);assert(before&&afterStep);
   const bp=path.join(oldOut,before.screen),ap=path.join(newOut,afterStep.original.file),bb=await fs.readFile(bp),ab=await fs.readFile(ap);
   assert(sha(bb)===before.screenSha256&&sha(ab)===afterStep.original.sha256&&bb.readUInt32BE(16)===width&&bb.readUInt32BE(20)===height&&ab.readUInt32BE(16)===width&&ab.readUInt32BE(20)===height);
   result.pairs.push({actual_native_action:nativeId,actual_new_dom_action:modernId,before:{file:"before/"+before.screen,sha256:sha(bb),actualOriginal:true},after:{file:"after/"+afterStep.original.file,sha256:sha(ab),actualOriginal:true}});
  }
  result.actual_pair=true;result.scope="actual original/current title menus before-after; not renderer gameplay qualification";await write();return result;
 }catch(e){result.failure=String(e.stack||e);await write();throw e;}finally{if(old)await old.close();if(modern)await modern.close();}
}
module.exports={runLocalizedTitlePair};
