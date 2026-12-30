#!/usr/bin/env python3
"""Recompute a strict R41 visual gate ONLY over the exact actual capture brackets.
No browser, no screenshots generated or rewritten, no use of later receipts to
qualify earlier pixels. Source version ambiguity is explicitly retained."""
import ast, hashlib,json,sys,struct
from pathlib import Path
runner=Path(__file__).with_name('smoke_bridge.py')
tree=ast.parse(runner.read_text())
ns={'FIXED_STOCK_IDS':{'stock:3'}}
names={'trusted','valid_preview','on_screen','actual_static_rows','fixed_stock_ids','art_marker','named_scope','same_static','visual_bracket'}
defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
exec(compile(ast.Module(body=defs,type_ignores=[]),'<exact-R41-gates>','exec'),ns)
receipt=Path(sys.argv[1]);raw=json.loads(receipt.read_text());output=Path(sys.argv[2])
r={'schema':'vc-r41-posthoc-same-actual-screenshot-brackets/1','scope':'Corrected gate over already executed actual screenshot only, no new browser run or later substitution','source_receipt_sha256':hashlib.sha256(receipt.read_bytes()).hexdigest(),'gate_sha256':hashlib.sha256(runner.read_bytes()).hexdigest(),'executed_runner_source_exact':False,'original_pass':raw.get('pass'), 'pass':False}
before=raw.get('preview_before');after=raw.get('preview_after')
image=next((raw.get(k) for k in ('actual_preview_screenshot','actual_partial_preview_screenshot','diagnostic_unqualified_screenshot') if raw.get(k)),None)
if before and after and image and image.get('path'):
    path=receipt.parent/image['path']
    if path.is_file():
        bits=path.read_bytes();sha=hashlib.sha256(bits).hexdigest()
        png_ok=len(bits)>24 and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390)
        image_ok=png_ok and sha==image.get('sha256') and len(bits)==image.get('bytes')
        r.update({'original_image':image,'exact_actual_png_sha_verified':image_ok,'actual_visual_bracket':ns['visual_bracket'](before,after)})
        r['pass']=bool(image_ok and r['actual_visual_bracket']['pass'])
        r['partial']=bool(image_ok and r['actual_visual_bracket']['partial'])
r['native_continued_after_close']=raw.get('native_continued_after_close')
r['interaction_pass']=raw.get('interaction_pass')
r['interaction_result']=raw.get('interaction_result')
output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))
