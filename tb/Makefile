# tb/Makefile
# Simple wrapper to run cocotb tests with either iverilog or verilator.
# Usage:
# make SIM=icarus MODULE=test_basic TOPLEVEL=cpu_top
# make SIM=verilator MODULE=test_randomized TOPLEVEL=cpu_top

SIM ?= icarus
TOPLEVEL ?= cpu_top
MODULE ?= test_basic

# cocotb make environment variables
export PYTHONPATH := $(PYTHONPATH):./cocotb
export TOPLEVEL
export MODULE

ifeq ($(SIM),icarus)
    SIM_ARGS = --vvp vvp
    SIMULATOR = iverilog
else ifeq ($(SIM),verilator)
    SIMULATOR = verilator
else
    $(error Unsupported SIM: $(SIM). Use 'icarus' or 'verilator')
endif

# Use cocotb's recommended invocation:
.PHONY: run
run:
	python -m pytest -q -k $(MODULE)

# Default target runs both tests (directed + randomized)
.PHONY: all
all:
	@echo "Running cocotb tests (directed and randomized) with SIM=$(SIM)"
	python -m pytest -q -k test_basic || exit 1
	python -m pytest -q -k test_randomized || exit 1

.PHONY: basic
basic:
	python -m pytest -q -k test_basic

.PHONY: randomized
randomized:
	python -m pytest -q -k test_randomized
