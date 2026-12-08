# -*- coding: utf-8 -*-
"""
Day 1 Reference Results
4/12/2026 9:09 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 9:09 pm"
__version__ = "1.0"
__copyright__ = __author__

from solution import *
from test_utils import run_test_cases, TestCase

type Solution = set[Id]
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get top 3 IDs by count"""
    sorted_ids = sort_ids(get_ids(input_file))
    print(f"Sorted IDs: {sorted_ids}")
    return set(entry[0] for entry in sorted_ids[:3])


def get_p2_soln(input_file: Path) -> Solution:
    """Get bottom 3 IDs by count"""
    sorted_ids = sort_ids(get_ids(input_file))
    print(f"Sorted IDs: {sorted_ids}")
    return set(entry[0] for entry in sorted_ids[-3:])


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return str(prod(solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d1_input_ref.txt"), {76, 57, 43}, "186276")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, day=1, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d1_input_ref.txt"), {45, 78, 55}, "193050")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result, day=1, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
