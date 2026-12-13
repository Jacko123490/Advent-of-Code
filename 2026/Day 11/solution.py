# -*- coding: utf-8 -*-
"""
2026 Day 11 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import override

type RegisterValue = int
type Instructions = list[Instruction]
type ID = int
type IDs = set[ID]


# P1 Functions
# -----------------------------------------------------------------------------
@dataclass
class Instruction(ABC):
    """Machine instruction."""
    x: RegisterValue
    geq: bool | None = None  # Determines if conditional is present (True: >, False <)
    y: RegisterValue | None = None

    def __post_init__(self):
        if self.geq is not None:
            assert self.y is not None

    # Forward processing
    def compute(self, acc: RegisterValue) -> RegisterValue | None:
        """Compute the result of this instruction, including conditionals."""
        if self.condition(acc):
            return self._compute(acc)
        else:
            return None

    def condition(self, acc: RegisterValue) -> bool:
        """Determine if the instruction condition is satisfied."""
        if self.geq is None:
            return True
        elif self.geq:
            return acc > self.y
        else:
            return acc < self.y

    @abstractmethod
    def _compute(self, acc: RegisterValue) -> RegisterValue:
        """Compute the arithmetic result of this instruction."""
        pass

    # Inverse processing
    def invert(self, acc: RegisterValue) -> set[RegisterValue]:
        """Compute possible inputs for a given output."""
        if self.geq is not None:
            inputs = set()
            if not self.condition(acc):
                inputs.add(acc)
            possible_input = self._invert(acc)
            if self.condition(possible_input):
                inputs.add(possible_input)
            return inputs
        else:
            return {self._invert(acc)}

    @abstractmethod
    def _invert(self, acc: RegisterValue) -> RegisterValue:
        """Compute the arithmetic inverse of this instruction."""
        pass

    # processing commands
    @classmethod
    def run_instructions(cls, instructions: Instructions, acc: RegisterValue) -> RegisterValue:
        """Process a sequence of instructions to mutate a register value."""
        for instruction in instructions:
            if (new_acc := instruction.compute(acc)) is not None:
                acc = new_acc
        return acc

    @classmethod
    def reverse_instructions(cls, instructions: Instructions, acc: RegisterValue) -> IDs:
        """Process an instruction solution to determine all possible inputs."""
        inputs: IDs = {acc}
        split_counter = 0
        for i, instruction in enumerate(reversed(instructions)):
            new_inputs = set()
            for acc in inputs:
                new_inputs.update(instruction.invert(acc))
            inputs = new_inputs

            if instruction.geq is not None:
                split_counter += 1
            print(f"Computed inputs for instruction {i}/{len(instructions)}, Inputs: {len(inputs)}/{2**split_counter}")
        return inputs


@dataclass
class Add(Instruction):
    """Addition assignment instruction."""

    @override
    def _compute(self, acc: RegisterValue) -> RegisterValue:
        return acc + self.x

    @override
    def _invert(self, acc: RegisterValue) -> RegisterValue:
        return acc - self.x


@dataclass
class Sub(Instruction):
    """Subtraction assignment instruction."""

    @override
    def _compute(self, acc: RegisterValue) -> RegisterValue:
        return self.x - acc

    @override
    def _invert(self, acc: RegisterValue) -> RegisterValue:
        return self.x - acc


def get_instructions(file: Path) -> Instructions:
    """Retrieve the set of instructions from a file."""
    instructions: list[Instruction] = []
    with file.open() as f:
        for line in f:
            line = line.strip().split()

            # Set condition if exists
            geq = None
            y = None
            if len(line) > 5:
                match line[7]:
                    case ">":
                        geq = True
                    case "<":
                        geq = False
                y = int(line[8])

            # Set command
            match line[3]:
                case "+":
                    instruction = Add(x=int(line[4]), geq=geq, y=y)
                case "-":
                    instruction = Sub(x=int(line[2]), geq=geq, y=y)
            instructions.append(instruction)
    return instructions


# P2 Functions
# -----------------------------------------------------------------------------


if __name__ == "__main__":
    input_file = Path("inputs/d11_input.txt")
    instructions = get_instructions(input_file)

    computed_solution = Instruction.run_instructions(instructions, 2026)
    print(f"D11 P1: {computed_solution}")  # 98474715

    ids = Instruction.reverse_instructions(instructions, 2026)
    print(f"IDs: {ids}")
    print(f"D11 P2: {len(ids)}")  # <result>
