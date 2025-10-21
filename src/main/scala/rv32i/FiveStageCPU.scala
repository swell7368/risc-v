// ================================================================================
// RV32I 5-Stage Pipeline CPU with Stall-based Hazard Handling
// ================================================================================

package rv32i

import chisel3._
import chisel3.util._

// ================================================================================
// Pipeline Register Bundles
// ================================================================================

class IF_ID_Reg extends Bundle {
  val pc = UInt(32.W)
  val inst = UInt(32.W)
}

class ID_EX_Reg extends Bundle {
  val pc = UInt(32.W)
  val inst = UInt(32.W)
  val rs1Data = UInt(32.W)
  val rs2Data = UInt(32.W)
  val immediate = UInt(32.W)
  val rs1Addr = UInt(5.W)
  val rs2Addr = UInt(5.W)
  val rdAddr = UInt(5.W)
  val funct3 = UInt(3.W)

  // Control signals
  val aluSrc = Bool()
  val aluSrc1 = Bool()
  val aluOp = UInt(2.W)
  val funct7_5 = Bool()
  val branch = Bool()
  val jump = UInt(2.W)
  val memRead = Bool()
  val memWrite = Bool()
  val regWrite = Bool()
  val memToReg = UInt(2.W)
}

class EX_MEM_Reg extends Bundle {
  val pc = UInt(32.W)
  val inst = UInt(32.W)
  val aluResult = UInt(32.W)
  val rs2Data = UInt(32.W)
  val rdAddr = UInt(5.W)
  val funct3 = UInt(3.W)
  val branchTarget = UInt(32.W)
  val branchTaken = Bool()

  // Control signals
  val branch = Bool()
  val jump = UInt(2.W)
  val memRead = Bool()
  val memWrite = Bool()
  val regWrite = Bool()
  val memToReg = UInt(2.W)
}

class MEM_WB_Reg extends Bundle {
  val inst = UInt(32.W)
  val aluResult = UInt(32.W)
  val memData = UInt(32.W)
  val rdAddr = UInt(5.W)

  // Control signals
  val regWrite = Bool()
  val memToReg = UInt(2.W)
}

// ================================================================================
// Hazard Detection Unit
// ================================================================================

class HazardDetectionUnit extends Module {
  val io = IO(new Bundle {
    // From ID stage
    val id_rs1 = Input(UInt(5.W))
    val id_rs2 = Input(UInt(5.W))
    val id_branch = Input(Bool())
    val id_jump = Input(UInt(2.W))

    // From EX stage
    val ex_rd = Input(UInt(5.W))
    val ex_memRead = Input(Bool())
    val ex_regWrite = Input(Bool())
    val ex_branch = Input(Bool())
    val ex_jump = Input(UInt(2.W))

    // From MEM stage
    val mem_rd = Input(UInt(5.W))
    val mem_regWrite = Input(Bool())

    // Stall control
    val stall = Output(Bool())
    val flush = Output(Bool())
  })

  // Data hazard detection
  // EX hazard: instruction in EX stage writes to register that ID stage needs
  val exHazard = io.ex_regWrite && (
    (io.ex_rd === io.id_rs1 && io.id_rs1 =/= 0.U) ||
    (io.ex_rd === io.id_rs2 && io.id_rs2 =/= 0.U)
  )

  // MEM hazard: instruction in MEM stage writes to register that ID stage needs
  val memHazard = io.mem_regWrite && (
    (io.mem_rd === io.id_rs1 && io.id_rs1 =/= 0.U) ||
    (io.mem_rd === io.id_rs2 && io.id_rs2 =/= 0.U)
  )

  // Control hazard: branch or jump in ID or EX stage
  val controlHazard = io.id_branch || io.id_jump =/= 0.U ||
                      io.ex_branch || io.ex_jump =/= 0.U

  // Stall if any hazard detected
  io.stall := exHazard || memHazard || controlHazard

  // Flush pipeline when control hazard is resolved
  io.flush := false.B
}

// ================================================================================
// 5-Stage Pipeline CPU
// ================================================================================

class FiveStageCPU extends Module {
  val io = IO(new Bundle {
    val imem = Flipped(new MemoryIO)
    val dmem = Flipped(new MemoryIO)
    val debugPC = Output(UInt(32.W))
    val debugInst = Output(UInt(32.W))
    val debugRegs = Output(Vec(32, UInt(32.W)))
    val halt = Input(Bool())
  })

  // ================================================================================
  // IF Stage - Instruction Fetch
  // ================================================================================

  val pc = RegInit(0.U(32.W))
  val pcPlus4 = pc + 4.U

