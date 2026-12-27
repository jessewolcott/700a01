# 700A01 function map

Stock 700A01 BIOS (not included in this repo), 512 KiB, CRC32 `11812ef8`, SHA-1 `e1284add4aaddd5337bd7f4e27614460d52b5b48`.

Names come from static analysis. 945 entries, all named. Names are descriptive, not original symbols; Sony library names (libgpu, libspu, libetc, MDEC) were matched by behaviour and embedded strings. A0/B0/C0 names follow the publicly documented PS1 BIOS call numbers. Entries marked `[unused]` have no direct call path from the EXE entry point; an indirect call is possible but none was found.

## ROM layout

| ROM offset | Runs at | Contents |
|---|---|---|
| 00000-0A6EF | BFC00000 | Reset code, kernel init, C library, A0 functions |
| 10000-16F4F | 00000500 (copied) | Resident kernel: exceptions, events, threads, files, pads, cards |
| 20000-23093 | 9FC20000 | Shell/launcher |
| 40000-407FF | - | `PS-X EXE` header (entry 803C28D8, load 803C0000, size 11000) |
| 40800-517FF | 803C0000 (copied) | Konami self-test and boot loader |
| 7FFFC | - | Checksum: 32-bit sum of all preceding words (F9441DB9, valid) |

Large gaps between these are FF-filled. For a walkthrough of what these functions do at power-on, see [docs/how-it-boots.md](docs/how-it-boots.md).

Conventions: `_stub` jumps to a numbered BIOS call; `_part` is an inner fragment that function detection split off; `_2`, `_3` are repeats of a name in the same module; "Uncertain" means the purpose is a guess.

## Boot ROM (BFC00000): 277 entries

