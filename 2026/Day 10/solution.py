# -*- coding: utf-8 -*-
"""
2026 Day 10 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

import itertools
import math as m
from abc import ABC
from collections import defaultdict
from collections.abc import Iterator
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Literal

# Simple Types
type Instructions = str  # A sequence of robot commands
type Tile = Literal["#", "."]  # Types of maze tiles
type Index = tuple[int, int]  # location within a maze
type SuperIndex = tuple[Index, ...]  # Index which indexes multiple graphs simultaneously
type Directions = set[Direction]  # Representation of a set of possible directions
type IndependentRegion[T: SparseGraph] = list[T]  # Collection of mazes within a single region
# Graph typing
type Weight = int  # Graph weights between maze nodes (number of instructions to get between nodes)
type EdgeData = tuple[Weight, Direction]  # Data associated with every graph edge
type Edges[Key] = dict[Key, EdgeData]  # Collection of edges for a node
type MazeDisplay = list[list[Tile]]  # Raw text representation of a Maze
type Neighbor = tuple[Index, *EdgeData]  # Data corresponding to a neighbour index of a Graph node
type Neighbors = Edges[Index]  # Collection of Neighbours for a Graph Node
type MazePath = list[Index]  # The list of indices indicating the path taken through a graph

WALL = "#"
PATH = "."
ROBOT = "@"
SHELTER = "S"


class Direction(Enum):
    """Represents a direction to point in the maze."""
    u = "u"
    d = "d"
    l = "l"
    r = "r"

    def flip(self) -> Direction:
        """Reverse the direction."""
        match self:
            case Direction.u:
                return Direction.d
            case Direction.d:
                return Direction.u
            case Direction.l:
                return Direction.r
            case Direction.r:
                return Direction.l
            case _:
                raise ValueError(f"Unknown direction {self}")

    def rotate(self, degree: int) -> Direction:
        """Rotate by 90* clockwise turns 'degree' times."""
        directions = [Direction.u, Direction.r, Direction.d, Direction.l]
        return directions[(directions.index(self) + degree) % len(directions)]

    @classmethod
    def flip_directions(cls, directions: Directions) -> Directions:
        """Return the ports of this tile inverted."""
        return {char.flip() for char in directions}

    @staticmethod
    def direction_char(directions: Directions) -> str:
        """Retrieve a character representing connected directions on a tile."""
        match directions:
            case set(s) if s == set(): return " "
            case set(s) if s == {Direction.u}: return "╵"
            case set(s) if s == {Direction.d}: return "╷"
            case set(s) if s == {Direction.l}: return "╴"
            case set(s) if s == {Direction.r}: return "╶"
            case set(s) if s == {Direction.u, Direction.d}: return "│"
            case set(s) if s == {Direction.l, Direction.r}: return "─"
            case set(s) if s == {Direction.d, Direction.r}: return "┌"
            case set(s) if s == {Direction.d, Direction.l}: return "┐"
            case set(s) if s == {Direction.u, Direction.r}: return "└"
            case set(s) if s == {Direction.u, Direction.l}: return "┘"
            case set(s) if s == {Direction.u, Direction.d, Direction.r}: return "├"
            case set(s) if s == {Direction.u, Direction.d, Direction.l}: return "┤"
            case set(s) if s == {Direction.l, Direction.r, Direction.u}: return "┴"
            case set(s) if s == {Direction.l, Direction.r, Direction.d}: return "┬"
            case set(s) if s == {Direction.l, Direction.r, Direction.u, Direction.d}: return "┼"
            case _:
                raise ValueError(f"Cannot handle directions: {directions}")


class Graph[Key](ABC):
    graph: dict[Key, Edges[Key]]

    def __getitem__(self, item: Index) -> Edges[Key]:
        """Retrieve the set of edges connected to 'index'."""
        return self.graph[item]

    def __call__(self, node: Index, edge: Index) -> tuple[Key, *EdgeData]:
        """Retrieve the edge defined by 'node' -> 'edge'."""
        return edge, *self.graph[node][edge]

    def __iter__(self) -> Iterator[tuple[Index, Edges[Key]]]:
        """Iterate over all (node, edges) pairs in the graph."""
        for node, neighbors in self.graph.items():
            yield node, neighbors


# P1 Functions
# -----------------------------------------------------------------------------
@dataclass
class Maze:
    """Representation of a single maze."""
    maze: MazeDisplay
    graph: SparseGraph = field(init=False)
    start: Index = field(init=False)
    end: Index = field(init=False)

    def __post_init__(self):
        for i, row in enumerate(self.maze):
            for j, tile in enumerate(row):
                if tile == ROBOT:
                    index = (i, j)
                    self.start = index
                    self[index] = PATH
                if tile == SHELTER:
                    index = (i, j)
                    self.end = index
                    self[index] = PATH
        self.graph = SparseGraph(self)

    def __str__(self) -> str:
        return "\n".join("".join(row) for row in self.maze)

    def __eq__(self, value: object) -> bool:
        if isinstance(value, Maze):
            return self.maze == value.maze
        return False

    def __getitem__(self, item: Index) -> Tile:
        return self.maze[item[0]][item[1]]

    def __setitem__(self, item: Index, value: Tile):
        self.maze[item[0]][item[1]] = value

    def __iter__(self) -> Iterator[tuple[Tile, Index]]:
        for i, row in enumerate(self.maze):
            for j, tile in enumerate(row):
                yield tile, (i, j)

    def __len__(self) -> int:
        return sum(len(row) for row in self.maze)

    # Indexing
    def get_neighbor(self, index: Index, direction: Direction) -> tuple[Index, Tile]:
        """Retrieve the tile in a direction from 'index'."""
        match direction:
            case Direction.u: index = (index[0] - 1, index[1])
            case Direction.d: index = (index[0] + 1, index[1])
            case Direction.l: index = (index[0], index[1] - 1)
            case Direction.r: index = (index[0], index[1] + 1)
            case _:
                raise ValueError(f"Unknown direction {direction}")
        return index, self[index]

    def get_neighbors(self, index: Index) -> Iterator[tuple[Index, Tile, Direction]]:
        """Return all positions adjacent to the provided index."""
        if index[0] > 0:
            neighbor_index = (index[0] - 1, index[1])
            yield neighbor_index, self[neighbor_index], Direction.u
        if index[0] < len(self.maze) - 1:
            neighbor_index = (index[0] + 1, index[1])
            yield neighbor_index, self[neighbor_index], Direction.d
        if index[1] > 0:
            neighbor_index = (index[0], index[1] - 1)
            yield neighbor_index, self[neighbor_index], Direction.l
        if index[1] < len(self.maze[0]) - 1:
            neighbor_index = (index[0], index[1] + 1)
            yield neighbor_index, self[neighbor_index], Direction.r

    def get_connections(self, index: Index) -> Directions:
        """Retrieve the connected directions at the provided index."""
        assert self[index] == PATH, f"Trying to get connection from {self[index]} {index} which is not a path."
        return {direction
                for neighbor_index, neighbor_tile, direction in self.get_neighbors(index)
                if neighbor_tile == PATH}


class SparseGraph(Graph[Index]):
    """Graph of connected maze nodes.
    Sparse nodes only count intersections and weight by the number of steps between them.
    """
    maze: Maze

    def __init__(self, maze: Maze):
        self.graph = {}
        self.maze = maze
        nodes: set[Index] = {maze.start}
        while nodes:
            node = nodes.pop()
            self.graph[node] = {}

            # Build edges
            for neighbor_index, neighbor_tile, direction in maze.get_neighbors(node):
                if neighbor_tile == PATH and direction not in self.get_connected_directions(node):
                    # Walk to next node and record it
                    steps = 1
                    straight_edge = {direction, direction.flip()}
                    while True:
                        if maze.get_connections(neighbor_index) == straight_edge:  # Step in direction for straight edges
                            neighbor_index, neighbor_tile = maze.get_neighbor(neighbor_index, direction)
                            steps += 1
                        else:  # Add connection node
                            self.graph[node][neighbor_index] = (steps, direction)
                            if neighbor_index not in self.graph and neighbor_index not in nodes:
                                nodes.add(neighbor_index)
                            break

    def get_connected_directions(self, node: Index) -> Directions:
        """Calculate all directions at this node with existing edges."""
        return set(direction for weight, direction in self.graph[node].values())

    def get_neighbors(self, index: Index) -> Iterator[Neighbor]:
        """Return each neighbour edge reachable from a node."""
        for neighbor_index, (weight, direction) in self.graph[index].items():
            yield neighbor_index, weight, direction

    # Pathfinding
    @classmethod
    def h(cls, start: Index, end: Index) -> float:
        """Search algorithm heuristic, uses manhattan distance between nodes to define weights."""
        return abs(start[0] - end[0]) + abs(start[1] - end[1])

    @classmethod
    def construct_path(cls, path_map: dict[Index, Index], end_node: Index) -> MazePath:
        """Reconstruct a path by following a map of the cheapest node links.
        Starts at the endpoint and follows the map back through the recorded cheapest links.
        """
        path: MazePath = [end_node]
        while end_node in path_map:
            end_node = path_map[end_node]
            path.insert(0, end_node)
        return path

    def generate_path(self, start: Index, end: Index) -> MazePath:
        """Uses A* algorithm to solve the maze between 'start' and 'finish'."""
        discovered_nodes: list[Index] = [start]  # Nodes to check next steps for
        path_map: dict[Index, Index] = {}  # Maps cheapest step to make from each recorded node to the next.

        # Weight functions
        g_score: dict[Index, float] = defaultdict(lambda: float('inf'))
        g_score[start] = 0
        f = lambda node: g_score[node] + self.h(node, end)

        # Step check map nodes
        while discovered_nodes:
            # Get closest node
            node = discovered_nodes.pop(discovered_nodes.index(min(discovered_nodes, key=lambda node: f(node))))

            if node == end:
                return self.construct_path(path_map, end)

            for neighbor_index, weight, direction in self.get_neighbors(node):
                projected_score = g_score[node] + weight
                if projected_score < g_score[neighbor_index]:  # Located a better path
                    path_map[neighbor_index] = node
                    g_score[neighbor_index] = projected_score
                    if neighbor_index not in discovered_nodes:
                        discovered_nodes.append(neighbor_index)
        raise Exception("No path found")

    def djikstras_path(self, start: Index, end: Index) -> MazePath:
        """Simple solution guaranteed to work.
        (Used to validate/compare solutions)
        """
        distances: dict[Index, float] = {index: 0 if index == start else float("inf") for index in self.graph}  # Distance of each vertex fom the start
        path_map: dict[Index, Index] = {}  # Maps cheapest step to make from each recorded node to the next.
        unvisited: set[Index] = set(index for index in self.graph)

        while unvisited:
            # Pop element with shortest distance
            node = min(unvisited, key=lambda index: distances[index])
            unvisited.remove(node)

            # Check each neighbour and update distances
            for neighbor_index, weight, direction in self.get_neighbors(node):
                relative_distance = distances[node] + weight
                if relative_distance < distances[neighbor_index]:
                    distances[neighbor_index] = relative_distance
                    path_map[neighbor_index] = node
        # After traversing whole map, compute shortest path
        return self.construct_path(path_map, end)

    def generate_steps(self, path: MazePath) -> Instructions:
        """Generate the steps required to follow the path provided.
        Uses edge weighting and directions to compute instruction set required.
        """
        steps: Instructions = ""
        for start, end in itertools.pairwise(path):
            end, weight, direction = self(start, end)
            steps += direction.value.upper() * weight
        return steps


def get_regions[T: SparseGraph](file: Path, graph_type: type[T] = SparseGraph) -> list[IndependentRegion[T]]:
    """Retrieve the set of regions to be mapped."""
    regions = []
    region_lines = []
    with file.open() as f:
        for line in f:
            line = line.strip()
            if line:
                region_lines.append(line)
            else:
                region: IndependentRegion = []
                i_prev = 0
                for i in range(1, len(region_lines[0])):
                    if all(line[i] == WALL for line in region_lines):
                        maze = Maze([list(line[i_prev:i+1]) for line in region_lines])
                        region.append(graph_type(maze))
                        i_prev = i
                regions.append(region)
                region_lines = []
    return regions


def get_instruction_set(graph: SparseGraph) -> Instructions:
    """Solve the maze and get the instruction set."""
    maze = graph.maze
    path = graph.generate_path(maze.start, maze.end)
    # path = graph.djikstras_path(start, end)  # Test full case
    draw_path(graph, path, StrColour.BLUE)
    return graph.generate_steps(path)


def compute_all_instructions(regions: list[IndependentRegion]) -> list[list[Instructions]]:
    """Compute instructions for every robot in all regions."""
    instructions: list[list[Instructions]] = []
    for region in regions:
        region_instructions: list[Instructions] = []
        instructions.append(region_instructions)
        for graph in region:
            region_instructions.append(get_instruction_set(graph))
    return instructions


# P2 Functions
# -----------------------------------------------------------------------------
class DenseGraph(SparseGraph):
    """Graph of connected maze nodes.
    Dense nodes count every tile as a node and all weights are 1.
    """

    # noinspection PyMissingConstructor
    def __init__(self, maze: Maze):
        self.graph = {}
        self.maze = maze
        nodes: set[Index] = {maze.start}
        while nodes:
            node = nodes.pop()
            self.graph[node] = {}

            # Build edges
            for neighbor_index, neighbor_tile, direction in maze.get_neighbors(node):
                if neighbor_tile == PATH and direction not in self.get_connected_directions(node):
                    self.graph[node][neighbor_index] = (1, direction)
                    if neighbor_index not in self.graph and neighbor_index not in nodes:
                        nodes.add(neighbor_index)


@dataclass
class LinkedRegion(Graph[SuperIndex]):
    """A collection of mazes in a region.
    Represents a supergraph of the combined states in each contained graph.

    Excusing poor notation:
    - Every node becomes a set of the positions in each subgraph:
    SG(K) => {{G1(K), G2(K), ...}, ...} (For all combinations of GN(K) within a set)

    - Every edge in the supergraph is the union of  becomes a traversable link between nodes
    by calling a broadcast command D: (D: Direction)
    SG(E: K -> K + D) => {{{G1(K), G2(K), ...}, {G1(K + D), G2(K + D), ...}}, ...}
    """
    graphs: list[DenseGraph]

    def __init__(self, graphs: list[DenseGraph]):
        # TODO


# Debug
# -----------------------------------------------------------------------------
class StrColour(Enum):
    """Colour options for printing strings to terminal."""
    RED = "\033[{}31m"
    GREEN = "\033[{}32m"
    YELLOW = "\033[{}33m"
    BLUE = "\033[{}34m"
    PURPLE = "\033[{}35m"
    RESET = "\033[0m"

    def colour_string(self, char: str, *styles: StrStyle) -> str:
        """Apply ANSI codes to style the provided string in the terminal output."""
        style_string = "".join(style.style_code() for style in styles)
        return f"{self.value.format(style_string if style_string else "0;")}{char}{StrColour.RESET.value}"


class StrStyle(Enum):
    """Colour options for printing strings to terminal."""
    BOLD = "\033[1m"
    FAINT = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    RESET = "\033[0m"

    def style_string(self, char: str) -> str:
        """Apply ANSI codes to style the provided string in the terminal output."""
        return f"{self.value}{char}{StrColour.RESET.value}"

    def style_code(self) -> str:
        """Get the modifier code to apply this style to an existing ansi code."""
        return f"{self.value[2]};"


def draw_path(graph: SparseGraph, path: MazePath, colour: StrColour):
    maze = graph.maze
    drawing = deepcopy(maze.maze)

    # Draw all edges
    in_direction = None
    for start, end in itertools.pairwise(path):
        end, weight, out_direction = graph(start, end)
        while True:
            # Calculate line segment
            directions = set(direction
                             for direction in [in_direction, out_direction]
                             if direction is not None)
            drawing[start[0]][start[1]] = colour.colour_string(Direction.direction_char(directions))
            if start == end:
                break

            # Update tile
            start, neighbor_tile = maze.get_neighbor(start, out_direction)
            in_direction = out_direction.flip()

    drawing[path[0][0]][path[0][1]] = colour.colour_string(ROBOT, StrStyle.BOLD)
    drawing[path[-1][0]][path[-1][1]] = colour.colour_string(SHELTER, StrStyle.BOLD)

    # Print maze
    print("\n".join("".join(line) for line in drawing))


if __name__ == "__main__":
    input_file = Path("inputs/d10_input.txt")
    regions = get_regions(input_file)

    instructions = compute_all_instructions(regions)
    print(f"Instructions: {instructions}")
    print(f"D10 P1: {m.prod(sum(len(instruction) 
                                for instruction in region_instructions) 
                            for region_instructions in instructions)}")  # 31585075200

    regions: list[Region[DenseGraph]] = get_regions(input_file, DenseGraph)
    <data> = get_<input> (input_file)
    <solution> = <compute_soln> (<data>)
    print(f"<solution>: {<solution>}")
    print(f"D10 P2: {<result>}")  # <result>
