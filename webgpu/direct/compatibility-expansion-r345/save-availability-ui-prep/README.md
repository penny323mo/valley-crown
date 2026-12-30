# R345 — explicit save capability and truthful continue-state UX (source only)

R342 six-player route already explicitly blocks legacy saves: `frontier_r46_parallel_fronts_view.gd` mounts the actual pause with no save control; on exit it asks for confirmation that progress will not be kept. The dedicated R343 detached verifier failed closed before starting Godot because the mandatory Landlock ABI syscall is unavailable (errno 38). This preparation does not retry, enable, or claim the R343 save system.

The title previously presented four-player records while another mode was selected and showed only “手動存檔” on the four-player card even when its prior verified-only Continue capability was enabled. Make capability clear:
- 2P / 6P still display “不儲存”; a successful selection tells the user the current fresh-only match ends on return to the main menu.
- 4P reports “核驗續玩” only when the existing exact `r148_feature()` gate is true, otherwise “手動存檔”; existing record action remains available independently of the selected new-game mode. Its label specifies four-player records, not that a saved game exists.
- In the existing four-player records modal, list errors and zero records are explicit; the Continue control remains disabled until a native verified selection. Verify success explains the actual existing pause-at-mount requirement: pressing Continue on the record restores the battle in a paused state; pressing Resume again advances game time.
- No new buttons, scene routing, storage reads/writes, codec changes, timer or save slots. No UI changes to live match or economy. Original title and modal geometry functions remain unchanged. All existing native signal/request/read call lines compare exactly to their R342 originals.

The new copy is bounded; mode-card capability “核驗續玩” has the same glyph count as original “手動存檔”; the records button “四人續玩紀錄” has the same glyph count as “四人存檔紀錄”. Existing card layout measurements remain authoritative. Actual mobile layout and full rendering are not validated. This is isolated exact-source materialization, not a screenshot or deployed game. The original R342 project remains untouched.
