/* ================================================================================
   RISC-V Linker Script for RV32I CPU
   ================================================================================
   This linker script defines the memory layout for the RV32I CPU.
   - Code starts at address 0x00000000
   - Data starts at address 0x00001000
   ================================================================================ */

OUTPUT_ARCH("riscv")
ENTRY(_start)

MEMORY
{
    /* Instruction memory: 4KB starting at 0x0 */
    imem (rx)  : ORIGIN = 0x00000000, LENGTH = 0x1000

    /* Data memory: 4KB starting at 0x1000 */
    dmem (rw)  : ORIGIN = 0x00001000, LENGTH = 0x1000
}

SECTIONS
{
    /* Code section */
    .text : {
        *(.text._start)
        *(.text.*)
        *(.text)
        . = ALIGN(4);
    } > imem

    /* Read-only data */
    .rodata : {
        *(.rodata.*)
        *(.rodata)
        . = ALIGN(4);
    } > imem

    /* Data section */
    .data : {
        *(.data.*)
        *(.data)
        *(.sdata.*)
        *(.sdata)
        . = ALIGN(4);
    } > dmem

    /* BSS section */
    .bss : {
        *(.bss.*)
        *(.bss)
        *(.sbss.*)
        *(.sbss)
        *(COMMON)
        . = ALIGN(4);
    } > dmem

    /* Discard sections */
    /DISCARD/ : {
        *(.note.*)
        *(.comment)
        *(.eh_frame)
    }
}
