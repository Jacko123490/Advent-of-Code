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

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

type TileLabel = Literal["#", "|", "-", "F", "7", "L", "J"]
type Index = tuple[int, int]
type Direction = Literal["u", "d", "l", "r"]
type Directions = set[Direction]
type FreeRegion = dict[Index, tuple[Direction | None, list[Direction]]]


# P1 Functions
# -----------------------------------------------------------------------------
@dataclass
class CircuitBoard:
    """Representation of the circuit board grid."""
    board: list[list[Tile | None]]

    def __str__(self) -> str:
        return "\n" + "\n".join("".join(tile.label if tile is not None else "." for tile in row) for row in self.board)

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

    # Indexing
    def get_neighbor(self, index: Index, direction: Direction) -> tuple[Tile | None, Index]:
        """Retrieve the tile in a direction from 'index'."""
        match direction:
            case "u": index = (index[0], index[1] - 1)
            case "d": index = (index[0], index[1] + 1)
            case "l": index = (index[0] - 1, index[1])
            case "r": index = (index[0] + 1, index[1])
            case _:
                raise ValueError(f"Unknown direction {direction}")
        return self[index], index

    def get_neighbors(self, index) -> Iterator[tuple[Direction, Index, Tile | None]]:
        """Return al positions adjacent to the provided index."""
        neighbors = {}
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
    def get_empty_space(self) -> Index | None:
        """Retrieve the next empty space on the board."""
        for tile, index in self:
            if tile is None:
                return index
        return None

    def build_region(self, index) -> FreeRegion:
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
        """Successively retrieve contiguous sections on the board until it is full."""
        while True:
            if index := self.get_empty_space():
                yield self.build_region(index)
            else:
                break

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

    def fill_region(self, region: FreeRegion):
        """Fill in an empty region on the board."""
        test_region: dict[Index, Tile] = {}
        states: dict[Index, list[int]] = {index: [0] if enforced else [0, 1]
                                          for index, (enforced, free) in region.items()}  # Track which connections to check next

        # Iterate through region and test tiles
        index_list = sorted(region.items(), key=lambda tile: (0 if tile[1][0] else 1, len(tile[1][1])))
        i = 0
        while i < len(index_list):
            index, (enforced, free) = index_list[i]
            state = states[index]

            # If exceeded available tiles, step back and reset this tile state
            # Code will vary the previous tile next
            if state[0] >= len(free):
                i -= 1
                if index in test_region:
                    test_region.pop(index)
                states[index] = [0] if enforced else [0, 1]
                print(f"Options checked, step back to i={i}.")
                continue

            # Generate next tile to test
            directions: Directions
            if enforced:
                directions = {enforced, free[state[0]]}
                state[0] += 1  # Increment state to test next tile
            else:
                directions = {free[state[0]], free[state[1]]}
                # Increment state to test next tile
                if state[0] + 1 >= len(free):  # If second direction is at the end
                    if state[1] + 1 >= state[0]:  # If the first direction is at the end
                        state[0] += 1  # Should trigger a step-back
                    else:
                        state[1] += 1  # Increment first direction
                else:
                    state[0] += 1  # Increment second direction

            if tile := Tile.from_directions(directions):
                print(f"Trying {index}: {tile}")
                if self.can_place(test_region, index, tile):
                    test_region[index] = tile
                    i += 1
                    print(f"Placed, moving to i={i}")
            print_region(self, region, test_region)

        # Found valid solution, fill region
        for index, tile in test_region.items():
            self[index] = tile

    def fill_board(self):
        """Fill in all the remaining empty spaces in the board."""
        self.determine_board()
        for region in self.get_empty_regions():
            self.fill_region(region)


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


def print_region(board: CircuitBoard, region: FreeRegion, test_region: dict[Index, Tile]):
    min_rows = max(0, min(index[0] for index in region) - 1)
    max_rows = min(len(board.board) - 1, max(index[0] for index in region) + 1)
    min_cols = max(0, min(index[1] for index in region) - 1)
    max_cols = min(len(board.board[0]) - 1, max(index[1] for index in region) + 1)

    array = []
    for i in range(min_rows, max_rows+1):
        row = []
        array.append(row)
        for j in range(min_cols, max_cols+1):
            index = (i, j)
            if index in test_region:
                row.append(test_region[index].label)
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
    print(f"D9 P2: {get_print_time(board)}")  # <result>
