# How the 700A01 BIOS boots

The System 573 is built on PlayStation hardware, and its BIOS is a PlayStation-style kernel with Konami's own loader on top. This page follows it from power-on to the start of a game. Function names link up with [FUNCTIONS.md](../FUNCTIONS.md).

These notes come from reading the code. The timings come from MAME.

## What's in the ROM

| ROM offset | Runs at | Contents |
|---|---|---|
| `00000` | `BFC00000` | Reset code, C library, colour bars |
| `10000` | `00000500` (copied to RAM) | Kernel: interrupts, events, files, pads |
| `20000` | `9FC20000` | Shell, which only loads the next stage |
| `40000` | - | `PS-X EXE` header |
| `40800` | `803C0000` (copied to RAM) | Konami's self-test and game loader |
| `51800` | - | Empty: 190,460 bytes of `FF` |
| `7FFFC` | - | Checksum: 32-bit sum of all the words before it |

To turn an address in Konami's program into a ROM offset: `address - 803C0000 + 40800`.

## The sequence

| Time | What happens | Function |
|---|---|---|
| 0.0 s | Set up the hardware, check RAM | `cold_boot` |
| 0.6 s | Colour bars | `show_colour_bars` |
| | Copy the kernel to RAM, start the shell, load Konami's program | `copy_kernel_to_ram`, `shell_main` |
| 0.7 s | Set up the screen and show the chip list | `run_self_test` |
| | Add up the whole ROM and compare with the checksum | `test_rom_checksum` |
| | Probe main RAM | `test_main_ram` |
| 1.4 s | Fill and compare video memory, which is the burst of static | `test_vram` |
| 2.2 s | Write and read back sound RAM | `test_sound_ram` |
| 2.3 s | Check that the I/O microcontroller answers | `test_jvs_mcu` |
| 2.3 s | Look for a game | `select_boot_device` |

## The chip list

| Label | What it checks |
|---|---|
| 22G | This BIOS ROM's checksum |
| 16H, 16G, 14H, 14G, 12H, 12G, 9H, 9G | Main RAM. One test covers all eight, so they always pass or fail together |
| 4L, 4P | Video RAM, also tested as a pair |
| 10Q | Sound RAM |
| 18E | The H8 microcontroller used for JVS I/O |
| CDR | The CD drive, marked only if starting from it fails |

If any chip before CDR fails, the BIOS blinks `HARDWARE ERROR...RESET` and stops resetting the watchdog timer after 240 frames, so the board restarts and tries again.

**If you change the ROM, update the checksum.** Otherwise 22G fails and the board restarts forever. The scripts here do it for you.

## Choosing a game

With DIP switch 4 on, the BIOS looks for an installed game in this order:

1. PCMCIA card 2
2. PCMCIA card 1
3. Onboard flash

Each one needs a `PS-X EXE` header at offset `24` and a matching CRC-32 at offset `20`. The CRC covers only the first byte and the bytes at power-of-two offsets, so it's a quick check and not a full one.

If none of them starts, or if DIP switch 4 is off, it reads `/PSX.EXE` from the CD drive. If that fails too, CDR is marked bad and the hardware error message appears.

Just before starting a game, `exec_loaded_program` turns off interrupts, stops sound and graphics, and clears the instruction cache.

## The two H8 files

MAME's `h8a01.bin` and `h8b01.bin` aren't program ROMs. MAME plays them back as the microcontroller's replies to the 18E check, because the real chip has never been dumped. `h8a01.bin` goes with this BIOS, and `h8b01.bin` with the later 700B01.
