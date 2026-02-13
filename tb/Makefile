# tb/Makefile
# Simple wrapper to run cocotb tests with either iverilog or verilator.
# Usage:
# make SIM=icarus MODULE=test_basic TOPLEVEL=cpu_top
# make SIM=icarus MODULE=test_randomized TOPLEVEL=cpu_top

SIM ?= icarus
TOPLEVEL_LANG ?= verilog
TOPLEVEL ?= cpu_top
MODULE ?= test_basic

# RTL sources (order matters: package first)
VERILOG_SOURCES += $(PWD)/../rtl/isa_defs.sv
VERILOG_SOURCES += $(PWD)/../rtl/alu.sv
VERILOG_SOURCES += $(PWD)/../rtl/control_unit.sv
VERILOG_SOURCES += $(PWD)/../rtl/regfile.sv
VERILOG_SOURCES += $(PWD)/../rtl/instruction_memory.sv
VERILOG_SOURCES += $(PWD)/../rtl/data_memory.sv
VERILOG_SOURCES += $(PWD)/../rtl/cpu_top.sv

# Put cocotb Python tests on PYTHONPATH
export PYTHONPATH := $(PWD)/cocotb:$(PYTHONPATH)

# Ensure sim/program.hex is reachable from the tb/ working directory
$(shell [ -L sim ] || ln -sf ../sim sim)

# cocotb's Makefile.sim provides the 'sim' target that compiles RTL,
# loads the VPI into the simulator, and runs @cocotb.test() functions.
include $(shell cocotb-config --makefiles)/Makefile.sim

# Convenience targets --------------------------------------------------

.PHONY: run basic randomized all

# 'run' delegates to cocotb's 'sim' target (the include above)
run: sim

# Run directed tests only
basic:
	$(MAKE) MODULE=test_basic sim

# Run randomized tests only
randomized:
	$(MAKE) MODULE=test_randomized sim

# Run both test suites sequentially
all:
	@echo "Running cocotb tests (directed + randomized) with SIM=$(SIM)"
	$(MAKE) MODULE=test_basic sim
	$(MAKE) MODULE=test_randomized sim
