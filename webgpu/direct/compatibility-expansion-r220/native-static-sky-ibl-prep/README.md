# R220 actual native image-based illumination source pilot (default off)

Current exact R214 native source uses one original DirectionalLight3D and
original WorldEnvironment, BG_COLOR, AMBIENT_SOURCE_COLOR (.49 R130 color)
and no Sky. Default REFLECTION_SOURCE_BG is not a sky in this route.
So native PBR surfaces receive direct light and uniform ambient, but not
actual environment cubemap direction/roughness-dependent response.
Current real R197 1280x720 raster remains historical; no R220 comparison
or new R214 screenshot has been produced.

Historical Three/WebGPU R58/R64 source has native snapshot-bound PBR
HemisphereLight, DirectionalLight, ACES tone mapping and fitted shadow
projection. Its own actual receipt explicitly reports incomplete native
world geometry/full terrain equivalence and visual_admission=false; source
does not justify replacing the current complete native view. Keep native
render authority, no Three overlay or public prototype.

R220 binds one static, broad analytic sky radiance source, not a raster
filter or synthetic screenshot. Real Godot cubemap filtering and
native GLES3 PBR roughness/normal sampling determine the result. 25%
directional diffuse hemisphere contribution blends with existing R130
ambient color/energy; reflection source changes from background to genuine
sky cubemap. Actual original direct sun and all shadow properties unchanged.
BG_COLOR remains exact, no visible sky image or fake atmospheric overlay.
No ReflectionProbe captures unseen enemies; sky shader uses only direction,
no world/camera/time/light data or image assets. All material resources,
gameplay, visibility/fog and save logic unchanged. Broad 64px/face lighting
cube is not art-texture reduction: all original map dimensions retained.

## Version-specific official support
- https://docs.godotengine.org/en/4.6/tutorials/export/exporting_for_web.html
- https://docs.godotengine.org/en/4.6/classes/class_environment.html
- https://docs.godotengine.org/en/4.6/classes/class_sky.html
- https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/sky_shader.html
- https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/drivers/gles3/rasterizer_scene_gles3.cpp
  lines 1427–1457 configure directional ambient/reflection source;
  lines 2276–2295 prepare/refresh sky radiance even when BG_COLOR is used;
  sky API allocates raw and filtered RGB10_A2 cubemaps.
- https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/drivers/gles3/shaders/scene.glsl
  lines 2037–2059 select radiance LOD by roughness/reflected direction;
  2091–2099 sample directional diffuse and mix with original ambient.
  Direct implementation evidence, not generic support inference.
- Full first generation may still be expensive; Godot incremental mode
  may build the initial cube in one frame. Static map uses PROCESS_MODE_QUALITY
  at64, no updates per frame. Two full 64^2×6×4-byte mip chains arithmetic
  upper bound262,144 B, excluding shader compile, engine/driver temporaries.

## Admission and evidence
Explicit private launch flag --r220-native-static-sky-ibl-private only.
Existing --r126-native-quality-private and --r161-native-clarity-private
prerequisites through native R202 quality gate; R210 optional MSAA flag
takes precedence/excludes pilot. No default flag change or public setting.
All original stable-frame and pointer checks unchanged. Require current
native model, tick>=40, exact R130 source, base1, no AA/HDR/XR, <=1MP current
output. One deferred allocation, then new genuine R202 stability interval
before SSAA. Four native postdraw intervals grace; three consecutive
>500ms native postdraw gaps trigger one deferred restoration of only owned
environment fields. Slow intervals are not GPU timing or proof of causality.
No re-enable in same native rig; no forced higher render target. Manual
standard removes optional sky. Native rig reset/exit restores/releases.

Actual Web proof later must show r220_native_static_ibl current bound
environment/sky/source properties and exact original direct light and
background retained, actual browser observation of actual64 cubemap
storage/generation and binding, positive native gameplay draw, exact
current camera/backing/model and unresized raster. Material normal/roughness
response not qualified by property values alone. One genuine matched
current raster if feasible, no retry, no iPhone/FPS/publication claims.
Actual native import/source/runtime not run.

Apply exact additive compose.py::patch(text) on current R214 or R217 view
(do not overwrite parallel changes) and copy two named new resources.
Both static source transformations produce exact pinned bytes.
