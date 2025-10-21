# RV32I Test Suite

이 디렉토리에는 RV32I 5-stage 파이프라인 CPU를 테스트하기 위한 어셈블리 코드와 도구가 포함되어 있습니다.

## 파일 구성

- `rv32i_test.s` - RV32I 명령어 종합 테스트 어셈블리 코드
- `asm_to_hex.sh` - 어셈블리를 HEX 파일로 변환하는 스크립트
- `linker.ld` - RISC-V 링커 스크립트

## 테스트 커버리지

`rv32i_test.s`는 다음 RV32I 명령어들을 테스트합니다:

### 1. R-Type 명령어
- `ADD`, `SUB` - 덧셈/뺄셈
- `AND`, `OR`, `XOR` - 논리 연산
- `SLL`, `SRL`, `SRA` - 시프트 연산
- `SLT`, `SLTU` - 비교 연산

### 2. I-Type 명령어
- `ADDI` - 즉시값 덧셈
- `ANDI`, `ORI`, `XORI` - 즉시값 논리 연산
- `SLLI`, `SRLI`, `SRAI` - 즉시값 시프트 연산
- `SLTI`, `SLTIU` - 즉시값 비교 연산
- `LW` - 워드 로드

### 3. S-Type 명령어
- `SW` - 워드 저장

### 4. B-Type 명령어 (분기)
- `BEQ`, `BNE` - 같음/다름 분기
- `BLT`, `BGE` - 작음/크거나같음 분기 (부호있음)
- `BLTU`, `BGEU` - 작음/크거나같음 분기 (부호없음)

### 5. J-Type 명령어 (점프)
- `JAL` - 점프 및 링크
- `JALR` - 레지스터 점프 및 링크

### 6. U-Type 명령어
- `LUI` - 상위 즉시값 로드
- `AUIPC` - PC에 상위 즉시값 더하기

### 7. 복잡한 테스트
- 반복문 (1부터 10까지 합계)
- 피보나치 수열 계산

## 사용 방법

### 필수 요구사항

RISC-V GNU Toolchain이 설치되어 있어야 합니다:

```bash
# Ubuntu/Debian
sudo apt-get install gcc-riscv64-unknown-elf

# 또는 소스에서 빌드
git clone https://github.com/riscv-collab/riscv-gnu-toolchain
cd riscv-gnu-toolchain
./configure --prefix=/opt/riscv --with-arch=rv32i --with-abi=ilp32
make
```

### 어셈블리를 HEX로 변환

```bash
# 기본 사용법
chmod +x asm_to_hex.sh
./asm_to_hex.sh rv32i_test.s

# 출력 파일 지정
./asm_to_hex.sh rv32i_test.s my_output.hex

# 다른 툴체인 사용
RISCV_PREFIX=riscv32-unknown-elf- ./asm_to_hex.sh rv32i_test.s
```

### 생성되는 파일

스크립트 실행 후 다음 파일들이 생성됩니다:

- `rv32i_test.elf` - ELF 실행 파일
- `rv32i_test.bin` - 바이너리 파일
- `rv32i_test.dump` - 디스어셈블리 파일 (검증용)
- `rv32i_test.hex` - HEX 파일 (메모리 로드용)
- `rv32i_test_verilog.hex` - Verilog 형식 HEX 파일

## HEX 파일 형식

생성된 HEX 파일은 각 줄에 32비트 명령어가 16진수로 표시됩니다:

```
00000093
00100113
fec00193
...
```

## 디버깅

디스어셈블리 파일(`*.dump`)을 확인하여 생성된 기계어 코드를 검증할 수 있습니다:

```bash
cat rv32i_test.dump
```

## 주의사항

1. 어셈블리 코드는 항상 `.text` 섹션에서 시작합니다
2. `_start` 레이블이 프로그램의 진입점입니다
3. 링커 스크립트는 코드를 0x0000에, 데이터를 0x1000에 배치합니다
4. 모든 명령어는 4바이트 정렬되어야 합니다
