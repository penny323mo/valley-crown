# Explicit vertex color for authored PBR buildings
The actual CC0 donor materials declare vertexColors=true. House, market and
garrison generated rows omitted color attributes, while the original gatehouse
and hall already have intentional vertex pigments. This is a detached browser
reproduction and a private integration candidate for the three missing paths.
No source textures or existing pigments are changed.

The common helper provides neutral white only when the material requests vertex
colors and the geometry has no color attribute. It rejects malformed or
nonfinite existing colors and leaves the garrison cloth's existing pigments
and the market's original retained CC0 source colors intact. The binary/native
simulation, topology, collision layout, material count, and renderer proof pins
are untouched. Actual WebGPU battlefield admission is **not** proven.

Run against a disposable copy of the exact icon candidate:
`python apply.py /path/to/candidate`. Then `python browser_test.py /path/to/candidate/package /path/to/out`.

The browser test imports the actual helper exports from the three patched runtime
adapters and uses original geometry, donor maps and same camera/lighting on both
arms. Actual WebGL2 isolated model render; not game screenshots or iPhone GPU/FPS.
The before/after isolated model render calls and triangle counts match exactly.
The earlier market detail geometry is not included here; its separate full SAT
and gameplay admission remain outstanding.
