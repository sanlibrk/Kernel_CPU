CC = gcc
CFLAGS = -std=c11 -O2 -g -Wall -Wextra -Werror -pedantic
PYTHON = python3

.PHONY: all test experiment week3 kernel-check presentation presentation-week3 clean
all: build/scheduler_sim build/linux_baseline

build:
	mkdir -p $@

build/scheduler_sim: src/scheduler_sim.c | build
	$(CC) $(CFLAGS) $< -o $@

build/linux_baseline: src/linux_baseline.c | build
	$(CC) $(CFLAGS) $< -o $@

test: all
	$(PYTHON) -m unittest discover -s tests -v

experiment: all
	$(PYTHON) scripts/run_experiments.py

week3: all
	$(PYTHON) scripts/run_week3.py

kernel-check:
	$(PYTHON) scripts/check_kernel_support.py

presentation:
	$(PYTHON) scripts/build_week2_presentation.py

presentation-week3:
	$(PYTHON) scripts/build_week3_presentation.py

clean:
	rm -rf build

.PHONY: week4
week4:
	mkdir -p results/hafta4
	@set -e; out=$$(mktemp results/hafta4/mixed.XXXXXXXX); \
		trap 'rm -f "$$out"' EXIT; \
		$(PYTHON) scripts/run_week4.py > "$$out"; \
		mv "$$out" "$$out.json"; \
		echo "$$out.json"

.PHONY: week5
week5:
	mkdir -p results/hafta5
	@$(PYTHON) scripts/run_week5.py --output "results/hafta5/AA-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

.PHONY: week5-model
week5-model: all
	@$(PYTHON) scripts/run_week5_model.py --output "results/hafta5/model-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

.PHONY: week6-model week7-model
week6-model: all
	mkdir -p results/hafta6
	@$(PYTHON) scripts/run_week6_model.py --output "results/hafta6/model-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

week7-model: all
	mkdir -p results/hafta7
	@$(PYTHON) scripts/run_week7_model.py --output "results/hafta7/model-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

.PHONY: week8-model week9-verify
week8-model: all
	mkdir -p results/hafta8
	@$(PYTHON) scripts/run_week8_model.py --output "results/hafta8/model-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

week9-verify:
	@$(PYTHON) scripts/verify_week9_guest.py experiments/hafta9/2026-12-06-guest

.PHONY: week10-verify
week10-verify:
	@$(PYTHON) scripts/verify_week10_recovery.py experiments/hafta10/2026-12-06-recovery

.PHONY: verify-weeks-11-15 week12-contract week13-crosswalk week11-live week14-live week15-live week15-stock-pilot
# Offline evidence and executable regression tests; does not load BPF or start a VM.
verify-weeks-11-15: test
	$(PYTHON) scripts/verify_week11_pause.py experiments/hafta11/2026-12-13-pause
	$(PYTHON) scripts/verify_week14_evidence.py --evidence archived --claim functional
	$(PYTHON) scripts/hafta14/verify_guest_matrix.py experiments/hafta14/2026-12-13-guest-matrix
	$(PYTHON) scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa
	$(PYTHON) scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa-repeat
	$(PYTHON) scripts/hafta15/verify_guest_pairs.py experiments/hafta15/2026-12-13-guest

week12-contract:
	mkdir -p results/hafta12
	$(PYTHON) scripts/run_week12_contract.py --output "results/hafta12/new-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

week13-crosswalk: all
	mkdir -p results/hafta13
	$(PYTHON) scripts/run_week13_crosswalk.py --output "results/hafta13/new-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

week15-stock-pilot:
	mkdir -p results/hafta15
	$(PYTHON) scripts/run_week15_pilot.py --output "results/hafta15/stock-$$(date -u +%Y%m%dT%H%M%SZ)-$$$$"

# Supply a prepared offline guest lab and a new output path. The shell wrappers
# use a one-vCPU TCG guest without networking, shared mounts, or attached disks.
week11-live:
	@test -n "$(LAB)" && test -n "$(OUT)" || { echo "Usage: make $@ LAB=/path/to/lab OUT=/path/to/new-dir"; exit 2; }
	bash scripts/hafta11/run_pause.sh "$(LAB)" "$(OUT)"
	$(PYTHON) scripts/verify_week11_pause.py "$(OUT)"

week14-live:
	@test -n "$(LAB)" && test -n "$(OUT)" || { echo "Usage: make $@ LAB=/path/to/lab OUT=/path/to/new-dir"; exit 2; }
	bash scripts/hafta14/run_guest_matrix.sh "$(LAB)" "$(OUT)"
	$(PYTHON) scripts/hafta14/verify_guest_matrix.py "$(OUT)"

week15-live:
	@test -n "$(LAB)" && test -n "$(OUT)" || { echo "Usage: make $@ LAB=/path/to/lab OUT=/path/to/new-dir"; exit 2; }
	bash scripts/hafta15/run_guest_pairs.sh "$(LAB)" "$(OUT)"
	$(PYTHON) scripts/hafta15/verify_guest_pairs.py "$(OUT)"
