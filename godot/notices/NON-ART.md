# Valley & Crown — supplementary non-art third-party notices for the R366 source set

This supplements, and does not replace, the repository's existing `THIRD_PARTY_NOTICES.txt`, all asset-specific credits, or the license texts. Third-party material remains subject to its applicable license; this notice does not license or waive rights in original game code, art, or branding. Scope: source-only repository review; no binary release or hosted deployment is approved or implied.

## Godot Engine

Godot Engine 4.6.3 stable, © 2014-present Godot Engine contributors; © 2007-2014 Juan Linietsky, Ariel Manzur. MIT license; other components have their own licenses. The exact notices are already present under `rebuild/web_qa/notices/godot-4.6.3/`: `LICENSE.txt` (SHA-256 `b0435e3b3e4e55238f05f4b306f30524a1b2e20147810d436eaa554fa6855c80`) and `COPYRIGHT.txt` (`b3330849267d56ddd3d62a513817506606c2195034411fe05859f0140bff9d8a`). Keep both unmodified.

- [Godot 4.6.3 license](https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/LICENSE.txt)
- [Godot 4.6.3 copyright and third-party notices](https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/COPYRIGHT.txt)
- [Godot licensing guidance](https://godotengine.org/license/)

The existing R179 adopted web runtime JS source is a modified Godot export-template derivative. Preserve these Godot notices when redistributing it. The official historical Godot 4.6 container recipe as of 4.6.3 release is [Dockerfile.web, commit 4150d2a1b766cc3ae7028fc477e677f57ab0bcd2](https://raw.githubusercontent.com/godotengine/build-containers/4150d2a1b766cc3ae7028fc477e677f57ab0bcd2/Dockerfile.web); it pins Emscripten 4.0.20. That is a documented source-side provenance indicator, not independently authenticated binary compiler attestation. Emscripten is available under MIT or University of Illinois/NCSA Open Source License. Include its exact [4.0.20 license](https://raw.githubusercontent.com/emscripten-core/emscripten/4.0.20/LICENSE) as `emscripten-4.0.20/LICENSE.txt` (SHA-256 `620a78084fc7ca97c0b5dea9abf891f3ffcadfdbf305276f099c9c4e12fc1d86`). Future playable runtime redistribution should independently confirm all actually linked toolchain components and visible availability of complete notices.

## Noto CJK fonts (renamed subsets)

Original Noto Sans CJK HK 2.004: © 2014-2021 Adobe (http://www.adobe.com/). Original Noto Serif CJK HK 2.003: © 2017-2024 Adobe (http://www.adobe.com/). These are the copyright strings preserved in the six actual derivative fonts' name tables. All six are distributed under the SIL Open Font License, Version 1.1; source project [Noto CJK](https://github.com/notofonts/noto-cjk). Preserve the complete existing OFL notice at `rebuild/ui/fonts/NOTO-LICENSE.txt` (SHA-256 `849f4ea9c214fa4ac3593b770c699f387534b11ce671264c1b10d85bdcb5997b`). Debian packaging-specific terms in that notice apply to the Debian packaging, not these font derivatives.

| Renamed subset | Original HK face | Unicode mapped outlines verified |
|---|---|---:|
| `field_hk.otf` | Noto Sans CJK HK Regular | 582 |
| `field_display_hk.otf` | Noto Serif CJK HK Bold | 582 |
| `r316_title_body_hk_fallback.otf` | Noto Sans CJK HK Regular | 31 |
| `r316_title_display_hk_fallback.otf` | Noto Serif CJK HK Regular | 31 |
| `royal_body_hk_fallback.otf` | Noto Sans CJK HK Regular | 11 |
| `royal_display_hk_fallback.otf` | Noto Serif CJK HK Regular | 11 |

The derivative family, PostScript and CFF names are Valley Crown names, not the original names. 1248 mapped Unicode glyph outlines and advances match the local original HK font collections. No assertion of font relicensing is made.
