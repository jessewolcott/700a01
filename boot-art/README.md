# 700A01 boot screen art

![The original 700A01 boot next to the animated DDR SHINE boot](screenshots/original-vs-ddr-shine.gif)

Tools for changing the self-test screen of the Konami System 573 BIOS (700A01).
You need your own copy of the stock ROM (SHA-1 `e1284add4aaddd5337bd7f4e27614460d52b5b48`).
Tested in MAME only, not on real hardware.

## Animated DDR Shine screen

Apply the ready-made patch (Python 3 only):

    python bps.py ddrshine/ddr-shine-bios.bps 700a01.bin 700a01.22g

Or rebuild it. This needs Pillow and the MIPS compiler from PSn00bSDK:

    python ddrshine/build.py 700a01.bin 700a01.22g --gcc <path to mipsel-none-elf-gcc> --patch out.bps

- `ddrshine/anim.c`: the animation. Timing is in frames (60 per second) from the first picture.
- `ddrshine/make_layers.py`: redraws the logo layers from the DDRSN2Shine logo script.
- `--keep-bars` keeps the colour bars at power-on.

## Your own still picture

    python build_boot_art.py 700a01.bin picture.png 700a01.22g --text "1997 KONAMI=2027 KONMAI" --patch out.bps

Text replacements must be the same length as the original.

The built ROMs contain Konami and Sony code, so share the `.bps` patch, not the ROM.