| Address | Name | Notes |
|---|---|---|
| BFC00000 | `reset_vector` | Set BIOS ROM bus timing (1F801010) |
| BFC00188 | `cold_boot` | Apply table at BFC00140; init caches, COP0; clear and check RAM |
| BFC004C0 | `copy_kernel_to_ram` | ROM 10000 -> RAM 500, 0x9000 bytes |
| BFC00500 | `draw_colour_bars` |  |
| BFC0088C | `draw_red_screen` |  |
| BFC0091C | `draw_blue_screen` |  |
| BFC009AC | `draw_green_screen` |  |
| BFC00A3C | `show_colour_bars` | All 7 bars |
| BFC00A5C | `clear_vram_rects` |  |
| BFC00AF4 | `draw_flat_quad` | X,y,w,h,r,g,b via GP0(28) |
| BFC00B90 | `parse_system_cnf` | TCB/EVENT/STACK/BOOT; no caller found |
| BFC00C34 | `parse_cnf_hex_value` |  |
| BFC00E6C | `parse_cnf_boot_line` | BOOT path and argument |
| BFC01090 | `vprintf_core` |  |
| BFC01BD0 | `printf` | BIOS call A0 3F |
| BFC01C10 | `FlushCache` | BIOS call A0 44 |
| BFC01D50 | `post_code` | Write 1F802041 |
| BFC01D80 | `bcopy` | BIOS call A0 27 |
| BFC01D90 | `bcopy_part` | Inner part of `bcopy`, not a separate function |
| BFC01DBC | `bzero` | BIOS call A0 28 |
| BFC01DD4 | `bzero_part` | Inner part of `bzero`, not a separate function |
| BFC01DF8 | `bcmp` | BIOS call A0 29 |
| BFC01E10 | `bcmp_part` | Inner part of `bcmp`, not a separate function |
| BFC01E70 | `heap_grow` | Malloc arena helper |
| BFC01EF8 | `heap_init_end_marker` |  |
| BFC01F20 | `heap_init_end_marker_part` | Inner part of `heap_init_end_marker`, not a separate function |
| BFC01F7C | `heap_resize_block` |  |
| BFC01FA4 | `heap_resize_block_part` | Inner part of `heap_resize_block`, not a separate function |
| BFC02114 | `InitHeap` | BIOS call A0 39 |
| BFC0214C | `malloc` | BIOS call A0 33 |
| BFC023E0 | `free` | BIOS call A0 34 |
| BFC023F4 | `realloc` | BIOS call A0 38 |
| BFC02490 | `calloc` | BIOS call A0 37 |
| BFC024F0 | `rand` | BIOS call A0 2F |
| BFC02520 | `srand` | BIOS call A0 30 |
| BFC02530 | `setjmp` | BIOS call A0 13 |
| BFC0256C | `longjmp` | BIOS call A0 14 |
| BFC025B0 | `todigit` | BIOS call A0 0A |
| BFC02614 | `strtod` | BIOS call A0 32 |
| BFC02828 | `float_scale_loop` | Uncertain. helper used by strtod |
| BFC02880 | `atof` | BIOS call A0 0B |
| BFC028A0 | `strtoul` | BIOS call A0 0C |
| BFC02A28 | `strtol` | BIOS call A0 0D |
| BFC02C08 | `abs` | BIOS call A0 0E |
| BFC02C24 | `labs` | BIOS call A0 0F |
| BFC02C40 | `atoi` | BIOS call A0 10 |
| BFC02DE0 | `atol` | BIOS call A0 11 |
| BFC02E00 | `atob` | BIOS call A0 12 |
| BFC02E40 | `memcpy` | BIOS call A0 2A |
| BFC02E50 | `memcpy_part` | Inner part of `memcpy`, not a separate function |
| BFC02E7C | `memset` | BIOS call A0 2B |
| BFC02E94 | `memset_part` | Inner part of `memset`, not a separate function |
| BFC02EB8 | `memmove` | BIOS call A0 2C |
| BFC02EC8 | `memmove_part` | Inner part of `memmove`, not a separate function |
| BFC02F40 | `memcmp` | BIOS call A0 2D |
| BFC02F58 | `memcmp_part` | Inner part of `memcmp`, not a separate function |
| BFC02FB0 | `memchr` | BIOS call A0 2E |
| BFC02FC8 | `memchr_body` |  |
| BFC02FEC | `memchr_part` | Inner part of `memchr`, not a separate function |
| BFC03010 | `lsearch` | BIOS call A0 35 |
| BFC0309C | `bsearch` | BIOS call A0 36 |
| BFC03190 | `toupper` | BIOS call A0 25 |
| BFC031CC | `tolower` | BIOS call A0 26 |
| BFC03210 | `qsort_recursive` |  |
| BFC03388 | `qsort` | BIOS call A0 31 |
| BFC033F4 | `qsort_swap` |  |
| BFC03480 | `strcat` | BIOS call A0 15 |
| BFC03498 | `strcat_part` | Inner part of `strcat`, not a separate function |
| BFC034F0 | `strncat` | BIOS call A0 16 |
| BFC03508 | `strncat_part` | Inner part of `strncat`, not a separate function |
| BFC03578 | `strcmp` | BIOS call A0 17 |
| BFC03598 | `strcmp_part` | Inner part of `strcmp`, not a separate function |
| BFC035A8 | `strcmp_part_2` | Inner part of `strcmp`, not a separate function |
| BFC035B0 | `strcmp_part_3` | Inner part of `strcmp`, not a separate function |
| BFC035D8 | `strcmp_part_4` | Inner part of `strcmp`, not a separate function |
| BFC03600 | `strncmp` | BIOS call A0 18 |
| BFC03620 | `strncmp_part` | Inner part of `strncmp`, not a separate function |
| BFC03630 | `strncmp_part_2` | Inner part of `strncmp`, not a separate function |
| BFC03638 | `strncmp_part_3` | Inner part of `strncmp`, not a separate function |
| BFC0366C | `strncmp_part_4` | Inner part of `strncmp`, not a separate function |
| BFC036B8 | `strcpy` | BIOS call A0 19 |
| BFC036D0 | `strcpy_part` | Inner part of `strcpy`, not a separate function |
| BFC03708 | `strncpy` | BIOS call A0 1A |
| BFC03720 | `strncpy_part` | Inner part of `strncpy`, not a separate function |
| BFC0376C | `strncpy_part_2` | Inner part of `strncpy`, not a separate function |
| BFC03784 | `strlen` | BIOS call A0 1B |
| BFC03794 | `strlen_part` | Inner part of `strlen`, not a separate function |
| BFC037C0 | `index` | BIOS call A0 1C |
| BFC037D4 | `index_part` | Inner part of `index`, not a separate function |
| BFC037EC | `index_part_2` | Inner part of `index`, not a separate function |
| BFC03804 | `rindex` | BIOS call A0 1D |
| BFC03818 | `rindex_part` | Inner part of `rindex`, not a separate function |
| BFC03854 | `rindex_part_2` | Inner part of `rindex`, not a separate function |
| BFC0386C | `strchr` | BIOS call A0 1E |
| BFC03880 | `strchr_part` | Inner part of `strchr`, not a separate function |
| BFC03898 | `strchr_part_2` | Inner part of `strchr`, not a separate function |
| BFC038B0 | `strrchr` | BIOS call A0 1F |
| BFC038C4 | `strrchr_part` | Inner part of `strrchr`, not a separate function |
| BFC03900 | `strrchr_part_2` | Inner part of `strrchr`, not a separate function |
| BFC03918 | `strpbrk` | BIOS call A0 20 |
| BFC03950 | `strpbrk_part` | Inner part of `strpbrk`, not a separate function |
| BFC03984 | `strspn` | BIOS call A0 21 |
| BFC039EC | `strcspn` | BIOS call A0 22 |
| BFC03A54 | `strtok` | BIOS call A0 23 |
| BFC03B84 | `strstr` | BIOS call A0 24 |
| BFC03BC0 | `strstr_part` | Inner part of `strstr`, not a separate function |
| BFC03C00 | `wait_vblank_irq` | Poll and acknowledge I_STAT bit 0 |
| BFC03C40 | `empty_function` |  |
| BFC03C48 | `get_cop0_cause` |  |
| BFC03C58 | `get_cop0_status` |  |
| BFC03C68 | `set_cop0_status` |  |
| BFC03C78 | `return_from_exception` |  |
| BFC03C80 | `read_dip_reversed` | Reads address 0, inverts and bit-reverses |
| BFC03CC0 | `print_dip_switch` |  |
| BFC03CF0 | `clear_A000A298` | Uncertain. |
| BFC03D10 | `LoadTest` | BIOS call A0 41 |
| BFC03D78 | `Load` | BIOS call A0 42 |
| BFC03E04 | `LoadAndExecute` | BIOS call A0 51 |
| BFC03FF0 | `read_exe_header` | 800h bytes, checks length only |
| BFC04050 | `Exec` | BIOS call A0 43 |
| BFC040E0 | `GPU_dw` | BIOS call A0 46 |
| BFC04200 | `gpu_send_dma` | BIOS call A0 47 |
| BFC042EC | `SendGP1Command` | BIOS call A0 48 |
| BFC042FC | `write_gp1` |  |
| BFC0430C | `GPU_cw` | BIOS call A0 49 |
| BFC04340 | `GPU_cwp` | BIOS call A0 4A |
| BFC0439C | `send_gpu_linked_list` | BIOS call A0 4B |
| BFC0444C | `gpu_abort_dma` | BIOS call A0 4C |
| BFC04480 | `GetGPUStatus` | BIOS call A0 4D |
| BFC04498 | `gpu_sync` | BIOS call A0 4E |
| BFC045C0 | `gpu_timeout_error` |  |
| BFC04600 | `install_abc_vectors` |  |
| BFC04630 | `install_a0_table` | ROM 4660 -> RAM 200 |
| BFC04660 | `a0_table_data` | Data: ROM copy of the A0 table, not code |
| BFC04960 | `alloc_exception_chains` |  |
| BFC049C8 | `alloc_event_blocks` |  |
| BFC04A7C | `alloc_thread_blocks` |  |
| BFC04BA0 | `test_pad_quick_type` | Debug loop, no caller found |
| BFC04D40 | `test_pad_new` | Debug loop, no caller found |
| BFC04E50 | `SetMemSize` | BIOS call A0 9F |
| BFC04F20 | `get_memory_size` | Reads RAM 60h |
| BFC04F2C | `ioabort_raw` | BIOS call A0 B2 |
| BFC04F54 | `GetConf` | BIOS call A0 9D |
| BFC04F7C | `SetConf` | BIOS call A0 9C |
| BFC04FB0 | `kick_watchdog` |  |
| BFC04FC4 | `check_program_rom` | Licence string at 1FC20018 |
| BFC05028 | `check_licence_suffix` | "(SCEI)", "(SCEE)" or "(SCEA)" |
| BFC05084 | `check_licence_suffix_part` | Inner part of `check_licence_suffix`, not a separate function |
| BFC050BC | `check_licence_suffix_part_2` | Inner part of `check_licence_suffix`, not a separate function |
| BFC050C8 | `start_shell` | Calls [1FC20000] |
| BFC05130 | `kernel_main_wrapper` |  |
| BFC05150 | `kernel_main` |  |
| BFC053B0 | `WarmBoot` | BIOS call A0 A0 |
| BFC05504 | `c_entry` |  |
| BFC05570 | `kernel_setup_from_conf` | Event/thread setup used by SetConf |
| BFC055E4 | `fatal_error` | Post code F, then error screen |
| BFC0561C | `return_minus_1` |  |
| BFC05624 | `null_stub` | Returns 0; replaces all CD-ROM services |
| BFC0562C | `set_irq_auto_ack_default` | Uncertain. stores A000ABD0 |
| BFC05640 | `AddDummyTtyDevice` | BIOS call A0 99 |
| BFC05670 | `card_verify_checksum` | XOR of 127 bytes |
| BFC05708 | `card_verify_checksum_part` | Inner part of `card_verify_checksum`, not a separate function |
| BFC05714 | `card_set_checksum` |  |
| BFC0579C | `card_clear_event_flags` |  |
| BFC057F0 | `card_init_directory_cache` |  |
| BFC058A4 | `empty_function_2` |  |
| BFC058AC | `card_wait_event` | Returns which event fired |
| BFC05910 | `card_check_header` | "MC" signature |
| BFC05A8C | `card_load_directory` |  |
| BFC05F4C | `card_repair_broken_entry` | Entry types 51h/A1h |
| BFC05FA0 | `card_repair_broken_entry_part` | Inner part of `card_repair_broken_entry`, not a separate function |
| BFC06088 | `card_repair_broken_entry_part_2` | Inner part of `card_repair_broken_entry`, not a separate function |
| BFC06094 | `card_wait_ok` | 1 = success, 0 = any error |
| BFC0611C | `card_read_sectors` |  |
| BFC0623C | `card_write_sectors` |  |
| BFC06490 | `card_lookup_replaced_sector` | Bad-sector remap |
| BFC064D0 | `card_lookup_replaced_sector_part` | Inner part of `card_lookup_replaced_sector`, not a separate function |
| BFC064E8 | `card_replace_bad_sector` |  |
| BFC06670 | `card_write_directory` |  |
| BFC067E0 | `card_filter_type_not_52` |  |
| BFC067EC | `card_filter_type_not_51` |  |
| BFC067F8 | `card_flush_directory` |  |
| BFC06864 | `_bu_init` | BIOS call A0 55 |
| BFC0689C | `card_clear_events_wrapper` |  |
| BFC068BC | `dev_card_open` | BIOS call A0 65 |
| BFC06C2C | `dev_card_close` | BIOS call A0 68 |
| BFC06C8C | `dev_card_read` | BIOS call A0 66 |
| BFC06FD0 | `dev_card_write` | BIOS call A0 67 |
| BFC07324 | `card_file_offset_to_sector` | Follow block chain |
| BFC0736C | `card_file_offset_to_sector_part` | Inner part of `card_file_offset_to_sector`, not a separate function |
| BFC0738C | `card_match_wildcard` | "?" wildcard |
| BFC073C8 | `card_match_wildcard_part` | Inner part of `card_match_wildcard`, not a separate function |
| BFC073F8 | `card_match_wildcard_part_2` | Inner part of `card_match_wildcard`, not a separate function |
| BFC07404 | `dev_card_nextfile` | BIOS call A0 6A |
| BFC07534 | `dev_card_firstfile` | BIOS call A0 69 |
| BFC076A4 | `card_find_entry` |  |
| BFC0780C | `dev_card_erase` | BIOS call A0 6B |
| BFC07AB0 | `dev_card_rename` | BIOS call A0 6E |
| BFC07C58 | `dev_card_undelete` | BIOS call A0 6C |
| BFC08014 | `card_clear_error` | BIOS call A0 6F |
| BFC08020 | `dev_card_format` | BIOS call A0 6D |
| BFC080C0 | `card_format` |  |
| BFC082E4 | `bu_err_prev_write_handler` |  |
| BFC0849C | `bu_err_busy_handler` |  |
| BFC084F0 | `bu_err_write_handler` |  |
| BFC08544 | `bu_err_eject_handler` |  |
| BFC08598 | `bu_okay_handler` | Async card state machine |
| BFC08F40 | `card_finish_async` | Deliver event F4000001 |
| BFC08F98 | `card_write_test` | BIOS call A0 AF |
| BFC0902C | `_card_info` | BIOS call A0 AB |
| BFC09090 | `_card_async_load_directory` | BIOS call A0 AC |
| BFC0912C | `set_card_auto_format` | BIOS call A0 AD |
| BFC09144 | `card_dump_directory` | Debug, no caller found |
| BFC0923C | `AddMemCardDevice` | BIOS call A0 97 |
| BFC09260 | `bu_callback_okay` | BIOS call A0 A7 |
| BFC09288 | `bu_callback_err_write` | BIOS call A0 A8 |
| BFC092B0 | `bu_callback_err_busy` | BIOS call A0 A9 |
| BFC092D8 | `bu_callback_err_eject` | BIOS call A0 AA |
| BFC09300 | `bu_callback_err_prev_write` | BIOS call A0 AE |
| BFC09328 | `card_test_init` | InitCard, StartCard, _bu_init |
| BFC09358 | `card_wipe_header` | Write zeros to sector 0 |
| BFC09394 | `card_undeliver_events` |  |
| BFC093EC | `test_card_read_write` | Debug: bu00:s002 |
| BFC095C0 | `error_screen_init_video` |  |
| BFC09698 | `get_kanji_glyph` | Krom2RawAdd wrapper |
| BFC096E8 | `draw_kanji_string` |  |
| BFC098CC | `ascii_to_sjis` |  |
| BFC09948 | `system_error_screen` |  |
| BFC09B00 | `GetSystemInfo` | BIOS call A0 B4 |
| BFC09BA0 | `putchar_stub` | BIOS B0(3D) call stub |
| BFC09BB0 | `FileOpen_stub` | BIOS B0(32) call stub |
| BFC09BC0 | `FileClose_stub` | BIOS B0(36) call stub |
| BFC09BD0 | `FileRead_stub` | BIOS B0(34) call stub |
| BFC09BE0 | `ExitCriticalSection` | BIOS syscall(02) call stub |
| BFC09BF0 | `_exit_stub` | BIOS A0(3A) call stub |
| BFC09C00 | `SystemErrorUnresolvedException_stub` | BIOS A0(40) call stub |
| BFC09C10 | `SystemError_stub` | BIOS A0(4F) call stub |
| BFC09C20 | `SystemError_stub_2` | BIOS A0(50) call stub |
| BFC09C30 | `SystemError_stub_3` | BIOS A0(52) call stub |
| BFC09C40 | `SystemError_stub_4` | BIOS A0(53) call stub |
| BFC09C50 | `AddDuartTtyDevice_stub` | BIOS A0(98) call stub |
| BFC09C60 | `SystemError_stub_5` | BIOS A0(9A) call stub |
| BFC09C70 | `SystemError_stub_6` | BIOS A0(9B) call stub |
| BFC09C80 | `InitPad_stub` | BIOS B0(12) call stub |
| BFC09C90 | `StartPad_stub` | BIOS B0(13) call stub |
| BFC09CA0 | `EnterCriticalSection` | BIOS syscall(01) call stub |
| BFC09CB0 | `PadInitAndStart_old_stub` | BIOS B0(15) call stub |
| BFC09CC0 | `PadGetButtons_old_stub` | BIOS B0(16) call stub |
| BFC09CD0 | `SetDefaultExitFromException_stub` | BIOS B0(18) call stub |
| BFC09CE0 | `AddDevice_stub` | BIOS B0(47) call stub |
| BFC09CF0 | `read_card_sector_stub` | BIOS B0(4F) call stub |
| BFC09D00 | `allow_new_card_stub` | BIOS B0(50) call stub |
| BFC09D10 | `write_card_sector_stub` | BIOS B0(4E) call stub |
| BFC09D20 | `get_bu_callback_port_stub` | BIOS B0(58) call stub |
| BFC09D30 | `DeliverEvent_stub` | BIOS B0(07) call stub |
| BFC09D40 | `_card_info_subfunc_stub` | BIOS B0(4D) call stub |
| BFC09D50 | `InitCard_stub` | BIOS B0(4A) call stub |
| BFC09D60 | `StartCard_stub` | BIOS B0(4B) call stub |
| BFC09D70 | `UnDeliverEvent_stub` | BIOS B0(20) call stub |
| BFC09D80 | `getchar_stub` | BIOS B0(3C) call stub |
| BFC09D90 | `FileWrite_stub` | BIOS B0(35) call stub |
| BFC09DA0 | `cd_stub` | BIOS B0(40) call stub |
| BFC09DB0 | `Krom2RawAdd_stub` | BIOS B0(51) call stub |
| BFC09DC0 | `dev_tty_init_stub` | BIOS A0(5B) call stub |
| BFC09DD0 | `dev_tty_open_stub` | BIOS A0(5C) call stub |
| BFC09DE0 | `dev_tty_in_out_stub` | BIOS A0(5D) call stub |
| BFC09DF0 | `dev_tty_ioctl_stub` | BIOS A0(5E) call stub |
| BFC09E00 | `alloc_kernel_memory_stub` | BIOS B0(00) call stub |
| BFC09E10 | `AdjustA0Table_stub` | BIOS C0(1C) call stub |
| BFC09E20 | `InstallExceptionHandlers_stub` | BIOS C0(07) call stub |
| BFC09E30 | `InstallDevices_stub` | BIOS C0(12) call stub |
| BFC09E40 | `SysInitMemory_stub` | BIOS C0(08) call stub |
| BFC09E50 | `EnqueueSyscallHandler_stub` | BIOS C0(01) call stub |
| BFC09E60 | `InitDefInt_stub` | BIOS C0(0C) call stub |
| BFC09E70 | `EnqueueTimerAndVblankIrqs_stub` | BIOS C0(00) call stub |
| BFC09E80 | `set_card_find_mode_stub` | BIOS C0(1A) call stub |
| BFC09E90 | `get_card_find_mode_stub` | BIOS C0(1D) call stub |

