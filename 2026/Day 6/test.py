# -*- coding: utf-8 -*-
"""
Day 6 Reference Results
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

type SolutionP1 = LightMap
type SolutionP2 = tuple[LightMap, Index]
detailed = True


def get_p1_soln(input_file: Path) -> SolutionP1:
    """Get LightMap from graph"""
    lights = get_lights(input_file)
    map = build_map(lights)
    return reorient_map(map, ((4, np.array((0, 0))), (9, np.array((0, 1))), (1, np.array((1, 0)))))[0]


def get_p2_soln(input_file: Path) -> SolutionP2:
    """Get oriented LightMap from graph"""
    lights = get_lights(input_file)
    map = build_map(lights)
    return reorient_map(map, ((1, np.array((11, 20))), (2, np.array((10, 22))), (3, np.array((12, 20)))))


def get_result_p1(solution: SolutionP1) -> int:
    """Compute the puzzle result using the solution object."""
    return get_center(solution)


def get_result_p2(solution: SolutionP2) -> int:
    """Compute the puzzle result using the solution object."""
    reoriented_map, translation = solution
    return ",".join(str(x) for x in np.argwhere(reoriented_map == 7)[0] + translation)  # Rare case where advent of code requests correct string instead of an integer


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[SolutionP1]] = [
        (Path("inputs/d6_input_ref-P1-1.txt"), np.array([[4, 9, 2], [1, 6, 5], [3, 8, 7]]), 6)
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result_p1, lambda x, y: np.array_equal(x, y),
                   day=6, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[SolutionP2]] = [
        (Path("inputs/d6_input_ref-P1-1.txt"), None, "12,22")  # Rare case where advent of code requests correct string instead of an integer
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result_p2, day=6, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
