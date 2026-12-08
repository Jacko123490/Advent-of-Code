# -*- coding: utf-8 -*-
"""
Day 2 Reference Results
4/12/2026 10:05 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 10:05 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *
from test_utils import run_test_cases, TestCase

type SolutionP1 = list[Steps]
type SolutionP2 = str
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get steps taken by program."""
    steps = walk_path(get_program(input_file))
    print(f"Steps: {steps}")
    return steps


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get bottom 3 IDs by count"""
    new_program = reorganise_program(get_program(input_file))
    print(f"New Program: {new_program}")
    return new_program


def get_result_p1(solution: SolutionP1) -> str:
    """Compute the puzzle result using the solution object."""
    return str(sum(solution))


def get_result_p2(solution: SolutionP2) -> str:
    """Compute the puzzle result using the solution object."""
    return get_result_p1(walk_path(solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d2_input_ref-P1-1.txt"), [1, 3, 6, 1, 5], "16"),
        (Path("inputs/d2_input_ref-P1-2.txt"), None, "11"),
        (Path("inputs/d2_input_ref-P1-3.txt"), None, "30"),
        (Path("inputs/d2_input_ref-P1-4.txt"), None, "35"),
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, day=2, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d2_input_ref-P2-1.txt"), "rrbbyy", "32"),
        (Path("inputs/d2_input_ref-P2-2.txt"), "rvvvbg", "33"),
        (Path("inputs/d2_input_ref-P2-3.txt"), None, "55"),
        (Path("inputs/d2_input_ref-P2-4.txt"), None, "103"),
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, day=2, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
