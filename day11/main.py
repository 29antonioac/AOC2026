import os
from pathlib import Path

import typer
from elf import (
    get_puzzle_input,
    submit_puzzle_answer,
)
from elf.helpers import timer
from rich.console import Console

YEAR = 2026
DAY = int(Path(__file__).parent.name.split("day")[-1])
LEADERBOARD = os.getenv("BOARD_ID")

console = Console()


def read_input(path: Path) -> str:
    """Read input from a file and return its contents."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}. Please add the missing file."
        )
    return path.read_text(encoding="utf-8")


def parse_input(input_data: str) -> list[str]:
    return [line for line in input_data.strip().splitlines()]

@timer()
def part1(input_data: str) -> str:
    parsed_input = [
        (line + " else acc" if "if" in line else line)
        for line in parse_input(input_data)
    ]

    loc = {"acc": 2026}

    statements = "\n".join(parsed_input)
    exec(statements, {}, loc)

    result = loc["acc"]

    return result


@timer()
def part2(input_data: str) -> str:
    parsed_input = [
        (line + " else acc" if "if" in line else line)
        for line in parse_input(input_data)
    ]

    statements = "\n".join(parsed_input)

    num_2026 = 0
    # Found this as a big neg number in line 5, only a big number like this can make acc go close to 2026
    base = int(-15262096757250 * 2.9199969)
    first_i = None
    # To find the minimum number on this range, I'm assuming the result function
    # has some regions where acc = 2026, near the base
    # A binary search can give us the smallest value that makes acc = 2026
    # in the region [-15262096757250 * 2.919997, -15262096757250 * 2.9199969]
    base = -44565276776287
    for i in range(int(-15262096757250 * 2.919997) - 200000, int(-15262096757250 * 2.9199969) + 60000):
        loc = {"acc": i}

        exec(statements, {}, loc)

        acc = loc["acc"]
        
        print(f"{int(-15262096757250 * 2.919997) - 14000} -> {(i-base)=} -> {first_i=} -> {i=} -> {acc=}")

        if loc["acc"] == 2026:
            num_2026 += 1
            if first_i is None:
                first_i = i

    return num_2026


def main(submit: bool = False):
    part_functions = [
        # part1, 
        part2
    ]

    day_input = get_puzzle_input(YEAR, DAY)
    test_input = read_input(Path("test_input.txt"))

    for idx, part in enumerate(part_functions):
        #test_result = part(test_input)
        #console.print(f"Part {idx + 1} Test Result: {test_result}")

        result: str = part(day_input)
        console.print(f"Part {idx + 1} Result: {result}")

        if submit:
            if result == "0":
                console.print(
                    f"Part {idx + 1} has not been tried to resolve, skipping..."
                )
                continue
            submission_result = submit_puzzle_answer(YEAR, DAY, idx + 1, result)
            console.print(submission_result.is_correct, submission_result.message)


if __name__ == "__main__":
    typer.run(main)
