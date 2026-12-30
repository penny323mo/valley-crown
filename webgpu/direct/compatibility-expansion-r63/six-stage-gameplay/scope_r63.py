"""Exact progressive stage and separate old whole art witness."""
import json,re
from pathlib import Path
import scope_gate as old
from scope_gate import PROFILE,GEOMETRY,MODEL,MODE,native_gate,bracket,trusted,sha,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops
from stage_r63 import inventory,PINS,ROUTE,RECEIPT as STAGE_RECEIPT
from gameplay_scope import current_input_frame
STAGE_SHA='726a7dc87afa287efd4fe3fcf35f16dff427f125699982a765aff845210b5641'
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve()
 old.need(receipt==web/STAGE_RECEIPT and pin==STAGE_SHA and sha(receipt)==pin,'exact R63 stage receipt')
 q=json.loads(receipt.read_text())
 p=old.exact_stage(web,web/old.STAGE_RECEIPT,old.STAGE_SHA)
 old.need(q['schema']=='vc-r63-private-progressive-stage/1' and q['private'] is True and q['public'] is False and q['browser'] is False and q['export'] is False and q['push'] is False and q['route']==ROUTE and q['prior_stage_sha256']==old.STAGE_SHA and q['native_pack']==p['pack'] and q['native_manifest_sha256']==p['manifest_sha256'] and q['source_authority_unchanged'] is True and q['new_visual_asset_transfer_bytes']==0,'R63 exact prior native pack')
 m=Path(__file__).with_name('stage-manifest-r63.json')
 old.need(sha(m)==q['stage_manifest_sha256'],'exact stage manifest')
 expected=json.loads(m.read_text());actual=inventory(web);actual.pop(STAGE_RECEIPT)
 old.need(actual==expected and len(actual)==q['inherited_files']+len(PINS),'entire exact R63 stage file set/digests')
 old.need(all(q['added'][x]==expected[x] and expected[x]['sha256']==v for x,v in PINS.items()),'R63 exact additive source pins')
 page=(web/ROUTE).read_text();cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page)[0])
 old.need(cfg['mainPack']==p['pack']['path'] and cfg['fileSizes'][cfg['mainPack']]==p['pack']['bytes'] and cfg['executable']=='frontier-parallel-r46','exact query route/pack')
 return {**p,'stage_receipt_sha256':pin,'route':ROUTE,'stage_manifest_sha256':q['stage_manifest_sha256'],'new_visual_asset_transfer_bytes':0}
def frame_gate(d,pack):
 return current_input_frame(d,pack,native_gate=native_gate,trusted=trusted,framebuffer_scope=old.r54.framebuffer_scope,geometry=GEOMETRY,model=MODEL)
def strict_visual_gate(d,pack):
 try:return bool(old.frame_gate(d,pack) and old.complete_scope(d))
 except (KeyError,TypeError,ValueError,IndexError):return False
