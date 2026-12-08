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

from pathlib import Path


# P1 Functions
# -----------------------------------------------------------------------------
def get_<input>(file: Path) -> <Datatype>:
    """Retrieve the program move sequence."""
    data = <datatype>
    with file.open() as f:
        for line in f:
            line = line.strip()
    return data


# P2 Functions
# -----------------------------------------------------------------------------


if __name__ == "__main__":
    input_file = Path("inputs/d<n>_input.txt")
    <data> = get_<input>(input_file)

    <solution> = <compute_soln>(<data>)
    print(f"<solution>: {<solution>}")
    print(f"D<n> P1: {<result>}")  # <result>

    <data> = get_<input> (input_file)
    <solution> = <compute_soln> (<data>)
    print(f"<solution>: {<solution>}")
    print(f"D<n> P2: {<result>}")  # <result>
