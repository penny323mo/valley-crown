extends "res://frontier_v7_realm_pause.gd"
## Reuse qualified V7 pause visuals, distinct V8 button identities only.
func mount(parent:Control,locale:RefCounted,skin:StyleBox,save_enabled:bool=false,slot_exists:bool=false,quality_enabled:bool=false,high_quality:bool=false,mirror_slot:bool=false,valley_slot:bool=false,compact_slot:bool=false,compact_v3_slot:bool=false,compact_product_slot:bool=false,compact_v4_slot:bool=false,compact_v5_slot:bool=false,compact_v8_slot:bool=false):
	super.mount(parent,locale,skin,save_enabled,slot_exists,quality_enabled,high_quality,mirror_slot,valley_slot,compact_slot,compact_v3_slot,compact_product_slot,compact_v4_slot,compact_v5_slot,compact_v8_slot)
	if not compact_v8_slot:return
	if is_instance_valid(save_button):save_button.name="SaveCompactV8Match"
	var leave:=find_child("ReturnCompactV7Title",true,false) as Button
	if is_instance_valid(leave):leave.name="ReturnCompactV8Title"
