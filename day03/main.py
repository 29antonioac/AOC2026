import os
from dataclasses import dataclass
from collections import Counter
from itertools import combinations, combinations_with_replacement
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


def parse_input(input_data: str) -> list[list[str]]:
    return [c for c in input_data.strip().splitlines()]
    
    
    
def distance(p1: tuple[int, int], p2: tuple[int, int]) -> int:
    """
    Returns square of Euclidean distance between two points in 2D space
    
    The square is just used to avoid floating number comparison.
    The value itself is not important
    """
    return (p2[0] - p1[0])**2 + (p2[1] - p1[1])**2


@timer()
def part1(input_data: str) -> str:
    parsed_input = parse_input(input_data)
    n_rows = len(parsed_input)
    n_cols = len(parsed_input[0])
    # print(f"{n_rows=},{n_cols=}")
    
    limit = min(n_rows, n_cols)
    n_trees = 0
    
    for square_size in range(1, limit):
        #print(f"Square size {square_size}")
        for row in range(0, n_rows - square_size):
            #print(f"Row {row}, row limit {n_rows - square_size}, col limit {n_cols - square_size}")
            for col in range(0, n_cols - square_size):
                #print(f"Checking [{row}, {col}], [{(row+square_size)}, {col}], [{row}, {(col+square_size)}], [{(row+square_size)}, {(col+square_size)}]", end=" ")
                if parsed_input[row][col] == '#' and parsed_input[row+square_size][col] == '#' and parsed_input[row][col+square_size] == '#' and parsed_input[row+square_size][col+square_size] == '#':
                    n_trees += 1
                    #print("OK")
                else:
                    pass
                    #print("NOPE")

    return n_trees


@timer()
def part2(input_data: str) -> str:
    parsed_input = parse_input(input_data)
    n_rows = len(parsed_input)
    n_cols = len(parsed_input[0])
    print(f"{n_rows=},{n_cols=}")
    
    trees = sorted(
        [(row, col) for row in range(n_rows) for col in range(n_cols) if parsed_input[row][col] == '#'],
        key=lambda tree: (tree[0], tree[1]),
    )
    trees_set = set(trees)
    
    n_squares = 0
    squares = set()
    for (p,q) in combinations(trees, 2):
        # Antonio's Theorem
        # For each pair of trees, check both orthogonal extensions looking for a square
        for i in [1,-1]:
            # Indexes are flipped on purpose to get the orthogonal vectors
            v1 = (-i*(q[1] - p[1]), i*(q[0] - p[0]))
            
            # After rotating the vector, apply to both points to extend the line to a square
            new_p = (p[0] + v1[0], p[1] + v1[1])
            new_q = (q[0] + v1[0], q[1] + v1[1])
            
            
            # Checking if we got out of bounds is cheaper than checking for existence of the tuple in the set
            if not all(0 <= pp < n_rows for pp in new_p):
                continue
                
            if not all(0 <= qq < n_rows for qq in new_q):
                continue
        
            
            # If both new points are trees, it's a square!
            # We keep them as a sorted tuple to be hashable
            if new_p in trees_set and new_q in trees_set:
                new_square = tuple(sorted([p, q, new_p, new_q], key=lambda tree: (tree[0], tree[1])))
                if new_square not in squares:
                    squares.add(new_square)
                    n_squares += 1        

    return n_squares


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
