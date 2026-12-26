# Private actual same-tab WebGL2 + WebGPU compositor prerequisite
This is a source-only diagnostic, not Godot/Three live gameplay or an image of a game. It explicitly never installs/uses a local Codex instance. The prior real hosted R166h Vulkan device queue and canvas texture readback succeeded, but visible compositor PNG was flat background. R187 real default-adapter SwiftShader had device failure. R188 split native WebGL2 process + separate Vulkan WebGPU process advanced actual source but visible GPU canvas remained blank. None qualifies new live WebGPU.

A same-tab Godot authority requires its original live WebGL2 context alongside the new Three WebGPURenderer. The exact Three 0.188.0 source from integrity-pinned npm requests featureLevel compatibility, high-performance powerPreference, and permits parameters.device. We preserve its default adapter/device path, and test it alongside a real WebGL2 canvas. Earlier GPU canaries did not prove this precise simultaneous compositor path.

Five bounded isolated browser flag arms on the same exact prior Chrome145 binary:
- Headless explicit Dawn SwiftShader adapter with ANGLE SwiftShader.
- Headless software compositor with explicit ANGLE SwiftShader WebGL fallback and Dawn SwiftShader.
- Headed Xvfb ANGLE GLES / Dawn OpenGLES with Vulkan disabled.
- Headed Xvfb ANGLE GL and Mesa Vulkan available.
- Headed Xvfb ANGLE Vulkan without disabling surface.

Each arm uses its own fresh browser process and same-page real WebGL2 pixels, actual WebGPU adapter/device/render queue and visible canvas texture readback + compositor PNG, then same-page actual Three 0.188 WebGPURenderer material/mesh render with original WebGL2 still alive. Direct GPU canary device released intentionally only after true dual capture to avoid a second unnecessary live GPU device. Both compositor canvases must visibly show expected pixels, no silent WebGL fallback; the Three material canary is separate nonblank actual render. Actual errors/partial screenshots/logs are retained even on no admission. No physical GPU or iPhone inferred from software Chrome, no gameplay/public claim. No heavy asset downloads; exact browser and npm integrity pins and actual installed dependency/ICD logs. Actual hardware available only if a separate real hardware environment reports/verifies itself, not this software hosted fixture.

Primary references:
- Chromium SwiftShader modes: https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md
- Chromium Dawn GLES adapter flag change: https://chromium.googlesource.com/chromium/src/+/dfe22492ac40b7561e51e27060ba9e74ee068a71
- Chromium explicit SwiftShader WebGPU adapter flag: https://chromium.googlesource.com/chromium/src/+/97b3f5d7800fde085af53b1b7455b730c215a874
- Chrome Dev Linux headless Vulkan testing reference: https://developer.chrome.com/blog/supercharge-web-ai-testing
- Three exact npm 0.188.0 archive integrity and actual WebGPUBackend source inspected; source pins supplied in npm-integrity-pins.json.
