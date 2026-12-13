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
from abc import ABC, abstractmethod
from collections import defaultdict
from collections.abc import Iterator
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Literal, override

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
type LinkedPath[Key] = dict[Key, Key]  # Linkedlist mapping of a path, used to track current shortest paths to each node
type MazePath[Key] = list[Key]  # The list of indices indicating the path taken through a graph
type DistanceMap = dict[Index, int]  # The distance from each index in a map to a goal

type MazeDisplay = list[list[Tile]]  # Raw text representation of a Maze
type Neighbor = tuple[Index, *EdgeData]  # Data corresponding to a neighbour index of a Graph node
type Neighbors = Edges[Index]  # Collection of Neighbours for a Graph Node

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

    def __iter__(self) -> Iterator[Direction]:
        """Iterate over all 4 directions clockwise starting from the current one."""
        for i in range(4):
            yield self.rotate(i)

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
    """Base class for a graph."""
    graph: dict[Key, Edges[Key]]

    def __init__(self):
        self.graph = {}

    def __getitem__(self, item: Index) -> Edges[Key]:
        """Retrieve the set of edges connected to 'index'."""
        return self.graph[item]

    def __call__(self, node: Key, edge: Key) -> tuple[Key, *EdgeData]:
        """Retrieve the edge defined by 'node' -> 'edge'."""
        return edge, *self.graph[node][edge]

    def __iter__(self) -> Iterator[tuple[Key, Edges[Key]]]:
        """Iterate over all (node, edges) pairs in the graph."""
        for node, neighbors in self.graph.items():
            yield node, neighbors

    # Pathfinding
    @abstractmethod
    def get_edges(self, index: Key) -> Iterator[tuple[Key, *EdgeData]]:
        """Return each edge reachable from a node."""
        pass

    @abstractmethod
    def h(self, node: Key, end: Key) -> float:
        """Search algorithm heuristic."""
        pass

    @abstractmethod
    def generate_path(self, start: Key, end: Key) -> MazePath[Key]:
        """Solve the maze between 'start' and 'finish'."""
        pass

    @classmethod
    def construct_path(cls, path_map: LinkedPath[Key], end_node: Key) -> MazePath[Key]:
        """Reconstruct a path by following a map of the cheapest node links.
        Starts at the endpoint and follows the map back through the recorded cheapest links.
        """
        path: MazePath[Key] = [end_node]
        while end_node in path_map:
            end_node = path_map[end_node]
            path.insert(0, end_node)
        return path

    def a_star_path(self, start: Key, end: Key) -> MazePath[Key]:
        """Uses A* algorithm to solve the maze."""
        discovered_nodes: list[Key] = [start]  # Nodes to check next steps for
        path_map: LinkedPath[Key] = {}  # Maps cheapest step to make from each recorded node to the next.

        # Weight functions
        g_score: dict[Key, float] = defaultdict(lambda: float('inf'))
        g_score[start] = 0
        f = lambda node: g_score[node] + self.h(node, end)

        # Step check map nodes
        while discovered_nodes:
            # Get closest node
            node = discovered_nodes.pop(discovered_nodes.index(min(discovered_nodes, key=lambda node: f(node))))

            if node == end:
                return self.construct_path(path_map, end)

            for neighbor_index, weight, direction in self.get_edges(node):
                projected_score = g_score[node] + weight
                if projected_score < g_score[neighbor_index]:  # Located a better path
                    path_map[neighbor_index] = node
                    g_score[neighbor_index] = projected_score
                    if neighbor_index not in discovered_nodes:
                        discovered_nodes.append(neighbor_index)
        raise Exception("No path found")

    def djikstra_path(self, start: Key, end: Key) -> MazePath[Key]:
        """Base path finding algorithm to find optimal solution.
        (Used to validate/compare solutions)
        """
        distances: dict[Key, float] = {index: 0 if index == start else float("inf") for index in self.graph}  # Distance of each vertex fom the start
        path_map: LinkedPath[Key] = {}  # Maps cheapest step to make from each recorded node to the next.
        unvisited: set[Key] = set(index for index in self.graph)

        while unvisited:
            # Pop element with shortest distance
            node = min(unvisited, key=lambda index: distances[index])
            unvisited.remove(node)

            # Check each neighbour and update distances
            for neighbor_index, weight, direction in self.get_edges(node):
                relative_distance = distances[node] + weight
                if relative_distance < distances[neighbor_index]:
                    distances[neighbor_index] = relative_distance
                    path_map[neighbor_index] = node
        # After traversing whole map, compute shortest path
        return self.construct_path(path_map, end)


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
        super().__init__()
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

    # Pathfinding
    @override
    def get_edges(self, index: Index) -> Iterator[tuple[Index, *EdgeData]]:
        for neighbor_index, edge_data in self.graph[index].items():
            yield neighbor_index, *edge_data

    @override
    def h(self, node: Index, end: Index) -> float:
        """Search algorithm heuristic, uses manhattan distance between nodes to define weights."""
        return abs(node[0] - end[0]) + abs(node[1] - end[1])

    @override
    def generate_path(self, start: Index, end: Index) -> MazePath[Index]:
        return self.a_star_path(start, end)

    def generate_steps(self, path: MazePath[Index]) -> Instructions:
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


