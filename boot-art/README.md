# Boot screen tools

Change the self-test screen of the Konami System 573 BIOS (700A01). To install the finished DDR SHINE version, follow the [main README](../README.md).

You need Python 3 and your own stock ROM (SHA-1 `e1284add4aaddd5337bd7f4e27614460d52b5b48`). The build scripts also need Pillow: `pip install pillow`. Run the commands below from this folder.

## Use your own picture

```
python build_boot_art.py 700a01.bin picture.png 700a01.22g
```

The picture is scaled and cropped to 320x240. Keep the top 56 lines and the lower left fairly plain, because the chip list and status text are drawn there.

| Option | What it does |
|---|---|
| `--text "OLD=NEW"` | Replace text everywhere it appears in the self-test program. Both sides must be the same length. Can be repeated |
| `--patch FILE.bps` | Also write a patch you can share |
| `--no-dither` | Turn off the dithering that smooths gradients |
| `--keep-checksum` | Leave the old checksum, to see the hardware error screen |

Match enough text to hit only what you want. `1997` on its own also changes dates inside Sony's library code, so use the whole phrase:

```
python build_boot_art.py 700a01.bin the-cat-88.png 700a01.22g --text "1997 KONAMI=2027 KONMAI"
```

![A cat boot screen made with this script](screenshots/the-cat-88.png)

Still pictures don't change the video memory test, so you still see static for a moment.

## Rebuild the DDR SHINE animation

This needs the MIPS compiler from [PSn00bSDK](https://github.com/Lameguy64/PSn00bSDK). It was built with GCC 12.3.0.

```
python ddrshine/build.py 700a01.bin 700a01.22g --gcc path/to/mipsel-none-elf-gcc --patch out.bps
```

| Option | What it does |
|---|---|
| `--gcc PATH` | The compiler. `objcopy` and `nm` must be next to it |
| `--patch FILE.bps` | Also write a patch you can share |
| `--keep-bars` | Keep the power-on colour bars |
| `--keep-checksum` | Leave the old checksum, to see the hardware error screen |

[docs/animation.md](../docs/animation.md) explains how it works and where to change the timing.

To change the logo, edit `ddrshine/ddr.png` and `ddrshine/shine.png`. Together they can be at most 252 pixels tall, and each at most 255 wide. Update the positions in `ddrshine/layers.json` to match. `ddrshine/make_layers.py` redraws both from the DDRSN2Shine project's logo script.

## Try it in MAME

Put the new `700a01.22g` in a folder named `sys573` with `h8a01.bin` from your MAME set, then point MAME at the folder above it:

```
ksys573 sys573 -rompath path/to/that/folder
```

Digital I/O games such as later DDR mixes also need MAME's `k573_dio` folder next to `sys573`.

## Problems

| What you see | Why |
|---|---|
| `WRONG CHECKSUMS` from MAME | Normal for a modified BIOS |
| `22G BAD`, then `HARDWARE ERROR...RESET` | The ROM's own checksum is wrong, usually because the file was edited by hand after building |
| Stays on `DRIVE CHECK` | No CD drive or game is attached. The stock BIOS does the same |
| `Input is not the stock 700A01 BIOS` | The input was already modified, or is a different version |

## Files

| File | Purpose |
|---|---|
| `build_boot_art.py` | Still picture and text changes |
| `bps.py` | Applies patches: `python bps.py patch.bps stock.bin output.22g` |
| `ddrshine/` | The animation: code, art, build script and finished patch |
| `sample.png`, `the-cat-88.png`, `ddr-shine.png` | Example pictures |
| `screenshots/` | MAME captures |

Built ROMs contain Konami and Sony code. Share the `.bps` patch instead.
