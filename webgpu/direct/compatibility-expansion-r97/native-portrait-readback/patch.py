from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
W=Path('/workspace/scratch/539b1a9434de')
B=W/'vc-r96-four-visual-product-source'
VIEW='frontier_r51_spacing_view.gd'
BASE_PIN='1e0d1232b2f5eb2d6f3127aab393b731d6e51c3c217d51ee20a61cd2e4ee7493'
def sha(b):return hashlib.sha256(b).hexdigest()
def patch_view(text:str)->str:
 anchor='func _publish_web_readback():\n'
 hook='\t\tresult["native_hud"]=r70_native_hud_receipt()\n'
 assert text.count(anchor)==text.count(hook)==1
 assert 'func r97_visible_native_portrait_receipt()' not in text
 text=text.replace(anchor,(D/'readback.gd.txt').read_text()+'\n'+anchor,1)
 return text.replace(hook,hook+'\t\tresult["native_current_portrait_art"]=r97_visible_native_portrait_receipt()\n',1)
if __name__=='__main__':
 receipt=B/'source-receipt.json';assert sha(receipt.read_bytes())=='cef5c3807839a4e8a39121a8e34f5a3f67d604bde2dd9b44248b2442c6b620e9'
 raw=(B/'project'/VIEW).read_bytes();assert sha(raw)==BASE_PIN
 output=patch_view(raw.decode()).encode();assert sha((B/'project'/VIEW).read_bytes())==BASE_PIN
 (D/VIEW).write_bytes(output)
 report={'schema':'vc-r97-native-portrait-readback-source-overlay/1','base_receipt_sha256':sha(receipt.read_bytes()),'base_view_sha256':BASE_PIN,'view_sha256':sha(output),'helper_text_sha256':sha((D/'readback.gd.txt').read_bytes()),'source_only':True,'only_file':VIEW,'full_readback_addition':'native_current_portrait_art','compact_aim_unchanged':True,'native_authority_input_unchanged':True,'actual_native_parse':False,'actual_browser':False,'actual_raster':False,'export':False,'push':False}
 (D/'source-receipt.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(sha((D/'source-receipt.json').read_bytes()),report['view_sha256'])
