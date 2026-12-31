extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## Identical inherited strategy except the separately authenticated R35 model,
## never enables this controller on any historical match or new count.
const FoodAccessModel=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==FoodAccessModel and g.players.size()==6 and g.open_identity==FoodAccessModel.OPEN_MODEL_IDS[6] and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
