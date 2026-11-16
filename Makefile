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
