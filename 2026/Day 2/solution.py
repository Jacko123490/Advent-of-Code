# -*- coding: utf-8 -*-
"""
2026 Day 2 Problems
2/12/2026 3:00 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "2/12/2026 3:00 pm"
__version__ = "1.0"
__copyright__ = __author__

from collections.abc import Iterator
from pathlib import Path

type Waypoint = str
type Program = str
type Steps = int
WAYPOINT_SEQ = "roygbv"


# P1 Functions
# -----------------------------------------------------------------------------
def get_program(file: Path) -> Program:
    """Retrieve the program move sequence."""
    with file.open() as f:
        return f.read().strip()


def get_next_waypoint() -> Iterator[Waypoint]:
    """Return an infinite sequence of waypoints."""
    i = 0
    while True:
        yield WAYPOINT_SEQ[i % len(WAYPOINT_SEQ)]
        i += 1


def walk_path(program: Program) -> list[Steps]:
    """Iterate over waypoints according to the given program.
    Returns the number steps taken by each instruction.
    """
    steps = []
    waypoints = get_next_waypoint()
    next(waypoints)  # Use starting position
    for char in program:
        counter = 0
        while True:
            curr_waypoint = next(waypoints)
            counter += 1
            if curr_waypoint == char:
                steps.append(counter)
                break
    return steps


# P2 Functions
# -----------------------------------------------------------------------------
def get_furthest(current: Waypoint) -> Waypoint:
    """Calculate the furthest waypoint from the current one."""
    waypoints = get_next_waypoint()

    # Loop to current position
    curr_waypoint = next(waypoints)
    while curr_waypoint != current:
        curr_waypoint = next(waypoints)

    # Loop to furthest character
    for _ in range(len(WAYPOINT_SEQ) - 1):
        char = next(waypoints)
    return char


def reorganise_program(program: Program) -> Program:
    """Rearrange the available instructions in 'program' to use the most number of steps."""
    new_program = ""
    curr_waypoint = WAYPOINT_SEQ[0]  # Start at first waypoint
    while program:
        # Move all entries for current waypoint from program -> new_program
        #   (These will use the most number of steps out of the remaining entries)
        new_program += curr_waypoint * program.count(curr_waypoint)  # Add to new
        program = program.replace(curr_waypoint, "")  # Remove from old

        # Find the furthest waypoint from current to get the next program entries for
        curr_waypoint = get_furthest(curr_waypoint)
    return new_program


if __name__ == "__main__":
    input_file = Path("inputs/d2_input.txt")
    program = get_program(input_file)

    steps = walk_path(program)
    print(f"P1 Steps: {steps}")
    print(f"D2 P1: {sum(steps)}")  # 3880

    new_program = reorganise_program(program)
    steps = walk_path(new_program)
    print(f"Steps P2: {steps}")
    print(f"D2 P2: {sum(steps)}")  # 6391
