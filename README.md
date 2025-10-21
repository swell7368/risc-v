# RV32I 5-Stage Pipeline CPU

Chisel로 구현한 RISC-V RV32I 5단계 파이프라인 프로세서입니다.

## 프로젝트 개요

이 프로젝트는 교육 목적으로 설계된 RISC-V RV32I ISA를 구현한 5단계 파이프라인 CPU입니다.

### 주요 특징

- **5단계 파이프라인 구조**
  - IF (Instruction Fetch): 명령어 인출
  - ID (Instruction Decode): 명령어 디코드 및 레지스터 읽기
  - EX (Execute): ALU 연산 및 분기 판정
  - MEM (Memory): 메모리 접근
  - WB (Write Back): 레지스터 쓰기

- **Hazard 처리**
  - 모든 데이터 해저드는 **stall**로 처리
  - 제어 해저드(분기/점프)도 **stall**로 처리
  - 순수한 stall 기반 구현 (forwarding 없음, branch prediction 없음)

- **지원 명령어**
  - R-Type: ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU
  - I-Type: ADDI, ANDI, ORI, XORI, SLLI, SRLI, SRAI, SLTI, SLTIU, LW, JALR
  - S-Type: SW
  - B-Type: BEQ, BNE, BLT, BGE, BLTU, BGEU
  - U-Type: LUI, AUIPC
  - J-Type: JAL

## 프로젝트 구조

```
risc-v/
├── build.sbt                          # SBT 빌드 설정
├── README.md                          # 이 파일
├── src/
│   ├── main/
│   │   └── scala/
│   │       └── rv32i/
│   │           ├── FiveStageCPU.scala      # 5단계 파이프라인 CPU
│   │           └── SingleCycleCPU.scala    # 단일 사이클 CPU (참고용)
│   └── test/
│       └── scala/
│           └── rv32i/
│               ├── FiveStageCPUTest.scala  # 5단계 CPU 테스트
│               └── SingleCycleCPUTest.scala
└── tests/
    ├── README.md                      # 테스트 가이드
    ├── rv32i_test.s                   # RV32I 종합 테스트 어셈블리
    ├── asm_to_hex.sh                  # 어셈블리 → HEX 변환 스크립트
    └── linker.ld                      # 링커 스크립트
```

## 빌드 및 실행

### 필수 요구사항

1. **Scala & SBT**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install openjdk-11-jdk
   echo "deb https://repo.scala-sbt.org/scalasbt/debian all main" | sudo tee /etc/apt/sources.list.d/sbt.list
   curl -sL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x2EE0EA64E40A89B84B2DF73499E82A75642AC823" | sudo apt-key add
   sudo apt-get update
   sudo apt-get install sbt
   ```

2. **RISC-V GNU Toolchain** (어셈블리 테스트용)
   ```bash
   sudo apt-get install gcc-riscv64-unknown-elf
   ```

### 빌드

```bash
# 의존성 다운로드 및 컴파일
sbt compile

# 테스트 실행
sbt test

# Verilog 생성 (선택사항)
sbt "runMain circt.stage.ChiselMain --target-dir generated --module rv32i.FiveStageCPU"
```

## CPU 설계 상세

### 파이프라인 레지스터

- **IF/ID**: PC, Instruction
- **ID/EX**: PC, Instruction, RS1 Data, RS2 Data, Immediate, Control Signals
- **EX/MEM**: PC, Instruction, ALU Result, RS2 Data, Branch Target, Control Signals
- **MEM/WB**: Instruction, ALU Result, Memory Data, Control Signals

### Hazard Detection Unit

모든 hazard를 감지하고 stall을 발생시킵니다:

1. **Data Hazard (RAW)**
   - EX 단계의 목적지 레지스터를 ID 단계에서 읽을 때
   - MEM 단계의 목적지 레지스터를 ID 단계에서 읽을 때
   - WB 단계의 목적지 레지스터를 ID 단계에서 읽을 때
   - **처리**: Pipeline stall (IF/ID 유지, ID/EX에 bubble 삽입)

2. **Load-Use Hazard**
   - Load 명령어 직후 해당 레지스터를 사용하는 경우
   - **처리**: Pipeline stall

3. **Control Hazard**
   - Branch/Jump 명령어 실행 시
   - **처리**: Pipeline stall (분기 결정까지 대기)

### 메모리 인터페이스

```scala
class MemoryIO extends Bundle {
  val addr = Output(UInt(32.W))
  val writeData = Output(UInt(32.W))
  val writeEnable = Output(Bool())
  val readData = Input(UInt(32.W))
  val readEnable = Output(Bool())
}
```

## 테스트

### Chisel 테스트

```bash
# 모든 테스트 실행
sbt test

# 특정 테스트만 실행
sbt "testOnly rv32i.FiveStageCPUTest"
```

### 어셈블리 테스트

```bash
cd tests

# 어셈블리를 HEX로 변환
./asm_to_hex.sh rv32i_test.s

# 생성된 파일 확인
ls -la rv32i_test.*
```

자세한 내용은 [tests/README.md](tests/README.md)를 참조하세요.

## 성능 특성

### Stall 기반 구현의 특징

- **장점**:
  - 단순하고 이해하기 쉬운 구조
  - 하드웨어 복잡도가 낮음
  - 검증이 용이함
  - 교육 목적에 적합

- **단점**:
  - Forwarding이 없어 성능이 낮음
  - 연속된 의존성이 있는 명령어에서 많은 stall 발생
  - Branch prediction이 없어 분기 패널티가 큼

### CPI (Cycles Per Instruction) 분석

- **이상적인 경우**: 1.0 CPI (hazard 없는 경우)
- **실제 예상**: 2.0~3.0 CPI
  - Data hazard로 인한 stall
  - Load-use hazard로 인한 stall
  - Control hazard로 인한 stall

## 향후 개선 사항

1. **Forwarding (Data Bypassing)**
   - EX/MEM → EX forwarding
   - MEM/WB → EX forwarding
   - 예상 성능 향상: 30-50%

2. **Branch Prediction**
   - Static prediction (always taken/not taken)
   - Dynamic prediction (1-bit, 2-bit predictor)
   - 예상 성능 향상: 20-40%

3. **추가 기능**
   - M extension (곱셈/나눗셈)
   - C extension (압축 명령어)
   - 캐시 메모리

## 참고 자료

- [RISC-V ISA Specification](https://riscv.org/technical/specifications/)
- [Chisel/FIRRTL Documentation](https://www.chisel-lang.org/)
- Computer Organization and Design RISC-V Edition by Patterson & Hennessy

## 라이센스

이 프로젝트는 교육 목적으로 제작되었습니다.

## 기여

버그 리포트나 개선 제안은 이슈로 등록해주세요.

## 저자

5-Stage RV32I Pipeline CPU Implementation