  // Instruction memory interface
  io.imem.addr := pc
  io.imem.writeEnable := false.B
  io.imem.writeData := 0.U
  io.imem.readEnable := true.B

  // ================================================================================
  // IF/ID Pipeline Register
  // ================================================================================

  val if_id_reg = RegInit(0.U.asTypeOf(new IF_ID_Reg))
  val if_id_valid = RegInit(false.B)

  // ================================================================================
  // ID Stage - Instruction Decode
  // ================================================================================

  val id_inst = if_id_reg.inst
  val id_pc = if_id_reg.pc

  // Instruction fields
  val id_opcode = id_inst(6, 0)
  val id_rd = id_inst(11, 7)
  val id_funct3 = id_inst(14, 12)
  val id_rs1 = id_inst(19, 15)
  val id_rs2 = id_inst(24, 20)
  val id_funct7 = id_inst(31, 25)

  // Control unit
  val control = Module(new Control)
  control.io.opcode := id_opcode

  // Register file
  val regFile = Module(new RegisterFile)
  regFile.io.readAddr1 := id_rs1
  regFile.io.readAddr2 := id_rs2

  // Immediate generator
  val immGen = Module(new ImmediateGenerator)
  immGen.io.inst := id_inst
  immGen.io.immType := control.io.immType

  // ================================================================================
  // ID/EX Pipeline Register
  // ================================================================================

  val id_ex_reg = RegInit(0.U.asTypeOf(new ID_EX_Reg))
  val id_ex_valid = RegInit(false.B)

  // ================================================================================
  // EX Stage - Execute
  // ================================================================================

  // ALU Control
  val aluControl = Module(new ALUControl)
  aluControl.io.aluOp := id_ex_reg.aluOp
  aluControl.io.funct3 := id_ex_reg.funct3
  aluControl.io.funct7_5 := id_ex_reg.funct7_5

  // ALU
  val alu = Module(new ALU)
  alu.io.a := Mux(id_ex_reg.aluSrc1, id_ex_reg.pc, id_ex_reg.rs1Data)
  alu.io.b := Mux(id_ex_reg.aluSrc, id_ex_reg.immediate, id_ex_reg.rs2Data)
  alu.io.aluControl := aluControl.io.aluControl

  // Branch comparator
  val branchComp = Module(new BranchComparator)
  branchComp.io.rs1 := id_ex_reg.rs1Data
  branchComp.io.rs2 := id_ex_reg.rs2Data
  branchComp.io.branchType := id_ex_reg.funct3

  val ex_branchTarget = id_ex_reg.pc + id_ex_reg.immediate
  val ex_jalrTarget = (id_ex_reg.rs1Data + id_ex_reg.immediate) & ~1.U(32.W)
  val ex_branchTaken = (id_ex_reg.branch && branchComp.io.taken) || id_ex_reg.jump =/= 0.U

  val ex_targetAddr = MuxCase(ex_branchTarget, Seq(
    (id_ex_reg.jump === 2.U) -> ex_jalrTarget,  // JALR
    (id_ex_reg.jump === 1.U) -> ex_branchTarget, // JAL
    (id_ex_reg.branch) -> ex_branchTarget        // Branch
  ))

  // ================================================================================
  // EX/MEM Pipeline Register
  // ================================================================================

  val ex_mem_reg = RegInit(0.U.asTypeOf(new EX_MEM_Reg))
  val ex_mem_valid = RegInit(false.B)

  // ================================================================================
  // MEM Stage - Memory Access
  // ================================================================================

  io.dmem.addr := ex_mem_reg.aluResult
  io.dmem.writeData := ex_mem_reg.rs2Data
  io.dmem.writeEnable := ex_mem_reg.memWrite && !io.halt && ex_mem_valid
  io.dmem.readEnable := ex_mem_reg.memRead && ex_mem_valid

  // ================================================================================
  // MEM/WB Pipeline Register
  // ================================================================================

  val mem_wb_reg = RegInit(0.U.asTypeOf(new MEM_WB_Reg))
  val mem_wb_valid = RegInit(false.B)

  // ================================================================================
  // WB Stage - Write Back
  // ================================================================================

  val wb_writeData = MuxCase(mem_wb_reg.aluResult, Seq(
    (mem_wb_reg.memToReg === 1.U) -> mem_wb_reg.memData,
    (mem_wb_reg.memToReg === 2.U) -> mem_wb_reg.aluResult  // PC+4 stored in aluResult
  ))

  regFile.io.writeAddr := mem_wb_reg.rdAddr
  regFile.io.writeData := wb_writeData
  regFile.io.writeEnable := mem_wb_reg.regWrite && !io.halt && mem_wb_valid

