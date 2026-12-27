# How the animation works

This page explains the DDR SHINE boot screen for anyone who wants to change it. The code is [anim.c](../boot-art/ddrshine/anim.c), and [build.py](../boot-art/ddrshine/build.py) puts it in the ROM. For the stock boot sequence, see [how-it-boots.md](how-it-boots.md).

## The problem

The stock BIOS draws a few frames, then spends up to 0.7 seconds in a memory test without drawing anything. Animating from its own draw code would freeze most of the time. Its video memory test also overwrites the picture on screen, which is the static you see.

## The approach

**Draw from the vertical blank interrupt.** Every frame, a callback shows the finished picture, builds a new drawing list and hands it to the GPU. The tests keep running in between. If the GPU is still busy, that frame is skipped.

**Let the BIOS keep its own text.** The stock code still builds the chip list and status lines. Instead of drawing them, it hands the list over, and the callback draws it on top of the animation.

**Show the half of video memory that isn't being tested.** The board has 2 MB, and the BIOS tests it as two 1 MB halves. The font and art are loaded into both, and the display switches to the other half before each part of the test. The full test still runs. Drawing pauses only while test data is being copied.

## Timeline

Times are in frames (60 per second) from the first picture, which appears about 0.75 seconds after power-on.

| Frame | What happens |
|---|---|
| 0 | Rays start turning, DDR flies in from the left |
| 5 | SHINE flies in from the right |
| 17 | Impact: flash, shake, sparks |
| 20 | Star pops in |
| 34 | Light sweeps across the letters, then again every 110 frames |
| 45 | Logo starts pulsing every 30 frames (120 BPM) |

The self-test finishes around frame 100. The animation carries on until the game starts.

`IMPACT` in `anim.c` moves the landing. The white flash is the last `rect` before the text is drawn; lower its multiplier to soften it.

## Changes to the stock ROM

| Address | Stock | Now |
|---|---|---|
| ROM `A48` | Colour bar mask `7F` | `00`, so all the bars are black |
| `803C0A78` | Calls `load_ui_graphics` | Calls the loader stub |
| `803C1404`, `803C1424` | Call `PutDrawEnv`, `PutDispEnv` | Removed |
| `803C1430` | Calls `DrawOTag` | `hook_text` |
| `803C1B54`, `803C1BBC` | Call `LoadImage` in the video memory test | `hook_test_load` |
| `803C1B70`, `803C1BD8` | Call `StoreImage` in the video memory test | `hook_test_store` |
| `803C1C08`, `803C1C24` | Call `load_ui_graphics` after the test | `hook_test_done` (does nothing) |
| `803C1E8C` | Status text on line 15 | Line 20, below the logo |
| `803CA4F4` | Start of `flash_wait_toggle` | Loader stub, 72 bytes |
| Two text strings | `1997 KONAMI` | `2027 KONMAI` |
| ROM `52000` | Empty | Animation code, 7 KB |
| ROM `56000` | Empty | Logo texture and palettes, 38 KB |
| ROM `7FFFC` | Checksum | Recalculated |

The build stops if any of these places doesn't hold the expected stock code.

The stub overwrites part of a flash programming routine that nothing in the BIOS was found to call. That comes from reading the code. The game tests, including discs installing to flash, showed no problem.

## Memory use

| Where | Used for |
|---|---|
| `803F0000-803F7B44` | Code, drawing list and state. Between the loader's own data and its stack |
| `80300000`, 38 KB | Copy of the art, outside the video memory test's buffers |
| Video (0,0) and (0,240) | The two frames, 320x240 each |
| Video (320,0) | Logo texture, 256x144 in 256 colours, with three palettes below it |
| Video (768,256) and (768,384) | The stock font and its palettes |

The video layout repeats 512 lines lower for the second half. About 140 KB of ROM is still free.

## Known limits

- **Speed on real hardware is unknown.** MAME draws instantly. A real GPU takes time, so frames could be dropped.
- **Faulty video memory hasn't been tried.** The error screen should still appear from the half that passed, but that's from reading the code.
- **It only fits this BIOS.** The addresses are specific to 700A01 and won't match 700B01 or the Gacha Gachamp version.
