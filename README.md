# Forge16

Forge16 is my small 16-bit assembly language for the CS 240 Final Project.
I kept the design intentionally simple so the assembler and simulator are
realistic to finish in Python 3.

The full design explanation is in `specification.md`.

## Run the tests

Run this from the folder that contains `tests.py` and `examples/`. Unzipping
the submission puts the files directly in the current folder, with no extra
folder. The tests load the example files by relative path, so they must be run
from this folder.

Command: `python3 -m unittest tests.py -v`

## Run an example

Run these from the same folder:

- `python3 simulator.py examples/arithmetic.asm`
- `python3 simulator.py examples/loop.asm`
- `python3 simulator.py examples/subroutine.asm`

The original examples print `42`, `15`, and `15`.

To run all three examples as a proof of concept, run `python3 run_examples.py`.

For the final presentation demonstrations, run `python3 run_final_examples.py`.

The first demonstration reads `[12, -4, 9]`, stores the values in memory,
calls a subroutine, and outputs `17`. The second computes the eighth Fibonacci
step in a loop and outputs `21`. The runner prints the input, expected result,
actual result, and pass/fail status.

## Assemble a program

Command: `python3 assembler.py examples/arithmetic.asm -o arithmetic.f16b`

The output file contains one 16-bit binary instruction per line.

## Basic syntax

A small Forge16 program looks like this:

- `LI R0, 12`
- `LI R1, 30`
- `ADD R2, R0, R1`
- `OUT 0, R2`
- `HALT`

Comments start with a semicolon. Labels end with a colon. Registers are
`R0` through `R7`, and `R7` is reserved as the stack pointer.

## Project files

- `isa.py` contains opcodes, formats, flags, and encoding helpers.
- `assembler.py` parses Forge16 and creates 16-bit machine code.
- `simulator.py` executes Forge16 instructions.
- `tests.py` contains the automated tests.
- `run_examples.py` assembles and runs all three examples.
- `run_final_examples.py` runs the two nontrivial Module 3 demonstrations.
- `examples/` contains the original and final demonstration programs.
- `specification.md` explains the language choices, encoding, examples, and errors.
- `test_results.txt` is the saved output from the final test run.