  // ================================================================================
  // Hazard Detection
  // ================================================================================

  val hazardUnit = Module(new HazardDetectionUnit)
  hazardUnit.io.id_rs1 := id_rs1
  hazardUnit.io.id_rs2 := id_rs2
  hazardUnit.io.id_branch := control.io.branch
  hazardUnit.io.id_jump := control.io.jump
  hazardUnit.io.ex_rd := id_ex_reg.rdAddr
  hazardUnit.io.ex_memRead := id_ex_reg.memRead
  hazardUnit.io.ex_regWrite := id_ex_reg.regWrite
  hazardUnit.io.ex_branch := id_ex_reg.branch
  hazardUnit.io.ex_jump := id_ex_reg.jump
  hazardUnit.io.mem_rd := ex_mem_reg.rdAddr
  hazardUnit.io.mem_regWrite := ex_mem_reg.regWrite

  val stall = hazardUnit.io.stall && if_id_valid

  // ================================================================================
  // Pipeline Control Logic
  // ================================================================================

  // Calculate PC+4 for jump/branch return address
  val id_pcPlus4 = id_pc + 4.U

  when(!io.halt) {
    // WB stage - always advance
    mem_wb_reg.inst := ex_mem_reg.inst
    mem_wb_reg.aluResult := Mux(ex_mem_reg.memToReg === 2.U,
                                 ex_mem_reg.pc + 4.U,  // For JAL/JALR, store PC+4
                                 ex_mem_reg.aluResult)
    mem_wb_reg.memData := io.dmem.readData
    mem_wb_reg.rdAddr := ex_mem_reg.rdAddr
    mem_wb_reg.regWrite := ex_mem_reg.regWrite
    mem_wb_reg.memToReg := ex_mem_reg.memToReg
    mem_wb_valid := ex_mem_valid

    // MEM stage - always advance
    ex_mem_reg.pc := id_ex_reg.pc
    ex_mem_reg.inst := id_ex_reg.inst
    ex_mem_reg.aluResult := alu.io.result
    ex_mem_reg.rs2Data := id_ex_reg.rs2Data
    ex_mem_reg.rdAddr := id_ex_reg.rdAddr
    ex_mem_reg.funct3 := id_ex_reg.funct3
    ex_mem_reg.branchTarget := ex_targetAddr
    ex_mem_reg.branchTaken := ex_branchTaken
    ex_mem_reg.branch := id_ex_reg.branch
    ex_mem_reg.jump := id_ex_reg.jump
    ex_mem_reg.memRead := id_ex_reg.memRead
    ex_mem_reg.memWrite := id_ex_reg.memWrite
    ex_mem_reg.regWrite := id_ex_reg.regWrite
    ex_mem_reg.memToReg := id_ex_reg.memToReg
    ex_mem_valid := id_ex_valid

    when(stall) {
      // Stall: Insert bubble in ID/EX, hold IF/ID and PC
      id_ex_reg := 0.U.asTypeOf(new ID_EX_Reg)
      id_ex_valid := false.B
      // IF/ID and PC remain unchanged
    }.otherwise {
      // No stall: advance pipeline normally

      // EX stage
      id_ex_reg.pc := id_pc
      id_ex_reg.inst := id_inst
      id_ex_reg.rs1Data := regFile.io.readData1
      id_ex_reg.rs2Data := regFile.io.readData2
      id_ex_reg.immediate := immGen.io.immediate
      id_ex_reg.rs1Addr := id_rs1
      id_ex_reg.rs2Addr := id_rs2
      id_ex_reg.rdAddr := id_rd
      id_ex_reg.funct3 := id_funct3
      id_ex_reg.aluSrc := control.io.aluSrc
      id_ex_reg.aluSrc1 := control.io.aluSrc1
      id_ex_reg.aluOp := control.io.aluOp
      id_ex_reg.funct7_5 := id_funct7(5)
      id_ex_reg.branch := control.io.branch
      id_ex_reg.jump := control.io.jump
      id_ex_reg.memRead := control.io.memRead
      id_ex_reg.memWrite := control.io.memWrite
      id_ex_reg.regWrite := control.io.regWrite
      id_ex_reg.memToReg := control.io.memToReg
      id_ex_valid := if_id_valid

      // IF stage
      if_id_reg.pc := pc
      if_id_reg.inst := io.imem.readData
      if_id_valid := true.B

      // Update PC
      pc := pcPlus4
    }
  }

  // ================================================================================
  // Debug Output
  // ================================================================================

  io.debugPC := pc
  io.debugInst := if_id_reg.inst
  io.debugRegs := regFile.io.debugRegs
}
