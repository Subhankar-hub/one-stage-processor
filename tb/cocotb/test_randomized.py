# test_randomized.py
# Randomized tests: generate random sequence of instructions and check against scoreboard model.
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from scoreboard import Scoreboard, OPC_ADD, OPC_SUB, OPC_ADDI, OPC_LOAD, OPC_STORE, OPC_NOP
import random
import os

# helper to tick n cycles
async def tick_cycles(dut, n):
    for _ in range(n):
        await RisingEdge(dut.clk)

def pack_r(opcode, rd, rs1, rs2):
    return (opcode << 26) | (rd << 22) | (rs1 << 18) | (rs2 << 14)

def pack_i(opcode, rd, rs1, imm):
    imm_mask = imm & 0x3FFF
    return (opcode << 26) | (rd << 22) | (rs1 << 18) | imm_mask

def pack_s(opcode, rs1, rs2, imm):
    imm_mask = imm & 0x3FFF
    return (opcode << 26) | (0 << 22) | (rs1 << 18) | (rs2 << 14) | imm_mask

@cocotb.test()
async def test_randomized_sequences(dut):
    seed = int(os.environ.get("TEST_SEED", "0x1234"), 0)
    random.seed(seed)
    cocotb.log.info(f"Randomized test seed: {seed}")
    sb = Scoreboard(seed=seed)

    # start clock
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # synchronous reset
    dut.reset.value = 1
    await RisingEdge(dut.clk)
    dut.reset.value = 0
    await RisingEdge(dut.clk)

    # generate random program of N instructions
    N = 64
    prog = []
    for i in range(N):
        opc = random.choice([OPC_ADD, OPC_SUB, OPC_ADDI, OPC_LOAD, OPC_STORE, OPC_NOP])
        if opc in [OPC_ADD, OPC_SUB]:
            rd = random.randint(0,15)
            rs1 = random.randint(0,15)
            rs2 = random.randint(0,15)
            instr = pack_r(opc, rd, rs1, rs2)
        elif opc == OPC_ADDI:
            rd = random.randint(0,15)
            rs1 = random.randint(0,15)
            imm = random.randint(-100, 100) & 0x3FFF
            instr = pack_i(opc, rd, rs1, imm)
        elif opc == OPC_LOAD:
            rd = random.randint(0,15)
            rs1 = random.randint(0,15)
            imm = random.randint(-10, 10) & 0x3FFF
            instr = pack_i(opc, rd, rs1, imm)
        elif opc == OPC_STORE:
            rs1 = random.randint(0,15)
            rs2 = random.randint(0,15)
            imm = random.randint(-10, 10) & 0x3FFF
            instr = pack_s(opc, rs1, rs2, imm)
        else:
            instr = 0
        prog.append(instr)

    # write program into instruction memory of DUT
    for idx, instr in enumerate(prog):
        # set memory cell in u_imem.mem
        dut.u_imem.mem[idx].value = instr

    # execute program and compare states after each cycle
    for pc, instr in enumerate(prog):
        sb.exec_instr(instr)
        await RisingEdge(dut.clk)

        # Compare registers
        for r in range(16):
            dut_r = int((await dut.u_regfile.regs[r].value).integer) & 0xFFFFFFFF
            ref_r = sb.get_regs()[r] & 0xFFFFFFFF
            assert dut_r == ref_r, f"PC {pc}: reg x{r} mismatch DUT={hex(dut_r)} REF={hex(ref_r)}"

        # Compare a small range of memory (0..31)
        for m in range(32):
            dut_m = int((await dut.u_dmem.mem[m].value).integer) & 0xFFFFFFFF
            ref_m = sb.get_mem()[m] & 0xFFFFFFFF
            assert dut_m == ref_m, f"PC {pc}: mem[{m}] mismatch DUT={hex(dut_m)} REF={hex(ref_m)}"
