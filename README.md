# DDR SHINE BIOS for the Konami System 573

An animated boot screen for the System 573's 700A01 BIOS, plus a full map of how that BIOS works.

![Before and after: the original 700A01 boot on the left, the DDR SHINE boot on the right](boot-art/screenshots/original-vs-ddr-shine.gif)

*Before and after, captured in MAME and lined up from power-on.*

The self-test still runs in full and still reports every chip. It just looks better while it does:

- the DDR SHINE logo flies in, flashes and sparkles while the checks run;
- the burst of static during the video memory test is gone;
- the power-on colour bars are now black;
- startup takes about 0.1 seconds longer.

> **Tested in MAME only.** Nobody has run this on a real System 573 yet. If you try it, keep your original BIOS chip (location 22G) so you can go back.

## Install it

You need Python 3 and your own dump of the stock BIOS. No BIOS files are included here.

| File | Size | CRC32 | SHA-1 |
|---|---|---|---|
| `700a01.22g` (stock) | 524,288 | `11812ef8` | `e1284add4aaddd5337bd7f4e27614460d52b5b48` |
| `700a01.22g` (DDR SHINE) | 524,288 | `97928fd0` | `8e53b1a283c13ff9048a1a143504b1cf58867168` |

1. Apply the patch:

   ```
   python boot-art/bps.py boot-art/ddrshine/ddr-shine-bios.bps stock-700a01.bin 700a01.22g
   ```

   It refuses to run on the wrong input file. The patch is in the standard BPS format, so other BPS patchers should work too.

2. In your MAME `roms` folder, back up `sys573/700a01.22g`, then replace it with the new file.

3. Start any System 573 game. MAME warns `700a01.22g WRONG CHECKSUMS`, which is expected for a modified BIOS, and carries on.

To go back, restore your backup.

## What has been tested

Each of these ran on both the stock and the DDR SHINE BIOS in MAME 0.289 and reached the same screens:

| Setup | Got to |
|---|---|
| Installed DDR EXTREME PRO | Title, demo and rankings |
| Five install discs (two EXTREME builds, a multi-mix disc, 3rd MIX, MegaMix) | Installer |
| A DDRShine multi-build disc | Installer menu |
| A deliberately wrong BIOS checksum | `22G BAD` and the blinking hardware error message |

Not tested: real hardware, and what the screen does when video memory is actually faulty.

## Make your own

You can put any picture behind the self-test, or change the text, with one command. See [boot-art/README.md](boot-art/README.md).

## Documentation

| Document | What it covers |
|---|---|
| [boot-art/README.md](boot-art/README.md) | Custom pictures and text, rebuilding the animation, all options, troubleshooting |
| [docs/how-it-boots.md](docs/how-it-boots.md) | What the BIOS does from power-on to starting a game |
| [docs/animation.md](docs/animation.md) | How the animation runs during the self-test, memory use, every change made to the ROM |
| [FUNCTIONS.md](FUNCTIONS.md) | All 945 detected functions, named, with addresses |

## License and legal

This is an unofficial fan project, not affiliated with Konami or Sony. The built BIOS images contain their code, so please share the patch and not the ROM.

The code and documentation written for this project are under the [MIT License](LICENSE). That does not cover the original BIOS, or the Konami and Dance Dance Revolution names, logos and artwork, which belong to their owners.
