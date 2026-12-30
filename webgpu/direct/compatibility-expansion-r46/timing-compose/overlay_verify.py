"""Exact six-file overlay verifier and localhost serving shim (no copying game)."""
import hashlib,json
from pathlib import Path
from http.server import SimpleHTTPRequestHandler
from keep_gate import source_contract,STAGE_RECEIPT_SHA
RECEIPT_SHA='fc3941ae17b958ae398a686d1b7c32b253d0eb3d52ed797c52b509182a49ad10'
WASM_SHA='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'
PCK_SHA='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
ALLOWED=frozenset(('frontier-six-r46-profile.html','frontier-six-r46-profile-engine.js','runtime/compatibility-six-host-r46-profile.mjs','runtime/compatibility-six-work-pump-r46-profile.mjs','runtime/compatibility-six-scene-r46-profile.mjs','runtime/compatibility-six-timing-profile-r46.mjs'))
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1024*1024):h.update(b)
    return h.hexdigest()
def require(b,msg):
    if not b:raise ValueError(msg)
def verify_overlay(base,overlay,receipt,stage):
    base,overlay,receipt,stage=map(Path,(base,overlay,receipt,stage))
    require(base.resolve()!=overlay.resolve() and base.resolve() not in overlay.resolve().parents,'overlay must be separate from exact base')
    require(digest(receipt)==RECEIPT_SHA,'exact overlay receipt mismatch')
    doc=json.loads(receipt.read_text());rows=doc['output_pins'];inputs=doc['input_pins']
    require(set(rows)==ALLOWED,'overlay file allowlist mismatch')
    require(set(p.relative_to(overlay).as_posix() for p in overlay.rglob('*') if p.is_file())==ALLOWED,'unexpected/missing overlay file')
    for name,want in rows.items():
        p=overlay/name
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(overlay.resolve()) and digest(p)==want,'overlay file digest mismatch: '+name)
        require(not (base/name).exists(),'overlay would shadow existing base path: '+name)
    for name,want in inputs.items():
        require(digest(base/name)==want,'exact frozen source mismatch: '+name)
    require(digest(base/'frontier-six-r39.wasm')==WASM_SHA,'native WASM mismatch')
    require(digest(stage)==STAGE_RECEIPT_SHA,'R45 private stage mismatch')
    g=source_contract(base,stage)
    require(g['native_pck_sha256']==PCK_SHA,'native PCK mismatch')
    return {'keep_source_contract':g,'private':True,'public':False,'overlay_receipt_sha256':RECEIPT_SHA,'base_stage_receipt_sha256':STAGE_RECEIPT_SHA,'base_wasm_sha256':WASM_SHA,'base_pck_sha256':PCK_SHA,'base_compound_sha256':g['source_sha256'],'overlay_pins':rows,'base_pins':inputs,'unchanged_file_serving':'all non-allowlisted URLs exact inherited base; no base files modified'}
class OverlayHandler(SimpleHTTPRequestHandler):
    """Only the exact six new paths can be served from verified separate overlay."""
    def __init__(self,*args,base,overlay,pins,**kwargs):
        self.base=Path(base).resolve();self.overlay=Path(overlay).resolve();self.pins=frozenset(pins)
        require(self.pins==ALLOWED,'invalid overlay request allowlist')
        super().__init__(*args,directory=str(self.base),**kwargs)
    def translate_path(self,path):
        inherited=Path(super().translate_path(path))
        # super normalizes URL path; relative names are safely restricted to the allowlist.
        # Never let directory/symlink aliases broaden the overlay selection.
        try:name=inherited.relative_to(self.base).as_posix()
        except ValueError:return str(inherited)
        if name in self.pins:return str(self.overlay/name)
        return str(inherited)
    def end_headers(self):
        self.send_header('Cache-Control','no-store');super().end_headers()
    def log_message(self,*_):pass
