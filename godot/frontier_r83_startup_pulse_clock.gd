extends Node
## Independent root-only native process watchdog. No Timer countdown state.
## Actual native process callback is the sole pulse producer. No JS heartbeat.
signal native_pulse
var last_pulse_ms:int=-1
func _ready():
	process_mode=Node.PROCESS_MODE_ALWAYS
	set_process(true)
func _process(_delta:float):
	var now:=Time.get_ticks_msec()
	if last_pulse_ms>=0 and now-last_pulse_ms<100:return
	last_pulse_ms=now
	native_pulse.emit()
