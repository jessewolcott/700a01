ENTRY(hook_init)
SECTIONS {
  . = 0x803F0000;
  .text : { *(.text*) *(.rodata*) *(.data*) *(.sdata*) . = ALIGN(4); }
  .bss (NOLOAD) : { *(.bss*) *(.sbss*) *(COMMON) }
  _end = .;
  ASSERT(_end < 0x803F9000, "too big: would reach the BIOS stack")
  /DISCARD/ : { *(.reginfo) *(.MIPS.*) *(.pdr) *(.comment) *(.gnu.attributes) }
}
