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

class PasswordGenerator:
    def __init__(self, seed: str, start: int, length: int):
        self.seed = seed
        self.start = start
        self.length = length
        self.password = None
        self.extended = False
    
    def __str__(self):
        return f"{self.seed=} - {self.start=} - {self.length=} - {self.password=}"
        
    def extend_start(self):
        if not self.extended:
            self.start += 100000000000000
            self.extended = True
        
    
    def generate(self):
        if self.password is not None:
            return self.password
        
        password_parts = [self.seed]
        step = 1
        
        password = "".join(password_parts)
        
        while len(password) < self.start + self.length:
            print(f"{step=} - {len(password)=}/{(self.start + self.length)=}")
            new_piece = password[step-1:2*step-1][::-1]
            password_parts.append(new_piece)
            password = "".join(password_parts)
            step += 1
        
        self.password = password[self.start - 1:self.start - 1 + self.length]
        return self.password

def read_input(path: Path) -> str:
    """Read input from a file and return its contents."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}. Please add the missing file."
        )
    return path.read_text(encoding="utf-8")


def parse_input(input_data: str) -> PasswordGenerator:
    lines = input_data.strip().splitlines()
    
    seed = lines[0].split("Seed: ")[-1]
    start = int(lines[1].split("Password start: ")[-1])
    length = int(lines[2].split("Password length: ")[-1])
    
    return PasswordGenerator(
        seed, start, length,
    )



@timer()
def part1(input_data: str) -> str:
    generator = parse_input(input_data)
    generator.generate()
    
    result = generator.password

    return result


@timer()
def part2(input_data: str) -> str:
    generator = parse_input(input_data)
    generator.extend_start()
    generator.generate()
    
    result = generator.password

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
