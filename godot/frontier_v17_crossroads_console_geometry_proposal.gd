extends RefCounted
## SOURCE-ONLY GEOMETRY PROPOSAL, not instantiated, compiled, tested in Godot or shipped.
## Input must be the already measured CSS safe rectangle, not backing buffer size.
## No input, game, save, selection, node creation or route changes.
static func layout_css(safe:Rect2i,expanded:bool,paged:bool,visible_cards:int)->Dictionary:
	if safe.size.x<500 or safe.size.y<275 or visible_cards<0:return {}
	var wide:=safe.size.x>=740
	var gap:=4
	var w:=safe.size.x
	var footer:=safe.end.y
	var header_h:=62 if wide else 50
	var bank_w:=clampi(floori(w*(.148 if wide else .127)),62,112)
	var nav_w:=maxi(44,floori(w*(.066 if wide else .080)))
	var status_w:=w-3*bank_w-4*nav_w-7*gap
	if status_w<100:return {}
	var head:=Rect2i(safe.position,Vector2i(w,header_h))
	var header_slots:Array[Rect2i]=[]
	var x:=safe.position.x
	for width:int in [bank_w,bank_w,bank_w,status_w,nav_w,nav_w,nav_w,nav_w]:
		header_slots.append(Rect2i(x,safe.position.y,width,header_h));x+=width+gap
	var map_w:=144 if wide else 96
	var map_h:=112 if wide else 88
	var info_w:=220 if wide else 156
	var info_h:=104 if wide else 84
	var cap:=3 if wide else 2
	var deck_w:=w-map_w-info_w-12
	if deck_w<244:return {}
	var card_h:=80 if wide else 72
	var deck_h:=card_h+56
	var open_y:=footer-deck_h
	var deck:=Rect2i(safe.end.x-deck_w,open_y,deck_w,deck_h)
	var map:=Rect2i(safe.position.x,footer-map_h,map_w,map_h)
	var info:=Rect2i(map.end.x+6,footer-info_h,info_w,info_h)
	var category_slots:Array[Rect2i]=[]
	var inner_w:=deck_w-8
	var category_w:=floori((inner_w-3*gap)/4.)
	x=deck.position.x+4
	for j:int in 4:
		var cw:=category_w if j<3 else deck.end.x-4-x
		category_slots.append(Rect2i(x,deck.position.y+4,cw,44));x+=cw+gap
	var card_slots:Array[Rect2i]=[]
	var card_w:=floori((inner_w-(cap-1)*gap)/float(cap))
	x=deck.position.x+4
	for j:int in cap:
		var cw:=card_w if j<cap-1 else deck.end.x-4-x
		card_slots.append(Rect2i(x,deck.position.y+52,cw,card_h));x+=cw+gap
	var pager:=Rect2i(info.position.x,info.position.y-(48 if paged else 26),info.size.x,44 if paged else 22)
	var pager_controls:Array[Rect2i]=[]
	if paged:
		pager_controls=[Rect2i(pager.position.x,pager.position.y,44,44),Rect2i(pager.end.x-44,pager.position.y,44,44)]
	var title_page:=Rect2i(pager.position.x+(48 if paged else 4),pager.position.y,pager.size.x-(96 if paged else 8),pager.size.y)
	var reopen:=Rect2i(safe.end.x-90,footer-54,90,54)
	var central:=Rect2i(safe.position.x+4,head.end.y+4,w-8,(open_y if expanded else mini(map.position.y,info.position.y))-head.end.y-4)
	if expanded:central.size.y=mini(central.size.y,pager.position.y-central.position.y)
	if central.size.x<180 or central.size.y<100:return {}
	for r:Rect2i in header_slots.slice(4)+category_slots+card_slots+pager_controls+[reopen]:
		if r.size.x<44 or r.size.y<44 or not safe.encloses(r):return {}
	return {"safe":safe,"header":head,"header_slots":header_slots,"map":map,"info":info,"deck":deck,"category":category_slots,"cards":card_slots,"card_capacity":cap,"shown_card_slots":card_slots.slice(0,mini(visible_cards,cap)),"pager":pager,"pager_controls":pager_controls,"title_page":title_page,"reopen":reopen,"central":central,"expanded":expanded,"paged":paged,"wide":wide}
