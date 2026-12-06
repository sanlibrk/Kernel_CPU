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
