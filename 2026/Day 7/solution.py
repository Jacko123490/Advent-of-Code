# -*- coding: utf-8 -*-
"""
2026 Day 7 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

import numpy as np
import re
import sympy as sp
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

type Var = str
type Index = np.typing.NDArray
type Positions = dict[Var, Index]
type DependencyMap = dict[Var, set[Var]]


# P1 Functions
# -----------------------------------------------------------------------------
@dataclass
class InstructionMap:
    """Collection of instructions which cn be searched."""
    instructions: list[Instruction]

    def __iter__(self) -> Iterator[Instruction]:
        return iter(self.instructions)

    def get_instructions_by_name(self, name: Var) -> list[Instruction]:
        """Retrieve all instructions in the collection with 'name'."""
        return [instruction for instruction in self.instructions if instruction.name == name]

    def get_simplest_instruction_by_name(self, name: Var) -> Instruction:
        """Retrieve the instruction with 'name' that has the fewest dependents."""
        return min(self.get_instructions_by_name(name), key=lambda instruction: len(instruction.get_dependants()))


@dataclass
class Instruction(ABC):
    """Base behaviour for each type of instruction."""
    name: Var

    @abstractmethod
    def __str__(self):
        pass

    def compute_position(self, instructions: InstructionMap, solution_map: Positions) -> Index:
        """Calculate the position of this variable given its instruction.
        Appends the result onto the solution array for quick reference.
        """
        # Short circuit if solution already computed
        if self.name in solution_map:
            return solution_map[self.name]

        # Compute position and save value
        index = self._compute_position(instructions, solution_map)
        solution_map[self.name] = index
        return index

    @abstractmethod
    def _compute_position(self, instructions: InstructionMap, solution_map: Positions) -> Index:
        """Raw computation for the position of this variable."""
        pass

    @abstractmethod
    def get_dependants(self) -> list[Var]:
        """Get all variables which this one depends on."""
        pass

    @abstractmethod
    def get_coefficients(self) -> tuple[Index, dict[Var, float]]:
        """Returns the equation solution and coefficients representing this instruction equation."""
        pass

    @staticmethod
    def generate_instruction(line: str) -> Instruction:
        """Generate an instruction object from an equation sequence."""
        name, equation = line.split(" is ")
        match equation:
            case s if match := re.fullmatch(r"at (\d+,\d+)", s):
                index = np.array([int(num) for num in match.group(1).split(",")])
                return PositionInstruction(name, index)
            case s if match := re.fullmatch(r"([-+]\d+,[-+]\d+) from (\w+)", s):
                translation = np.array([int(num) for num in match.group(1).split(",")])
                relative = match.group(2)
                return RelativeInstruction(name, translation, relative)
            case s if match := re.fullmatch(r"between (\w+) and (\w+)", s):
                A = match.group(1)
                B = match.group(2)
                return BetweenInstruction(name, (A, B))
            case _:
                raise Exception(f"Unknown equation: {equation}")


class PositionInstruction(Instruction):
    """Instruction which specifies the position directly."""
    position: Index

    def __init__(self, name: Var, position: Index):
        super().__init__(name)
        self.position = position

    def __str__(self):
        return f"{self.name} is at {self.position}"

    def _compute_position(self, instructions: InstructionMap, solution_map: Positions) -> Index:
        return self.position

    def get_dependants(self) -> list[Var]:
        return []

    def get_coefficients(self) -> tuple[Index, dict[Var, float]]:
        return self.position, {self.name: 1}


class RelativeInstruction(Instruction):
    """Instruction which specifies the position relative to a variable."""
    translation: Index
    relative: Var

    def __init__(self, name: Var, translation: Index, relative: Var):
        super().__init__(name)
        self.translation = translation
        self.relative = relative

    def __str__(self):
        return f"{self.name} is {self.translation} from {self.relative}"

    def _compute_position(self, instructions: InstructionMap, solution_map: Positions) -> Index:
        instruction = instructions.get_simplest_instruction_by_name(self.relative)
        return self.translation + instruction.compute_position(instructions, solution_map)

    def get_dependants(self) -> list[Var]:
        return [self.relative]

    def get_coefficients(self) -> tuple[Index, dict[Var, float]]:
        return self.translation, {self.name: 1, self.relative: -1}


class BetweenInstruction(Instruction):
    """Instruction which specifies the position in-between two variables."""
    neighbors: tuple[Var, Var]

    def __init__(self, name: Var, neighbors: tuple[Var, Var]):
        super().__init__(name)
        self.neighbors = neighbors

    def __str__(self):
        return f"{self.name} is between {self.neighbors[0]} and {self.neighbors[1]}"

    def _compute_position(self, instructions: InstructionMap, solution_map: Positions) -> Index:
        instruction_a = instructions.get_simplest_instruction_by_name(self.neighbors[0])
        instruction_b = instructions.get_simplest_instruction_by_name(self.neighbors[1])
        A = instruction_a.compute_position(instructions, solution_map)
        B = instruction_b.compute_position(instructions, solution_map)
        return (B + A) // 2

    def get_dependants(self) -> list[Var]:
        return list(self.neighbors)

    def get_coefficients(self) -> tuple[Index, dict[Var, float]]:
        return np.array([0, 0]), {
            self.name: 2,
            self.neighbors[0]: -1,
            self.neighbors[1]: -1,
        }


def get_instructions(file: Path) -> InstructionMap:
    """Retrieve the program move sequence."""
    with file.open() as f:
        return InstructionMap([Instruction.generate_instruction(line.strip()) for line in f])


# P2 Functions
# -----------------------------------------------------------------------------
# Instruction dependency detangling
def check_dependents(instructions: InstructionMap):
    """Checks for instructions with dependants that dont have instructions."""
    for instruction in instructions:
        for dependant in instruction.get_dependants():
            assert dependant in instructions, \
                f"The instruction '{instruction}', requires {dependant} which does not have an instruction."


def get_dependency_map(instructions: InstructionMap) -> dict[Var, set[Var]]:
    """Constructs a map of what each instruction is dependent on."""
    return {instruction.name: set(instruction.get_dependants()) for instruction in instructions}


def get_dependency_struct(map: DependencyMap, start: Var) -> dict | None:
    """Constructs a recursive map of dependencies beginning from a starting point."""
    if dependents := map[start]:
        level_structure = {}
        for var in dependents:
            dep_struct = get_dependency_struct(map, var)
            level_structure[var] = dep_struct[var] if dep_struct else None  # Function wraps 'start' value in a dictionary, unwrap for recursive calls
        return {start: level_structure}
    else:
        return None


# Moving to proper linear algebra solution for simultaneous equations, using sympy to get solutions that work well with integers
def build_solution_array(instructions: InstructionMap) -> tuple[sp.Matrix, sp.Matrix, dict[Var, int]]:
    """Convert the set of instructions into a linear algebra equation.

    :returns: (M, b, indices) where Mx = b, and 'indices' maps x[i] -> Var
    """
    # Construct index map
    variables = set(var
                    for instruction in instructions
                    for var in (instruction.name, *instruction.get_dependants()))  # Expand name and dependants from each instruction to collect all instances
    indices = {var: i for i, var in enumerate(variables)}  # Assign indices to each variable

    # Construct Equation arrays
    M = []
    b = []
    for instruction in instructions:
        row = [0] * len(indices)
        solution, coefficients = instruction.get_coefficients()
        for var, coefficient in coefficients.items():
            row[indices[var]] = coefficient

        b.append(solution)
        M.append(row)

    return sp.SparseMatrix(sp.Matrix(M)), sp.Matrix(b), indices


def solve_solution_array(M: sp.Matrix, b: sp.Matrix, indices: dict[Var, int]) -> Positions:
    """Solve the linear sequence for the system of coordinates provided by the instructions."""
    solution_x, _ = M.gauss_jordan_solve(b[:, 0])
    solution_y, _ = M.gauss_jordan_solve(b[:, 1])

    # Return non-parametric results in index form
    return {var: np.array([round(solution_x[index]), round(solution_y[index])])
            for var, index in indices.items()
            if isinstance(solution_x[index], sp.Number) and isinstance(solution_y[index], sp.Number)}


if __name__ == "__main__":
    input_file = Path("inputs/d7_input.txt")
    instructions = get_instructions(input_file)
    # from pprint import pprint
    # map = get_dependency_struct(get_dependency_map(instructions), "X")
    # pprint(map, width=1)
    # check_dependants(instructions)

    positions: Positions = {}
    shovel = instructions.get_simplest_instruction_by_name("SHOVEL")
    solution1 = shovel.compute_position(instructions, positions)
    print(positions)
    print(f"D7 P1: {solution1}")  # [19959, 11185]

    M, b, indices = build_solution_array(instructions)
    solution2 = solve_solution_array(M, b, indices)
    print(f"D7 P2: {solution2["X"]}")  # [17537, 13787]
