"""Simulator for Forge16 machine code."""

from isa import MEMORY_SIZE, OPCODE_NAMES, WORD_MASK, to_signed


class SimulationError(Exception):
    """Raised when a Forge16 program fails during execution."""


class Simulator:
    def __init__(self, program, input_values=None):
        if any(not 0 <= word <= WORD_MASK for word in program):
            raise SimulationError("invalid 16-bit instruction")
        if len(program) > MEMORY_SIZE:
            raise SimulationError("program is larger than memory")
        self.program = list(program)
        self.memory = [0] * MEMORY_SIZE
        self.registers = [0] * 8
        self.registers[7] = MEMORY_SIZE - 1
        self.flags = {"Z": 0, "N": 0, "C": 0, "V": 0}
        self.pc = 0
        self.halted = False
        self.outputs = []
        self.inputs = list(input_values or [])
        self.input_index = 0
        for address, word in enumerate(program):
            self.memory[address] = word

    def _set_result_flags(self, result, carry=0, overflow=0):
        value = result & WORD_MASK
        self.flags["Z"] = int(value == 0)
        self.flags["N"] = int(bool(value & 0x8000))
        self.flags["C"] = int(bool(carry))
        self.flags["V"] = int(bool(overflow))

    def _logical_flags(self, result):
        value = result & WORD_MASK
        self.flags["Z"] = int(value == 0)
        self.flags["N"] = int(bool(value & 0x8000))
        self.flags["C"] = 0
        self.flags["V"] = 0

    def _read_input(self):
        if self.input_index >= len(self.inputs):
            raise SimulationError("input requested but no input value was provided")
        value = self.inputs[self.input_index]
        self.input_index += 1
        if not isinstance(value, int) or not -32768 <= value <= 65535:
            raise SimulationError("input value is not a valid 16-bit number")
        return value & WORD_MASK

    def step(self):
        if self.halted:
            return
        if not 0 <= self.pc < len(self.program):
            raise SimulationError("program counter left the program")

        instruction = self.program[self.pc]
        opcode = (instruction >> 11) & 0x1F
        name = OPCODE_NAMES.get(opcode)
        if name is None:
            raise SimulationError(f"invalid opcode {opcode:05b}")

        next_pc = self.pc + 1
        rd = (instruction >> 8) & 0x7
        rs1 = (instruction >> 5) & 0x7
        rs2 = (instruction >> 2) & 0x7
        value8 = instruction & 0xFF
        address = value8

        if name == "ADD":
            raw = self.registers[rs1] + self.registers[rs2]
            signed_overflow = (~(self.registers[rs1] ^ self.registers[rs2]) & (self.registers[rs1] ^ raw) & 0x8000) != 0
            self.registers[rd] = raw & WORD_MASK
            self._set_result_flags(raw, raw > WORD_MASK, signed_overflow)
        elif name == "SUB":
            raw = self.registers[rs1] - self.registers[rs2]
            signed_overflow = ((self.registers[rs1] ^ self.registers[rs2]) & (self.registers[rs1] ^ raw) & 0x8000) != 0
            self.registers[rd] = raw & WORD_MASK
            self._set_result_flags(raw, self.registers[rs1] >= self.registers[rs2], signed_overflow)
        elif name in {"AND", "OR", "XOR"}:
            if name == "AND":
                result = self.registers[rs1] & self.registers[rs2]
            elif name == "OR":
                result = self.registers[rs1] | self.registers[rs2]
            else:
                result = self.registers[rs1] ^ self.registers[rs2]
            self.registers[rd] = result
            self._logical_flags(result)
        elif name == "NOT":
            self.registers[rd] = (~self.registers[rs1]) & WORD_MASK
            self._logical_flags(self.registers[rd])
        elif name == "LI":
            self.registers[rd] = value8
            if value8 & 0x80:
                self.registers[rd] |= 0xFF00
            self._logical_flags(self.registers[rd])
        elif name == "LD":
            self.registers[rd] = self.memory[address]
        elif name == "ST":
            self.memory[address] = self.registers[rd]
        elif name in {"JMP", "BEQ", "BNE", "CALL"}:
            target = (instruction >> 3) & 0xFF
            if name == "JMP":
                next_pc = target
            elif name == "BEQ" and self.flags["Z"]:
                next_pc = target
            elif name == "BNE" and not self.flags["Z"]:
                next_pc = target
            elif name == "CALL":
                if self.registers[7] <= 0:
                    raise SimulationError("stack overflow")
                self.memory[self.registers[7]] = next_pc
                self.registers[7] -= 1
                next_pc = target
        elif name == "RET":
            if self.registers[7] >= MEMORY_SIZE - 1:
                raise SimulationError("stack underflow")
            self.registers[7] += 1
            next_pc = self.memory[self.registers[7]]
        elif name == "IN":
            if address != 0:
                raise SimulationError("invalid I/O port")
            self.registers[rd] = self._read_input()
        elif name == "OUT":
            if address != 0:
                raise SimulationError("invalid I/O port")
            self.outputs.append(to_signed(self.registers[rd]))
        elif name == "HALT":
            self.halted = True

        self.pc = next_pc

    def run(self, max_steps=10000):
        steps = 0
        while not self.halted:
            if steps >= max_steps:
                raise SimulationError("maximum instruction count exceeded")
            self.step()
            steps += 1
        return self.outputs


def simulate(program, input_values=None, max_steps=10000):
    machine = Simulator(program, input_values)
    machine.run(max_steps=max_steps)
    return machine


if __name__ == "__main__":
    import argparse
    import sys
    from assembler import AssemblyError, assemble_file

    parser = argparse.ArgumentParser(description="Run a Forge16 source file")
    parser.add_argument("source")
    parser.add_argument(
        "--input", nargs="*", type=int, default=[],
        help="numbers to feed to IN instructions, in order",
    )
    args = parser.parse_args()
    try:
        machine = simulate(assemble_file(args.source), args.input)
    except (AssemblyError, SimulationError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
    for value in machine.outputs:
        print(value)
