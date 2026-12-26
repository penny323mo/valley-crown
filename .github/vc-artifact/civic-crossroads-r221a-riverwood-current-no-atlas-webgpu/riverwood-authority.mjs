/** Exact frozen private native Riverwood capture only. No live host, old
 * map relabeling or authority synthesis. Caller also pins actual raw packet. */
export function realRiverwoodFrozen(s){
 const a=s?.riverwood_current,t=s?.terrain;
 return s?.active===true&&s.lineage===4&&s.seat===0&&s.input_allowed===false&&Number.isSafeInteger(s.session)&&s.session>0&&Number.isSafeInteger(s.sequence)&&s.sequence>0&&Number.isSafeInteger(s.tick)&&s.tick>=0&&a?.schema==='vc-riverwood-current-authority/1'&&a.layout==='v23_crossroads_riverwood_4p_v1'&&a.geometry_receipt==='68ada5f8eb6f73fe2b296f7aad5978f2704973e7ed048eabbd338985afbf0741'&&a.input_disabled_private_capture===true&&t?.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6;
}
