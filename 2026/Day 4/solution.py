# -*- coding: utf-8 -*-
"""
Day 4 Solutions
4/12/2026 7:42 pm
@author: Jacob Wilkinson

<Introduction>
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 7:42 pm"
__version__ = "1.0"
__copyright__ = __author__

from pathlib import Path

type Charset = dict[str, set[int]]  # (char, indices)
type Barcode = tuple[int, Charset]  # (len, character positions)


def read_barcodes(file: Path) -> list[Barcode]:
    """Parse an input and convert it to a sequence of barcodes."""
    with file.open() as file:
        return [generate_barcode(line.strip()) for line in file]


def read_barcode(file: Path) -> Barcode:
    """Parse an input and convert it to a single large barcode."""
    with file.open() as file:
        lines = [line.strip() for line in file]
    return generate_barcode("".join(lines))


def generate_barcode(line: str) -> Barcode:
    """Read a barcode line into an object."""
    length = len(line)
    charset: Charset = {}
    for i, char in enumerate(line):
        if char in charset:
            charset[char].add(i)
        else:
            charset[char] = {i}
    return length, charset


def mod_charset(charset: Charset, n: int) -> Charset:
    """Compute the modulo indices for the current charset"""
    new_charset: Charset = {char: set(i % n for i in indices) for char, indices in charset.items()}
    new_charset.pop("?", None)  # We can ignore wildcards in subsequences, they dont cause conflicts
    return new_charset


def compute_min_sequence(barcode: Barcode) -> str:
    """Compute the minimum repeatable sequence to reproduce the barcode"""
    charset = barcode[1]
    for seq_len in range(1, barcode[0] + 1):
        # Get modulo subset to work out where characters must appear in subsequence
        subset = mod_charset(charset, seq_len)

        # Check for character conflicts, if none then a valid repeatable sequence can be constructed
        seq_check = set()
        for indices in subset.values():
            if seq_check & indices:
                break
            else:
                seq_check.update(indices)
        else:
            # Construct sequence
            sequence = ["?"] * seq_len
            for char, indices in subset.items():
                for index in indices:
                    sequence[index] = char
            return "".join(sequence)
    raise Exception("Could not compute sequence. Should not reach.")


def get_instructions(barcodes: list[Barcode]) -> list[str]:
    """Parse a set of barcodes into a set of instructions to parse."""
    return [compute_min_sequence(barcode) for barcode in barcodes]


input = Path("inputs/d4_input.txt")
barcodes = read_barcodes(input)
# print(barcodes)
instructions = get_instructions(barcodes)
solution = [len(instructions) for instructions in instructions]
# print(list(zip(instructions, solution)))
print(f"D4 P1: {sum(len(instructions) for instructions in instructions)}")  # 7960

# Repeat solution with single large input
barcode = read_barcode(input)
# print(barcode)
instruction = compute_min_sequence(barcode)
solution = len(instruction)
# print((instruction, solution))
print(f"D4 P2: {solution}")  # 1681
