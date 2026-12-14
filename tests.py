"""Automated tests for Forge16."""

import unittest

from assembler import AssemblyError, assemble
from isa import OPCODES, format_word
from simulator import SimulationError, Simulator, simulate


ARITHMETIC = """
LI R0, 12
LI R1, 30
ADD R2, R0, R1
OUT 0, R2
HALT
"""

LOOP = """
LI R0, 0
LI R1, 1
LI R2, 1
LI R3, 6
LI R5, 0
LOOP:
ADD R0, R0, R1
ADD R1, R1, R2
SUB R5, R1, R3
BNE LOOP
OUT 0, R0
HALT
"""

SUBROUTINE = """
LI R0, 7
LI R1, 8
CALL ADD_NUMBERS
OUT 0, R2
HALT
ADD_NUMBERS:
ADD R2, R0, R1
RET
"""


class Forge16Tests(unittest.TestCase):
    def test_arithmetic_example(self):
        self.assertEqual(simulate(assemble(ARITHMETIC)).outputs, [42])

    def test_loop_example(self):
        self.assertEqual(simulate(assemble(LOOP)).outputs, [15])

    def test_subroutine_example(self):
        self.assertEqual(simulate(assemble(SUBROUTINE)).outputs, [15])

    def test_nontrivial_input_memory_subroutine_example(self):
        with open("examples/input_sum.asm", encoding="utf-8") as stream:
            source = stream.read()
        self.assertEqual(simulate(assemble(source), [12, -4, 9]).outputs, [17])

    def test_nontrivial_fibonacci_example(self):
        with open("examples/fibonacci.asm", encoding="utf-8") as stream:
            source = stream.read()
        self.assertEqual(simulate(assemble(source)).outputs, [21])

    def test_input_and_output(self):
        source = "IN R0, 0\nOUT 0, R0\nHALT\n"
        self.assertEqual(simulate(assemble(source), [27]).outputs, [27])

    def test_logic_memory_and_jump_instructions(self):
        source = """
LI R0, 12
LI R1, 10
AND R2, R0, R1
OR R3, R0, R1
XOR R4, R0, R1
NOT R5, R0
ST R2, 200
LD R6, 200
JMP OUTPUT
LI R0, 99
OUTPUT:
OUT 0, R2
OUT 0, R3
OUT 0, R4
OUT 0, R5
OUT 0, R6
HALT
"""
        self.assertEqual(simulate(assemble(source)).outputs, [8, 14, 6, -13, 8])

    def test_negative_immediate(self):
        source = "LI R0, -1\nOUT 0, R0\nHALT\n"
        self.assertEqual(simulate(assemble(source)).outputs, [-1])

    def test_zero_branch(self):
        source = """
LI R0, 4
LI R1, 4
SUB R2, R0, R1
BEQ EQUAL
LI R3, 99
OUT 0, R3
HALT
EQUAL:
LI R3, 1
OUT 0, R3
HALT
"""
        self.assertEqual(simulate(assemble(source)).outputs, [1])

    def test_carry_and_signed_overflow_flags(self):
        machine = Simulator(assemble("ADD R2, R0, R1\nHALT\n"))
        machine.registers[0] = 0xFFFF
        machine.registers[1] = 1
        machine.step()
        self.assertEqual(machine.registers[2], 0)
        self.assertEqual(machine.flags["C"], 1)
        self.assertEqual(machine.flags["Z"], 1)

        machine = Simulator(assemble("ADD R2, R0, R1\nHALT\n"))
        machine.registers[0] = 0x7FFF
        machine.registers[1] = 1
        machine.step()
        self.assertEqual(machine.registers[2], 0x8000)
        self.assertEqual(machine.flags["V"], 1)

    def test_every_instruction_is_16_bits(self):
        words = assemble(ARITHMETIC)
        self.assertTrue(all(len(format_word(word)) == 16 for word in words))

    def test_opcodes_are_unique(self):
        self.assertEqual(len(OPCODES), len(set(OPCODES.values())))

    def test_invalid_register(self):
        with self.assertRaisesRegex(AssemblyError, "invalid register"):
            assemble("LI R9, 1\nHALT\n")

    def test_immediate_out_of_range(self):
        with self.assertRaisesRegex(AssemblyError, "immediate value"):
            assemble("LI R0, 128\nHALT\n")

    def test_undefined_label(self):
        with self.assertRaisesRegex(AssemblyError, "undefined label"):
            assemble("JMP NOWHERE\nHALT\n")

    def test_duplicate_label(self):
        with self.assertRaisesRegex(AssemblyError, "duplicate label"):
            assemble("A:\nLI R0, 1\nA:\nHALT\n")

    def test_missing_halt(self):
        with self.assertRaisesRegex(AssemblyError, "must contain HALT"):
            assemble("LI R0, 1\n")

    def test_stack_underflow(self):
        with self.assertRaisesRegex(SimulationError, "stack underflow"):
            simulate(assemble("RET\nHALT\n"))

    def test_invalid_memory_address(self):
        with self.assertRaisesRegex(AssemblyError, "address/port must be 0-255"):
            assemble("LD R0, 256\nHALT\n")

    def test_invalid_io_port(self):
        with self.assertRaisesRegex(SimulationError, "invalid I/O port"):
            simulate(assemble("OUT 1, R0\nHALT\n"))

    def test_invalid_opcode(self):
        with self.assertRaisesRegex(SimulationError, "invalid opcode"):
            simulate([0b10001 << 11])

    def test_wrong_operand_count(self):
        with self.assertRaisesRegex(AssemblyError, "requires 3 operands"):
            assemble("ADD R0, R1\nHALT\n")

    def test_program_too_large(self):
        source = "\n".join(["LI R0, 0"] * 256 + ["HALT"])
        with self.assertRaisesRegex(AssemblyError, "larger than 256"):
            assemble(source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
