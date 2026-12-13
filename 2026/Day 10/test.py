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

type SolutionP1 = list[list[Instructions]]
type SolutionP2 = list[Instructions]
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get instructions for all regions."""
    regions = get_regions(input_file)
    return compute_all_individual_instructions(regions)


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get <Solution>"""
    regions: list[LinkedRegion] = [LinkedRegion(graphs) for graphs in get_regions(input_file, DenseGraph)]
    return compute_all_linked_instructions(regions)


def get_result_p1(solution: SolutionP1) -> str:
    """Compute the puzzle result using the solution object."""
    return str(m.prod(sum(len(instruction)
                          for instruction in region_instructions)
                      for region_instructions in solution))


def get_result_p2(solution: SolutionP2) -> str:
    """Compute the puzzle result using the solution object."""
    return str(m.prod(len(instruction) for instruction in solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d10_input_ref-P1-1.txt"), [
            ["DDDDRRRR", "RRRRDDDD", "DDDDRRUURRDD"],
            ["DDRRRRDD", "DDDDRRRR", "DDDDRRRR", "RRRRDDLLDDRR"],
            ["DDDDRRDDRRRR", "DDDDDDRRRRUULLUURRRRDDDD", "RRDDRRRRDDDD"],
        ], "48384")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, day=10, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d10_input_ref-P1-1.txt"), [
            "RRRRDLLLLDDDDRRUURRDD",
            "DDRRRRDDLLDRDRRR",
            "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD",
        ], "11424")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, day=10, problem=2, detailed=detailed)

    ['RRRRDLLLLDDDDRRUURRDD', 'DDRRRRDDLLDRDRRR', 'RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD']
    ['RRRRDLLLLDDDDRRUURRDD', 'DDRRRRDDLLDRRDRR', 'RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD']


if __name__ == "__main__":
    test_P1()
    test_P2()
