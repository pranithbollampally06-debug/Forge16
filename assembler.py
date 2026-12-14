"""Assembler for the Forge16 assembly language."""

import re
import sys
from dataclasses import dataclass

from isa import (
    FORMATS, MEMORY_SIZE, OPCODES, REGISTER_NAMES,
    encode_branch, encode_immediate, encode_memory, encode_r,
    encode_unary, encode_zero, format_word,
)


class AssemblyError(Exception):
    """Raised when a Forge16 source program is invalid."""


@dataclass
class ParsedLine:
    line_number: int
    text: str
    mnemonic: str
    operands: list[str]


LABEL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _strip_comment(line):
    return line.split(";", 1)[0].strip()


def _parse_register(token, line_number):
    register = REGISTER_NAMES.get(token.upper())
    if register is None:
        raise AssemblyError(f"line {line_number}: invalid register '{token}'")
    return register


def _parse_number(token, line_number, description):
    try:
        return int(token, 0)
    except ValueError as exc:
        raise AssemblyError(
            f"line {line_number}: invalid {description} '{token}'"
        ) from exc


def _parse_source(source):
    labels = {}
    instructions = []
    address = 0

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = _strip_comment(raw_line)
        if not line:
            continue

        if ":" in line:
            label_text, line = line.split(":", 1)
            label = label_text.strip()
            if not LABEL_RE.fullmatch(label):
                raise AssemblyError(f"line {line_number}: invalid label name '{label}'")
            if label.upper() in labels:
                raise AssemblyError(f"line {line_number}: duplicate label '{label}'")
            labels[label.upper()] = address
            line = line.strip()
            if not line:
                continue

        fields = line.split(None, 1)
        mnemonic = fields[0].upper()
        if mnemonic not in OPCODES:
            raise AssemblyError(f"line {line_number}: unknown instruction '{fields[0]}'")

        operand_text = fields[1] if len(fields) == 2 else ""
        operands = [part.strip() for part in operand_text.split(",")] if operand_text else []
        if any(not operand for operand in operands):
            raise AssemblyError(f"line {line_number}: empty operand")
        instructions.append(ParsedLine(line_number, line, mnemonic, operands))
        address += 1

        if address > MEMORY_SIZE:
            raise AssemblyError(
                f"line {line_number}: program is larger than {MEMORY_SIZE} words"
            )

    if not any(line.mnemonic == "HALT" for line in instructions):
        raise AssemblyError("program must contain HALT")
    return labels, instructions


def _require_count(line, expected):
    if len(line.operands) != expected:
        raise AssemblyError(
            f"line {line.line_number}: {line.mnemonic} requires {expected} operands"
        )


def _check_byte(value, line, description):
    if not 0 <= value <= 255:
        raise AssemblyError(
            f"line {line.line_number}: {description} must be 0-255"
        )


def assemble(source):
    labels, instructions = _parse_source(source)
    words = []

    for line in instructions:
        name = line.mnemonic
        fmt = FORMATS[name]

        if fmt == "R":
            _require_count(line, 3)
            words.append(encode_r(name, *[_parse_register(x, line.line_number) for x in line.operands]))
        elif fmt == "U":
            _require_count(line, 2)
            rd = _parse_register(line.operands[0], line.line_number)
            rs = _parse_register(line.operands[1], line.line_number)
            words.append(encode_unary(name, rd, rs))
        elif fmt == "I":
            _require_count(line, 2)
            rd = _parse_register(line.operands[0], line.line_number)
            value = _parse_number(line.operands[1], line.line_number, "immediate")
            if not -128 <= value <= 127:
                raise AssemblyError(f"line {line.line_number}: immediate value must be -128 through 127")
            words.append(encode_immediate(name, rd, value))
        elif fmt == "M":
            _require_count(line, 2)
            if name != "OUT":
                register = _parse_register(line.operands[0], line.line_number)
            else:
                register = _parse_register(line.operands[1], line.line_number)
            address = _parse_number(
                line.operands[0] if name == "OUT" else line.operands[1],
                line.line_number,
                "address/port",
            )
            _check_byte(address, line, "address/port")
            words.append(encode_memory(name, register, address))
        elif fmt == "B":
            _require_count(line, 1)
            target = labels.get(line.operands[0].upper())
            if target is None:
                raise AssemblyError(f"line {line.line_number}: undefined label '{line.operands[0]}'")
            words.append(encode_branch(name, target))
        else:
            _require_count(line, 0)
            words.append(encode_zero(name))

    return words


def assemble_file(path):
    with open(path, encoding="utf-8") as stream:
        return assemble(stream.read())


def write_binary(words, path):
    with open(path, "w", encoding="utf-8") as stream:
        for word in words:
            stream.write(format_word(word) + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Assemble a Forge16 source file")
    parser.add_argument("source")
    parser.add_argument("-o", "--output", default="program.f16b")
    args = parser.parse_args()
    try:
        machine_code = assemble_file(args.source)
    except AssemblyError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
    write_binary(machine_code, args.output)
    print(f"assembled {len(machine_code)} instructions into {args.output}")
