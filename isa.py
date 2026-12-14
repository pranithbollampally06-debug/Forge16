"""Forge16 instruction definitions and encoding helpers."""

WORD_MASK = 0xFFFF
MEMORY_SIZE = 256
REGISTER_COUNT = 8

OPCODES = {
    "ADD": 0b00000,
    "SUB": 0b00001,
    "AND": 0b00010,
    "OR": 0b00011,
    "XOR": 0b00100,
    "NOT": 0b00101,
    "LI": 0b00110,
    "LD": 0b00111,
    "ST": 0b01000,
    "JMP": 0b01001,
    "BEQ": 0b01010,
    "BNE": 0b01011,
    "CALL": 0b01100,
    "RET": 0b01101,
    "IN": 0b01110,
    "OUT": 0b01111,
    "HALT": 0b10000,
}

OPCODE_NAMES = {value: key for key, value in OPCODES.items()}
REGISTER_NAMES = {f"R{i}": i for i in range(REGISTER_COUNT)}

FORMATS = {
    "ADD": "R", "SUB": "R", "AND": "R", "OR": "R", "XOR": "R",
    "NOT": "U", "LI": "I", "LD": "M", "ST": "M",
    "JMP": "B", "BEQ": "B", "BNE": "B", "CALL": "B",
    "RET": "Z", "IN": "M", "OUT": "M", "HALT": "Z",
}


def encode_r(name, rd, rs1, rs2):
    return (OPCODES[name] << 11) | (rd << 8) | (rs1 << 5) | (rs2 << 2)


def encode_unary(name, rd, rs):
    return (OPCODES[name] << 11) | (rd << 8) | (rs << 5)


def encode_immediate(name, rd, value):
    return (OPCODES[name] << 11) | (rd << 8) | (value & 0xFF)


def encode_memory(name, register, address):
    return (OPCODES[name] << 11) | (register << 8) | address


def encode_branch(name, address):
    return (OPCODES[name] << 11) | (address << 3)


def encode_zero(name):
    return OPCODES[name] << 11


def to_signed(value):
    value &= WORD_MASK
    return value - 0x10000 if value & 0x8000 else value


def format_word(word):
    return f"{word & WORD_MASK:016b}"
