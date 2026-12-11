# -*- coding: utf-8 -*-
"""
2026 Day <N> Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

import math as m
import itertools
from collections.abc import Iterator
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

type TileLabel = Literal["#", "|", "-", "F", "7", "L", "J"]
type Index = tuple[int, int]
type Direction = Literal["u", "d", "l", "r"]
type Directions = set[Direction]
type FreeRegion = dict[Index, tuple[Direction | None, list[Direction]]]
type FilledRegion = dict[Index, Tile]

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
PURPLE = "\033[35m"
BOLD = "\033[1m"
RESET = "\033[0m"


# P1 Functions
# -----------------------------------------------------------------------------
@dataclass
class CircuitBoard:
    """Representation of the circuit board grid."""
    board: list[list[Tile | None]]
    debug: bool = False

    def __str__(self) -> str:
        return "\n".join("".join(tile.label if tile is not None else "." for tile in row) for row in self.board)

    def __eq__(self, value: object) -> bool:
        if isinstance(value, CircuitBoard):
            return self.board == value.board
        return False

    def __getitem__(self, item: Index) -> Tile | None:
        return self.board[item[0]][item[1]]

    def __setitem__(self, item: Index, value: Tile | None):
        self.board[item[0]][item[1]] = value

    def __iter__(self) -> Iterator[tuple[Tile | None, Index]]:
        for i, row in enumerate(self.board):
            for j, tile in enumerate(row):
                yield tile, (i, j)

    def __len__(self) -> int:
        return sum(len(row) for row in self.board)

    # Indexing
    def get_neighbor(self, index: Index, direction: Direction) -> tuple[Tile | None, Index]:
        """Retrieve the tile in a direction from 'index'."""
        match direction:
            case "u": index = (index[0] - 1, index[1])
            case "d": index = (index[0] + 1, index[1])
            case "l": index = (index[0], index[1] - 1)
            case "r": index = (index[0], index[1] + 1)
            case _:
                raise ValueError(f"Unknown direction {direction}")
        return self[index], index

    def get_neighbors(self, index) -> Iterator[tuple[Direction, Index, Tile | None]]:
        """Return all positions adjacent to the provided index."""
        if index[0] > 0:
            neighbor_index = (index[0] - 1, index[1])
            yield "u", neighbor_index, self[neighbor_index]
        if index[0] < len(self.board) - 1:
            neighbor_index = (index[0] + 1, index[1])
            yield "d", neighbor_index, self[neighbor_index]
        if index[1] > 0:
            neighbor_index = (index[0], index[1] - 1)
            yield "l", neighbor_index, self[neighbor_index]
        if index[1] < len(self.board[0]) - 1:
            neighbor_index = (index[0], index[1] + 1)
            yield "r", neighbor_index, self[neighbor_index]

    # Solution Methods
    def get_connections(self, index: Index) -> tuple[Directions, Directions]:
        """Returns all possible connections at 'index'.
        Any square with more than 2 required directions cannot be filled.

        :returns: (enforced_connections, free_connections)
        """
        free_directions: Directions = set()
        enforced_directions: Directions = set()
        for direction, neighbor_index, tile in self.get_neighbors(index):
            if tile is None:  # Empty neighbours can take a connection
                free_directions.add(direction)
            elif direction in tile.i_ports():  # Neighbours can connect if the inverse points in the same direction
                enforced_directions.add(direction)

        if len(enforced_directions) > 2:
            raise Exception(f"Index: {index} is over-constrained. Needs Connections: {enforced_directions}")
        return enforced_directions, free_directions

    def determine_tile(self, index: Index) -> bool:
        """Fill in an empty tile at 'index' if it can be determined."""
        enforced_directions, free_directions = self.get_connections(index)

        # Check if there are any required tiles
        if len(enforced_directions) == 2:
            if tile := Tile.from_directions(enforced_directions):
                self[index] = tile
                return True
            else:
                return False
        else:
            free_directions.update(enforced_directions)

        # Check if available positions enforce a trace
        if tile := Tile.from_directions(free_directions):
            self[index] = tile
            return True
        else:
            return False

    def determine_board(self):
        """Fill in all the empty spaces in the board which can be directly determined."""
        filled_entries = True
        while filled_entries:
            # We know whole board is determined if we search through without adding anything
            filled_entries = False

            # Check if each tile can be filled
            for tile, index in self:
                if tile is None and self.determine_tile(index):
                    filled_entries = True

    # P2 Functions
    # -----------------------------------------------------------------------------
    def build_region(self, index) -> FreeRegion:
        """Given a starting index, determine the contiguous region of connected free space."""
        region: FreeRegion = {}
        next_spots = {index}
        while next_spots:
            index = next_spots.pop()
            enforced, free = self.get_connections(index)

            # Theoretically these should be enforced by 'self.determine_board()'
            assert len(enforced) < 2, \
                ("Determined board shouldn't have any tiles enforced by more than 1 adjacent tile. "
                 f"Instead got: {enforced} at Index: {index}")
            if len(enforced) == 1:
                assert len(free) > 0, \
                    ("Tile with one enforced position needs at least 1 free position to connect."
                     f"Enforced: {enforced}, Free: {free} at Index: {index}")
            elif len(enforced) == 0:
                assert len(free) > 1, \
                    ("Tile needs at least 2 free positions to connect."
                     f"Free: {free} at Index: {index}")

            region[index] = (next(iter(enforced)) if enforced else None, list(free))

            for direction, neighbor_index, tile in self.get_neighbors(index):
                if tile is None and neighbor_index not in region:
                    next_spots.add(neighbor_index)
        return region

    def get_empty_regions(self) -> Iterator[FreeRegion]:  # {index: (enforced, free)}
        """Successively retrieve each contiguous section on the board."""
        returned_indices: set[Index] = set()
        for tile, index in self:
            if tile is None and index not in returned_indices:
                region = self.build_region(index)
                yield region
                returned_indices.update(region)

    def can_place(self, test_region: dict[Index, Tile], index: Index, tile: Tile) -> bool:
        """Check if a tile can be placed, given a partial 'test_region' placement."""
        for direction, neighbor_index, neighbor_tile in self.get_neighbors(index):
            if neighbor_index in test_region:
                if (direction in test_region[neighbor_index].i_ports()  # Neighbour is pointing in
                        and not (direction in tile.ports)):  # Tile should be pointing out
                    return False
                if (direction not in test_region[neighbor_index].i_ports()  # Neighbour is not pointing in
                        and not (direction not in tile.ports)):  # Tile should not be pointing out
                    return False
        return True

    def get_region_fills(self, region: FreeRegion) -> list[FilledRegion]:
        """Fill in an empty region on the board."""
        filled_regions = []
        test_region: dict[Index, Tile] = {}
        states: dict[Index, list[int]] = {index: [0] if enforced else [0, 1]
                                          for index, (enforced, free) in region.items()}  # Track which connections to check next

        # Iterate through region and test tiles that can fit, saving any valid solutions found
        #   Depth-first search to fill region as fast as possible, then step back to search other options
        index_list = sorted(region.items(), key=lambda tile: (0 if tile[1][0] else 1, len(tile[1][1])))
        i = 0
        if self.debug:
            print("Filling empty region...")
            print_region(self, region, test_region)
        while i < len(index_list):
            # All options should be exhausted once the system steps back through a full state in each entry
            if i < 0:
                if self.debug:
                    print("All solutions found...")
                break

            index, (enforced, free) = index_list[i]
            state = states[index]

            # If all tile variations have been checked reset this tile state,
            #   then step back to check other variations of the previous tile
            if state[-1] >= len(free):
                i -= 1
                prev_index = index_list[i][0]
                if self.debug:
                    print(f"Options checked, step back to i={i}.")
                    print_region(self, region, test_region, prev_index, False)
                if prev_index in test_region:
                    test_region.pop(prev_index)
                states[index] = [0] if enforced else [0, 1]
                continue

            # Generate next tile to test
            directions: Directions
            if enforced:
                directions = {enforced, free[state[0]]}
                state[0] += 1  # Increment state to test next tile
            else:
                directions = {free[state[0]], free[state[1]]}
                # Increment state to test next tile
                if state[0] >= state[1]:  # If first direction runs into second
                    state[1] += 1  # Increment second direction
                    state[0] = 0  # Reset First direction
                else:
                    state[0] += 1  # Increment first direction

            # Add tile to test region
            if tile := Tile.from_directions(directions):
                if self.debug:
                    print(f"Trying {index}: {tile}")
                if self.can_place(test_region, index, tile):
                    test_region[index] = tile
                    i += 1
                    if self.debug:
                        print(f"Placed, moving to i={i}")
                        print_region(self, region, test_region, index, True)
                else:
                    if self.debug:
                        print_region(self, region, test_region, index, None)

            # Add solution to list
            if len(test_region) == len(region):
                if self.debug:
                    print("Solution found, adding to list...")
                    print_region(self, region, test_region)
                filled_regions.append(deepcopy(test_region))

                # Revert step forward made by placing last tile
                i -= 1
                if index in test_region:
                    test_region.pop(index)

        return filled_regions

    def get_walked_path(self, start: Index) -> set[Index]:
        """Walk the path created by the board and check if the whole board was walked."""
        path: set[Index] = set()
        index: Index = start
        step_direction = Tile.flip_direction(next(iter(self[start].i_ports())))
        while index not in path:
            # Update previous variables
            path.add(index)

            # Calculate next step
            directions = deepcopy(self[index].ports)
            directions.remove(Tile.flip_direction(step_direction))
            step_direction = next(iter(directions))  # Set new direction
            tile, index = self.get_neighbor(index, step_direction)

            assert tile is not None, \
                f"Stepping {step_direction} to empty tile: {index}"
            assert step_direction in tile.i_ports(), \
                f"Stepping {step_direction} to tile {tile}: {index}, does not connect."
        return path

        # board_locations = set(index for tile, index in self if tile is not None and len(tile.ports) > 0)  weird generator error using self.__iter()?
        board_locations = set((i, j) for i in range(len(self.board)) for j in range(len(self.board[i])))
        return set(path) == board_locations

    def get_all_paths(self) -> list[set[Index]]:
        """Get all walkable paths on this board."""
        paths: list[set[Index]] = []
        for tile, index in self:
            if not any(index in path for path in paths):
                paths.append(self.get_walked_path(index))
        return paths

    def fill_board(self):
        """Fill in all the remaining empty spaces in the board."""
        self.determine_board()

        # Get solution fills for each empty region onn the board
        solution_set: list[tuple[FreeRegion, list[FilledRegion]]] = []
        for region in self.get_empty_regions():
            if False:
                self.debug = True
            solution_set.append((region, self.get_region_fills(region)))
            self.debug = False
        empty_solutions = [region for region, solutions in solution_set if len(solutions) == 0]
        assert not empty_solutions, f"Could not locate solutions for regions: {empty_solutions}"

        # Iterate through region solutions and find continuous path
        solution_lists = sorted([solution for region, solution in solution_set], key=lambda solution: len(solution))
        states = [0 for _ in solution_lists]
        # for i, solutions in enumerate(itertools.product(*[solutions[1] for solutions in solution_set])):
        while True:
            # Fill all regions according to the current solution state
            for state, solutions in zip(states, solution_lists):
                solution = solutions[state]
                # Fill solution
                for index, tile in solution.items():
                    self[index] = tile



            # Check if valid
            if i % 10000 == 0:
                print(f"Checking combo: {i}/{region_combinations}")
            if self.get_walked_path():
                print("Solution found...")
                return


class Tile:
    """Representation of a trace tile on a circuit board."""
    label: TileLabel
    ports: Directions

    def __init__(self, char: TileLabel) -> None:
        self.label = char
        match char:
            case "#": self.ports = set()
            case "|": self.ports = {"u", "d"}
            case "-": self.ports = {"l", "r"}
            case "F": self.ports = {"d", "r"}
            case "7": self.ports = {"d", "l"}
            case "L": self.ports = {"u", "r"}
            case "J": self.ports = {"u", "l"}
            case _:
                raise ValueError(f"Unknown character: {char}")

    @staticmethod
    def from_directions(directions: Directions) -> Tile | None:
        """Create a tile from the pair of directions that it must connect."""
        match directions:
            case set(s) if s == set(""): return Tile("#")
            case set(s) if s == set("ud"): return Tile("|")
            case set(s) if s == set("lr"): return Tile("-")
            case set(s) if s == set("dr"): return Tile("F")
            case set(s) if s == set("dl"): return Tile("7")
            case set(s) if s == set("ur"): return Tile("L")
            case set(s) if s == set("ul"): return Tile("J")
            case _:
                return None

    def __str__(self) -> str:
        return self.label

    def __repr__(self) -> str:
        return f"Tile('{self.label}')"

    def __eq__(self, value: object) -> bool:
        if isinstance(value, Tile):
            return self.label == value.label
        return False

    @staticmethod
    def flip_direction(direction: Direction) -> Direction:
        """Reverse the direction of a character"""
        match direction:
            case "u": return "d"
            case "d": return "u"
            case "l": return "r"
            case "r": return "l"
            case _:
                raise ValueError(f"Unknown direction {direction}")

    def i_ports(self) -> Directions:
        """Return the ports of this tile inverted."""
        return {self.flip_direction(char) for char in self.ports}


def get_board(file: Path) -> CircuitBoard:
    """Retrieve the damaged circuit board."""
    board: list[list[Tile | None]] = []
    with file.open() as f:
        for line in f:
            board.append([Tile(char) if char != "." else None for char in line.strip()])
    return CircuitBoard(board)


def trace_print_time(char: TileLabel) -> int:
    """Compute the time taken to print a trace tile."""
    match char:
        case "#": return 0
        case "|": return 2
        case "-": return 3
        case "F": return 5
        case "7": return 7
        case "L": return 11
        case "J": return 13
        case _:
            raise ValueError(f"Unknown character {char}")


def get_print_time(board: CircuitBoard) -> int:
    """Compute the print time of a circuit board."""
    sum = 0
    for tile, index in board:
        if tile is not None:
            sum += trace_print_time(tile.label) * (1 + index[0] + index[1] * 1000)
    return sum


def print_region(board: CircuitBoard, region: FreeRegion, test_region: dict[Index, Tile],
                 placed_character: Index | None = None, added: bool | None = True):
    min_rows = max(0, min(index[0] for index in region) - 1)
    max_rows = min(len(board.board) - 1, max(index[0] for index in region) + 1)
    min_cols = max(0, min(index[1] for index in region) - 1)
    max_cols = min(len(board.board[0]) - 1, max(index[1] for index in region) + 1)
    PLACEMENT_HIGHLIGHT = f"{BOLD}{PURPLE}" if added is None else f"{BOLD}{BLUE}" if added else f"{BOLD}{RED}"

    array = []
    for i in range(min_rows, max_rows+1):
        row = []
        array.append(row)
        for j in range(min_cols, max_cols+1):
            index = (i, j)
            # Define colour of placed character
            prepend = ""
            if index == placed_character:
                prepend = PLACEMENT_HIGHLIGHT

            # Work out which character to add
            if index in test_region:
                row.append(f"{GREEN}{prepend}{test_region[index].label}{RESET}")
            elif index in region:
                row.append(f"{YELLOW}{prepend}?{RESET}")
            else:
                row.append(board[index].label if board[index] else ".")
    print("\n" + "\n".join("".join(col for col in row) for row in array))


if __name__ == "__main__":
    input_file = Path("inputs/d9_input.txt")
    board = get_board(input_file)

    board.determine_board()
    print(f"Board: {board}")
    print(f"D9 P1: {get_print_time(board)}")  # 7875755811

    board = get_board(input_file)
    board.fill_board()
    print(f"Board: {board}")
    print(f"D9 P2: {get_print_time(board)}")  # <result>
