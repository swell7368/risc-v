#!/usr/bin/env python3
"""
Fixed RV32I Test Program Generator with correct instruction encoding
"""

import os
import sys

class RV32IAssembler:
    """RV32I assembler with corrected instruction encoding"""
    
    def __init__(self):
        self.instructions = []
        self.pc = 0
    
    @staticmethod
    def to_signed(value, bits):
        """Convert to signed representation"""
        if value < 0:
            return (1 << bits) + value
        return value
    
    # R-Type: opcode[6:0] | rd[11:7] | funct3[14:12] | rs1[19:15] | rs2[24:20] | funct7[31:25]
    def r_type(self, opcode, rd, funct3, rs1, rs2, funct7):
        inst = (opcode & 0x7F) | ((rd & 0x1F) << 7) | ((funct3 & 0x7) << 12) | \
               ((rs1 & 0x1F) << 15) | ((rs2 & 0x1F) << 20) | ((funct7 & 0x7F) << 25)
        return f"{inst:08x}"
    
    # I-Type: opcode[6:0] | rd[11:7] | funct3[14:12] | rs1[19:15] | imm[31:20]
    def i_type(self, opcode, rd, funct3, rs1, imm):
        imm = self.to_signed(imm, 12) & 0xFFF
        inst = (opcode & 0x7F) | ((rd & 0x1F) << 7) | ((funct3 & 0x7) << 12) | \
               ((rs1 & 0x1F) << 15) | (imm << 20)
        return f"{inst:08x}"
    
    # S-Type: opcode[6:0] | imm[4:0][11:7] | funct3[14:12] | rs1[19:15] | rs2[24:20] | imm[11:5][31:25]
    def s_type(self, opcode, funct3, rs1, rs2, imm):
        imm = self.to_signed(imm, 12) & 0xFFF
        imm_4_0 = imm & 0x1F
        imm_11_5 = (imm >> 5) & 0x7F
        inst = (opcode & 0x7F) | (imm_4_0 << 7) | ((funct3 & 0x7) << 12) | \
               ((rs1 & 0x1F) << 15) | ((rs2 & 0x1F) << 20) | (imm_11_5 << 25)
        return f"{inst:08x}"
    
    # B-Type: opcode[6:0] | imm[11][7] | imm[4:1][11:8] | funct3[14:12] | rs1[19:15] | rs2[24:20] | imm[10:5][30:25] | imm[12][31]
    def b_type(self, opcode, funct3, rs1, rs2, imm):
        imm = self.to_signed(imm, 13) & 0x1FFF
        imm_11 = (imm >> 11) & 0x1
        imm_4_1 = (imm >> 1) & 0xF
        imm_10_5 = (imm >> 5) & 0x3F
        imm_12 = (imm >> 12) & 0x1
        
        inst = (opcode & 0x7F) | (imm_11 << 7) | (imm_4_1 << 8) | ((funct3 & 0x7) << 12) | \
               ((rs1 & 0x1F) << 15) | ((rs2 & 0x1F) << 20) | (imm_10_5 << 25) | (imm_12 << 31)
        return f"{inst:08x}"
    
    # U-Type: opcode[6:0] | rd[11:7] | imm[31:12]
    def u_type(self, opcode, rd, imm):
        imm = imm & 0xFFFFF
        inst = (opcode & 0x7F) | ((rd & 0x1F) << 7) | (imm << 12)
        return f"{inst:08x}"
    
    # J-Type: opcode[6:0] | rd[11:7] | imm[19:12][19:12] | imm[11][20] | imm[10:1][30:21] | imm[20][31]
    def j_type(self, opcode, rd, imm):
        imm = self.to_signed(imm, 21) & 0x1FFFFF
        imm_19_12 = (imm >> 12) & 0xFF
        imm_11 = (imm >> 11) & 0x1
        imm_10_1 = (imm >> 1) & 0x3FF
        imm_20 = (imm >> 20) & 0x1
        
        inst = (opcode & 0x7F) | ((rd & 0x1F) << 7) | (imm_19_12 << 12) | \
               (imm_11 << 20) | (imm_10_1 << 21) | (imm_20 << 31)
        return f"{inst:08x}"
    
    # R-Type Instructions
    def add(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x0, rs1, rs2, 0x00)
    
    def sub(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x0, rs1, rs2, 0x20)
    
    def sll(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x1, rs1, rs2, 0x00)
    
    def slt(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x2, rs1, rs2, 0x00)
    
    def sltu(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x3, rs1, rs2, 0x00)
    
    def xor(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x4, rs1, rs2, 0x00)
    
    def srl(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x5, rs1, rs2, 0x00)
    
    def sra(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x5, rs1, rs2, 0x20)
    
    def or_(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x6, rs1, rs2, 0x00)
    
    def and_(self, rd, rs1, rs2):
        return self.r_type(0x33, rd, 0x7, rs1, rs2, 0x00)
    
    # I-Type ALU Instructions
    def addi(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x0, rs1, imm)
    
    def slti(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x2, rs1, imm)
    
    def sltiu(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x3, rs1, imm)
    
    def xori(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x4, rs1, imm)
    
    def ori(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x6, rs1, imm)
    
    def andi(self, rd, rs1, imm):
        return self.i_type(0x13, rd, 0x7, rs1, imm)
    
    def slli(self, rd, rs1, shamt):
        return self.i_type(0x13, rd, 0x1, rs1, shamt & 0x1F)
    
    def srli(self, rd, rs1, shamt):
        return self.i_type(0x13, rd, 0x5, rs1, shamt & 0x1F)
    
    def srai(self, rd, rs1, shamt):
        return self.i_type(0x13, rd, 0x5, rs1, (shamt & 0x1F) | 0x400)
    
    # Load Instructions
    def lb(self, rd, rs1, imm):
        return self.i_type(0x03, rd, 0x0, rs1, imm)
    
    def lh(self, rd, rs1, imm):
        return self.i_type(0x03, rd, 0x1, rs1, imm)
    
    def lw(self, rd, rs1, imm):
        return self.i_type(0x03, rd, 0x2, rs1, imm)
    
    def lbu(self, rd, rs1, imm):
        return self.i_type(0x03, rd, 0x4, rs1, imm)
    
    def lhu(self, rd, rs1, imm):
        return self.i_type(0x03, rd, 0x5, rs1, imm)
    
    # Store Instructions
    def sb(self, rs2, rs1, imm):
        return self.s_type(0x23, 0x0, rs1, rs2, imm)
    
    def sh(self, rs2, rs1, imm):
        return self.s_type(0x23, 0x1, rs1, rs2, imm)
    
    def sw(self, rs2, rs1, imm):
        return self.s_type(0x23, 0x2, rs1, rs2, imm)
    
    # Branch Instructions
    def beq(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x0, rs1, rs2, imm)
    
    def bne(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x1, rs1, rs2, imm)
    
    def blt(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x4, rs1, rs2, imm)
    
    def bge(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x5, rs1, rs2, imm)
    
    def bltu(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x6, rs1, rs2, imm)
    
    def bgeu(self, rs1, rs2, imm):
        return self.b_type(0x63, 0x7, rs1, rs2, imm)
    
    # Jump Instructions
    def jal(self, rd, imm):
        return self.j_type(0x6F, rd, imm)
    
    def jalr(self, rd, rs1, imm):
        return self.i_type(0x67, rd, 0x0, rs1, imm)
    
    # Upper Immediate Instructions
    def lui(self, rd, imm):
        return self.u_type(0x37, rd, imm)
    
    def auipc(self, rd, imm):
        return self.u_type(0x17, rd, imm)
    
    # Pseudo-instructions
    def nop(self):
        return self.addi(0, 0, 0)


