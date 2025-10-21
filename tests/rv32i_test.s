# ================================================================================
# RV32I Comprehensive Test Suite
# Tests R-type, I-type, Load/Store, Branch, and Jump instructions
# ================================================================================

.section .text
.globl _start

_start:
    # ============================================================================
    # Test 1: R-Type Instructions (ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU)
    # ============================================================================

    # Setup test values
    li      x1, 100         # x1 = 100
    li      x2, 50          # x2 = 50
    li      x3, -20         # x3 = -20

    # Arithmetic operations
    add     x4, x1, x2      # x4 = 100 + 50 = 150
    sub     x5, x1, x2      # x5 = 100 - 50 = 50

    # Logical operations
    li      x6, 0xFF0       # x6 = 0xFF0
    li      x7, 0x0FF       # x7 = 0x0FF
    and     x8, x6, x7      # x8 = 0x0F0
    or      x9, x6, x7      # x9 = 0xFFF
    xor     x10, x6, x7     # x10 = 0xF0F

    # Shift operations
    li      x11, 16         # x11 = 16
    li      x12, 2          # x12 = 2
    sll     x13, x11, x12   # x13 = 16 << 2 = 64
    srl     x14, x11, x12   # x14 = 16 >> 2 = 4
    li      x15, -16        # x15 = -16
    sra     x16, x15, x12   # x16 = -16 >>> 2 = -4 (arithmetic shift)

    # Comparison operations
    slt     x17, x2, x1     # x17 = 1 (50 < 100)
    slt     x18, x1, x2     # x18 = 0 (100 < 50)
    sltu    x19, x3, x1     # x19 = 0 (unsigned: 0xFFFFFFEC > 100)

    # ============================================================================
    # Test 2: I-Type Instructions (ADDI, ANDI, ORI, XORI, SLLI, SRLI, SRAI, SLTI, SLTIU)
    # ============================================================================

    # Arithmetic immediate
    addi    x20, x0, 42     # x20 = 42
    addi    x21, x20, -10   # x21 = 42 - 10 = 32

    # Logical immediate
    li      x22, 0xF00      # x22 = 0xF00
    andi    x23, x22, 0xFF0 # x23 = 0xF00
    ori     x24, x22, 0x0FF # x24 = 0xFFF
    xori    x25, x22, 0xFFF # x25 = 0x0FF

    # Shift immediate
    li      x26, 32         # x26 = 32
    slli    x27, x26, 3     # x27 = 32 << 3 = 256
    srli    x28, x26, 2     # x28 = 32 >> 2 = 8
    li      x29, -32        # x29 = -32
    srai    x30, x29, 2     # x30 = -32 >>> 2 = -8

    # Comparison immediate
    slti    x31, x20, 50    # x31 = 1 (42 < 50)

    # ============================================================================
    # Test 3: Load/Store Instructions (LW, SW)
    # ============================================================================

    # Store values to memory
    li      x1, 0x1000      # Base address
    li      x2, 0xDEADBEEF  # Test value 1
    li      x3, 0xCAFEBABE  # Test value 2

    sw      x2, 0(x1)       # mem[0x1000] = 0xDEADBEEF
    sw      x3, 4(x1)       # mem[0x1004] = 0xCAFEBABE
    sw      x2, 8(x1)       # mem[0x1008] = 0xDEADBEEF

    # Load values from memory
    lw      x4, 0(x1)       # x4 = mem[0x1000] = 0xDEADBEEF
    lw      x5, 4(x1)       # x5 = mem[0x1004] = 0xCAFEBABE
    lw      x6, 8(x1)       # x6 = mem[0x1008] = 0xDEADBEEF

    # Test offset addressing
    addi    x7, x1, 4       # x7 = 0x1004
    lw      x8, 0(x7)       # x8 = mem[0x1004] = 0xCAFEBABE
    lw      x9, -4(x7)      # x9 = mem[0x1000] = 0xDEADBEEF

    # ============================================================================
    # Test 4: Branch Instructions (BEQ, BNE, BLT, BGE, BLTU, BGEU)
    # ============================================================================

    # Setup test values
    li      x1, 10          # x1 = 10
    li      x2, 10          # x2 = 10
    li      x3, 20          # x3 = 20
    li      x4, -5          # x4 = -5

    # Test BEQ (Branch if Equal)
    li      x10, 0          # x10 = 0 (will be set to 1 if branch not taken)
    beq     x1, x2, beq_taken
    li      x10, 1          # Should be skipped
