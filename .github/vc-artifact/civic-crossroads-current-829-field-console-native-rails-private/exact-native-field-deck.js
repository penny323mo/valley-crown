function exactNativeFieldDeck(commands,close){
 if(!Array.isArray(commands)||!close||close.method!=="presentation_control"||close.action!=="deck_close"||typeof close.token!=="string"||close.display_cost!=null)return null;
 const cats=commands.filter(c=>c.method==="set_deck_category"),nav=commands.filter(c=>c.method==="presentation_control"&&["deck_next","deck_prev"].includes(c.action)),actions=commands.filter(c=>c.method==="command"||c.method==="grand_slot");
 if(cats.length!==3||new Set(cats.map(c=>c.action)).size!==3||!cats.every(c=>["build","train","economy"].includes(c.action)&&c.display_cost==null)||nav.length>2||new Set(nav.map(c=>c.action)).size!==nav.length||nav.some(c=>c.display_cost!=null)||actions.length>4||cats.length+nav.length+actions.length!==commands.length)return null;
 const rows=[...cats,close,...nav,...actions];if(rows.some(c=>typeof c.token!=="string"||!c.token||typeof c.label!=="string"||!c.label.trim())||new Set(rows.map(c=>c.token)).size!==rows.length)return null;
 return {cats,nav,actions};
}
