from pathlib import Path
import hashlib,sys
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes()
assert H(b)=='e0045baa7124e15f0c705c4c025964779fbdcad6838046ab486fc06cc5437e9a'
s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('89f261421257ee36ba8115bb155a1e29c8b5d0ceee944a4a2dfb3fd0b97e7be7','f85cddaa5c0a6abff32f93c28390fd6d461d41277550a62dcf6a969e87adc971')
R("vc-r727-private-current-count-three-opening-probe/1","vc-r727-private-current-count-mature-canopy-live-opening-probe/1")
R("actual_opening_only:true,","actual_opening_only:true,actual_mature_canopy_live_scope_pending:true,")
R('candidateNonwood:true,drawLease:q.drawLease','candidateNonwood:true,candidateMatureCountCanopy:true,drawLease:q.drawLease')
proof="woodAuthority:{sourceSession:s.session,sourceSequence:s.sequence,sourceTick:s.tick,stockRows:s.stock_art_current.rows,actualStocks:s.stocks.filter(r=>r.kind===1),terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,current_b64:s.terrain.current_b64}},"
R('return {evidence:g.evidence,gpu:await g.firstFrameEvidence(),displayed:', 'return {'+proof+'evidence:g.evidence,gpu:await g.firstFrameEvidence(),displayed:')
R('return {tick:s.tick,session:s.session,sequence:s.sequence,identity:', 'return {'+proof+'tick:s.tick,session:s.session,sequence:s.sequence,identity:')
R(" rec.actualThreeFirst=g;save();",""" function canopy(e,w){try{
  if(!e||!w||e.session!==w.sourceSession||e.sequence!==w.sourceSequence||e.tick!==w.sourceTick||!e.actualCandidateMatureCountCanopy||e.actualCandidateMatureCountCanopyFallback||e.actualCurrentCountCanopyThreeTree!==false||e.draws>175)return false;
  const x=e.currentWoodsArt;if(x.status!=='PRIVATE_CURRENT_WOODS'||!x.matureFiveCanopy||x.budgetFallback||x.layoutFallbackIds.length||x.held.length||x.rendered.length!==6||x.actualLeafThinDaylight.length!==3)return false;
  const t=w.terrain,m=Buffer.from(t.current_b64,'base64');if(m.length!==t.width*t.width||t.hex!==(count===6))return false;
  let sum=0;const seen=new Set();for(const g of x.rendered){if(seen.has(g.stock)||g.trees.length!==5||!g.all_source_geometry_inside_actual_mask)return false;seen.add(g.stock);const r=w.stockRows.find(a=>a.id===g.stock),stock=w.actualStocks.find(a=>a.id===g.stock);
   if(!r||!stock||r.kind!==1||stock.kind!==1||stock.owner!==r.owner||r.left!==stock.left||r.left!==g.wood_left||r.left<=0||r.cells.length!==g.cells||r.cells.length!==(count===2?25:19)||!r.cells.every(([q,s])=>m[(s+t.radius)*t.width+q+t.radius]===255))return false;sum+=g.triangles;
  }return sum===x.proposed_source_triangles&&sum<=180000;
 }catch{return false}}
 rec.actualThreeFirst=g;save();check(canopy(g.evidence,g.woodAuthority),"actual mature canopy paused: exact six native finite fully current masks, 30 trees, no fallback, bounded real WebGPU draws");""")
R(" rec.actualThreeLive=endThree;save();"," rec.actualThreeLive=endThree;save();check(canopy(endThree.evidence,endThree.woodAuthority),\"actual mature canopy live resumed: exact native finite masks/source identity, no fallback, bounded real WebGPU draws\");")
R('rec.complete=true;rec.actual_three_renderer=true;','rec.complete=true;rec.actual_mature_canopy_live_scope_pending=false;rec.actual_mature_canopy_live_opening_resume=true;rec.actual_three_renderer=true;')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
