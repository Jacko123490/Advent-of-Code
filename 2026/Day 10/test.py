# -*- coding: utf-8 -*-
"""
Day 10 Reference Results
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

type Solution = list[list[Instructions]]
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get instructions for all regions."""
    regions = get_regions(input_file)
    return compute_all_instructions(regions)


def get_p2_soln(input_file: Path) -> Solution:
    """Get <Solution>"""
    pass


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return str(m.prod(sum(len(instruction)
                          for instruction in region_instructions)
                      for region_instructions in solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d10_input_ref-P1-1.txt"), [
            ["DDDDRRRR", "RRRRDDDD", "DDDDRRUURRDD"],
            ["DDRRRRDD", "DDDDRRRR", "DDDDRRRR", "RRRRDDLLDDRR"],
            ["DDDDRRDDRRRR", "DDDDDDRRRRUULLUURRRRDDDD", "RRDDRRRRDDDD"],
        ], "48384")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, day=10, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d10_input_ref-P2-1.txt"), None, "")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result, day=10, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
