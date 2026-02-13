# scoreboard.py
# Reference model and scoreboard for the simple ISA.
# It models registers and data memory and executes instructions deterministically.
# Used by tests to compare DUT state after each instruction.

from dataclasses import dataclass
import random

# Constants matching ISA
OPC_NOP   = 0
OPC_ADD   = 1
OPC_SUB   = 2
OPC_ADDI  = 3
OPC_LOAD  = 4
OPC_STORE = 5

REG_COUNT = 16
MEM_DEPTH = 256

def signext14(val):
    # val is 14-bit unsigned; convert to 32-bit signed int
    if val & (1 << 13):
        return val | (~((1 << 14) - 1))  # negative
    else:
        return val & ((1 << 14) - 1)

@dataclass
class ArchState:
    regs: list
    mem: list

    def __init__(self):
        self.regs = [0] * REG_COUNT
        self.mem = [0] * MEM_DEPTH

    def copy(self):
        s = ArchState()
        s.regs = list(self.regs)
        s.mem = list(self.mem)
        return s

class Scoreboard:
    def __init__(self, seed=None):
        if seed is None:
            seed = 12345
        self.seed = seed
        random.seed(seed)
        self.state = ArchState()

    def exec_instr(self, instr_word):
        # decode fields according to encoding:
        opcode = (instr_word >> 26) & 0x3F
        rd = (instr_word >> 22) & 0xF
        rs1 = (instr_word >> 18) & 0xF
        rs2 = (instr_word >> 14) & 0xF
        imm14 = instr_word & 0x3FFF
        imm = signext14(imm14)

        # extract register values
        rv1 = self.state.regs[rs1]
        rv2 = self.state.regs[rs2]

        if opcode == OPC_NOP:
            pass
        elif opcode == OPC_ADD:
            res = (rv1 + rv2) & 0xFFFFFFFF
            if rd != 0:
                self.state.regs[rd] = res
        elif opcode == OPC_SUB:
            res = (rv1 - rv2) & 0xFFFFFFFF
            if rd != 0:
                self.state.regs[rd] = res
        elif opcode == OPC_ADDI:
            res = (rv1 + imm) & 0xFFFFFFFF
            if rd != 0:
                self.state.regs[rd] = res
        elif opcode == OPC_LOAD:
            addr = (rv1 + imm) & 0xFFFFFFFF
            # word-indexed memory; ensure addr in range
            idx = addr & (MEM_DEPTH - 1)
            val = self.state.mem[idx]
            if rd != 0:
                self.state.regs[rd] = val
        elif opcode == OPC_STORE:
            addr = (rv1 + imm) & 0xFFFFFFFF
            idx = addr & (MEM_DEPTH - 1)
            self.state.mem[idx] = rv2 & 0xFFFFFFFF
        else:
            # Unknown treated as NOP
            pass

    def get_regs(self):
        return list(self.state.regs)

    def get_mem(self):
        return list(self.state.mem)
