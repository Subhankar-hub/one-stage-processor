# test_basic.py
# Directed tests: reset, reg0 immutability, ADD / SUB / ADDI, LOAD/STORE correctness
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from scoreboard import Scoreboard
import random

# helper to drive clock for N cycles
async def tick_cycles(dut, n):
    for _ in range(n):
        await RisingEdge(dut.clk)

@cocotb.test()
async def test_reset_and_basic_ops(dut):
    """Directed test: reset behavior, reg0 immutability, ADD/ADDI/SUB, LOAD/STORE"""
    seed = 0xC0FFEE
    random.seed(seed)
    sb = Scoreboard(seed=seed)
    cocotb.log.info(f"Seed: {seed}")

    # start clock
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # apply synchronous reset (hold for one rising edge)
    dut.reset.value = 1
    await RisingEdge(dut.clk)
    dut.reset.value = 0
    await RisingEdge(dut.clk)

    # After reset, registers and memory must be zero
    # Access internal regfile via hierarchical name (u_regfile.regs)
    for i in range(16):
        val = int((await dut.u_regfile.regs[i].value).integer)
        assert val == 0, f"Reg x{i} not zero after reset (got {val})"

    # Program in sim/program.hex executes on each clock.
    # Let simulation run for 8 cycles (program length)
    # We'll update the scoreboard by reading instruction memory and executing model step-by-step.
    # Read instruction memory from DUT's imem
    for pc in range(8):
        # fetch instruction from instruction memory instance
        instr_val = int((await dut.u_imem.mem[pc].value).integer)
        sb.exec_instr(instr_val)
        # tick cpu one cycle (instruction executed on rising edge)
        await RisingEdge(dut.clk)

        # compare regfile
        for r in range(16):
            dut_r = int((await dut.u_regfile.regs[r].value).integer)
            ref_r = sb.get_regs()[r] & 0xFFFFFFFF
            assert dut_r == ref_r, f"Cycle {pc}: reg x{r} mismatch: DUT={hex(dut_r)} REF={hex(ref_r)}"

    # Check memory location 0 after STORE from program
    dut_mem0 = int((await dut.u_dmem.mem[0].value).integer)
    ref_mem0 = sb.get_mem()[0] & 0xFFFFFFFF
    assert dut_mem0 == ref_mem0, f"Memory[0] mismatch: DUT={hex(dut_mem0)} REF={hex(ref_mem0)}"

    # final checks on specific registers from directed program:
    # The program sets:
    # r1 = 5, r2 = 3, r3 = r1 + r2 = 8, store r3 to mem[0], load r4=mem[0]=8, r5 = r4 - r2 = 5
    expected = {1:5, 2:3, 3:8, 4:8, 5:5}
    for reg, val in expected.items():
        dut_r = int((await dut.u_regfile.regs[reg].value).integer) & 0xFFFFFFFF
        assert dut_r == (val & 0xFFFFFFFF), f"Reg x{reg} expected {val}, got {dut_r}"

    # test reg0 immutability: ensure reg0 remains zero
    dut_r0 = int((await dut.u_regfile.regs[0].value).integer)
    assert dut_r0 == 0, f"Register x0 must be hardwired to 0, got {dut_r0}"
