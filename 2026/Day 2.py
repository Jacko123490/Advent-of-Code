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

WAYPOINT_SEQ = "roygbv"


def get_next_waypoint() -> Iterator[str]:
    i = 0
    while True:
        yield WAYPOINT_SEQ[i % len(WAYPOINT_SEQ)]
        i += 1


def get_furthest(current: str) -> str:
    waypoints = get_next_waypoint()

    # Loop to current position
    curr_waypoint = next(waypoints)
    while curr_waypoint != current:
        curr_waypoint = next(waypoints)

    # Loop to furthest character
    for _ in range(len(WAYPOINT_SEQ) - 1):
        char = next(waypoints)
    return char


def walk_path(program: str) -> list[int]:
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

# Count numbers of each ID
with open("inputs/d2_input.txt", "r") as file:
    program = file.read().strip()

steps = walk_path(program)
print(f"Steps P1: {steps}")
print(f"D2 P1: {sum(steps)}")  # 3880

# Get sequence of waypoints to work out which instructions gets it the furthest next
new_program = ""
waypoints = get_next_waypoint()
curr_waypoint = WAYPOINT_SEQ[0]

while program:
    new_program += curr_waypoint * program.count(curr_waypoint)
    program = program.replace(curr_waypoint, "")
    curr_waypoint = get_furthest(curr_waypoint)

steps = walk_path(new_program)
print(f"Steps P2: {steps}")
print(f"D2 P2: {sum(steps)}")  # 6391