def get_single_instruction_set(graph: SparseGraph) -> tuple[MazePath[Index], Instructions]:
    """Solve the maze and get the instruction set."""
    maze = graph.maze
    path = graph.generate_path(maze.start, maze.end)
    # path = graph.djikstra_path(start, end)  # Test full case
    return path, graph.generate_steps(path)


def compute_all_individual_instructions(regions: list[IndependentRegion[SparseGraph]]) -> list[list[Instructions]]:
    """Compute instructions for every robot in all regions."""
    instruction_set: list[list[Instructions]] = []
    for region in regions:
        paths: list[MazePath[Index]] = []
        region_instructions: list[Instructions] = []
        instruction_set.append(region_instructions)
        for graph in region:
            path, instructions = get_single_instruction_set(graph)
            region_instructions.append(instructions)
            paths.append(path)
        display_maze_solution(region, paths, StrColour.BLUE)
    return instruction_set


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

    def generate_distance_map(self, end: Index) -> DistanceMap:
        """Determine the distance map to a goal for this graph."""
        distance_map: DistanceMap = {end: 0}
        to_search: set[Index] = {end}
        while to_search:
            node = to_search.pop()

            for neighbor_node, weight, direction in self.get_edges(node):
                if neighbor_node not in distance_map and neighbor_node not in to_search:
                    to_search.add(neighbor_node)
                    distance_map[neighbor_node] = distance_map[node] + weight
        return distance_map


class LinkedRegion(Graph[SuperIndex]):
    """A collection of mazes in a region.
    Represents a supergraph of the combined states in each contained graph.
    Due to complexity of supergraph, initialisation does not build whole object,
    instead discovered edges are built as they are reached using a search algorithm.
    This means that any identified paths should be queriable after generation.

    Excusing poor notation:
    - Every node becomes a set of the positions in each subgraph:
    SG(K) => {{G1(K), G2(K), ...}, ...} (For all combinations of GN(K) within a set)

    - Every edge in the supergraph is the union of  becomes a traversable link between nodes
    by calling a broadcast command D: (D: Direction)
    SG(E: K -> K + D) => {{{G1(K), G2(K), ...}, {G1(K + D), G2(K + D), ...}}, ...}
    """
    graphs: list[DenseGraph]
    distance_maps: list[DistanceMap]

    def __init__(self, graphs: list[DenseGraph]):
        super().__init__()
        self.graphs = graphs
        self.distance_maps = [{} for _ in graphs]

    # Pathfinding
    def start(self) -> SuperIndex:
        """Starting Superindex for Region."""
        return tuple(graph.maze.start for graph in self.graphs)

    def end(self) -> SuperIndex:
        """Starting Superindex for Region."""
        return tuple(graph.maze.end for graph in self.graphs)

    def generate_steps(self, path: MazePath[SuperIndex]) -> Instructions:
        """Generate the steps required to follow the path provided.
        Uses edge weighting and directions to compute instruction set required.
        """
        steps: Instructions = ""
        for start, end in itertools.pairwise(path):
            end, weight, direction = self(start, end)
            steps += direction.value.upper()
        return steps

    @override
    def get_edges(self, index: SuperIndex) -> Iterator[tuple[SuperIndex, *EdgeData]]:
        moves: dict[Direction, list[None | tuple[Index, *EdgeData]]] = {direction: [] for direction in Direction.l}
        # Get direction each robot will move and work out SuperEdge
        for i, (graph, index_i) in enumerate(zip(self.graphs, index)):
            # Fill out default entries
            for direction, neighbor_list in moves.items():
                neighbor_list.append(None)

            # Update actual edges
            for neighbor_index, weight, direction in graph.get_edges(index_i):
                moves[direction][i] = (neighbor_index, weight, direction)

        # Combine and yield edges from each graph into SuperEdge for each movement direction
        for edge in moves.values():
            if not all(entry is None for entry in edge):  # Only return edges where at least one robot moves
                # Build neighbour node using steps taken in each graph
                indices: list[Index] = []
                for entry, index_i in zip(edge, index):
                    if entry is None:  # Robot did not move, use same index
                        indices.append(index_i)
                    else:  # Update edge for robot movement
                        neighbor_index, weight, direction = entry
                        indices.append(neighbor_index)

                # Update graph with discovered node
                neighbor_index = tuple(indices)
                if index not in self.graph:
                    self.graph[index] = {}
                self.graph[index][neighbor_index] = (1, direction)
                yield neighbor_index, 1, direction

    @override
    def h(self, node: SuperIndex, end: SuperIndex) -> float:
        """Search algorithm heuristic, uses maximum distance to end across all robots.
        Since we have multiple agents summing the manhattan distance overestimates
        the total distance to complete the maze, which breaks the heuristic contract for A*.

        Instead we can use the fact that we can pre-compute the known distance from each maze to the goal.
        The heuristic is then the furthest distance for each robot to the goal in their own mazes.
        """
        return max(distance_map[start_i] for distance_map, start_i in zip(self.distance_maps, node))

    @override
    def generate_path(self, start: SuperIndex, end: SuperIndex) -> MazePath[SuperIndex]:
        """Uses IDA* algorithm to solve the maze between 'start' and 'finish'."""
        # Generate distance maps for each maze
        self.distance_maps = [graph.generate_distance_map(end_i) for graph, end_i in zip(self.graphs, end)]
        return self.a_star_path(start, end)


