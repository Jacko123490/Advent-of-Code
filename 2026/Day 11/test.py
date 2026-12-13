# -*- coding: utf-8 -*-
"""
Day 11 Reference Results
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

type SolutionP1 = Instructions
type SolutionP2 = IDs
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get the set of instructions."""
    return get_instructions(input_file)


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get <Solution>"""
    instructions = get_instructions(input_file)
    return Instruction.reverse_instructions(instructions, 2026)


def get_result_p1(solution: SolutionP1) -> str:
    """Compute the puzzle result using the solution object."""
    return str(Instruction.run_instructions(solution, 2026))


def get_result_p2(solution: SolutionP2) -> str:
    """Compute the puzzle result using the solution object."""
    return str(len(solution))


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d11_input_ref-P1-1.txt"), None, "3545")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, day=11, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d11_input_ref-P1-1.txt"),
         set(int(id) for id in "412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447, \
         448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477, \
         478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507".split(", ")),
         "40")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, day=11, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
