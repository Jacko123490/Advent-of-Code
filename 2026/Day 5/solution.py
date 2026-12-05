# -*- coding: utf-8 -*-
"""
2026 Day 5 Problems
4/12/2026 11:07 pm
@author: Jacob Wilkinson
"""
__author__ = "Jacob Wilkinson"
__email__ = "jacob.r.wilkinson45@gmail.com"
__date__ = "4/12/2026 11:07 pm"
__version__ = "1.0"
__copyright__ = __author__

import re
from pathlib import Path

type Button = str
type Display = int


# P1 Functions
# -----------------------------------------------------------------------------
def get_buttons(file: Path) -> list[Button]:
    """Retrieve the program move sequence."""
    with file.open() as f:
        data = f.read().strip().split(" ")
    return data


def press_button(value: Display, button: str, digit_limit: bool = False) -> Display:
    """Press a button from a current display value and update the display."""
    try:
        result: int
        match button:
            case s if match := re.fullmatch(r"\[(\d+)\]", s):
                digit = int(match.group(1))
                result = digit if value == 0 else int(str(value) + str(digit))
            case s if match := re.fullmatch(r"\[\*(\d+)\]", s):
                digit = int(match.group(1))
                result = value * digit
            case s if match := re.fullmatch(r"\[/(\d+)\]", s):
                digit = int(match.group(1))
                result = int(value / digit)
            case s if match := re.fullmatch(r"\[(\d+)->(\d+)\]", s):
                result = int(str(value).replace(match.group(1), match.group(2)))
            case s if re.fullmatch(r"\[oct\]", s):
                result = int(f"{value:o}")
            case s if re.fullmatch(r"\[bksp\]", s):
                screen = str(value)
                result = 0 if len(screen) <= 1 else int(screen[:-1])
            case _:
                raise ValueError(f"Invalid button {button}")

        if digit_limit and len(str(result)) > 4:
            return value
        else:
            return result
    except Exception as e:
        print(f"Button: {button}")
        raise e


def press_buttons(buttons: list[Button]) -> set[Display]:
    """Search all values reachable from 3 button presses.
    Does this by pressing all combinations of 3 buttons.
    """
    values = {0}
    for button1 in buttons:
        value1 = press_button(0, button1)
        values.add(value1)

        for button2 in buttons:
            value2 = press_button(value1, button2)
            values.add(value2)

            for button3 in buttons:
                value3 = press_button(value2, button3)
                values.add(value3)
    return values


# P2 Functions
# -----------------------------------------------------------------------------
def press_all_buttons(buttons: list[Button]) -> set[Display]:
    """Locate all possible display values available by pressing buttons.
    Searches all possible values by pressing all buttons at each reachable value,
    any new values can be recorded and searched while existing values are ignored.
    """
    values = set()
    new_values = {0}
    while new_values:
        values.update(new_values)

        # Check reachable values from here
        value = new_values.pop()
        for button in buttons:
            new_value = press_button(value, button, digit_limit=True)
            if not (new_value in values or new_value in new_values):
                new_values.add(new_value)
    return values


if __name__ == "__main__":
    input_file = Path("inputs/d5_input.txt")
    buttons = get_buttons(input_file)

    displays = press_buttons(buttons)
    print(f"Displays: {displays}")
    print(f"D5 P1: {sum(displays)}")  # 22118

    displays = press_all_buttons(buttons)
    print(f"Displays: {displays}")
    print(f"D5 P2: {sum(displays)}")  # 43595896