def generate_test_programs():
    """Generate test programs with correct encoding"""
    
    asm = RV32IAssembler()
    os.makedirs("test_programs", exist_ok=True)
    
    # Test 1: R-Type Instructions
    print("Generating test_01_rtype.hex...")
    with open("test_programs/test_01_rtype.hex", "w") as f:
        f.write(f"// Test 1: R-Type Instructions\n")
        f.write(f"{asm.addi(1, 0, 5)}  // addi x1, x0, 5\n")
        f.write(f"{asm.addi(2, 0, 10)}  // addi x2, x0, 10\n")
        f.write(f"{asm.add(3, 1, 2)}  // add x3, x1, x2 (= 15)\n")
        f.write(f"{asm.sub(4, 1, 2)}  // sub x4, x1, x2 (= -5)\n")
        f.write(f"{asm.and_(5, 1, 2)}  // and x5, x1, x2 (= 0)\n")
        f.write(f"{asm.or_(6, 1, 2)}  // or x6, x1, x2 (= 15)\n")
        f.write(f"{asm.xor(7, 1, 2)}  // xor x7, x1, x2 (= 15)\n")
        f.write(f"{asm.slt(8, 1, 2)}  // slt x8, x1, x2 (= 1)\n")
        f.write(f"{asm.sltu(9, 1, 2)}  // sltu x9, x1, x2 (= 1)\n")
        f.write(f"{asm.addi(10, 0, 2)}  // addi x10, x0, 2\n")
        f.write(f"{asm.sll(11, 1, 10)}  // sll x11, x1, x10 (= 20)\n")
        f.write(f"{asm.srl(12, 2, 10)}  // srl x12, x2, x10 (= 2)\n")
        f.write(f"{asm.addi(13, 0, -8)}  // addi x13, x0, -8\n")
        f.write(f"{asm.addi(14, 0, 1)}  // addi x14, x0, 1\n")
        f.write(f"{asm.sra(15, 13, 14)}  // sra x15, x13, x14 (= -4)\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    # Test 2: I-Type Immediate Instructions
    print("Generating test_02_imm.hex...")
    with open("test_programs/test_02_imm.hex", "w") as f:
        f.write(f"// Test 2: I-Type Immediate Instructions\n")
        f.write(f"{asm.addi(1, 0, 100)}  // addi x1, x0, 100\n")
        f.write(f"{asm.addi(2, 1, -50)}  // addi x2, x1, -50 (= 50)\n")
        f.write(f"{asm.andi(3, 1, 0x0F)}  // andi x3, x1, 0x0F (= 4)\n")
        f.write(f"{asm.ori(4, 1, 0x0F)}  // ori x4, x1, 0x0F (= 111)\n")
        f.write(f"{asm.xori(5, 1, 0xFF)}  // xori x5, x1, 0xFF (= 155)\n")
        f.write(f"{asm.slti(6, 1, 200)}  // slti x6, x1, 200 (= 1)\n")
        f.write(f"{asm.slti(7, 1, 50)}  // slti x7, x1, 50 (= 0)\n")
        f.write(f"{asm.sltiu(8, 1, 200)}  // sltiu x8, x1, 200 (= 1)\n")
        f.write(f"{asm.slli(9, 1, 2)}  // slli x9, x1, 2 (= 400)\n")
        f.write(f"{asm.srli(10, 1, 2)}  // srli x10, x1, 2 (= 25)\n")
        f.write(f"{asm.addi(11, 0, -16)}  // addi x11, x0, -16\n")
        f.write(f"{asm.srai(12, 11, 2)}  // srai x12, x11, 2 (= -4)\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    # Test 3: Load/Store Instructions
    print("Generating test_03_load_store.hex...")
    with open("test_programs/test_03_load_store.hex", "w") as f:
        f.write(f"// Test 3: Load/Store Instructions\n")
        f.write(f"// Initialize test data\n")
        f.write(f"{asm.addi(1, 0, 0x100)}  // addi x1, x0, 0x100 (base addr)\n")
        f.write(f"{asm.addi(2, 0, 0x12)}  // addi x2, x0, 0x12\n")
        f.write(f"{asm.addi(3, 0, 0x34)}  // addi x3, x0, 0x34\n")
        f.write(f"{asm.addi(4, 0, 0x56)}  // addi x4, x0, 0x56\n")
        f.write(f"{asm.addi(5, 0, 0x78)}  // addi x5, x0, 0x78\n")
        f.write(f"// Store bytes\n")
        f.write(f"{asm.sb(2, 1, 0)}  // sb x2, 0(x1) - store 0x12\n")
        f.write(f"{asm.sb(3, 1, 1)}  // sb x3, 1(x1) - store 0x34\n")
        f.write(f"{asm.sb(4, 1, 2)}  // sb x4, 2(x1) - store 0x56\n")
        f.write(f"{asm.sb(5, 1, 3)}  // sb x5, 3(x1) - store 0x78\n")
        f.write(f"// Load word\n")
        f.write(f"{asm.lw(6, 1, 0)}  // lw x6, 0(x1) - load 0x78563412\n")
        f.write(f"// Store halfwords\n")
        f.write(f"{asm.addi(7, 0, 0xAB)}  // addi x7, x0, 0xAB\n")
        f.write(f"{asm.addi(8, 0, 0xCD)}  // addi x8, x0, 0xCD\n")
        f.write(f"{asm.sh(7, 1, 4)}  // sh x7, 4(x1) - store 0x00AB\n")
        f.write(f"{asm.sh(8, 1, 6)}  // sh x8, 6(x1) - store 0x00CD\n")
        f.write(f"// Load halfwords\n")
        f.write(f"{asm.lh(9, 1, 0)}  // lh x9, 0(x1) - load sign-ext 0x3412\n")
        f.write(f"{asm.lhu(10, 1, 2)}  // lhu x10, 2(x1) - load zero-ext 0x7856\n")
        f.write(f"// Store word\n")
        f.write(f"{asm.lui(11, 0xDEADB)}  // lui x11, 0xDEADB\n")
        f.write(f"{asm.addi(11, 11, 0xEEF)}  // addi x11, x11, 0xEEF (=0xDEADBEEF)\n")
        f.write(f"{asm.sw(11, 1, 8)}  // sw x11, 8(x1)\n")
        f.write(f"{asm.lw(12, 1, 8)}  // lw x12, 8(x1) - verify\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    # Test 4: Branch Instructions
    print("Generating test_04_branch.hex...")
    with open("test_programs/test_04_branch.hex", "w") as f:
        f.write(f"// Test 4: Branch Instructions\n")
        f.write(f"{asm.addi(1, 0, 10)}  // addi x1, x0, 10\n")
        f.write(f"{asm.addi(2, 0, 10)}  // addi x2, x0, 10\n")
        f.write(f"{asm.addi(3, 0, 20)}  // addi x3, x0, 20\n")
        f.write(f"{asm.addi(10, 0, 0)}  // addi x10, x0, 0 (result reg)\n")
        f.write(f"// Test BEQ (should branch)\n")
        f.write(f"{asm.beq(1, 2, 8)}  // beq x1, x2, +8\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.nop()}  // nop (skipped)\n")
        f.write(f"{asm.addi(10, 10, 10)}  // addi x10, x10, 10 (target)\n")
        f.write(f"// Test BNE (should branch)\n")
        f.write(f"{asm.bne(1, 3, 8)}  // bne x1, x3, +8\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.nop()}  // nop (skipped)\n")
        f.write(f"{asm.addi(10, 10, 100)}  // addi x10, x10, 100 (target)\n")
        f.write(f"// Test BLT (should branch)\n")
        f.write(f"{asm.blt(1, 3, 8)}  // blt x1, x3, +8\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.nop()}  // nop (skipped)\n")
        f.write(f"{asm.addi(10, 10, 1000)}  // addi x10, x10, 1000 (target)\n")
        f.write(f"// Test BGE (should NOT branch)\n")
        f.write(f"{asm.bge(1, 3, 8)}  // bge x1, x3, +8\n")
        f.write(f"{asm.addi(10, 10, 2)}  // addi x10, x10, 2 (executed)\n")
        f.write(f"{asm.nop()}  // nop\n")
        f.write(f"{asm.nop()}  // nop\n")
        f.write(f"// x10 should be 1112 (10 + 100 + 1000 + 2)\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    # Test 5: Jump Instructions
    print("Generating test_05_jump.hex...")
    with open("test_programs/test_05_jump.hex", "w") as f:
        f.write(f"// Test 5: Jump Instructions\n")
        f.write(f"{asm.addi(10, 0, 0)}  // addi x10, x0, 0 (counter)\n")
        f.write(f"// Test JAL\n")
        f.write(f"{asm.jal(1, 12)}  // jal x1, +12 (skip next 2 insts)\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.addi(10, 10, 10)}  // addi x10, x10, 10 (target)\n")
        f.write(f"// Test JALR\n")
        f.write(f"{asm.addi(2, 0, 32)}  // addi x2, x0, 32 (jump addr)\n")
        f.write(f"{asm.jalr(3, 2, 0)}  // jalr x3, x2, 0\n")
        f.write(f"{asm.addi(10, 10, 1)}  // addi x10, x10, 1 (skipped)\n")
        f.write(f"{asm.addi(10, 10, 100)}  // addi x10, x10, 100 (at PC=32)\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    # Test 6: Simple Fibonacci
    print("Generating test_06_fibonacci.hex...")
    with open("test_programs/test_06_fibonacci.hex", "w") as f:
        f.write(f"// Test 6: Fibonacci Sequence (first 10 numbers)\n")
        f.write(f"{asm.addi(1, 0, 0)}  // x1 = 0 (fib[n-2])\n")
        f.write(f"{asm.addi(2, 0, 1)}  // x2 = 1 (fib[n-1])\n")
        f.write(f"{asm.addi(3, 0, 8)}  // x3 = 8 (counter)\n")
        f.write(f"{asm.addi(4, 0, 0x200)}  // x4 = 0x200 (memory base)\n")
        f.write(f"// Store first two values\n")
        f.write(f"{asm.sw(1, 4, 0)}  // sw x1, 0(x4) - store 0\n")
        f.write(f"{asm.sw(2, 4, 4)}  // sw x2, 4(x4) - store 1\n")
        f.write(f"{asm.addi(4, 4, 8)}  // x4 += 8\n")
        f.write(f"// Loop start\n")
        f.write(f"{asm.add(5, 1, 2)}  // x5 = x1 + x2 (next fib)\n")
        f.write(f"{asm.sw(5, 4, 0)}  // sw x5, 0(x4) - store result\n")
        f.write(f"{asm.addi(1, 2, 0)}  // x1 = x2 (shift)\n")
        f.write(f"{asm.addi(2, 5, 0)}  // x2 = x5 (shift)\n")
        f.write(f"{asm.addi(4, 4, 4)}  // x4 += 4\n")
        f.write(f"{asm.addi(3, 3, -1)}  // x3 -= 1\n")
        f.write(f"{asm.bne(3, 0, -24)}  // bne x3, x0, loop\n")
        f.write(f"// Results at 0x200: 0,1,1,2,3,5,8,13,21,34\n")
        f.write(f"{asm.jal(0, 0)}  // jal x0, 0 (infinite loop)\n")
    
    print("\nTest programs generated successfully!")
    print("Files created in 'test_programs/' directory:")
    print("  - test_01_rtype.hex: R-Type arithmetic/logical operations")
    print("  - test_02_imm.hex: I-Type immediate operations")
    print("  - test_03_load_store.hex: Memory load/store operations")
    print("  - test_04_branch.hex: Conditional branch operations")
    print("  - test_05_jump.hex: Jump and link operations")
    print("  - test_06_fibonacci.hex: Fibonacci sequence calculation")
    print("\nExpected results:")
    print("  Test 1: x3=15, x4=-5, x5=0, x6=15, x7=15, x8=1")
    print("  Test 2: x2=50, x3=4, x4=111, x9=400, x12=-4")
    print("  Test 3: x6=0x78563412, x12=0xDEADBEEF")
    print("  Test 4: x10=1112")
    print("  Test 5: x10=110")
    print("  Test 6: Memory[0x200:0x224] = [0,1,1,2,3,5,8,13,21,34]")


def verify_encoding():
    """Verify instruction encoding with known values"""
    asm = RV32IAssembler()
    
    tests = [
        ("addi x1, x0, 5", asm.addi(1, 0, 5), "00500093"),
        ("add x3, x1, x2", asm.add(3, 1, 2), "002081b3"),
        ("sub x4, x1, x2", asm.sub(4, 1, 2), "402082b3"),
        ("beq x1, x2, 8", asm.beq(1, 2, 8), "00208463"),
        ("jal x0, 0", asm.jal(0, 0), "0000006f"),
    ]
    
    print("\nVerifying instruction encoding:")
    all_pass = True
    for name, generated, expected in tests:
        if generated.lower() == expected.lower():
            print(f"  ✓ {name}: {generated}")
        else:
            print(f"  ✗ {name}: got {generated}, expected {expected}")
            all_pass = False
    
    return all_pass


if __name__ == "__main__":
    if verify_encoding():
        generate_test_programs()
    else:
        print("\nError: Encoding verification failed!")
        sys.exit(1)
