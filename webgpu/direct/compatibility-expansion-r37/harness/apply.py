#!/usr/bin/env python3
"""Read-only native action receipt extension for local gap verification.
Does not send a native command, alter snapshots or weaken R36 authority.
"""
def transform_launch(s):
    # The bounded history already retains accepted/reason/selection/tick and
    # sequence. Preserve exact reply status and selected own worker cargo/mode
    # as the actual native reply emitted them, instead of sampling later HUD.
    anchor='sequence:p.snapshot?.sequence,currentBuildEvidence:observableCurrentBuildReply(p)'
    repl='sequence:p.snapshot?.sequence,native_status:p.snapshot?.hud?.status,own_selected_workers:p.snapshot?.actors?.filter(a=>a.seat===p.snapshot?.seat&&a.kind==="worker"&&p.snapshot?.hud?.selected?.includes(a.id)).map(({id,mode,cargo_amount,cargo_material,has_cargo,cell,world})=>({id,mode,cargo_amount,cargo_material,has_cargo,cell,world})),currentBuildEvidence:observableCurrentBuildReply(p)'
    if s.count(anchor)!=1: raise ValueError('R37 exact native reply anchor absent or ambiguous')
    return s.replace(anchor,repl,1)
