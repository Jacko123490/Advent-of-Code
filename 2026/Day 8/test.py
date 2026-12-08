# -*- coding: utf-8 -*-
"""
Day 8 Reference Results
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

type SolutionP1 = tuple[Sequence, int, int]
type SolutionP2 = tuple[str, list[int]]
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get the solution sequence."""
    seed, start, length = get_seed(input_file)
    return generate_sequence(seed, start + length), start, length


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get the solution sequence."""
    seed, start, length = get_seed(input_file)
    start += 100000000000000
    return seed, fold_back_sequence(seed, start, length)


def get_result_p1(solution: SolutionP1) -> str:
    """Compute the puzzle result using the solution object."""
    sequence, start, length = solution
    return sequence[(start - 1):(start - 1) + length]


def get_result_p2(solution: SolutionP2) -> str:
    """Compute the puzzle result using the solution object."""
    seed, indices = solution
    return "".join(seed[i] for i in indices)


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d8_input_ref-P1-1.txt"),
         ("abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc", 60, 8),
         "dceacbed")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, day=8, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d8_input_ref-P1-1.txt"), None, "edebcaac")
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, day=8, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
