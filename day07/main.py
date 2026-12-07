import os
from abc import abstractmethod
from collections import defaultdict
from functools import cache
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


def parse_input(input_data: str) -> dict:
   
    instructions = defaultdict(list)
    for line in input_data.strip().splitlines():
        if "is at" in line:
            point, _, location = line.partition(" is at ")
            real, _, imag = location.partition(",")
            instructions[point].append(complex(real=int(real), imag=int(imag)))
        else:
            point, _, location = line.partition(" is ")
            if "from" in location:
                translation, _, origin = location.partition(" from ")
                real, _, imag = translation.partition(",")
                instructions[point].append((origin, complex(real=int(real), imag=int(imag))))
                if point != 'X' and point != 'SHOVEL':
                    # pass
                    if point == "DV":
                        print(line)
                    instructions[origin].append((point, complex(real=-int(real), imag=-int(imag))))
            else:
                between1, _, between2 = location.replace("between ", "").partition(" and ")
                instructions[point].append((between1, between2))
    
    return instructions


coords = dict()
seen = []
found_known = 0

def resolve_point(instructions, point_label: str):
    global found_known
    knowns_to_check = ["KNHJVG", "DV", "MMHS", "DKBH", "CSBB"]

    if point_label in knowns_to_check:
        found_known += 1
    
    points = instructions.get(point_label)
    print(f"Resolving {point_label} -> {points}")
    if found_known >= len(knowns_to_check):
        raise RuntimeError(f"CYCLING from {point_label} -> {points}")
    
    print(f"{seen=}")
    for idx, point in enumerate(points[::-1]):
        if point[0] not in seen:
            seen.append(point[0])
            break
    print(f"Checking point[{idx}] {point}")
    #print(f"{coords=}")
    
    if point in coords:
        print(f"This point {point}:{coords[point]} has already been resolved")
        return coords[point]
           
    match point:
        case complex() as p:
            resolved = p
        case (str(p1), str(p2)):
            resolved = (resolve_point(instructions, p1) + resolve_point(instructions, p2)) / 2
        case (str(p1), complex() as p2):
            resolved = resolve_point(instructions, p1) + p2
        case other:
            raise ValueError("Something went wrong")
    coords[point] = resolved
    return resolved

@timer()
def part1(input_data: str) -> str:
    instructions = parse_input(input_data)
    
    # Recursive function from the shovel
    shovel = resolve_point(instructions, "SHOVEL")
    return f"{int(shovel.real)},{int(shovel.imag)}"



@timer()
def part2(input_data: str) -> str:
    instructions = parse_input(input_data)
    
    # Recursive function from the shovel
    shovel = resolve_point(instructions, "X")
    return f"{int(shovel.real)},{int(shovel.imag)}"


def main(submit: bool = False):
    part_functions = [
        # part1, 
        part2,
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
