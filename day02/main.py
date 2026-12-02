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

WAYPOINTS = {c: idx for idx, c in enumerate("roygbv")}



def read_input(path: Path) -> str:
    """Read input from a file and return its contents."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}. Please add the missing file."
        )
    return path.read_text(encoding="utf-8")


def parse_input(input_data: str) -> list[str]:
    return input_data.strip().splitlines()

def count_steps(parsed_input: list[int]) -> int:
    result = 0
    current_position = 0
    for n in parsed_input:
        # print(f"next is {n}")
        steps = (n - current_position) % len(WAYPOINTS)
        if steps == 0:
            steps = len(WAYPOINTS)
        # print(f"steps is {steps}")
        result += steps
        # print(f"Result is {result}")
        current_position = n
    return result

@timer()
def part1(input_data: str) -> str:
    parsed_input = [
        WAYPOINTS[c] 
        for c in parse_input(input_data)[0]
    ]
    
    result = count_steps(parsed_input)
    

    return str(result)


@timer()
def part2(input_data: str) -> str:
    parsed_input = [
        WAYPOINTS[c] 
        for c in parse_input(input_data)[0]
    ]
    
    sorted_input = sorted(
        parsed_input,
        key=lambda v: len(WAYPOINTS)+1 if v == 0 else v,
        reverse=True,
    )

    result = count_steps(sorted_input)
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
