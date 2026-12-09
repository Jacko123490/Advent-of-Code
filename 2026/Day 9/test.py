# -*- coding: utf-8 -*-
"""
Day 9 Reference Results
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

type Solution = CircuitBoard
detailed = True


def get_p1_soln(input_file: Path) -> Solution:
    """Get determined board."""
    board = get_board(input_file)
    board.determine_board()
    return board


def get_p2_soln(input_file: Path) -> Solution:
    """Get get filled board."""
    board = get_board(input_file)
    board.fill_board()
    return board


def get_result(solution: Solution) -> str:
    """Compute the puzzle result using the solution object."""
    return str(get_print_time(solution))


def build_board(input: str) -> CircuitBoard:
    """Build a circuit board from a string."""
    board: list[list[Tile | None]] = []
    for line in input.split("\n"):
        board.append([Tile(char) if char != "." else None for char in line.strip()])
    return CircuitBoard(board)


# Tests
# -----------------------------------------------------------------------------
def test_P1():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d9_input_ref-P1-1.txt"),
         build_board(
             """F-7#F7
                L.....
                F..JF.
                L..7..
                F.....
                L-J#LJ"""
         ),
         "290521"),
        (Path("inputs/d9_input_ref-P1-2.txt"),
         build_board(
             """F-7
                |#|
                L-J"""
         ),
         "50104"),
        (Path("inputs/d9_input_ref-P1-3.txt"),
         build_board(
             """F7F-.....7
                |||F..|L..
                ..||FJL-..
                ...LJF-..J
                L..7#L..-7
                F..JF-.F7|
                |F7#L..|||
                |||F...JLJ
                ||||..---7
                LJLJL----J"""
         ),
         "1853455"),
    ]
    run_test_cases(expected_solutions, get_p1_soln, get_result, day=9, problem=1, detailed=detailed)


def test_P2():
    expected_solutions: list[TestCase[Solution]] = [
        (Path("inputs/d9_input_ref-P1-1.txt"),
         build_board(
             """F-7#F7
                L7|FJ|
                FJLJFJ
                L7F7L7
                FJ|L7|
                L-J#LJ"""
         ),
         "662985"),
        (Path("inputs/d9_input_ref-P1-3.txt"),
         build_board(
             """F7F-7F7F-7
                |||FJ||L7|
                ||||FJL-J|
                |LJLJF---J
                L--7#L---7
                F--JF-7F7|
                |F7#L7||||
                |||F7|LJLJ
                |||||L---7
                LJLJL----J"""
         ),
         "2663193"),
    ]
    run_test_cases(expected_solutions, get_p2_soln, get_result, day=9, problem=2, detailed=detailed)


if __name__ == "__main__":
    test_P1()
    test_P2()
