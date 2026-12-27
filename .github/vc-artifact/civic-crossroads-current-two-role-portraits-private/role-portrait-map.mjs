/** Strict source art mapping, original native command/cost/token authority unchanged. */
export function rolePortraitKey(c,hud){
 if(!c?.token?.startsWith('button:')||typeof c.action!=='string'||typeof c.method!=='string'||typeof c.label!=='string'||c.label.trimStart().startsWith('取消'))return null;
 if(c.method==='command'&&c.action==='horse'&&c.label==='騎兵'&&hud?.pending!=='horse')return 'cavalry-team0';
 if(c.method==='grand_slot'&&c.action==='grand_armour'&&c.label.trimStart().startsWith('重甲兵')&&hud?.pending!=='armour')return 'armour-team0';
 return null;
}
