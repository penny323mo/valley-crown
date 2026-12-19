"""Build a Pages preview launcher with no browser save mounts."""
from pathlib import Path
import json
import re
import sys

html = Path(sys.argv[1])
source = html.read_text(encoding="utf-8")
pattern = r"(?m)^const GODOT_CONFIG = (?P<config>\{[^\r\n]*\});$"
captures = list(re.finditer(pattern, source))
if len(captures) != 1:
    raise ValueError("Unexpected Godot HTML template; did not disable shared save mount")
match = captures[0]
config = json.loads(match["config"])
if config.get("executable") != "index" or config.get("serviceWorker"):
    raise ValueError("Unexpected Godot export target or service worker")
config["persistentPaths"] = []
start, end = match.span("config")
html.write_text(source[:start] + json.dumps(config, separators=(",", ":")) + source[end:], encoding="utf-8")
