# Top-level Makefile
SIM ?= icarus
TOPLEVEL ?= cpu_top
MODULE ?= test_basic

.PHONY: sim run

# Primary target runs cocotb tests in tb directory.
run:
	$(MAKE) -C tb SIM=$(SIM) TOPLEVEL=$(TOPLEVEL) MODULE=$(MODULE) run

# Shortcut for running both tests
test:
	$(MAKE) -C tb SIM=$(SIM) TOPLEVEL=$(TOPLEVEL) MODULE=test_basic run
	$(MAKE) -C tb SIM=$(SIM) TOPLEVEL=$(TOPLEVEL) MODULE=test_randomized run

.PHONY: clean
clean:
	@echo "Clean not implemented (simulator dependent). Remove generated files manually."
