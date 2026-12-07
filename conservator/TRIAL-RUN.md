# Trial run, 3 December 2026

Version 0.1 run against works from the ralgo.art site repository (dali1986/Ralgo-web,
commit c8965b9), on a 2-core Linux machine with Chrome 158 and software graphics.

## Results

| Work | Files | Outside dependencies | Seconds per frame | Repeatable | Check |
| --- | --- | --- | --- | --- | --- |
| The Dreaming Fire | 25 | 0 | 0.15 | yes | pass |
| What the Water Kept | 35 | 0 | 0.38 | yes | pass |
| Illuminations | 13 | 0 | 0.12 | yes | pass |
| The Machine Tapestry | 14 | 3 (Google Fonts) | 0.01 | yes | pass |
| Temper | 16 | 0 | 0.72 | yes, after its loading screen | pass |
| Sage | 15 | 5 (p5 from a CDN, Google Fonts, its own API) | 0.01 | n/a | not sealed |

"Repeatable" means two offline renders with the same seed and virtual clock matched
pixel for pixel (SSIM 1.0, no changed pixels) at every captured frame.

## What the tests showed

- **Fire drill, no WebGL 2:** The Dreaming Fire still passed. It falls back cleanly.
- **Fire drill, no WebGL:** The Dreaming Fire failed and the monitor caught it, with an
  incident report naming the console error ("WebGL unavailable").
- **Damaged file:** one byte appended to a script in a scratch copy was reported as "bits damaged".
- **Edited ledger:** changing one word in a scratch ledger was reported as a broken chain.
- **Restore drill:** Illuminations rebuilt and passed from a copy of its package alone.
- **Version flow:** on a scratch copy, a Machine Tapestry version with the font links
  removed was tested, sealed as a Tier 3 proposal, approved by a named person, and then
  became the version that `check` tests. The genesis package was untouched.

## Findings about the works

- **The Machine Tapestry** loads fonts from Google. Offline it falls back to other fonts.
  Bundling the font files would make it self-contained.
- **Sage** cannot run without its API at sage-api.ralgo.workers.dev and p5 from a CDN.
  As a live work it is server-dependent; only its page shell rendered offline.
- **Temper** first captured a frame during its loading fade, which depends on real
  shader-compile time and was not repeatable. Capturing later frames fixed it.
- **Chromatic Turbulence** costs about 6 seconds per frame on software graphics and was
  left out. It needs a longer time budget or a runner with a graphics card.

## Caveats

- Every work shows grade P0: no storage routes are recorded and the five documents are
  still templates. The trial packages were sealed that way on purpose, to test the tool.
  For real use, fill in the documents before sealing.
- Frames were captured at 480 x 270 (960 x 720 for the Tapestry) on software graphics.
  A pass shows the work runs and is stable, not how it looks on a real display.
- The GitHub Actions workflow has not been run.
