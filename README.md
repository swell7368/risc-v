# RV32I Single-Cycle Processor Test Framework

## Project Structure
```
rv32i-core/
├── build.sbt                     # SBT build configuration
├── src/
│   ├── main/
│   │   └── scala/
│   │       └── rv32i/
│   │           └── RV32ICore.scala    # Core implementation
│   └── test/
│       └── scala/
│           └── rv32i/
│               └── RV32ICoreTester.scala  # Test framework
├── test_programs/               # Generated hex files
│   ├── test_01_rtype.hex
│   ├── test_02_imm.hex
│   ├── test_03_load_store.hex
│   ├── test_04_branch.hex
│   ├── test_05_jump.hex
│   └── test_06_fibonacci.hex
├── fixed_hex_generator.py       # Test program generator
└── run_tests.sh                 # Test runner script
```

## Setup Instructions

### Prerequisites
- Scala 2.13.x
- SBT 1.x
- Python 3.x
- Chisel3/ChiselTest

### Installation
```bash
# Clone the project
git clone <your-repo>
cd rv32i-core

# Generate test programs
python3 fixed_hex_generator.py

# Compile the design
sbt compile
```

## Running Tests

### Method 1: Run All Tests
```bash
./run_tests.sh
```

### Method 2: Run Individual Tests
```bash
# R-Type instructions only
sbt "testOnly *RV32ICoreTester -- -z R-Type"

# I-Type instructions only
sbt "testOnly *RV32ICoreTester -- -z I-Type"

# Memory operations
sbt "testOnly *RV32ICoreTester -- -z memory"

# Full test suite
sbt test
```

### Method 3: Generate and Test Custom Programs
```python
# Edit fixed_hex_generator.py to add custom test
python3 fixed_hex_generator.py
sbt "testOnly *RV32ICoreTester"
```

## Implementation Progress

### ✅ Completed Components
- [x] Basic Core Structure
- [x] Program Counter
- [x] Register File
- [x] Instruction Decoder
- [x] Immediate Generator
- [x] ALU
- [x] Memory Interface

### 📝 Instruction Support
- [x] **R-Type**: ADD, SUB, SLL, SLT, SLTU, XOR, SRL, SRA, OR, AND
- [x] **I-Type ALU**: ADDI, SLTI, SLTIU, XORI, ORI, ANDI, SLLI, SRLI, SRAI
- [x] **Load**: LB, LH, LW, LBU, LHU
- [x] **Store**: SB, SH, SW
- [x] **Branch**: BEQ, BNE, BLT, BGE, BLTU, BGEU
- [x] **Jump**: JAL, JALR
- [x] **Upper Immediate**: LUI, AUIPC

## Test Programs

### Test 1: R-Type Instructions
Tests all R-type arithmetic and logical operations.
- Expected: `x3=15, x4=-5, x5=0, x6=15, x7=15, x8=1`

### Test 2: I-Type Immediate
Tests immediate operations and sign extension.
- Expected: `x2=50, x3=4, x4=111, x9=400, x12=-4`

### Test 3: Load/Store
Tests memory operations with different data sizes.
- Expected: `x6=0x78563412, x12=0xDEADBEEF`

### Test 4: Branch
Tests all conditional branch instructions.
- Expected: `x10=1112`

### Test 5: Jump
Tests JAL and JALR instructions.
- Expected: `x10=110`

### Test 6: Fibonacci
Calculates first 10 Fibonacci numbers.
- Expected: `Memory[0x200:0x224] = [0,1,1,2,3,5,8,13,21,34]`

## Debugging Tips

### View Waveforms
```bash
# Tests generate VCD files
gtkwave test_run_dir/*/RV32ICore.vcd
```

### Add Custom Debug Output
```scala
// In test file
println(f"PC: 0x${dut.io.pc.peek().litValue}%08x")
println(f"Inst: 0x${inst}%08x")
println(f"x1 = ${dut.io.regFile(1).peek().litValue}")
```

### Memory Inspection
```scala
// Read memory location
val value = readMemory(memory, 0x1000)
println(f"Mem[0x1000] = 0x$value%08x")
```

## Common Issues and Solutions

### Issue 1: Instruction Encoding Errors
```bash
# Verify encoding
python3 -c "from fixed_hex_generator import *; verify_encoding()"
```

### Issue 2: Memory Access Issues
- Ensure addresses are word-aligned for LW/SW
- Check immediate sign extension
- Verify memory size in TestMemory

### Issue 3: Branch Target Calculation
- Branch offsets are PC-relative and in bytes
- Remember to multiply by 2 for compressed instructions (if supported)

### Issue 4: Test Timeout
- Increase timeout in test: `dut.clock.setTimeout(100)`
- Check for infinite loops in test program

## Development Workflow

1. **Implement Feature**
   - Edit `RV32ICore.scala`
   - Add instruction support

2. **Create Test Program**
   - Edit `fixed_hex_generator.py`
   - Generate hex file

3. **Write Test Case**
   - Edit `RV32ICoreTester.scala`
   - Add test assertions

4. **Run and Debug**
   - Run test
   - Check waveforms if needed
   - Fix issues

5. **Repeat for Next Feature**

## Performance Metrics

| Metric | Value |
|--------|-------|
| Clock Period | 10 ns (100 MHz) |
| CPI | 1 (single-cycle) |
| Instruction Count | Full RV32I ISA |
| Memory Size | 1024 words (4KB) |

## Contributing

1. Fork the repository
2. Create feature branch
3. Implement and test
4. Submit pull request

## License

MIT License - See LICENSE file for details