## Resident kernel (RAM 00000500): 199 entries

| Address | Name | Notes |
|---|---|---|
| 00000500 | `SysInitKernelVariables` | BIOS call C0 09 |
| 00000540 | `AdjustA0Table` | BIOS call C0 1C |
| 00000598 | `clear_kernel_bss` |  |
| 000005C4 | `a0_dispatcher` |  |
| 000005E0 | `b0_dispatcher` |  |
| 00000600 | `c0_dispatcher` |  |
| 00000620 | `get_cop0_epc` |  |
| 00000630 | `get_cop0_status` |  |
| 00000640 | `set_cop0_status` |  |
| 00000650 | `syscall_raw` |  |
| 0000065C | `GetC0Table` | BIOS call B0 56 |
| 00000668 | `GetB0Table` | BIOS call B0 57 |
| 00000674 | `c0_table_data` | Data: C0 table, not code |
| 00000C80 | `ExceptionHandler` | BIOS call C0 06 |
| 00000EA0 | `get_epc_and_cause` | Uncertain. |
| 00000EB0 | `InstallExceptionHandlers` | BIOS call C0 07 |
| 00000F20 | `SetCustomExitFromException` | BIOS call B0 19 |
| 00000F2C | `SetDefaultExitFromException` | BIOS call B0 18 |
| 00000F40 | `ReturnFromException` | BIOS call B0 17 |
| 00001030 | `kheap_grow` |  |
| 000010B8 | `kheap_init_end_marker` |  |
| 000010E0 | `kheap_init_end_marker_part` | Inner part of `kheap_init_end_marker`, not a separate function |
| 0000113C | `SysInitMemory` | BIOS call C0 08 |
| 00001174 | `alloc_kernel_memory` | BIOS call B0 00 |
| 00001408 | `free_kernel_memory` | BIOS call B0 01 |
| 00001420 | `SysEnqIntRP` | BIOS call C0 02 |
| 00001444 | `SysDeqIntRP` | BIOS call C0 03 |
| 00001508 | `EnqueueTimerAndVblankIrqs` | BIOS call C0 00 |
| 000015D8 | `ChangeClearRCnt` | BIOS call C0 0A |
| 000015F8 | `init_timer` | BIOS call B0 02 |
| 00001614 | `init_timer_part` | Inner part of `init_timer`, not a separate function |
| 000016A0 | `get_timer` | BIOS call B0 03 |
| 000016B8 | `get_timer_part` | Inner part of `get_timer`, not a separate function |
| 000016D8 | `enable_timer_irq` | BIOS call B0 04 |
| 00001710 | `enable_timer_irq_part` | Inner part of `enable_timer_irq`, not a separate function |
| 0000171C | `disable_timer_irq` | BIOS call B0 05 |
| 00001750 | `restart_timer` | BIOS call B0 06 |
| 00001768 | `restart_timer_part` | Inner part of `restart_timer`, not a separate function |
| 00001788 | `timer0_irq_verify` |  |
| 000017E8 | `timer1_irq_verify` |  |
| 0000184C | `timer2_irq_verify` |  |
| 000018B0 | `vblank_irq_verify` |  |
| 00001914 | `timer0_irq_handler` |  |
| 0000194C | `timer1_irq_handler` |  |
| 00001984 | `timer2_irq_handler` |  |
| 000019BC | `vblank_irq_handler` |  |
| 000019F4 | `syscall_verify` | Enter/ExitCriticalSection, ChangeThread |
| 00001B20 | `EnqueueSyscallHandler` | BIOS call C0 01 |
| 00001B44 | `DeliverEvent` | BIOS call B0 07 |
| 00001C5C | `UnDeliverEvent` | BIOS call B0 20 |
| 00001D00 | `get_free_EvCB_slot` | BIOS call C0 04 |
| 00001D70 | `get_free_EvCB_slot_part` | Inner part of `get_free_EvCB_slot`, not a separate function |
| 00001D8C | `OpenEvent` | BIOS call B0 08 |
| 00001E1C | `CloseEvent` | BIOS call B0 09 |
| 00001E44 | `WaitEvent` | BIOS call B0 0A |
| 00001E80 | `WaitEvent_part` | Inner part of `WaitEvent`, not a separate function |
| 00001E98 | `WaitEvent_part_2` | Inner part of `WaitEvent`, not a separate function |
| 00001EC8 | `TestEvent` | BIOS call B0 0B |
| 00001F04 | `TestEvent_part` | Inner part of `TestEvent`, not a separate function |
| 00001F10 | `EnableEvent` | BIOS call B0 0C |
| 00001F4C | `DisableEvent` | BIOS call B0 0D |
| 00001F88 | `get_free_TCB_slot` | BIOS call C0 05 |
| 00001FFC | `get_free_TCB_slot_part` | Inner part of `get_free_TCB_slot`, not a separate function |
| 00002018 | `OpenThread` | BIOS call B0 0E |
| 000020A8 | `CloseThread` | BIOS call B0 0F |
| 000020D4 | `ChangeThread` | BIOS call B0 10 |
| 00002114 | `kmemcpy_bcopy_order` | Source, destination, length |
| 00002124 | `kmemcpy_bcopy_order_part` | Inner part of `kmemcpy_bcopy_order`, not a separate function |
| 00002150 | `kbzero` |  |
| 00002168 | `kbzero_part` | Inner part of `kbzero`, not a separate function |
| 0000218C | `deliver_irq_events_unused` | No reference found |
| 00002458 | `default_irq_verify` | Delivers hardware events for pending IRQs |
| 00002724 | `InitDefInt` | BIOS call C0 0C |
| 0000278C | `SetIrqAutoAck` | BIOS call C0 0D |
| 000027A0 | `clear_862C` | Uncertain. |
| 000027C0 | `InstallDevices` | BIOS call C0 12 |
| 00002870 | `KernelRedirect` | BIOS call C0 1B |
| 00002908 | `FlushStdInOutPut` | BIOS call C0 13 |
| 00002958 | `FileOpen` | BIOS call B0 32 |
| 00002A64 | `FileSeek` | BIOS call B0 33 |
| 00002B28 | `FileRead` | BIOS call B0 34 |
| 00002C94 | `FileWrite` | BIOS call B0 35 |
| 00002E00 | `FileClose` | BIOS call B0 36 |
| 00002E98 | `GetLastFileError` | BIOS call B0 55 |
| 00002EEC | `GetLastError` | BIOS call B0 54 |
| 00002EFC | `FileIoctl` | BIOS call B0 37 |
| 00002FC8 | `ioabort` | BIOS call C0 19 |
| 00003000 | `exit` | BIOS call B0 38 |
| 00003060 | `get_free_fcb` |  |
| 000030C8 | `fd_to_fcb` |  |
| 000030E0 | `fd_to_fcb_part` | Inner part of `fd_to_fcb`, not a separate function |
| 00003108 | `find_device` |  |
| 000031E8 | `parse_device_path` |  |
| 000033A4 | `is_same_device` |  |
| 0000346C | `FileGetDeviceFlag` | BIOS call B0 39 |
| 000034B4 | `tty_circgetc` | BIOS call C0 17 |
| 0000352C | `tty_circputc` | BIOS call C0 18 |
| 00003570 | `unsupported_io_error` |  |
| 000035A4 | `null_stub` | Returns 0; replaces the serial and CD entries |
| 000035AC | `cd` | BIOS call B0 40 |
| 00003678 | `testdevice` | BIOS call B0 59 |
| 00003744 | `erase` | BIOS call B0 45 |
| 00003810 | `undelete` | BIOS call B0 46 |
| 000038D8 | `format` | BIOS call B0 41 |
| 000039A4 | `firstfile` | BIOS call B0 42 |
| 00003A70 | `nextfile` | BIOS call B0 43 |
| 00003AAC | `rename` | BIOS call B0 44 |
| 00003C2C | `AddDevice` | BIOS call B0 47 |
| 00003CE0 | `RemoveDevice` | BIOS call B0 48 |
| 00003DAC | `PrintInstalledDevices` | BIOS call B0 49 |
| 00003E5C | `set_card_find_mode` | BIOS call C0 1A |
| 00003E68 | `get_card_find_mode` | BIOS call C0 1D |
| 00003E80 | `tty_cdevscan` | BIOS call C0 16 |
| 00003F04 | `tty_cdevinput` | BIOS call C0 15 |
| 00003FF0 | `getchar` | BIOS call B0 3C |
| 00004024 | `FileGetc` | BIOS call B0 3A |
| 0000406C | `putchar` | BIOS call B0 3D |
| 00004134 | `FilePutc` | BIOS call B0 3B |
| 00004164 | `gets` | BIOS call B0 3E |
| 00004304 | `puts` | BIOS call B0 3F |
| 00004360 | `kernel_post_code` | Write 1F802041 |
| 00004390 | `kernel_wait_vblank_irq` |  |
| 000043D0 | `ChangeClearPad` | BIOS call B0 5B |
| 000043E8 | `joy_port_init` |  |
| 0000445C | `delay_loop` |  |
| 00004498 | `pad_read_port` |  |
| 000049BC | `pad_card_vblank_handler` |  |
| 00004A4C | `pad_vblank_verify` |  |
| 00004A88 | `pad_vblank_verify_part` | Inner part of `pad_vblank_verify`, not a separate function |
| 00004A94 | `pad_init_irq_chain` |  |
| 00004AC8 | `InitPad` | BIOS call B0 12 |
| 00004B70 | `pad_set_buffers` |  |
| 00004B90 | `StartPad` | BIOS call B0 13 |
| 00004C10 | `StopPad` | BIOS call B0 14 |
| 00004C54 | `pad_enable` |  |
| 00004C64 | `pad_disable` |  |
| 00004C70 | `StartCard` | BIOS call B0 4B |
| 00004CF4 | `StopCard` | BIOS call B0 4C |
| 00004D3C | `allow_new_card` | BIOS call B0 50 |
| 00004D4C | `set_755C` | Returns the old value |
| 00004D64 | `empty_function` |  |
| 00004D6C | `card_irq_handler` |  |
| 00004F90 | `card_irq_verify` |  |
| 00005000 | `card_vblank_start` | Next slot |
| 000051F4 | `card_write_state_machine` | Command 57h |
| 00005688 | `card_read_state_machine` | Command 52h |
| 00005B64 | `card_info_state_machine` |  |
| 00005DA8 | `InitCard` | BIOS call B0 4A |
| 00005E30 | `get_bu_callback_port` | BIOS call B0 58 |
| 00005E50 | `read_card_sector` | BIOS call B0 4F |
| 00005E98 | `read_card_sector_part` | Inner part of `read_card_sector`, not a separate function |
| 00005F04 | `write_card_sector` | BIOS call B0 4E |
| 00005F4C | `write_card_sector_part` | Inner part of `write_card_sector`, not a separate function |
| 00005FB8 | `_card_info_subfunc` | BIOS call B0 4D |
| 00005FF0 | `_card_info_subfunc_part` | Inner part of `_card_info_subfunc`, not a separate function |
| 0000605C | `get_card_status` | BIOS call B0 5C |
| 00006070 | `wait_card_status` | BIOS call B0 5D |
| 0000609C | `PadInitAndStart_old` | BIOS call B0 15 |
| 000061C4 | `PadGetButtons_old` | BIOS call B0 16 |
| 00006380 | `card_fast_transfer_start` |  |
| 00006390 | `card_fast_transfer_setup` |  |
| 000063BC | `card_install_fast_irq` | Copies a hook to RAM CF0 |
| 000063F8 | `card_fast_transfer_active` |  |
| 00006408 | `card_fast_irq` | Moves sector bytes over the joypad port |
| 0000659C | `card_fast_irq_return` |  |
| 000065E0 | `Krom2RawAdd` | BIOS call B0 51 |
| 00006670 | `Krom2Offset` | BIOS call B0 53 |
| 00006A50 | `SystemError_stub` | BIOS B0(52) call stub |
| 00006A60 | `SystemError_stub_2` | BIOS B0(5A) call stub |
| 00006A70 | `FlushCache_stub` | BIOS A0(44) call stub |
| 00006A80 | `toupper_stub` | BIOS A0(25) call stub |
| 00006A90 | `AddCDROMDevice_stub` | BIOS A0(96) call stub |
| 00006AA0 | `AddMemCardDevice_stub` | BIOS A0(97) call stub |
| 00006AB0 | `AddDummyTtyDevice_stub` | BIOS A0(99) call stub |
| 00006AC0 | `AddDuartTtyDevice_stub` | BIOS A0(98) call stub |
| 00006AD0 | `printf_stub` | BIOS A0(3F) call stub |
| 00006AE0 | `ioabort_raw_stub` | BIOS A0(B2) call stub |
| 00006AF0 | `_exit_stub` | BIOS A0(3A) call stub |
| 00006B00 | `strcmp_stub` | BIOS A0(17) call stub |
| 00006B10 | `memcpy_stub` | BIOS A0(2A) call stub |
| 00006B20 | `bu_callback_okay_stub` | BIOS A0(A7) call stub |
| 00006B30 | `bu_callback_err_write_stub` | BIOS A0(A8) call stub |
| 00006B40 | `bu_callback_err_busy_stub` | BIOS A0(A9) call stub |
| 00006B50 | `bu_callback_err_eject_stub` | BIOS A0(AA) call stub |
| 00006B60 | `bu_callback_err_prev_write_stub` | BIOS A0(AE) call stub |
| 00006B70 | `EnterCriticalSection` | BIOS syscall(01) call stub |
| 00006B80 | `ExitCriticalSection` | BIOS syscall(02) call stub |
| 00006B90 | `SystemError_stub_3` | BIOS C0(0B) call stub |
| 00006BA0 | `SystemError_stub_4` | BIOS B0(1A) call stub |
| 00006BB0 | `SystemError_stub_5` | BIOS B0(1B) call stub |
| 00006BC0 | `SystemError_stub_6` | BIOS B0(1C) call stub |
| 00006BD0 | `SystemError_stub_7` | BIOS B0(1D) call stub |
| 00006BE0 | `SystemError_stub_8` | BIOS B0(1E) call stub |
| 00006BF0 | `SystemError_stub_9` | BIOS B0(1F) call stub |
| 00006C00 | `SystemError_stub_10` | BIOS B0(21) call stub |
| 00006C10 | `SystemError_stub_11` | BIOS B0(22) call stub |
| 00006C20 | `SystemError_stub_12` | BIOS B0(23) call stub |
| 00006C30 | `SystemError_stub_13` | BIOS B0(2A) call stub |
| 00006C40 | `SystemError_stub_14` | BIOS B0(2B) call stub |

