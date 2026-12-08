# -*- coding: utf-8 -*-
"""
2026 Day 88 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

from pathlib import Path

type Sequence = str


# P1 Functions
# -----------------------------------------------------------------------------
def get_seed(file: Path) -> tuple[str, int, int]:
    """Retrieve the generation data."""
    with file.open() as f:
        seed = next(f).strip().split(": ")[1]
        start = next(f).strip().split(": ")[1]
        length = next(f).strip().split(": ")[1]
    return seed, int(start), int(length)


def generate_sequence(seed: str, length: int, _N: int = 1) -> str:
    """Generate the password sequence from the seed."""
    subseq = seed[(_N-1):(_N-1) + _N]
    seed += subseq[::-1]
    if len(seed) > length:
        return seed
    else:
        return generate_sequence(seed, length, _N + 1)


# P2 Functions
# -----------------------------------------------------------------------------
def looping_generator(seed: str, length: int) -> str:
    """Simple case where we use a while loop instead of recursion to generate the sequence."""
    n = 1
    while len(seed) < length:
        subseq = seed[(n-1):(n-1) + n]
        seed += subseq[::-1]
        n += 1
        if n % 1000 == 0:
            print(f"N: {n}, Len: {len(seed)}")
    return seed


def writing_generator(seed: str, start: int, length: int) -> str:
    """Generate the sequence by reading a file and appending bytes."""
    file = Path("seed.txt")
    with file.open("w", encoding="ascii") as f:
        f.write(seed)

    with file.open("ab+") as f:
        n = 1
        while f.tell() < start + length:
            # Write current substring
            current = n * 2 - 2
            end = n - 1
            while current >= end:
                f.seek(current)
                f.write(f.read(1))
                current -= 1
            f.flush()

            # Update loop
            n += 1
            if n % 1000 == 0:
                print(f"N: {n}, Len: {f.tell()}")

    with file.open("r", encoding="ascii") as f:
        f.seek(start)
        return f.read(length)


def find_last_cycle(seed: str, length: int) -> tuple[int, int]:
    """Work out which step will make the sequence length > 'length'.
    :return: (N, sequence_size)
    """
    size = len(seed)
    n = 0
    while size < length:
        n += 1
        size += n
    return n, size


def fold_back_sequence(seed: str, start: int, length: int) -> list[int]:
    """Back propagate final password onto initial seed.

    Compute password by taking indices of final password and working out which
    characters from previous steps map to them. Then we can replace the indices
    of the final password with indices for an earlier part of the string.
    Eventually this maps back onto indices within the original seed.

    Eg.
    For N=11:                                                   vvvvvvvvvvv (New String)
    abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc
                                                               ^^^^^^^^     (PW)
    For N=10:                                           vvvvvvvvvv (New String)
    abcdeacbed|ccaedebcaec|debcaaccdebcdeaccdebbedeaccdeacbedeaccd
                   ^^^^^^^                                       ^ (PW)
    """
    # Compute indices of final password
    indices = [(start-1) + i for i in range(length)]

    # Reduce indices while there are any larger than the seed
    while any(index > len(seed) - 1 for index in indices):
        # Locate step which includes largest indices
        n, size = find_last_cycle(seed, max(indices) + 1)

        # Back propagate each index caught by this step
        for i in range(len(indices)):
            if (index := indices[i]) > (size-1) - n:
                indices[i] = (n-1) + (size-1) - index
    return indices


if __name__ == "__main__":
    input_file = Path("inputs/d8_input.txt")
    seed, start, length = get_seed(input_file)  # Seed: thbdfwsv, Start: 1458, Length: 16

    sequence = generate_sequence(seed, start + length)
    print(f"Sequence: {sequence}")
    print(f"D8 P1: {sequence[(start - 1):(start - 1) + length]}")  # fhbfdbswfdtvswfh

    start += 100000000000000
    indices = fold_back_sequence(seed, start, length)
    print(f"D8 P2: {"".join(seed[i] for i in indices)}")  # ssbdfhbtvfwsbdhb
