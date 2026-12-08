# -*- coding: utf-8 -*-
"""
2026 Day 6 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

import math as m
import numpy as np
from collections.abc import Iterator
from copy import deepcopy
from pathlib import Path

type LightGraph = dict[int, set[int]]
type LightMap = np.typing.NDArray[np.integer]
type Index = np.typing.NDArray[np.integer]
type LightRef = tuple[int, Index]


# P1 Functions
# -----------------------------------------------------------------------------
def get_lights(file: Path) -> LightGraph:
    """Retrieve the program move sequence."""
    # Get raw data
    lights: LightGraph = {}
    with file.open() as f:
        for line in f:
            line = line.strip().split("-")
            lights[int(line[0])] = set(int(light) for light in line[1].split(","))

    # backpropagate connections
    updated_lights: LightGraph = deepcopy(lights)
    for light, connections in lights.items():
        for connected_light in connections:
            if connected_light not in updated_lights:
                updated_lights[connected_light] = {light}
            else:
                updated_lights[connected_light].add(light)
    return updated_lights


def get_corner(lights: LightGraph) -> int:
    """Retrieve any light which is valid to be at a corner."""
    for light, connections in lights.items():
        if len(connections) == 2:
            return light
    raise Exception("Could not locate a corner.")


def get_adjacencies(map: LightMap, index: Index) -> Iterator[Index]:
    """Calculate the available orthogonally adjacent indices from the current map."""
    for dx in [-1, 1]:
        x = index[0] + dx
        if x < 0 or x >= map.shape[0]:
            continue  # Ignore pieces outside edge
        yield np.array((x, index[1]))

    for dy in [-1, 1]:
        y = index[1] + dy
        if y < 0 or y >= map.shape[1]:
            continue  # Ignore pieces outside edge
        yield np.array((index[0], y))


def get_neighbors(map: LightMap, index: Index) -> set[int]:
    """Get the current set of lights neighboring an index on the map."""
    neighbors: set[int] = set()
    for adjacency in get_adjacencies(map, index):
        if (light := int(map[tuple(adjacency)])) != 0:
            neighbors.add(light)
    return neighbors


def place_light(map: LightMap, light: int, index: Index, connections: set[int]):
    """Place the given light at the given index if valid."""
    # Check each neighbor
    for test_index in get_adjacencies(map, index):
        test_light = map[tuple(test_index)]
        if test_light == 0:
            continue  # Ignore unplaced lights
        elif test_light not in connections:  # Check if test light should be there
            raise Exception(f"Could not place light: {light}: {connections}. "
                            f"Neighbor {test_index}: {test_light} should not be adjacent.")

    # Place light
    map[tuple(index)] = light


def build_map(lights: LightGraph) -> LightMap:
    """Using the graph of lights and connections, construct an array of lights satisfying this.

    In order to construct grid we place the current light and then identify which of the
    connected lights to place next. Since lights with 4 connections can be difficult to orient
    due to parity issues we place connected lights with the lowest number of connections first.
    Then, if multiple options exist we place the light with the most existing lights nearby,
    ensuring that we are placing lights with known locations first.

    Ie. if a position has 2-3 neighbors already placed then we can make sure we put the right
    light there first before putting whatever is left in a spot with only 1 existing neighbor.
    """
    size = int(m.sqrt(len(lights)))
    map = np.zeros(shape=(size, size), dtype=int)
    to_place: tuple[int, Index] = (get_corner(lights), np.array((0, 0)))
    while to_place:
        # Place light
        light, index = to_place
        connections = lights[light]
        place_light(map, light, index, connections)

        # Get next light to place
        # - Collect free neighbors and unmapped connections
        connection_map: dict[int, tuple[list[Index], set[int]]] = {}  # Order data by number of connections each neighbor has
        for neighbor in get_adjacencies(map, index):
            neighbor_light = int(map[tuple(neighbor)])
            if neighbor_light == 0:
                neighbor_adj_count = len(list(get_adjacencies(map, neighbor)))
                if neighbor_adj_count in connection_map:
                    connection_map[neighbor_adj_count][0].append(neighbor)
                else:
                    connection_map[neighbor_adj_count] = ([neighbor], set())
            else:
                assert neighbor_light in connections, \
                    f"Adjacent light ({neighbor_light}) not listed in connections for {light}: {connections}."
                connections.remove(neighbor_light)

        # - Add connections with matching numbers of neighbors
        for connection in connections:
            connection_adj_count = len(lights[connection])
            assert connection_adj_count in connection_map, \
                f"No Neighbors found with {connection_adj_count} connections for light {light}: {connections}."
            connection_map[connection_adj_count][1].add(connection)

        # - Exit if there are no valid connections
        if not connection_map:
            break

        # - Find next placement from data with lowest number of connections
        neighbors, connections = connection_map[min(connection_map.keys())]
        assert len(neighbors) == len(connections), \
            f"Available connections: {connections} and neighbors: {neighbors}, cannot be mapped together."
        existing_connections = [(neighbor, get_neighbors(map, neighbor)) for neighbor in neighbors]
        neighbor, existing_connection = max(existing_connections, key=lambda x: len(x[1]))  # Find neighbor with most existing connections. (Easiest to fit lights with most neighbors known)

        # - Find the connection which can fit in spot (First connection with neighbors matching existing ones)
        for connection in connections:
            if existing_connection.issubset(lights[connection]):
                break
        else:
            raise Exception(f"Could not locate valid connection in {connections} that can fit in Neighbor: {neighbor}")

        to_place = (connection, neighbor)
    return map


def get_center(map: LightMap) -> int:
    """Retrieve the light at the center of the map."""
    shape = map.shape
    return map[shape[0] // 2, shape[1] // 2]


# P2 Functions
# -----------------------------------------------------------------------------
def verify_map(map: LightMap, reference: tuple[LightRef, LightRef, LightRef]) -> Index | None:
    """Verify if a map satisfies the reference points."""
    light1, index1 = reference[0]
    translation = index1 - np.argwhere(map == light1)[0]

    for (light, index) in reference:
        try:
            if map[tuple(index - translation)] != light:
                return None
        except Exception:
            return None
    return translation


def reorient_map(map: LightMap, reference: tuple[LightRef, LightRef, LightRef]) -> tuple[LightMap, Index]:
    """Reorient the map so that the reference points align."""
    for test_map in [map, np.fliplr(map)]:
        for i in range(4):
            new_map = np.rot90(test_map, k=i)
            if (translation := verify_map(new_map, reference)) is not None:
                return new_map, translation


if __name__ == "__main__":
    input_file = Path("inputs/d6_input.txt")
    lights = get_lights(input_file)
    light_map = build_map(lights)

    print(f"Light Map: {np.array(light_map)}")
    print(f"D6 P1: {get_center(light_map)}")  # 603

    reoriented_map, translation = reorient_map(light_map, ((1, np.array((47, 30))), (2, np.array((29, 59))), (3, np.array((56,35)))))
    soln_idx = np.argwhere(reoriented_map == 2026)[0] + translation
    print(f"D6 P2: {soln_idx}")  # [27,45]