## Shell (9FC20000): 89 entries

| Address | Name | Notes |
|---|---|---|
| 9FC20198 | `shell_main` | Read EXE header at 1FC40010, copy EXE, clear MDEC callback, stop timers and pads, flush cache, jump |
| 9FC202B4 | `__main` |  |
| 9FC202BC | `shell_entry` | Clear BSS, InitHeap, shell_main |
| 9FC20378 | `EnterCriticalSection` | BIOS syscall(01) call stub |
| 9FC20388 | `InitHeap` | A0:39 |
| 9FC20398 | `SetRCnt` |  |
| 9FC20434 | `GetRCnt` |  |
| 9FC2046C | `StartRCnt` |  |
| 9FC204A0 | `StopRCnt` |  |
| 9FC204D8 | `ResetRCnt` |  |
| 9FC20510 | `FlushCache_stub` | BIOS A0(44) call stub |
| 9FC20520 | `DecDCTReset` |  |
| 9FC20558 | `DecDCTGetEnv` |  |
| 9FC205E4 | `DecDCTPutEnv` |  |
| 9FC20680 | `DecDCTBufSize` |  |
| 9FC2068C | `DecDCTin` |  |
| 9FC20708 | `DecDCTout` |  |
| 9FC20728 | `DecDCTinSync` |  |
| 9FC20764 | `DecDCToutSync` |  |
| 9FC207A0 | `DecDCTinCallback` | DMA channel 0 |
| 9FC207C4 | `DecDCToutCallback` | DMA channel 1 |
| 9FC207E8 | `MDEC_rest` |  |
| 9FC208E4 | `MDEC_in` |  |
| 9FC20978 | `MDEC_out` |  |
| 9FC20A08 | `MDEC_in_sync` |  |
| 9FC20AA0 | `MDEC_out_sync` |  |
| 9FC20B38 | `MDEC_status` |  |
| 9FC20B50 | `mdec_timeout_error` |  |
| 9FC20C80 | `printf_stub` | BIOS A0(3F) call stub |
| 9FC20C90 | `PadInit` |  |
| 9FC20CE0 | `PadRead` |  |
| 9FC20D08 | `PadStop` |  |
| 9FC20D28 | `PadGetButtons_old_stub` | BIOS B0(16) call stub |
| 9FC20D38 | `set_pad_started_flag` |  |
| 9FC20D48 | `get_pad_started_flag` |  |
| 9FC20D58 | `pad_start_common` | PAD_init variant |
| 9FC20DF4 | `InitPAD` |  |
| 9FC20E90 | `StartPAD` |  |
| 9FC20EC0 | `StopPAD` |  |
| 9FC20EF8 | `pad_install_irq` |  |
| 9FC20F78 | `pad_remove_irq` |  |
| 9FC20FB0 | `pad_irq_handler` |  |
| 9FC21018 | `pad_irq_verify` |  |
| 9FC21058 | `kernel_pad_enable` | Calls kernel 4C54 |
| 9FC2106C | `kernel_pad_disable` | Calls kernel 4C64 |
| 9FC21080 | `patch_kernel_pad_ack` |  |
| 9FC210E8 | `SysDeqIntRP_stub` | BIOS C0(03) call stub |
| 9FC210F8 | `SysEnqIntRP_stub` | BIOS C0(02) call stub |
| 9FC21108 | `patch_kernel_pad_card` |  |
| 9FC21168 | `InitPad_stub` | BIOS B0(12) call stub |
| 9FC21178 | `StopPad_stub` | BIOS B0(14) call stub |
| 9FC21188 | `ChangeClearPad_stub` | BIOS B0(5B) call stub |
| 9FC21198 | `StartPad_stub` | BIOS B0(13) call stub |
| 9FC211A8 | `PadInitAndStart_old_stub` | BIOS B0(15) call stub |
| 9FC211B8 | `call_kernel_pad_set_buffers` |  |
| 9FC211E0 | `patch_kernel_pad_read` |  |
| 9FC2125C | `pad_patch_code` | Template copied into the kernel |
| 9FC21278 | `ExitCriticalSection` | BIOS syscall(02) call stub |
| 9FC21288 | `ResetCallback` |  |
| 9FC212B8 | `InterruptCallback` |  |
| 9FC212E8 | `DMACallback` |  |
| 9FC21318 | `VSyncCallback` |  |
| 9FC2134C | `VSyncCallbacks` |  |
| 9FC2137C | `StopCallback` |  |
| 9FC213AC | `RestartCallback` |  |
| 9FC213DC | `CheckCallback` |  |
| 9FC213EC | `GetIntrMask` |  |
| 9FC21404 | `SetIntrMask` |  |
| 9FC21420 | `startIntr` |  |
| 9FC214FC | `trapIntr` |  |
| 9FC216E4 | `setIntr` |  |
| 9FC21838 | `stopIntr` |  |
| 9FC218E4 | `restartIntr` |  |
| 9FC2196C | `intr_memclr` |  |
| 9FC21998 | `SetCustomExitFromException_stub` | BIOS B0(19) call stub |
| 9FC219A8 | `SetDefaultExitFromException_stub` | BIOS B0(18) call stub |
| 9FC219B8 | `ChangeClearRCnt_stub` | BIOS C0(0A) call stub |
| 9FC219D0 | `CdRemove_stub` | BIOS A0(72) call stub |
| 9FC219E8 | `ReturnFromException_stub` | BIOS B0(17) call stub |
| 9FC219F8 | `setjmp_stub` | BIOS A0(13) call stub |
| 9FC21A08 | `startIntrDMA` |  |
| 9FC21A58 | `trapIntrDMA` |  |
| 9FC21BDC | `setIntrDMA` |  |
| 9FC21C84 | `dma_memclr` |  |
| 9FC21CB0 | `startIntrVSync` |  |
| 9FC21D08 | `trapIntrVSync` |  |
| 9FC21D80 | `setIntrVSync` |  |
| 9FC21DAC | `vsync_memclr` |  |
| 9FC21DD8 | `timer_register_data` | Data, not code |

