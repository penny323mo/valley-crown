"use strict";
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const dir=path.dirname(__filename),H=b=>crypto.createHash("sha256").update(b).digest("hex"),h=fs.readFileSync(path.join(dir,"exact-native-field-deck.js"));
assert.equal(H(h),"4cbb98eb218381a90f33e394d72fed098db3cc23f0afb554cfda80d953483841");
const decide=vm.runInNewContext(h.toString()+"\nexactNativeFieldDeck");
for(const [count,file,pin]of [[2,"native-inventory-2p.json","f15a9362b9f2dc176a17fad288c956311de7dc2dbcdec1db0e956e554f386300"],[6,"native-inventory-6p.json","16105c7798c7696fcea983282ab8b7c89c4833ef3549234e1e946c9a5139e9e8"]]){
 const b=fs.readFileSync(path.join(dir,file));assert.equal(H(b),pin);const source=JSON.parse(b);assert.equal(source.checks,28);assert.equal(source.failures.length,0);
 for(const page of source.pages){const rows=page.commands,close=rows.find(x=>x.method==="presentation_control"&&x.action==="deck_close"),c=rows.filter(x=>x!==close),g=decide(c,close);if(page.action==="selected"){assert(!g);continue;}assert(g);const flat=[...g.cats,close,...g.nav,...g.actions];assert.equal(flat.length,rows.length);assert.equal(new Set(flat.map(x=>x.token)).size,rows.length);assert(flat.every(x=>rows.includes(x)));if(page.page===0){assert.equal(flat.length,7);assert.equal(g.cats.length+g.nav.length+1,5);assert.equal(g.actions.length,2);assert.deepEqual(g.actions.find(x=>x.action==="barracks").display_cost,[0,70,0]);assert.deepEqual(g.actions.find(x=>x.action==="stable").display_cost,[0,84,0]);}if(page.page===1){assert.equal(flat.length,7);assert.equal(g.cats.length+g.nav.length+1,6);assert.equal(g.actions.length,1);assert.equal(g.actions[0].action,"grand_house");}if(page.page===2){assert.equal(flat.length,5);assert.equal(g.actions.length,0);}
 console.log(JSON.stringify({count,actualNativeOnly:true,actualBrowser:false,page:page.page,action:page.action,rows:rows.length,nav:g.cats.length+g.nav.length+1,paidOrNativeActions:g.actions.map(x=>x.action),exactNativeObjects:true}));
 }
}
