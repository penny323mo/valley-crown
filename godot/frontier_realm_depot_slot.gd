extends "res://frontier_realm_save_slot.gd"
## Separate explicit experimental depot slot. Never writes legacy or pattern
## keys, never migrates automatically, transport semantics remain pinned.
const DEPOT_KEY:="valley-crown.realm.session.forward-depot.v3"
const DEPOT_PATH:="user://realm-session-forward-depot-v3.json"
const DEPOT_TMP:="user://realm-session-forward-depot-v3.tmp"
func slot_key()->String:return DEPOT_KEY
func slot_path()->String:return DEPOT_PATH
func slot_tmp()->String:return DEPOT_TMP