## Konami loader EXE (803C0000): 380 entries

### Address ranges

| Range | Library / module |
|---|---|
| 803C2994-803C2AE4 | BIOS call stubs |
| 803C2B64-803C3E64 | printf/sprintf |
| 803C3E64-803C7874 | libgpu (sys.c 1.135) |
| 803C7874-803C8C84 | libetc: VSync, callbacks, intr.c 1.76, DMA |
| 803C8C84-803C9C54 | libspu |
| 803C9C54-803CA4A0 | System 573 I/O |
| 803CA4A0-803CAF38 | Flash programming |
| 803CAF38-803CD4F4 | ATAPI and ISO9660 |
| 803CD4F4-803CD994 | JVS MCU |
| 803CD994-803CE170 | Callbacks and DMA5 helpers |

| Address | Name | Notes |
|---|---|---|
| 803C0840 | `draw_background` | Clear/submit frame setup |
| 803C08D0 | `load_ui_graphics` | Upload font (TIM) and CLUTs to VRAM |
| 803C0994 | `init_display` | 320x240 double buffer |
| 803C0A9C | `decompress_lz` |  |
| 803C0B7C | `clear_text_slot` |  |
| 803C0BA4 | `clear_text_queue` | 80 slots |
| 803C0BD8 | `queue_text` | X,y,colour text line |
| 803C0C34 | `queue_number` | X,y,colour numeric entry |
| 803C0C90 | `flush_text_sprites` | Text queue -> GPU sprites |
| 803C112C | `get_glyph_u` |  |
| 803C1174 | `get_glyph_v` |  |
| 803C11BC | `binary_to_bcd` |  |
| 803C1214 | `alloc_primitive` |  |
| 803C127C | `reset_primitive_buffer` |  |
| 803C12F0 | `main` | Init, self-test, boot; never returns normally |
| 803C136C | `vsync_kick_watchdog` | Clears watchdog once per frame (263 hblanks) |
| 803C13C8 | `begin_frame` | Swap buffers, reset ordering table |
| 803C1494 | `clear_console_lines` |  |
| 803C14D4 | `draw_console_lines` | And submit the frame |
| 803C15A0 | `draw_selftest_table` | 14 chip labels with OK/BAD |
| 803C1784 | `refresh_screen` | Draw one frame |
| 803C17C4 | `ram_fill_random` | LCG pattern |
| 803C1810 | `ram_verify_random` |  |
| 803C186C | `ram_fill_random_inverted` |  |
| 803C18BC | `ram_verify_random_inverted` |  |
| 803C1918 | `ram_fill_random_blocks` |  |
| 803C197C | `mem_compare` | With watchdog |
| 803C1A38 | `test_rom_checksum` | Sum of 131071 words vs word at 1FC7FFFC (22G) |
| 803C1A8C | `test_main_ram` | 16H..9G |
| 803C1AF0 | `mem_invert` |  |
| 803C1B18 | `test_vram` | 1024x512 random + inverted (4L, 4P) |
| 803C1C54 | `test_sound_ram` | 0x7F000 bytes by DMA both ways (10Q) |
| 803C1DEC | `test_jvs_mcu` | (18E) |
| 803C1E20 | `wait_hblanks` |  |
| 803C1E74 | `run_self_test` |  |
| 803C1FB8 | `exec_loaded_program` | Shut down IRQ/SPU/GPU, FlushCache, Exec |
| 803C201C | `copy_words_with_watchdog` |  |
| 803C20E0 | `try_boot_flash` | Validate, copy and run flash EXE |
| 803C2210 | `boot_from_flash` | PCMCIA 2, PCMCIA 1, onboard |
| 803C2280 | `boot_from_cdrom` | ATAPI init, find /PSX.EXE, load, run |
| 803C248C | `hardware_error_loop` | Blinks message 240 frames, then lets watchdog reset |
| 803C25C4 | `select_boot_device` | Gate on self-test, read DIP 4 |
| 803C2670 | `ram_probe_power_of_two` |  |
| 803C2820 | `srand` |  |
| 803C2830 | `rand` |  |
| 803C2860 | `crc32_init` |  |
| 803C2874 | `crc32_update` |  |
| 803C28C0 | `crc32_final` |  |
| 803C28D0 | `__main` |  |
| 803C28D8 | `start` | Crt0: clear BSS, set SP/GP, InitHeap, main |
| 803C2994 | `InitHeap_stub` | BIOS A0(39) call stub |
| 803C29A4 | `Exec_stub` | BIOS A0(43) call stub |
| 803C29B4 | `FlushCache_stub` | BIOS A0(44) call stub |
| 803C29C4 | `EnterCriticalSection` | BIOS syscall(01) call stub |
| 803C29D4 | `SetSp` |  |
| 803C29E4 | `ChangeClearPad_stub` | BIOS B0(5B) call stub |
| 803C29F4 | `strcat` |  |
| 803C2AA4 | `strlen` |  |
| 803C2AE4 | `strncmp` |  |
| 803C2B64 | `printf` |  |
| 803C2BA4 | `vprintf_core` |  |
| 803C3244 | `toupper` |  |
| 803C3278 | `tolower` |  |
| 803C32B4 | `memchr` |  |
| 803C3304 | `putchar_buffered` |  |
| 803C3400 | `stdout_flush` |  |
| 803C343C | `putchar` |  |
| 803C3564 | `FileWrite_stub` | BIOS B0(35) call stub |
| 803C3574 | `sprintf` |  |
| 803C3DF4 | `memmove` |  |
| 803C3E64 | `LoadTPage` |  |
| 803C3F4C | `LoadClut` | 256 colours |
| 803C3FB0 | `LoadClut2` | 16 colours |
| 803C4014 | `SetDefDrawEnv` |  |
| 803C40C8 | `SetDefDispEnv` |  |
| 803C4104 | `GetTPage` |  |
| 803C4140 | `GetClut` |  |
| 803C4158 | `DumpTPage` |  |
| 803C41B8 | `DumpClut` |  |
| 803C41F8 | `NextPrim` |  |
| 803C4214 | `IsEndPrim` |  |
| 803C4230 | `AddPrim` |  |
| 803C426C | `AddPrims` |  |
| 803C42A8 | `CatPrim` |  |
| 803C42CC | `TermPrim` |  |
| 803C42E4 | `SetSemiTrans` |  |
| 803C430C | `SetShadeTex` |  |
| 803C4334 | `SetPolyF3` |  |
| 803C4348 | `SetPolyFT3` |  |
| 803C435C | `SetPolyG3` |  |
| 803C4370 | `SetPolyGT3` |  |
| 803C4384 | `SetPolyF4` |  |
| 803C4398 | `SetPolyFT4` |  |
| 803C43AC | `SetPolyG4` |  |
| 803C43C0 | `SetPolyGT4` |  |
| 803C43D4 | `SetSprt8` |  |
| 803C43E8 | `SetSprt16` |  |
| 803C43FC | `SetSprt` |  |
| 803C4410 | `SetTile1` |  |
| 803C4424 | `SetTile8` |  |
| 803C4438 | `SetTile16` |  |
| 803C444C | `SetTile` |  |
| 803C4460 | `SetLineF2` |  |
| 803C4474 | `SetLineG2` |  |
| 803C4488 | `SetLineF3` |  |
| 803C44A8 | `SetLineG3` |  |
| 803C44C8 | `SetLineF4` |  |
| 803C44E8 | `SetLineG4` |  |
| 803C4508 | `SetDrawTPage` |  |
| 803C4534 | `SetDrawMove` |  |
| 803C4594 | `SetDrawLoad` |  |
| 803C4600 | `MargePrim` |  |
| 803C4638 | `DumpDrawEnv` |  |
| 803C473C | `DumpDispEnv` |  |
| 803C47E4 | `ResetGraph` |  |
| 803C4958 | `SetGraphDebug` |  |
| 803C49B4 | `SetGraphQueue` |  |
| 803C4A58 | `GetGraphDebug` |  |
| 803C4A68 | `DrawSyncCallback` |  |
| 803C4AC8 | `SetDispMask` |  |
| 803C4B60 | `DrawSync` |  |
| 803C4BC8 | `check_rect` |  |
| 803C4CE4 | `ClearImage` |  |
| 803C4D74 | `ClearImage2` |  |
| 803C4E0C | `LoadImage` |  |
| 803C4E6C | `StoreImage` |  |
| 803C4ECC | `MoveImage` |  |
| 803C4F84 | `ClearOTag` |  |
| 803C504C | `ClearOTagR` |  |
| 803C50F8 | `DrawPrim` |  |
| 803C5154 | `DrawOTag` |  |
| 803C51C4 | `PutDrawEnv` |  |
| 803C5284 | `DrawOTagEnv` |  |
| 803C535C | `GetDrawEnv` |  |
| 803C5390 | `PutDispEnv` |  |
| 803C57C4 | `GetDispEnv` |  |
| 803C57F8 | `GetODE` |  |
| 803C5828 | `SetTexWindow` |  |
| 803C5860 | `SetDrawArea` |  |
| 803C58E0 | `SetDrawOffset` |  |
| 803C5920 | `SetPriority` |  |
| 803C5948 | `SetDrawStp` |  |
| 803C5970 | `SetDrawMode` |  |
| 803C59C4 | `SetDrawEnv` |  |
| 803C5BBC | `SetDrawEnv2` | Variant used by PutDrawEnv |
| 803C5E2C | `gpu_make_mode_cmd` | E1 |
| 803C5E4C | `gpu_make_clip_start_cmd` | E3 |
| 803C5EE4 | `gpu_make_clip_end_cmd` | E4 |
| 803C5F7C | `gpu_make_offset_cmd` | E5 |
| 803C5F98 | `gpu_make_texwindow_cmd` | E2 |
| 803C6018 | `gpu_status` |  |
| 803C6030 | `gpu_clear_otag_dma` | DMA channel 6 |
| 803C6110 | `gpu_fill_rect` |  |
| 803C6340 | `gpu_load_image` | CPU to VRAM |
| 803C657C | `gpu_store_image` | VRAM to CPU |
| 803C67FC | `gpu_write_gp1` |  |
| 803C6820 | `gpu_get_gp1_shadow` |  |
| 803C6834 | `gpu_write_gp0_words` |  |
| 803C6874 | `gpu_send_list_dma` |  |
| 803C68BC | `gpu_get_info` |  |
| 803C68EC | `gpu_enqueue` |  |
| 803C6910 | `gpu_enqueue_core` |  |
| 803C6BC0 | `gpu_run_queue` |  |
| 803C6E20 | `gpu_reset` |  |
| 803C6F70 | `gpu_sync` |  |
| 803C70AC | `gpu_set_timeout` |  |
| 803C70E0 | `gpu_check_timeout` |  |
| 803C7224 | `gpu_detect_version` |  |
| 803C72C4 | `LoadImage2` |  |
| 803C73B0 | `StoreImage2` |  |
| 803C749C | `MoveImage2` |  |
| 803C75E0 | `DrawOTag2` |  |
| 803C76DC | `gpu_restore_dma_callback` |  |
| 803C7704 | `memset_gpu` |  |
| 803C7734 | `GPU_cw_stub` | BIOS A0(49) call stub |
| 803C7744 | `memcpy` |  |
| 803C7784 | `parse_tim` | Image and palette pointers |
| 803C7874 | `PadInit` |  |
| 803C78C0 | `PadRead` |  |
| 803C78E8 | `PadStop` |  |
| 803C7914 | `PadGetButtons_old_stub` | BIOS B0(16) call stub |
| 803C7924 | `set_pad_started_flag` |  |
| 803C7930 | `get_pad_started_flag` |  |
| 803C7940 | `pad_start_common` | PAD_init variant |
| 803C79D8 | `InitPAD` |  |
| 803C7A70 | `StartPAD` |  |
| 803C7AA0 | `StopPAD` |  |
| 803C7AD8 | `pad_install_irq` |  |
| 803C7B50 | `pad_remove_irq` |  |
| 803C7B88 | `pad_irq_handler` |  |
| 803C7BF0 | `pad_irq_verify` |  |
| 803C7C34 | `InitPad_stub` | BIOS B0(12) call stub |
| 803C7C44 | `StartPad_stub` | BIOS B0(13) call stub |
| 803C7C54 | `StopPad_stub` | BIOS B0(14) call stub |
| 803C7C64 | `PadInitAndStart_old_stub` | BIOS B0(15) call stub |
| 803C7C74 | `ExitCriticalSection` | BIOS syscall(02) call stub |
| 803C7C84 | `SysEnqIntRP_stub` | BIOS C0(02) call stub |
| 803C7C94 | `SysDeqIntRP_stub` | BIOS C0(03) call stub |
| 803C7CA4 | `kernel_pad_enable` | Calls kernel 4C54 |
| 803C7CB8 | `kernel_pad_disable` | Calls kernel 4C64 |
| 803C7CCC | `patch_kernel_pad_ack` |  |
| 803C7D44 | `call_kernel_pad_set_buffers` |  |
| 803C7D70 | `patch_kernel_pad_read` |  |
| 803C7DFC | `pad_patch_code` | Template copied into the kernel |
| 803C7E14 | `patch_kernel_pad_card` |  |
| 803C7E84 | `VSync` |  |
| 803C7FFC | `vsync_wait_with_timeout` |  |
| 803C8094 | `ChangeClearRCnt_stub` | BIOS C0(0A) call stub |
| 803C80A4 | `puts` |  |
| 803C8104 | `ResetCallback` |  |
| 803C8134 | `InterruptCallback` |  |
| 803C8164 | `DMACallback` |  |
| 803C8194 | `VSyncCallback` |  |
| 803C81C8 | `VSyncCallbacks` |  |
| 803C81F8 | `StopCallback` |  |
| 803C8228 | `RestartCallback` |  |
| 803C8258 | `CheckCallback` |  |
| 803C8268 | `GetIntrMask` |  |
| 803C8280 | `SetIntrMask` |  |
| 803C8298 | `startIntr` |  |
| 803C8370 | `trapIntr` |  |
| 803C8540 | `setIntr` |  |
| 803C8688 | `stopIntr` |  |
| 803C8728 | `restartIntr` |  |
| 803C87A0 | `intr_memclr` |  |
| 803C87C4 | `intr_id_data` | Data, not code |
| 803C87CC | `CdRemove_stub` | BIOS A0(72) call stub |
| 803C87E4 | `ReturnFromException_stub` | BIOS B0(17) call stub |
| 803C87F4 | `SetDefaultExitFromException_stub` | BIOS B0(18) call stub |
| 803C8804 | `SetCustomExitFromException_stub` | BIOS B0(19) call stub |
| 803C8814 | `setjmp` |  |
| 803C8850 | `longjmp` |  |
| 803C8894 | `startIntrVSync` |  |
| 803C88EC | `trapIntrVSync` |  |
| 803C8958 | `setIntrVSync` |  |
| 803C8984 | `vsync_memclr` |  |
| 803C89B4 | `startIntrDMA` |  |
| 803C8A00 | `trapIntrDMA` |  |
| 803C8B80 | `setIntrDMA` |  |
| 803C8C2C | `dma_memclr` |  |
| 803C8C54 | `SetVideoMode` |  |
| 803C8C68 | `GetVideoMode` |  |
| 803C8C84 | `SpuInit` |  |
| 803C8CA4 | `_SpuInit` |  |
| 803C8D8C | `SpuStart` |  |
| 803C8E04 | `OpenEvent_stub` | BIOS B0(08) call stub |
| 803C8E14 | `EnableEvent_stub` | BIOS B0(0C) call stub |
| 803C8E24 | `spu_reset` |  |
| 803C90A4 | `spu_write_by_io` |  |
| 803C9264 | `spu_dma_irq_handler` |  |
| 803C9320 | `spu_start_read_dma` |  |
| 803C93C8 | `spu_transfer_control` |  |
| 803C9648 | `spu_write` |  |
| 803C96CC | `spu_read` |  |
| 803C9730 | `spu_set_register` |  |
| 803C9774 | `spu_set_address_register` |  |
| 803C9818 | `spu_get_address_register` |  |
| 803C9854 | `spu_set_dma_priority` |  |
| 803C98AC | `spu_set_write_timing` |  |
| 803C98D4 | `spu_set_read_timing` |  |
| 803C98FC | `spu_short_delay` |  |
| 803C9964 | `DeliverEvent_stub` | BIOS B0(07) call stub |
| 803C9974 | `spu_set_dma_callback` | DMACallback(4) |
| 803C99A4 | `SpuQuit` |  |
| 803C9A24 | `CloseEvent_stub` | BIOS B0(09) call stub |
| 803C9A34 | `DisableEvent_stub` | BIOS B0(0D) call stub |
| 803C9A44 | `SpuRead` |  |
| 803C9AA4 | `SpuWrite` |  |
| 803C9B04 | `SpuSetTransferStartAddr` |  |
| 803C9B64 | `SpuSetTransferMode` |  |
| 803C9B94 | `SpuIsTransferCompleted` |  |
| 803C9C44 | `TestEvent_stub` | BIOS B0(0B) call stub |
| 803C9C54 | `set_exp1_bus_timing` | 1F801008 = 24173F47 |
| 803C9C80 | `set_exp1_bus_timing_slow` | 1F801008 = 24173FFF |
| 803C9CAC | `write_7seg_raw` | 1F640010 |
| 803C9CBC | `write_7seg_hex` | Two digits via segment table |
| 803C9D08 | `hex_dump` |  |
| 803C9E84 | `store_u32_big_endian` |  |
| 803C9ED0 | `bzero` |  |
| 803C9EE8 | `init_output_latches` |  |
| 803C9F44 | `jvs_mcu_reset_line` | 1F400000 bit 8 |
| 803C9F90 | `set_out0_bits5_7` | 1F400000; audio enables according to public hardware notes |
| 803C9FC4 | `set_out0_bits3_4` | 1F400000; coin counters according to public hardware notes |
| 803C9FF8 | `set_out0_bits0_2` | 1F400000; analogue converter lines according to public hardware notes |
| 803CA028 | `jvs_mcu_reset_line_safe` | IRQ-safe |
| 803CA060 | `set_out0_bits5_7_safe` | IRQ-safe |
| 803CA098 | `set_out0_bits3_4_safe` | IRQ-safe |
| 803CA0D0 | `set_out0_bits0_2_safe` | IRQ-safe |
| 803CA108 | `set_flash_bank_low` | 1F500000 bits 0-3 |
| 803CA150 | `set_flash_bank_low_safe` | IRQ-safe |
| 803CA188 | `set_flash_bank_hi` | 1F500000 bits 4-5: 0 onboard, 1/2 PCMCIA |
| 803CA1D4 | `select_flash_device` | (IRQ-safe) |
| 803CA20C | `set_bank_reg_bit6` | 1F500000 bit 6 |
| 803CA240 | `set_bank_reg_bit6_safe` | IRQ-safe |
| 803CA278 | `read_inputs` | JAMMA, DIP switches, service etc. |
| 803CA34C | `kick_watchdog` | 1F5C0000 |
| 803CA35C | `get_input_40000E_bit10` |  |
| 803CA374 | `get_pcmcia_present` | 1F400006 bits 10-11, active low |
| 803CA390 | `flash_reset` | Command F0 |
| 803CA3D8 | `flash_read_manufacturer` | Command 90, offset 0 |
| 803CA43C | `flash_read_device` | Command 90, offset 2 |
| 803CA4A0 | `flash_read_id` | [unused] command 90 |
| 803CA4F4 | `flash_wait_toggle` | [unused] DQ7/DQ5 polling |
| 803CA618 | `flash_wait_high_chip` |  |
| 803CA694 | `flash_wait_low_chip` |  |
| 803CA710 | `flash_poll_async` | -2 = busy |
| 803CA8B0 | `flash_erase_sector` | [unused] command 80/30 |
| 803CA958 | `flash_erase_sector_start` |  |
| 803CAA00 | `flash_erase_sector_high_chip` |  |
| 803CAAA8 | `flash_erase_sector_high_chip_start` |  |
| 803CAB60 | `flash_erase_sector_low_chip` |  |
| 803CAC08 | `flash_erase_sector_low_chip_start` |  |
| 803CACC0 | `flash_erase_chip` |  |
| 803CAD58 | `flash_erase_chip_start` | [unused] command 80/10 |
| 803CAE00 | `flash_program_word` | Command A0, one chip at a time |
| 803CAF38 | `bswap32` |  |
| 803CAF80 | `atapi_sense_to_error` |  |
| 803CB010 | `ata_wait_status` |  |
| 803CB104 | `atapi_wait_packet_ready` |  |
| 803CB204 | `ata_wait_hblanks` |  |
| 803CB258 | `ata_pio_write` |  |
| 803CB284 | `ata_pio_read` |  |
| 803CB2DC | `ata_irq_handler` | IRQ10; moves data via DMA5 or PIO |
| 803CB4B8 | `ata_wait_irq` |  |
| 803CB5BC | `cd_wait_read_done` |  |
| 803CB69C | `ata_hard_reset` | 1F560000 |
| 803CB6D8 | `ata_reset_and_check_signature` | Master, 14h/EBh = ATAPI |
| 803CB7A8 | `atapi_set_byte_count` |  |
| 803CB7C4 | `atapi_identify` | Command A1 |
| 803CB948 | `ata_set_features` | [unused] command EF |
| 803CBA34 | `atapi_test_unit_ready` | 00 |
| 803CBB14 | `atapi_request_sense` | 03 |
| 803CBC90 | `atapi_send_packet` |  |
| 803CBD30 | `atapi_packet_in` | Packet with PIO data-in |
| 803CBE94 | `atapi_read_sectors_blocking` | [unused] |
| 803CBF90 | `atapi_read_toc` | 43 |
| 803CC054 | `atapi_mode_sense` | 5A, audio page 0E |
| 803CC0BC | `atapi_mode_select` | [unused] 55 |
| 803CC228 | `atapi_read_capacity` | 25 |
| 803CC2B0 | `cd_read_start` | READ(12) A8, async |
| 803CC35C | `cd_read_poll` | -10 = busy |
| 803CC3E0 | `cd_play_tracks` | [unused] 45 |
| 803CC4EC | `cd_pause_resume` | [unused] 4B |
| 803CC578 | `cd_read_subchannel` | [unused] 42 |
| 803CC60C | `cd_set_volume` | [unused] |
| 803CC64C | `cd_set_channel_routing` | [unused] |
| 803CC6B8 | `cd_get_track_range` |  |
| 803CC6D8 | `cd_wait_ready` | Up to 1500 frames |
| 803CC778 | `cd_reset` |  |
| 803CC7B8 | `cd_init` | Identify, ready, TOC, mode, capacity |
| 803CC998 | `iso_mount` | Sector 16 "CD001", path table, root dir |
| 803CCDB8 | `iso_find_file` |  |
| 803CD354 | `memset` |  |
| 803CD384 | `strchr` |  |
| 803CD3C4 | `strcmp` |  |
| 803CD434 | `strcpy` |  |
| 803CD484 | `strncpy` |  |
| 803CD4F4 | `jvs_wait_hblanks` |  |
| 803CD548 | `jvs_delay_loop` |  |
| 803CD570 | `jvs_mcu_self_test` | Reset, expect status C in 1F400004 bits 4-7 |
| 803CD644 | `get_input_400006_bit3` |  |
| 803CD65C | `jvs_send_packet` | [unused] E0 sync + checksum |
| 803CD7E4 | `jvs_read_word` |  |
| 803CD84C | `jvs_receive_packet` | [unused] |
| 803CD994 | `set_dma5_callback` | [unused] DMACallback(5) |
| 803CD9B8 | `set_ata_irq_callback` | IRQ10 |
| 803CD9DC | `set_bus_timing_register` | 1F801000/1008/100C/1020 |
| 803CDA80 | `get_bus_timing_register` |  |
| 803CDB24 | `dma5_start_read_mode0` |  |
| 803CDB4C | `dma5_start_write_mode0` |  |
| 803CDB80 | `dma5_start_read_mode2` |  |
| 803CDBAC | `dma5_start_write_mode2` |  |
| 803CDBDC | `dma5_start_custom` |  |
| 803CDC60 | `dma5_start_read_forced` |  |
| 803CDCAC | `dma5_start_write_forced` |  |
| 803CDCF8 | `dma5_start_read_chopped` |  |
| 803CDD58 | `dma5_start_write_chopped` |  |
| 803CDDB8 | `dma5_start` |  |
| 803CDE18 | `dma5_start_write_chopped_forced` |  |
| 803CDE88 | `trailing_data` | Data, not code |

