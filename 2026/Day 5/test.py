# -*- coding: utf-8 -*-
"""
Day 5 Reference Results
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *
from test_utils import run_test_cases, TestCase

type Solution = set[Display]
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get possible displays"""
    buttons = get_buttons(input_file)
    return press_buttons(buttons)


def get_p2_soln(input_file: Path) -> Solution:
    """Get possible displays"""
    buttons = get_buttons(input_file)
    return press_all_buttons(buttons)


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return str(sum(solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d5_input_ref-P1-1.txt"),
         {0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999}, "4268")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, day=5, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d5_input_ref-P1-1.txt"), None, "35332647")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result, day=5, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
