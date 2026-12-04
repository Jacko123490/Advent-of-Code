# -*- coding: utf-8 -*-
"""
Day 4 Reference Results
4/12/2026 8:12 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 8:12 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *
from test_utils import run_test_cases, TestCase

type SolutionP1 = list[str]
type SolutionP2 = str
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get Instruction sequences"""
    barcodes = read_barcodes(input_file)
    print(f"Barcodes: {barcodes}")
    return get_instructions(barcodes)


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get Instruction sequence"""
    barcode = read_barcode(input_file)
    print(f"Barcode: {barcode}")
    return compute_min_sequence(barcode)


def get_result_p1(solution: SolutionP1) -> int:
    """Compute the puzzle result using the solution object."""
    return sum(len(instructions) for instructions in solution)


def get_result_p2(solution: SolutionP2) -> int:
    """Compute the puzzle result using the solution object."""
    return len(solution)


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d4_input_ref-P1-1.txt"), ["rgb", "vr", "o?yv?", "?vbg", "b", "?"], 16)
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, 4, 1, detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d4_input_ref-P2-1.txt"), "rrovbrgog?yy?vro", 16)
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, 4, 2, detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
