# -*- coding: utf-8 -*-
"""
Day 3 Reference Results
4/12/2026 11:04 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:04 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *
from test_utils import run_test_cases, TestCase

type Solution = int
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get number of squares in field."""
    trees = get_trees(input_file)
    print(print_field(trees))
    return count_straight_squares(trees)


def get_p2_soln(input_file: Path) -> Solution:
    """Get number of squares in field."""
    trees = get_trees(input_file)
    print(print_field(trees))
    return count_rotated_squares(trees)


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return str(solution)


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d3_input_ref-P1-1.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P1-2.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P1-3.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P1-4.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P1-5.txt"), None, "2"),
        (Path("inputs/d3_input_ref-P1-6.txt"), None, "2"),
        (Path("inputs/d3_input_ref-P1-7.txt"), None, "2"),
        (Path("inputs/d3_input_ref-P1-8.txt"), None, "2"),
        (Path("inputs/d3_input_ref-P1-9.txt"), None, "5"),
        (Path("inputs/d3_input_ref-P1-10.txt"), None, "30"),
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, day=3, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d3_input_ref-P2-1.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P2-2.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P2-3.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P2-4.txt"), None, "1"),
        (Path("inputs/d3_input_ref-P2-5.txt"), None, "6"),
        (Path("inputs/d3_input_ref-P2-6.txt"), None, "6"),
        (Path("inputs/d3_input_ref-P2-7.txt"), None, "5"),
        (Path("inputs/d3_input_ref-P2-8.txt"), None, "196"),
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result, day=3, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