beq_taken:

    # Test BNE (Branch if Not Equal)
    li      x11, 0          # x11 = 0 (will be set to 1 if branch not taken)
    bne     x1, x3, bne_taken
    li      x11, 1          # Should be skipped
bne_taken:

    # Test BLT (Branch if Less Than - signed)
    li      x12, 0          # x12 = 0
    blt     x4, x1, blt_taken
    li      x12, 1          # Should be skipped
blt_taken:

    # Test BGE (Branch if Greater or Equal - signed)
    li      x13, 0          # x13 = 0
    bge     x1, x4, bge_taken
    li      x13, 1          # Should be skipped
bge_taken:

    # Test BLTU (Branch if Less Than - unsigned)
    li      x14, 0          # x14 = 0
    bltu    x1, x3, bltu_taken
    li      x14, 1          # Should be skipped
bltu_taken:

    # Test BGEU (Branch if Greater or Equal - unsigned)
    li      x15, 0          # x15 = 0
    bgeu    x3, x1, bgeu_taken
    li      x15, 1          # Should be skipped
bgeu_taken:

    # ============================================================================
    # Test 5: Jump Instructions (JAL, JALR)
    # ============================================================================

    # Test JAL (Jump and Link)
    li      x16, 0          # x16 = 0 (will not be set if jump works)
    jal     x17, jal_target # Jump to jal_target, x17 = return address
    li      x16, 1          # Should be skipped
jal_target:

    # Test JALR (Jump and Link Register)
    la      x18, jalr_target # x18 = address of jalr_target
    li      x19, 0          # x19 = 0 (will not be set if jump works)
    jalr    x20, 0(x18)     # Jump to address in x18, x20 = return address
    li      x19, 1          # Should be skipped
jalr_target:

    # ============================================================================
    # Test 6: Upper Immediate Instructions (LUI, AUIPC)
    # ============================================================================

    # Test LUI (Load Upper Immediate)
    lui     x21, 0x12345    # x21 = 0x12345000

    # Test AUIPC (Add Upper Immediate to PC)
    auipc   x22, 0x1000     # x22 = PC + 0x1000000

    # ============================================================================
    # Test 7: Complex Control Flow - Loop Test
    # ============================================================================

    # Calculate sum from 1 to 10
    li      x23, 0          # x23 = sum = 0
    li      x24, 1          # x24 = i = 1
    li      x25, 10         # x25 = limit = 10

loop_start:
    add     x23, x23, x24   # sum += i
    addi    x24, x24, 1     # i++
    ble     x24, x25, loop_start # if i <= 10, continue loop

    # x23 should now be 55 (sum of 1 to 10)

    # ============================================================================
    # Test 8: Fibonacci Sequence
    # ============================================================================

    li      x26, 0          # x26 = fib[n-2] = 0
    li      x27, 1          # x27 = fib[n-1] = 1
    li      x28, 8          # x28 = counter = 8

fib_loop:
    add     x29, x26, x27   # x29 = fib[n] = fib[n-2] + fib[n-1]
    mv      x26, x27        # x26 = fib[n-1]
    mv      x27, x29        # x27 = fib[n]
    addi    x28, x28, -1    # counter--
    bnez    x28, fib_loop   # if counter != 0, continue

    # x27 should now be 34 (9th Fibonacci number)

    # ============================================================================
    # End of tests - Infinite loop
    # ============================================================================

end_loop:
    j       end_loop        # Infinite loop to halt execution

# ================================================================================
# Data section (if needed)
# ================================================================================

.section .data
test_data:
    .word   0xDEADBEEF
    .word   0xCAFEBABE
    .word   0x12345678
    .word   0x9ABCDEF0
