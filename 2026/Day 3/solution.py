# -*- coding: utf-8 -*-
"""
2026 Day 3 Problems
4/12/2026 6:20 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 6:20 pm"
__version__ = "1.0"
__copyright__ = __author__

from pathlib import Path

type TreePos = tuple[int, int]
type TreeSet = list[TreePos]


def collect_puzzle(file: Path) -> TreeSet:
    """Convert a tree array into a list of trees."""
    trees = []
    with file.open("r") as f:
        for row, line in enumerate(f.readlines()):
            line = line.strip()
            for col, char in enumerate(line):
                if char == "#":
                    trees.append((row, col))
    return trees


def print_puzzle(puzzle: TreeSet) -> str:
    """Print a puzzle with trees."""
    line = "." * max(tree[1] for tree in puzzle)
    lines = [line for _ in range(max(tree[0] for tree in puzzle) + 1)]
    for row, col in puzzle:
        lines[row] = lines[row][:col] + "#" + lines[row][col + 1:]
    return "\n".join(lines)


def count_straight_squares_from_root(trees: TreeSet, root: TreePos) -> int:
    """Counts squares which can be formed from root.
    Only considers squares formed from root at top left to avoid double counting.
    """
    count = 0
    squares = []
    root_row, root_col = root
    for row, col in trees:
        # Check each tree in same row and try to form a square
        if row == root_row and col > root_col:
            size = col - root_col

            # Make trees to check at each corner
            orthogonal_tree: TreePos = (root_row + size, root_col)
            diagonal_tree: TreePos = (root_row + size, root_col + size)

            # If all 4 corners exist then a square exists
            if orthogonal_tree in trees and diagonal_tree in trees:
                count += 1
                square = [root, (row, col), diagonal_tree, orthogonal_tree]
                squares.append(square)
    return count


def count_straight_squares(puzzle: TreeSet) -> int:
    """Count squares which can be formed from each tree orthogonally."""
    return sum(count_straight_squares_from_root(puzzle, tree) for tree in puzzle)

test_cases = [
    (Path("inputs/d3_input_P1-1.txt"), 1),
    (Path("inputs/d3_input_P1-2.txt"), 1),
    (Path("inputs/d3_input_P1-3.txt"), 2),
    (Path("inputs/d3_input_P1-4.txt"), 2),
    (Path("inputs/d3_input_P1-5.txt"), 2),
    (Path("inputs/d3_input_P1-6.txt"), 5),
    (Path("inputs/d3_input_P1-7.txt"), 30),
]
for puzzle_input, expected_output in test_cases:
    puzzle = collect_puzzle(puzzle_input)
    result = count_straight_squares(puzzle)
    assert result == expected_output, f"Expected {expected_output} squares in puzzle, instead got {result}:\n{puzzle}\n"

puzzle = collect_puzzle(Path("inputs/d3_input.txt"))
# print(puzzle)
print(f"D3 P1: {count_straight_squares(puzzle)}")  # 347


def sub(a: TreePos, b: TreePos) -> TreePos:
    """return a-b"""
    return a[0] - b[0], a[1] - b[1]


def add(a: TreePos, b: TreePos) -> TreePos:
    """return a-b"""
    return a[0] + b[0], a[1] + b[1]


def rot(a: TreePos) -> TreePos:
    """return a rotated clockwise"""
    return a[1], -a[0]


def count_rotated_squares_from_root(trees: TreeSet, root: TreePos) -> int:
    """Counts squares which can be formed from root, allowing rotations.
    To avoid double counting, only checks squares which can be formed using
    the trees in the lower-right quadrant of this root.

    Works out square by forming vector with tree in lower-right quadrant
    and rotating this vector to determine other positions.
    """
    count = 0
    squares = []
    root_row, root_col = root
    for tree in trees:
        # Check each tree in lower-right quadrant and try to form a square
        if tree[0] >= root_row and tree[1] > root_col:
            vec = sub(tree, root)
            orth_vec = rot(vec)

            # Make trees to check at each corner
            orthogonal_tree = add(root, orth_vec)
            diagonal_tree = add(orthogonal_tree, vec)

            # If all 4 corners exist then a square exists
            if orthogonal_tree in trees and diagonal_tree in trees:
                count += 1
                square = [root, tree, diagonal_tree, orthogonal_tree]
                squares.append(square)
    return count


def count_rotated_squares(puzzle: TreeSet) -> int:
    """Count squares which can be formed from each tree including rotations."""
    return sum(count_rotated_squares_from_root(puzzle, tree) for tree in puzzle)


test_cases = [
    (Path("inputs/d3_input_P2-2.txt"), 1),
    (Path("inputs/d3_input_P2-3.txt"), 1),
    (Path("inputs/d3_input_P2-3.txt"), 1),
    (Path("inputs/d3_input_P2-4.txt"), 1),
    (Path("inputs/d3_input_P2-5.txt"), 6),
    (Path("inputs/d3_input_P2-6.txt"), 6),
    (Path("inputs/d3_input_P2-7.txt"), 5),
    (Path("inputs/d3_input_P2-8.txt"), 196),
]
for puzzle_input, expected_output in test_cases:
    puzzle = collect_puzzle(puzzle_input)
    result = count_rotated_squares(puzzle)
    assert result == expected_output, (f"Expected {expected_output} squares in puzzle, instead got {result}:"
                                       f"\n{puzzle}\n{print_puzzle(puzzle)}\n")

puzzle = collect_puzzle(Path("inputs/d3_input.txt"))
# print(puzzle)
print(f"D3 P2: {count_rotated_squares(puzzle)}")  # 1579
