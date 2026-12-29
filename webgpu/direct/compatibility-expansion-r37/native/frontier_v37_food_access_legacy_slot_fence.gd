extends "res://frontier_realm_save_flow.gd"
## Base renderer asks for legacy slot headers while assembling old pause UI.
## In this independent scene, do not even read those unrelated slot keys.
func has_saved(_variant:bool=false,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false)->bool:return false
func mirror_has_header()->bool:return false
func valley_has_header(_count:int)->bool:return false
