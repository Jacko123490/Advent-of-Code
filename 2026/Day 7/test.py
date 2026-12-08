# -*- coding: utf-8 -*-
"""
Day 7 Reference Results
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

type Solution = Positions
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get the computed set of positions for each variable. (By following instruction dependencies)"""
    instructions = get_instructions(input_file)
    positions: Positions = {}
    shovel = instructions.get_simplest_instruction_by_name("SHOVEL")
    shovel.compute_position(instructions, positions)
    return positions


def get_p2_soln(input_file: Path) -> Solution:
    """Get the computed set of positions for each variable. (Using linear algebra)"""
    instructions = get_instructions(input_file)
    M, b, indices = build_solution_array(instructions)
    solution = solve_solution_array(M, b, indices)
    return solution


def compare_positions(solutiona: Solution, solutionb: Solution) -> bool:
    """Determines if a set of solutions for the position of each variable align."""
    if solutiona.keys() != solutionb.keys():
        return False

    for var, positiona in solutiona.items():
        positionb = solutionb[var]
        if not all(positiona == positionb):
            return False
    return True


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return ",".join(str(x) for x in solution["SHOVEL"])


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    """Test simple solution using direct dependencies to solve system."""
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d7_input_ref-P1-1.txt"),
         {
             "A": np.array([10606, 13707]),
             "B": np.array([10623,13546]),
             "C": np.array([10410,13777]),
             "D": np.array([10501,13717]),
             "E": np.array([10379,13888]),
             "F": np.array([9960,13817]),
             "SHOVEL": np.array([10185,13797]),
         },
         "10185,13797")
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, compare_positions, day=7, problem=1, detailed=detailed)


def test_P2():
    """Test full linear algebra solution to solve equation system.."""
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d7_input_ref-P1-1.txt"),
         {
             "A": np.array([10606, 13707]),
             "B": np.array([10623, 13546]),
             "C": np.array([10410, 13777]),
             "D": np.array([10501, 13717]),
             "E": np.array([10379, 13888]),
             "F": np.array([9960, 13817]),
             "SHOVEL": np.array([10185, 13797]),
         },
         "10185,13797")
    ]  # Test same solution on new method
    run_test_cases(expected_solutions, get_p2_soln, get_result, compare_positions, day=7, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
