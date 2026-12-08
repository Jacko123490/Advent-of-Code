# -*- coding: utf-8 -*-
"""
Test Utilities
4/12/2026 9:29 pm
@author: Jacob Wilkinson

A collection of utility functions to automate tests against demonstration inputs.

'Solutions' are a more complex data format that can be used to validate operation
solution behaviour better than the single integer output needed to solve the puzzle.
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 9:29 pm"
__version__ = "1.0"
__copyright__ = __author__

from collections.abc import Callable
from pathlib import Path

type TestCase[T] = tuple[Path, T | None, str]  # Single entry with an (input_file, expected_solution, expected_result)
type TestFunc[T] = Callable[[Path], T]  # f(input_file) -> solution
type SolutionValidator[T] = Callable[[T, T], bool]  # f(computed_solution, expected_solution) -> bool
type ResultFunc[T] = Callable[[T], str]  # f(solution) -> result<int>


def run_test_cases[SolutionType](test_cases: list[TestCase[SolutionType]],
                                 test_function: TestFunc[SolutionType],
                                 result_function: ResultFunc[SolutionType],
                                 solution_validator: SolutionValidator[SolutionType] | None = None,
                                 day: int = 0, problem: int = 0,
                                 detailed: bool = False):
    """Run a collection of test cases and evaluate them against a set of expected solutions."""
    print(f"Testing D{day} P{problem}...")
    for i, (file, expected_solution, expected_result) in enumerate(test_cases):
        if detailed:
            print(f"\t* {file.stem}: ({i+1}/{len(test_cases)})")

        # Check Solutions
        solution = test_function(file)
        if expected_solution is not None:
            if solution_validator is None:
                solution_validator = lambda x, y: x == y
            assert solution_validator(solution, expected_solution), \
                f"{file.stem} - Expected Soln: {expected_solution}, Actual Soln: {solution}"
        if detailed:
            print(f"\t\t- Solution: {solution}")

        # Check Results
        result = result_function(solution)
        assert result == expected_result, \
            f"{file.stem} - Expected Result: {expected_result}, Actual Result: {result}"
        if detailed:
            print(f"\t\t- Result: {result}")

    print("\tValid...")
