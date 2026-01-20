Project: basic-1stage-processor
Description: Single-cycle, 1-stage processor (fetch + decode + execute + writeback in one clock)
Date: Verified and packaged

-- Architecture summary --
This is a single-cycle 1-stage processor: fetch -> decode -> execute -> writeback executed every rising clock edge.
No pipelining, no interrupts, no hazard forwarding. PC increments by 1 (word-addressed instruction memory).

-- ISA (minimal custom) --
Instruction width: 32 bits
Register file: 16 general-purpose registers (x0..x15). Register x0 is hardwired to zero.
Data-path width: 32-bit words.
Memory model: Word-addressed data memory and word-indexed instruction memory.
Addressing: All memory addresses used by LOAD/STORE are word addresses (i.e., address 0 refers to word 0). Immediate offsets are applied as word offsets. This simplifies single-cycle memory timing.

Instruction format (fixed 32-bit layout):
 [31:26] opcode (6 bits)
 [25:22] rd     (4 bits)    ; destination register (R/I types)
 [21:18] rs1    (4 bits)    ; source register 1 / base register for memory
 [17:14] rs2    (4 bits)    ; source register 2 (R-type) / store source (S-type)
 [13:0]  imm14  (14 bits)   ; signed immediate (two's complement) for I-type/S-type

Semantics (all register/memory values 32-bit signed/unsigned as used by arithmetic operations):
- NOP
  opcode = 6'd0
  No operation.

- ADD rd, rs1, rs2
  opcode = 6'd1
  rd = rs1 + rs2

- SUB rd, rs1, rs2
  opcode = 6'd2
  rd = rs1 - rs2

- ADDI rd, rs1, imm
  opcode = 6'd3
  rd = rs1 + sign_extend(imm14)

- LOAD rd, [rs1 + imm]
  opcode = 6'd4
  rd = DATA_MEM[ rs1_value + sign_extend(imm14) ]

- STORE [rs1 + imm] = rs2
  opcode = 6'd5
  DATA_MEM[ rs1_value + sign_extend(imm14) ] = rs2_value

Notes:
- imm14 is sign-extended to 32 bits before use.
- Memory is word-indexed so the effective memory index equals the integer result (no byte-to-word conversion).
- Writes to register x0 are ignored (x0 remains 0).
- All control signals are combinationally derived from the opcode; write-backs and PC update happen synchronously on the rising clock.

-- Files / How to run --
Prerequisites:
- Python 3
- cocotb
- either Icarus Verilog (iverilog + vvp) or Verilator (with cocotb support)

Top-level:
  make SIM=icarus           # Run directed and randomized cocotb tests using Icarus
  make SIM=verilator       # Run using Verilator

Or run tests from tb directory:
  cd tb
  make SIM=icarus MODULE=test_basic
  make SIM=icarus MODULE=test_randomized

The Makefiles expose variables:
  SIM=icarus or SIM=verilator
  TOPLEVEL=cpu_top
  MODULE=<cocotb python module name>

-- Project contents --
project_root/
├── rtl/
│   ├── cpu_top.sv
│   ├── alu.sv
│   ├── regfile.sv
│   ├── control_unit.sv
│   ├── instruction_memory.sv
│   ├── data_memory.sv
│   └── isa_defs.sv
├── tb/
│   ├── cocotb/
│   │   ├── test_basic.py
│   │   ├── test_randomized.py
│   │   └── scoreboard.py
│   └── Makefile
├── sim/
│   └── program.hex
├── Makefile
└── README.md

-- Verification coverage --
Directed tests:
- Reset behavior
- Register x0 immutability
- ADD / SUB / ADDI correctness
- LOAD / STORE correctness

Randomized tests:
- Random instruction sequences (within ISA)
- Random register operands and immediates
- Memory consistency checking via scoreboard reference model

Scoreboard:
- Python reference model that executes instructions step-by-step
- Compares register file and data memory state after each clock
- Deterministic seeds are printed for reproducibility

All sources are synthesizable SystemVerilog (use of always_ff / always_comb, no latches). Reset is synchronous.


