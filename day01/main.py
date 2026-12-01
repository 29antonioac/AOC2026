import os
from collections import Counter
from functools import reduce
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
    return input_data.strip().splitlines()
    
def get_counter(input_data: str) -> list[tuple[int, int]]:
    parsed = [int(n) for n in parse_input(input_data)]
    counter = sorted(
        list(Counter(parsed).items()),
        key=lambda item: item[-1],
    )
    return counter


@timer()
def part1(input_data: str) -> str:
    counter = get_counter(input_data)
    top_n = [item[0] for item in counter[-3:]]
    result = reduce(lambda x,y: x*y, top_n)

    return result


@timer()
def part2(input_data: str) -> str:
    counter = get_counter(input_data)
    bottom_n = [item[0] for item in counter[:3]]
    result = reduce(lambda x,y: x*y, bottom_n)

    return result


def main(submit: bool = False):
    part_functions = [part1, part2]

    day_input = get_puzzle_input(YEAR, DAY)
    test_input = read_input(Path("test_input.txt"))

    for idx, part in enumerate(part_functions):
        test_result = part(test_input)
        console.print(f"Part {idx + 1} Test Result: {test_result}")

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
