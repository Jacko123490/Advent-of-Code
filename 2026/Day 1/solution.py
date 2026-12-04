# -*- coding: utf-8 -*-
"""
2026 Day 1 Problems
1/12/2026 3:30 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "1/12/2026 3:30 pm"
__version__ = "1.0"
__copyright__ = __author__

from math import prod
from pathlib import Path

type Id = int
type IdSet = dict[Id, int]


# P1+2 Functions
# -----------------------------------------------------------------------------
def get_ids(file: Path) -> IdSet:
    """Read a list of IDs and count occurrences."""
    # Count numbers of each ID
    ids: IdSet = {}
    with file.open() as f:
        for line in f:
            # Get ID in line
            id = int(line.strip())

            # Count ID
            if id in ids:
                ids[id] += 1
            else:
                ids[id] = 1
    return ids


def sort_ids(ids: IdSet) -> list[tuple[Id, int]]:
    """Sort IDs by count."""
    return sorted(ids.items(), key=lambda x: x[1], reverse=True)


if __name__ == "__main__":
    input_file = Path("inputs/d1_input.txt")
    ids = get_ids(input_file)
    sorted_ids = sort_ids(ids)
    print(f"Sorted IDs: {sorted_ids}")

    # Collect first and last 3 IDs by count and compute product
    print(f"D1 P1: {prod((x[0] for x in sorted_ids[:3]))}")  # 118738980
    print(f"D1 P2: {prod((x[0] for x in sorted_ids[-3:]))}")  # 151461720
