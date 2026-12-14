"""Run the two nontrivial Module 3 demonstrations."""

from assembler import assemble_file
from simulator import simulate


CASES = [
    ("input_sum.asm", [12, -4, 9], [17]),
    ("fibonacci.asm", [], [21]),
]


for filename, inputs, expected in CASES:
    path = f"examples/{filename}"
    actual = simulate(assemble_file(path), inputs).outputs
    print(f"{filename}")
    print(f"  input:    {inputs if inputs else '(none)'}")
    print(f"  expected: {expected}")
    print(f"  actual:   {actual}")
    print(f"  result:   {'PASS' if actual == expected else 'FAIL'}")