def get_broadcast_instruction_set(region: LinkedRegion) -> Instructions:
    """Solve the maze and get the instruction set."""
    path = region.generate_path(region.start(), region.end())
    paths = [list(path_i) for path_i in zip(*path)]
    instructions = region.generate_steps(path)

    print(f"Instructions: {instructions}")
    display_maze_solution(region.graphs, paths, StrColour.BLUE)
    return instructions


def compute_all_linked_instructions(regions: list[LinkedRegion]) -> list[Instructions]:
    """Compute instructions for every robot in all regions."""
    instructions: list[Instructions] = []
    for region in regions:
        instructions.append(get_broadcast_instruction_set(region))
    return instructions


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


def draw_maze_solution(graph: SparseGraph, path: MazePath[Index], colour: StrColour) -> MazeDisplay:
    """Draw a path through a Maze"""
    maze = graph.maze
    drawing = deepcopy(maze.maze)

    # Draw all edges
    in_direction = None
    for start, end in itertools.pairwise(path):
        if start == end:  # Handle case where a robot is given an instruction where it cant move
            continue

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
    return drawing


def draw_maze_solutions(graphs: list[SparseGraph], paths: list[MazePath[Index]], colour: StrColour) -> MazeDisplay:
    """Draw Simultaneous paths through all mazes in a region."""
    drawing: MazeDisplay = []
    for graph, path in zip(graphs, paths):
        drawing_i = draw_maze_solution(graph, path, colour)

        # Concatenate drawing_i to drawing
        for j, line in enumerate(drawing_i):
            if j >= len(drawing):
                drawing.append([])
            drawing[j].extend(line)
    return drawing


def display_maze_solution(graphs: list[SparseGraph], path: list[MazePath[Index]], colour: StrColour):
    """Draw a path through a Maze"""
    drawing = draw_maze_solutions(graphs, path, colour)
    print("\n".join("".join(line) for line in drawing))


