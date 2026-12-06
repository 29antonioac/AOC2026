import os
from abc import abstractmethod
from collections import deque
from enum import StrEnum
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

#############################
##### Operation classes #####
#############################
    
class Operation:
    @abstractmethod
    def __call__(self, input: int) -> int:
        pass
    
    def __str__(self):
        return type(self).__name__
    
    def __repr__(self):
        return f"{type(self).__name__} - {list(self.__dict__.items())}"

class SingleNumericOperation(Operation):
    def __init__(self, number: int):
        self.number = number

class Append(SingleNumericOperation):
    def __call__(self, input_number: int) -> int:
        if input_number == 0:
            return self.number

        return int(str(input_number) + str(self.number))

class Multiply(SingleNumericOperation):
    def __call__(self, input_number: int) -> int:
        return self.number * input_number

class Divide(SingleNumericOperation):
    def __call__(self, input_number: int) -> int:
        return input_number // self.number
        
        
class Replace(Operation):
    def __init__(self, number_one: int, number_two: int):
        self.number_one = number_one
        self.number_two = number_two
    
    def __call__(self, input_number: int) -> int:
        return int(str(input_number).replace(str(self.number_one), str(self.number_two)))
        
class Octal(Operation):
    def __call__(self, input_number: int) -> int:
        return int(oct(input_number).replace("0o", ""))

class BackSpace(Operation):
    def __call__(self, input_number: int) -> int:
        return input_number // 10        

##########################
###### Edge class ########
##########################

class Edge:
    def __init__(self, operation: Operation):
        self.operation = operation
    
    def __call__(self, number: int):
        return self.operation(number)
        
    def __str__(self):
        return str(self.operation)
    
    @classmethod
    def from_button(cls, button: str):
        button_stripped = button.strip("[]")
        
        if button_stripped.startswith("*"):
            return cls(operation=Multiply(number=int(button_stripped.replace("*", ""))))
        elif button_stripped.startswith("/"):
            return cls(operation=Divide(number=int(button_stripped.replace("/", ""))))
        elif "->" in button_stripped:
            number_one, _, number_two = button_stripped.partition("->")
            return cls(operation=Replace(number_one=int(number_one), number_two=int(number_two)))
        elif "oct" in button_stripped:
            return cls(operation=Octal())
        elif "bksp" in button_stripped:
            return cls(operation=BackSpace())
        else:
            return cls(operation=Append(int(button_stripped)))


#######################
##### Node class ######
#######################

class Node:
    def __init__(self, number: int, depth: int = 0):
        self._number = number
        self._depth = depth
    
    @property
    def number(self):
        return self._number
    
    @property
    def depth(self):
        return self._depth
    

###################
###### BFS ########
    
def BFS(edges: list[Edge], max_digits: int | None = None, max_depth: int | None = None):
    s: deque[Node] = deque([])
    numbers_seen = set([0])
    
    if max_digits:
        limit = 10**max_digits
    else:
        limit = float("inf")
        
    if not max_depth:
        max_depth = float("inf")
    
    s.append(Node(number=0, depth=0))
    while s:
        v = s.popleft()
        for e in edges:
            result = e(v.number)
            if result in numbers_seen or result >= limit or v.depth >= max_depth:
                continue
            numbers_seen.add(result)
            s.append(Node(number=result, depth=v.depth+1))
    
    return numbers_seen

@timer()
def part1(input_data: str) -> str:
    parsed_input = parse_input(input_data)
    
    edges = [Edge.from_button(b) for b in parsed_input[0].split(" ")]
    
    result = BFS(edges, max_depth = 3)

    return sum(result)


@timer()
def part2(input_data: str) -> str:
    parsed_input = parse_input(input_data)
    
    edges = [Edge.from_button(b) for b in parsed_input[0].split(" ")]
    
    result = BFS(edges, max_digits = 4)

    return sum(result)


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
