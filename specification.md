**Forge16 Language Specification**

**1. Short description**

For my custom language, I chose the name **Forge16**. The name is not meant to
represent anything complicated. I chose it because the language builds a
program from small instructions, and every instruction is 16 bits long.

My goal was to make a language that has the important parts of assembly, but
does not become too large to assemble and simulate for this project. Forge16
supports arithmetic, logic, memory, branches, subroutines, and numeric console
I/O.

**2. Main design choices**

| Part | Choice |
|---|---|
| Word and instruction size | 16 bits |
| Registers | `R0` through `R7` |
| Stack pointer | `R7` |
| Memory | 256 words of 16 bits |
| Valid addresses | 0 through 255 |
| Flags | Zero, negative, carry, overflow |
| I/O | Numeric console input/output on port 0 |
| Labels | Supported with a first assembly pass |
| Stack direction | Downward from address 255 |
| Program ending | `HALT` |
| Implementation language | Python 3 |

Memory is unified, meaning that the same address space is used for the program,
data, and stack. In normal programs, I keep data addresses away from the
instructions so that a store does not overwrite the program accidentally.

**3. Syntax**

Registers are written as `R0` through `R7`, and operands are separated by
commas. Labels start with a letter or underscore and end with a colon. Comments
start with a semicolon.

An example of the syntax:

- `; This is a comment`
- `LI R0, 12`
- `JMP START`
- (blank line)
- `START:`
- `OUT 0, R0`
- `HALT`

Immediate values for `LI` are signed values from `-128` through `127`.
Memory addresses and I/O ports are unsigned values from `0` through `255`.

**4. Instructions**

| Instruction | Syntax | What it does | Flags |
|---|---|---|---|
| `ADD` | `ADD Rd, Rs1, Rs2` | Adds two registers | Z, N, C, V |
| `SUB` | `SUB Rd, Rs1, Rs2` | Subtracts `Rs2` from `Rs1` | Z, N, C, V |
| `AND` | `AND Rd, Rs1, Rs2` | Bitwise AND | Z, N |
| `OR` | `OR Rd, Rs1, Rs2` | Bitwise OR | Z, N |
| `XOR` | `XOR Rd, Rs1, Rs2` | Bitwise XOR | Z, N |
| `NOT` | `NOT Rd, Rs` | Bitwise complement | Z, N |
| `LI` | `LI Rd, value` | Loads a signed immediate value | Z, N |
| `LD` | `LD Rd, address` | Loads memory into a register | None |
| `ST` | `ST Rs, address` | Stores a register in memory | None |
| `JMP` | `JMP label` | Always jumps | None |
| `BEQ` | `BEQ label` | Jumps when Z is 1 | None |
| `BNE` | `BNE label` | Jumps when Z is 0 | None |
| `CALL` | `CALL label` | Saves a return address and jumps | None |
| `RET` | `RET` | Returns from a subroutine | None |
| `IN` | `IN Rd, port` | Reads a number | None |
| `OUT` | `OUT port, Rs` | Prints a number | None |
| `HALT` | `HALT` | Stops the simulator | None |

The zero flag is set when the result is zero. The negative flag uses bit 15 of
the result. Carry is used for unsigned addition, and overflow is used when a
signed arithmetic result is too large or too small for 16 bits.

**5. Binary encoding**

Every instruction is exactly 16 bits. The first five bits are always the
opcode. Unused bits are zero.

| Format | Bit layout | Instructions |
|---|---|---|
| R-type | `opcode[15:11] rd[10:8] rs1[7:5] rs2[4:2] 00` | `ADD`, `SUB`, `AND`, `OR`, `XOR` |
| Unary | `opcode[15:11] rd[10:8] rs[7:5] 00000` | `NOT` |
| Immediate | `opcode[15:11] rd[10:8] value[7:0]` | `LI` |
| Memory | `opcode[15:11] register[10:8] address[7:0]` | `LD`, `ST`, `IN`, `OUT` |
| Branch | `opcode[15:11] address[10:3] 000` | `JMP`, `BEQ`, `BNE`, `CALL` |
| Zero operand | `opcode[15:11] 00000000000` | `RET`, `HALT` |

The opcodes are:

| Instruction | Opcode | Instruction | Opcode |
|---|---|---|---|
| `ADD` | `00000` | `SUB` | `00001` |
| `AND` | `00010` | `OR` | `00011` |
| `XOR` | `00100` | `NOT` | `00101` |
| `LI` | `00110` | `LD` | `00111` |
| `ST` | `01000` | `JMP` | `01001` |
| `BEQ` | `01010` | `BNE` | `01011` |
| `CALL` | `01100` | `RET` | `01101` |
| `IN` | `01110` | `OUT` | `01111` |
| `HALT` | `10000` |  |  |

For example, `LI R0, 12` is encoded as `00110 000 00001100`, or as one
16-bit instruction: `0011000000001100`.

**6. Required example programs**

**Arithmetic**

The program is:

- `LI R0, 12`
- `LI R1, 30`
- `ADD R2, R0, R1`
- `OUT 0, R2`
- `HALT`

Expected output: `42`

**Loop**

The program is:

- `LI R0, 0`
- `LI R1, 1`
- `LI R2, 1`
- `LI R3, 6`
- `LI R5, 0`
- (blank line)
- `LOOP:`
- `ADD R0, R0, R1`
- `ADD R1, R1, R2`
- `SUB R5, R1, R3`
- `BNE LOOP`
- (blank line)
- `OUT 0, R0`
- `HALT`

Expected output: `15`

The loop adds the values 1 through 5. When `R1` becomes 6, the subtraction
sets the zero flag and `BNE` stops looping.

**Subroutine**

The program is:

- `LI R0, 7`
- `LI R1, 8`
- `CALL ADD_NUMBERS`
- `OUT 0, R2`
- `HALT`
- (blank line)
- `ADD_NUMBERS:`
- `ADD R2, R0, R1`
- `RET`

Expected output: `15`

`CALL` places the return address on the stack. `RET` takes that address back
off the stack and continues the main program.

**7. Errors the assembler or simulator should report**

- Unknown instruction
- Invalid register
- Wrong number of operands
- Immediate value outside `-128` through `127`
- Address or port outside `0` through `255`
- Undefined label
- Duplicate label
- Invalid label name
- Stack underflow or overflow
- Program missing `HALT`
- Invalid opcode or invalid 16-bit instruction

The error messages include the line number when the problem is in the source
file. For example, these are the messages for an invalid register, an
out-of-range immediate, and an undefined label:

- `line 1: invalid register 'R9'`
- `line 1: immediate value must be -128 through 127`
- `line 1: undefined label 'MISSING'`

**8. Testing plan**

The initial tests check the three required examples, input/output, negative
values, branches, logic operations, memory, labels, subroutines, stack errors,
instruction size, and unique opcodes. The tests also include invalid register,
duplicate label, undefined label, missing `HALT`, and out-of-range immediate
cases.

The files for the implementation are:

- `isa.py` for opcodes and encoding helpers
- `assembler.py` for parsing and machine-code generation
- `simulator.py` for execution
- `tests.py` for automated tests