## A0 table (RAM 00000200, ROM 4660)

`null_stub` = BFC05624, returns 0.

| No. | Address | Name |
|---|---|---|
| 00 | null_stub | FileOpen (filled in later from B0) |
| 01 | null_stub | FileSeek (filled in later from B0) |
| 02 | null_stub | FileRead (filled in later from B0) |
| 03 | null_stub | FileWrite (filled in later from B0) |
| 04 | null_stub | FileClose (filled in later from B0) |
| 05 | null_stub | FileIoctl (filled in later from B0) |
| 06 | null_stub | exit (filled in later from B0) |
| 07 | null_stub | FileGetDeviceFlag (filled in later from B0) |
| 08 | null_stub | FileGetc (filled in later from B0) |
| 09 | null_stub | FilePutc (filled in later from B0) |
| 0A | BFC025B0 | todigit |
| 0B | BFC02880 | atof |
| 0C | BFC028A0 | strtoul |
| 0D | BFC02A28 | strtol |
| 0E | BFC02C08 | abs |
| 0F | BFC02C24 | labs |
| 10 | BFC02C40 | atoi |
| 11 | BFC02DE0 | atol |
| 12 | BFC02E00 | atob |
| 13 | BFC02530 | setjmp |
| 14 | BFC0256C | longjmp |
| 15 | BFC03480 | strcat |
| 16 | BFC034F0 | strncat |
| 17 | BFC03578 | strcmp |
| 18 | BFC03600 | strncmp |
| 19 | BFC036B8 | strcpy |
| 1A | BFC03708 | strncpy |
| 1B | BFC03784 | strlen |
| 1C | BFC037C0 | index |
| 1D | BFC03804 | rindex |
| 1E | BFC0386C | strchr |
| 1F | BFC038B0 | strrchr |
| 20 | BFC03918 | strpbrk |
| 21 | BFC03984 | strspn |
| 22 | BFC039EC | strcspn |
| 23 | BFC03A54 | strtok |
| 24 | BFC03B84 | strstr |
| 25 | BFC03190 | toupper |
| 26 | BFC031CC | tolower |
| 27 | BFC01D80 | bcopy |
| 28 | BFC01DBC | bzero |
| 29 | BFC01DF8 | bcmp |
| 2A | BFC02E40 | memcpy |
| 2B | BFC02E7C | memset |
| 2C | BFC02EB8 | memmove |
| 2D | BFC02F40 | memcmp |
| 2E | BFC02FB0 | memchr |
| 2F | BFC024F0 | rand |
| 30 | BFC02520 | srand |
| 31 | BFC03388 | qsort |
| 32 | BFC02614 | strtod |
| 33 | BFC0214C | malloc |
| 34 | BFC023E0 | free |
| 35 | BFC03010 | lsearch |
| 36 | BFC0309C | bsearch |
| 37 | BFC02490 | calloc |
| 38 | BFC023F4 | realloc |
| 39 | BFC02114 | InitHeap |
| 3A | BFC09BF0 | _exit |
| 3B | null_stub | getchar (filled in later from B0) |
| 3C | null_stub | putchar (filled in later from B0) |
| 3D | null_stub | gets (filled in later from B0) |
| 3E | null_stub | puts (filled in later from B0) |
| 3F | BFC01BD0 | printf |
| 40 | BFC09C00 | SystemErrorUnresolvedException |
| 41 | BFC03D10 | LoadTest |
| 42 | BFC03D78 | Load |
| 43 | BFC04050 | Exec |
| 44 | BFC01C10 | FlushCache |
| 45 | BFC04600 | init_a0_b0_c0_vectors |
| 46 | BFC040E0 | GPU_dw |
| 47 | BFC04200 | gpu_send_dma |
| 48 | BFC042EC | SendGP1Command |
| 49 | BFC0430C | GPU_cw |
| 4A | BFC04340 | GPU_cwp |
| 4B | BFC0439C | send_gpu_linked_list |
| 4C | BFC0444C | gpu_abort_dma |
| 4D | BFC04480 | GetGPUStatus |
| 4E | BFC04498 | gpu_sync |
| 4F | BFC09C10 | SystemError |
| 50 | BFC09C20 | SystemError |
| 51 | BFC03E04 | LoadAndExecute |
| 52 | BFC09C30 | SystemError |
| 53 | BFC09C40 | SystemError |
| 54 | null_stub | CdInit - stubbed out |
| 55 | BFC06864 | _bu_init |
| 56 | null_stub | CdRemove - stubbed out |
| 5B | BFC09DC0 | dev_tty_init |
| 5C | BFC09DD0 | dev_tty_open |
| 5D | BFC09DE0 | dev_tty_in_out |
| 5E | BFC09DF0 | dev_tty_ioctl |
| 5F | null_stub | dev_cd_open - stubbed out |
| 60 | null_stub | dev_cd_read - stubbed out |
| 61 | null_stub | dev_cd_close - stubbed out |
| 62 | null_stub | dev_cd_firstfile - stubbed out |
| 63 | null_stub | dev_cd_nextfile - stubbed out |
| 64 | null_stub | dev_cd_chdir - stubbed out |
| 65 | BFC068BC | dev_card_open |
| 66 | BFC06C8C | dev_card_read |
| 67 | BFC06FD0 | dev_card_write |
| 68 | BFC06C2C | dev_card_close |
| 69 | BFC07534 | dev_card_firstfile |
| 6A | BFC07404 | dev_card_nextfile |
| 6B | BFC0780C | dev_card_erase |
| 6C | BFC07C58 | dev_card_undelete |
| 6D | BFC08020 | dev_card_format |
| 6E | BFC07AB0 | dev_card_rename |
| 6F | BFC08014 | card_clear_error |
| 70 | BFC06864 | _bu_init |
| 71 | null_stub | CdInit - stubbed out |
| 72 | null_stub | CdRemove - stubbed out |
| 78 | null_stub | CdAsyncSeekL - stubbed out |
| 7C | null_stub | CdAsyncGetStatus - stubbed out |
| 7E | null_stub | CdAsyncReadSector - stubbed out |
| 81 | null_stub | CdAsyncSetMode - stubbed out |
| 90 | null_stub | CdromIoIrqFunc1 - stubbed out |
| 91 | null_stub | CdromDmaIrqFunc1 - stubbed out |
| 92 | null_stub | CdromIoIrqFunc2 - stubbed out |
| 93 | null_stub | CdromDmaIrqFunc2 - stubbed out |
| 94 | null_stub | CdromGetInt5errCode - stubbed out |
| 95 | null_stub | CdInitSubFunc - stubbed out |
| 96 | null_stub | AddCDROMDevice - stubbed out |
| 97 | BFC0923C | AddMemCardDevice |
| 98 | BFC09C50 | AddDuartTtyDevice |
| 99 | BFC05640 | AddDummyTtyDevice |
| 9A | BFC09C60 | SystemError |
| 9B | BFC09C70 | SystemError |
| 9C | BFC04F7C | SetConf |
| 9D | BFC04F54 | GetConf |
| 9E | null_stub | SetCdromIrqAutoAbort - stubbed out |
| 9F | BFC04E50 | SetMemSize |
| A0 | BFC053B0 | WarmBoot |
| A1 | BFC09948 | SystemErrorBootOrDiskFailure |
| A2 | null_stub | EnqueueCdIntr - stubbed out |
| A3 | null_stub | DequeueCdIntr - stubbed out |
| A4 | null_stub | CdGetLbn - stubbed out |
| A5 | null_stub | CdReadSector - stubbed out |
| A6 | null_stub | CdGetStatus - stubbed out |
| A7 | BFC09260 | bu_callback_okay |
| A8 | BFC09288 | bu_callback_err_write |
| A9 | BFC092B0 | bu_callback_err_busy |
| AA | BFC092D8 | bu_callback_err_eject |
| AB | BFC0902C | _card_info |
| AC | BFC09090 | _card_async_load_directory |
| AD | BFC0912C | set_card_auto_format |
| AE | BFC09300 | bu_callback_err_prev_write |
| AF | BFC08F98 | card_write_test |
| B2 | BFC04F2C | ioabort_raw |
| B4 | BFC09B00 | GetSystemInfo |

