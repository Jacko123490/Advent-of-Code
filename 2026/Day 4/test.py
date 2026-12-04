# -*- coding: utf-8 -*-
"""
<Title>
4/12/2026 8:12 pm
@author: Jacob Wilkinson

<Introduction>
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 8:12 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *


def test_P1():
    input = Path("inputs/d4_input_P1-ref.txt")
    barcodes = read_barcodes(input)
    print(barcodes)
    instructions = get_instructions(barcodes)
    solution = [len(instructions) for instructions in instructions]
    print(list(zip(instructions, solution)))
    expected_solution = [3, 2, 5, 4, 1, 1]
    assert solution == expected_solution, f"Expected {expected_solution}, got {solution}"

    print(f"D4 P1: {sum(solution)}")


def test_P2():
    input = Path("inputs/d4_input_P2-ref.txt")
    barcode = read_barcode(input)
    print(barcode)
    instruction = compute_min_sequence(barcode)
    solution = len(instruction)
    print((instruction, solution))
    expected_solution = 16
    assert solution == expected_solution, f"Expected {expected_solution}, got {solution}"

    print(f"D4 P2: {solution}")


test_P1()
test_P2()
