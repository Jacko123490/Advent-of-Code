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

# Count numbers of each ID
ids: dict[int, int] = {}
with open("inputs/d1_input.txt", "r") as file:
    for line in file.readlines():
        id = int(line.strip())

        if id in ids:
            ids[id] += 1
        else:
            ids[id] = 1

# Sort each ID by frequency and then multiply first and last 3
sorted_ids = sorted(ids.items(), key=lambda x: x[1], reverse=True)
print(f"Sorted IDs: {sorted_ids}")
print(f"D1 P1: {prod((x[0] for x in sorted_ids[:3]))}")  # 118738980
print(f"D1 P2: {prod((x[0] for x in sorted_ids[-3:]))}")  # 151461720