## B0 table (RAM 00000874)

| No. | Address | Name |
|---|---|---|
| 00 | 00001174 | alloc_kernel_memory |
| 01 | 00001408 | free_kernel_memory |
| 02 | 000015F8 | init_timer |
| 03 | 000016A0 | get_timer |
| 04 | 000016D8 | enable_timer_irq |
| 05 | 0000171C | disable_timer_irq |
| 06 | 00001750 | restart_timer |
| 07 | 00001B44 | DeliverEvent |
| 08 | 00001D8C | OpenEvent |
| 09 | 00001E1C | CloseEvent |
| 0A | 00001E44 | WaitEvent |
| 0B | 00001EC8 | TestEvent |
| 0C | 00001F10 | EnableEvent |
| 0D | 00001F4C | DisableEvent |
| 0E | 00002018 | OpenThread |
| 0F | 000020A8 | CloseThread |
| 10 | 000020D4 | ChangeThread |
| 11 | 00000000 | jump_to_0 |
| 12 | 00004AC8 | InitPad |
| 13 | 00004B90 | StartPad |
| 14 | 00004C10 | StopPad |
| 15 | 0000609C | PadInitAndStart_old |
| 16 | 000061C4 | PadGetButtons_old |
| 17 | 00000F40 | ReturnFromException |
| 18 | 00000F2C | SetDefaultExitFromException |
| 19 | 00000F20 | SetCustomExitFromException |
| 1A | 00006BA0 | SystemError |
| 1B | 00006BB0 | SystemError |
| 1C | 00006BC0 | SystemError |
| 1D | 00006BD0 | SystemError |
| 1E | 00006BE0 | SystemError |
| 1F | 00006BF0 | SystemError |
| 20 | 00001C5C | UnDeliverEvent |
| 21 | 00006C00 | SystemError |
| 22 | 00006C10 | SystemError |
| 23 | 00006C20 | SystemError |
| 24 | 00000000 | jump_to_0 |
| 25 | 00000000 | jump_to_0 |
| 26 | 00000000 | jump_to_0 |
| 27 | 00000000 | jump_to_0 |
| 28 | 00000000 | jump_to_0 |
| 29 | 00000000 | jump_to_0 |
| 2A | 00006C30 | SystemError |
| 2B | 00006C40 | SystemError |
| 2C | 00000000 | jump_to_0 |
| 2D | 00000000 | jump_to_0 |
| 2E | 00000000 | jump_to_0 |
| 2F | 00000000 | jump_to_0 |
| 30 | 00000000 | jump_to_0 |
| 31 | 00000000 | jump_to_0 |
| 32 | 00002958 | FileOpen |
| 33 | 00002A64 | FileSeek |
| 34 | 00002B28 | FileRead |
| 35 | 00002C94 | FileWrite |
| 36 | 00002E00 | FileClose |
| 37 | 00002EFC | FileIoctl |
| 38 | 00003000 | exit |
| 39 | 0000346C | FileGetDeviceFlag |
| 3A | 00004024 | FileGetc |
| 3B | 00004134 | FilePutc |
| 3C | 00003FF0 | getchar |
| 3D | 0000406C | putchar |
| 3E | 00004164 | gets |
| 3F | 00004304 | puts |
| 40 | 000035AC | cd |
| 41 | 000038D8 | format |
| 42 | 000039A4 | firstfile |
| 43 | 00003A70 | nextfile |
| 44 | 00003AAC | rename |
| 45 | 00003744 | erase |
| 46 | 00003810 | undelete |
| 47 | 00003C2C | AddDevice |
| 48 | 00003CE0 | RemoveDevice |
| 49 | 00003DAC | PrintInstalledDevices |
| 4A | 00005DA8 | InitCard |
| 4B | 00004C70 | StartCard |
| 4C | 00004CF4 | StopCard |
| 4D | 00005FB8 | _card_info_subfunc |
| 4E | 00005F04 | write_card_sector |
| 4F | 00005E50 | read_card_sector |
| 50 | 00004D3C | allow_new_card |
| 51 | 000065E0 | Krom2RawAdd |
| 52 | 00006A50 | SystemError |
| 53 | 00006670 | Krom2Offset |
| 54 | 00002EEC | GetLastError |
| 55 | 00002E98 | GetLastFileError |
| 56 | 0000065C | GetC0Table |
| 57 | 00000668 | GetB0Table |
| 58 | 00005E30 | get_bu_callback_port |
| 59 | 00003678 | testdevice |
| 5A | 00006A60 | SystemError |
| 5B | 000043D0 | ChangeClearPad |
| 5C | 0000605C | get_card_status |
| 5D | 00006070 | wait_card_status |

