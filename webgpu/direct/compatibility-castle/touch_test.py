#!/usr/bin/env python3
"""Run the exact previously verified touch harness against the castle route."""
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
source=Path(__file__).resolve().parent.parent/'compatibility'/'browser_test.py'
code=source.read_text()
old='/compatibility.html'
if code.count(old)!=1:raise ValueError('unexpected base test route')
with TemporaryDirectory() as d:
 p=Path(d)/'touch_test.py'
 p.write_text(code.replace(old,'/compatibility-castle.html',1))
 runpy.run_path(str(p),run_name='__main__')
