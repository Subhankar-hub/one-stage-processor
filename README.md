# Basic 1-Stage Processor

**Status:** Verified and packaged  
**HDL:** SystemVerilog  
**Verification:** Python (Cocotb) with Icarus Verilog/Verilator

## Overview
This project implements a **single-cycle, 1-stage processor**. The entire instruction lifecycle (Fetch $\rightarrow$ Decode $\rightarrow$ Execute $\rightarrow$ Writeback) completes within a single clock cycle.

The design features a custom minimal ISA, word-addressed memory, and a simplified control path with no pipelining, interrupts, or hazard forwarding logic. It is fully synthesizable and verified using a Python-based scoreboard.

## Architecture
* **Pipeline:** Single-stage (Non-pipelined).
* **Data Path Width:** 32-bit.
* **PC Increment:** +1 per cycle (Word-addressed instruction memory).
* **Register File:** 16 General Purpose Registers (`x0` to `x15`).
    * `x0` is hardwired to 0.
    * Two read ports, one write port.
* **Memory Model:**
    * Word-addressed Data Memory.
    * Word-indexed Instruction Memory.
    * No byte-alignment logic required (Address 0 = Word 0).

## Instruction Set Architecture (ISA)
The processor uses a fixed 32-bit instruction width.

### Instruction Format
| Bit Range | Field | Width | Description |
| :--- | :--- | :--- | :--- |
| `[31:26]` | **opcode** | 6 bits | Operation selector |
| `[25:22]` | **rd** | 4 bits | Destination register |
| `[21:18]` | **rs1** | 4 bits | Source register 1 / Base address |
| `[17:14]` | **rs2** | 4 bits | Source register 2 / Store source |
| `[13:0]` | **imm14** | 14 bits | Signed immediate (Two's Complement) |

### Instruction List
All immediates (`imm14`) are sign-extended to 32 bits before use.

| Mnemonic | Opcode | Format | Semantics / Operation |
| :--- | :--- | :--- | :--- |
| **NOP** | `6'd0` | - | No Operation. |
| **ADD** | `6'd1` | `ADD rd, rs1, rs2` | `rd = rs1 + rs2` |
| **SUB** | `6'd2` | `SUB rd, rs1, rs2` | `rd = rs1 - rs2` |
| **ADDI** | `6'd3` | `ADDI rd, rs1, imm` | `rd = rs1 + sext(imm14)` |
| **LOAD** | `6'd4` | `LOAD rd, [rs1+imm]` | `rd = MEM[rs1 + sext(imm14)]` |
| **STORE** | `6'd5` | `STORE [rs1+imm]=rs2`| `MEM[rs1 + sext(imm14)] = rs2` |

## Project Structure

```text
project_root/
├── rtl/                        # Synthesizable SystemVerilog Sources
│   ├── cpu_top.sv              # Top-level module
│   ├── alu.sv                  # Arithmetic Logic Unit
│   ├── regfile.sv              # Register File (x0-x15)
│   ├── control_unit.sv         # Combinational Control Logic
│   ├── instruction_memory.sv   # Read-only Instruction ROM
│   ├── data_memory.sv          # Read/Write Data RAM
│   └── isa_defs.sv             # Opcode and Type definitions
├── tb/                         # Testbench Environment
│   ├── cocotb/
│   │   ├── test_basic.py       # Directed tests
│   │   ├── test_randomized.py  # Constrained random tests
│   │   └── scoreboard.py       # Python Reference Model
│   └── Makefile                # Testbench-specific makefile
├── sim/
│   └── program.hex             # Hex file for simulation loading
├── Makefile                    # Root Makefile
└── README.md