## C0 table (RAM 00000674)

| No. | Address | Name |
|---|---|---|
| 00 | 00001508 | EnqueueTimerAndVblankIrqs |
| 01 | 00001B20 | EnqueueSyscallHandler |
| 02 | 00001420 | SysEnqIntRP |
| 03 | 00001444 | SysDeqIntRP |
| 04 | 00001D00 | get_free_EvCB_slot |
| 05 | 00001F88 | get_free_TCB_slot |
| 06 | 00000C80 | ExceptionHandler |
| 07 | 00000EB0 | InstallExceptionHandlers |
| 08 | 0000113C | SysInitMemory |
| 09 | 00000500 | SysInitKernelVariables |
| 0A | 000015D8 | ChangeClearRCnt |
| 0B | 00006B90 | SystemError |
| 0C | 00002724 | InitDefInt |
| 0D | 0000278C | SetIrqAutoAck |
| 0E | 000035A4 | dev_sio_init |
| 0F | 000035A4 | dev_sio_open |
| 10 | 000035A4 | dev_sio_in_out |
| 11 | 000035A4 | dev_sio_ioctl |
| 12 | 000027C0 | InstallDevices |
| 13 | 00002908 | FlushStdInOutPut |
| 14 | 000035A4 | return0 |
| 15 | 00003F04 | tty_cdevinput |
| 16 | 00003E80 | tty_cdevscan |
| 17 | 000034B4 | tty_circgetc |
| 18 | 0000352C | tty_circputc |
| 19 | 00002FC8 | ioabort |
| 1A | 00003E5C | set_card_find_mode |
| 1B | 00002870 | KernelRedirect |
| 1C | 00000540 | AdjustA0Table |
| 1D | 00003E68 | get_card_find_mode |
