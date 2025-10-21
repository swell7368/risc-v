#!/bin/bash

# ================================================================================
# RISC-V Assembly to Hex Converter
# Uses RISC-V GNU Toolchain to compile .s files and generate .hex files
# ================================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
RISCV_PREFIX="riscv64-unknown-elf-"
ARCH="rv32i"
ABI="ilp32"

# Function to print usage
usage() {
    echo "Usage: $0 <input.s> [output.hex]"
    echo ""
    echo "Convert RISC-V assembly (.s) to hex file (.hex)"
    echo ""
    echo "Arguments:"
    echo "  input.s    : Input assembly file"
    echo "  output.hex : Output hex file (optional, defaults to input name with .hex extension)"
    echo ""
    echo "Environment Variables:"
    echo "  RISCV_PREFIX : RISC-V toolchain prefix (default: riscv64-unknown-elf-)"
    echo "  ARCH         : RISC-V architecture (default: rv32i)"
    echo "  ABI          : RISC-V ABI (default: ilp32)"
    echo ""
    echo "Examples:"
    echo "  $0 test.s"
    echo "  $0 test.s output.hex"
    echo "  RISCV_PREFIX=riscv32-unknown-elf- $0 test.s"
    exit 1
}

# Check arguments
if [ $# -lt 1 ]; then
    usage
fi

INPUT_FILE="$1"
OUTPUT_FILE="${2:-${INPUT_FILE%.s}.hex}"

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    echo -e "${RED}Error: Input file '$INPUT_FILE' not found${NC}"
    exit 1
fi

# Get base name without extension
BASENAME="${INPUT_FILE%.s}"

# Temporary files
ELF_FILE="${BASENAME}.elf"
BIN_FILE="${BASENAME}.bin"
DUMP_FILE="${BASENAME}.dump"

echo -e "${YELLOW}RISC-V Assembly to Hex Converter${NC}"
echo "=================================="
echo "Input file:  $INPUT_FILE"
echo "Output file: $OUTPUT_FILE"
echo "Architecture: $ARCH"
echo "ABI: $ABI"
echo ""

# Check if RISC-V toolchain is installed
if ! command -v ${RISCV_PREFIX}gcc &> /dev/null; then
    echo -e "${RED}Error: RISC-V toolchain not found${NC}"
    echo "Please install riscv-gnu-toolchain or set RISCV_PREFIX environment variable"
    echo ""
    echo "Installation instructions:"
    echo "  Ubuntu/Debian: sudo apt-get install gcc-riscv64-unknown-elf"
    echo "  Or build from source: https://github.com/riscv-collab/riscv-gnu-toolchain"
    exit 1
fi

# Step 1: Assemble and link
echo -e "${GREEN}[1/4] Assembling and linking...${NC}"
${RISCV_PREFIX}gcc -march=$ARCH -mabi=$ABI -nostdlib -T linker.ld -o "$ELF_FILE" "$INPUT_FILE" 2>&1 || {
    # If custom linker script not found, use default linking
    echo -e "${YELLOW}Warning: Custom linker script not found, using default${NC}"
    ${RISCV_PREFIX}gcc -march=$ARCH -mabi=$ABI -nostdlib -nostartfiles -Wl,--section-start=.text=0x0 -o "$ELF_FILE" "$INPUT_FILE"
}

# Step 2: Generate binary
echo -e "${GREEN}[2/4] Generating binary...${NC}"
${RISCV_PREFIX}objcopy -O binary "$ELF_FILE" "$BIN_FILE"

# Step 3: Generate disassembly for verification
echo -e "${GREEN}[3/4] Generating disassembly...${NC}"
${RISCV_PREFIX}objdump -d -M no-aliases "$ELF_FILE" > "$DUMP_FILE"

# Step 4: Convert binary to hex
echo -e "${GREEN}[4/4] Converting to hex format...${NC}"
od -An -tx4 -w4 -v "$BIN_FILE" | awk '{print $1}' > "$OUTPUT_FILE"

# Alternative: Generate Verilog hex format (8 hex digits per line)
OUTPUT_VERILOG="${BASENAME}_verilog.hex"
od -An -tx4 -w4 -v "$BIN_FILE" | awk '{printf "%08s\n", $1}' > "$OUTPUT_VERILOG"

# Print statistics
echo ""
echo -e "${GREEN}Conversion complete!${NC}"
echo "=================================="
echo "Generated files:"
echo "  ELF file:        $ELF_FILE"
echo "  Binary file:     $BIN_FILE"
echo "  Disassembly:     $DUMP_FILE"
echo "  Hex file:        $OUTPUT_FILE"
echo "  Verilog hex:     $OUTPUT_VERILOG"
echo ""

# Print file sizes
FILE_SIZE=$(wc -c < "$BIN_FILE")
INST_COUNT=$((FILE_SIZE / 4))
echo "Binary size:     $FILE_SIZE bytes"
echo "Instruction count: $INST_COUNT instructions"
echo ""

# Print first few instructions
echo "First 10 instructions (from disassembly):"
echo "=================================="
${RISCV_PREFIX}objdump -d -M no-aliases "$ELF_FILE" | grep -A 10 "Disassembly of section .text:" | tail -n +3 | head -n 10
echo ""

echo -e "${GREEN}Done!${NC}"