if __name__ == "__main__":
    input_file = Path("inputs/d10_input.txt")

    regions = get_regions(input_file)
    instructions = compute_all_individual_instructions(regions)
    '''Instructions: [['RRRRRRDDDDDD', 'RRRRDDDDLLDDRRRR', 'DDRRRRRRDDDD', 'DDDDRRRRUUUURRDDDDDD'],
                   ['DDDDRRRR', 'DDRRRRDD', 'RRDDRRDD', 'RRRRDDDD', 'RRRRDDDD', 'RRRRDDDD', 'RRRRDDDD', 'RRDDDDRR', 'RRRRDDDD', 'RRDDRRDD', 'DDDDRRRR', 'RRRRDDDD'],
                   ['DDDDDDRRRRRR', 'RRDDLLDDRRDDRRRR', 'RRRRRRDDDDDD', 'DDRRRRUURRDDDDDD', 'DDDDDDRRRRRR'],
                   ['DDRRRRUURRRRRRRRRRDDLLDDDDLLDDRRRRDDDDDD', 'DDDDRRDDLLDDRRDDRRRRDDLLDDRRRRRRRRRR', 'DDRRDDRRRRRRUUUURRDDDDRRUURRDDDDDDDDDDLLDDRR'],
                   ['DDRRDDRRRRUURRRRUURRRRRRDDDDDDDDDDLLDDLLDDDDRRDDDDRRUUUURRDDRRRRUUUULLUURRUULLLLUURRRRUUUUUURRDDRRRRUULLUURRRRRRRRDDRRDDLLDDDDRRDDRRDDDDRRRRDDLLLLDDLLDDDDLLLLDDLLDDDDRRDDDDLLUULLUUUUUUUUUULLDDLLLLDDRRDDRRDDDDDDRRDDLLLLLLDDLLLLLLUULLLLLLUULLLLDDLLDDRRDDDDLLDDDDDDRRRRRRUULLLLUURRRRRRDDDDRRRRRRUUUULLDDLLUUUULLUULLUURRRRDDRRDDRRRRRRDDLLDDRRDDRRUUUUUURRUULLUURRRRDDRRUUUURRDDDDRRDDDDDDDDRRUUUURRRRUULLUUUUUURRUURRDDRRDDLLLLDDRRRRDDDDLLDDLLLLDDRRRRRRUURRDD',
                    'RRRRDDLLLLDDDDDDRRDDLLDDDDDDDDDDRRRRRRDDDDLLLLLLDDRRDDDDRRDDLLDDDDDDRRRRUURRRRRRUURRDDRRDDRRUUUURRDDDDDDDDLLLLUULLUULLLLDDDDLLLLUULLDDDDDDRRUURRRRRRUURRDDRRRRDDRRUURRDDRRRRUURRDDRRRRRRRRUULLUUUURRRRUUUURRDDRRDDDDRRDDDDRR']]'''
    print(f"Instructions: {instructions}")
    print(f"D10 P1: {m.prod(sum(len(instruction) 
                                for instruction in region_instructions) 
                            for region_instructions in instructions)}")  # 31585075200

    regions: list[LinkedRegion] = [LinkedRegion(graphs) for graphs in get_regions(input_file, DenseGraph)]
    instructions = compute_all_linked_instructions(regions)
    print(f"Instructions: {instructions}")
    '''Instructions: ['DDDDRUURRRUUUURRDRDDDLLDDRRRRD', 'RRRRDDRDUULLDLDLDDRRRRDD', 'DDRRDDRLLDDRRDDRUURRDDDDDRD',
                   'DDDRRRDRUURRDDRRRRRRUUUURRDDLLDDRRDUURRDDDLLDDRRRRDDDDDLLDDRRRRRRRRRR',
                   'DDRRDDRRDRRUULRDRRRUULRDRRRRRDDLLLLDDDDDDRRDDLLDDLLDDDDRRDDDDRRUUUURRDDRRRRUUUULLUURRDDDUULDDDLLLULLLURDDDRRDDDDRUUUUUURRDDLLDDDDDDRRRRUULLUURRRRRRRUURDDRRDDLLDDDDRRDDRRDDDDRRUUUURRDDLLLLDDLLDDDDLLLLDDLLDDDDRRDDDDLLUULLUUUUUUUUUULLDDLLLLDDRRDDRRDDDDDDRRDDLLLLLLDDLLLLLLUULLLLLLUULLLLDDLLDDRRDDDDLLDDDDDDRRRRRRUULLLLUURRRRRRDDDDRRRRRRUUUULLDDLLUUUULLUULLUURRRRDDRRDDRRRRRRDDLLDDRRDDRRUUUUUURRUULLUURRRRDDRRUURRUURRDDDDRRDDDDDDDDRRUUUURRRRUULLUUUUUURRRRUUUURRDDRRDDLLLLDDRRRRDDDDLLDDLLLLDDRRRRRRRUURRDD']'''
    print(f"D10 P2: {m.prod(len(instruction) for instruction in instructions)}")  # 670680000
