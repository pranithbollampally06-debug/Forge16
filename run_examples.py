"""Small proof-of-concept runner for the three Project 1 examples."""

from pathlib import Path

from assembler import assemble_file
from simulator import simulate


def main():
    examples = Path(__file__).parent / "examples"
    for name in ("arithmetic.asm", "loop.asm", "subroutine.asm"):
        machine = simulate(assemble_file(examples / name))
        print(f"{name}: {machine.outputs}")


if __name__ == "__main__":
    main()
