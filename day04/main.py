import os
from collections import deque
from itertools import combinations_with_replacement, product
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


def count_minimum_instructions(barcode: str) -> int:
    known = [c for c in barcode if c != '?']
    distinct = set(known)
    
    # If only 1 or 0 known, 1 is enough
    if len(known) <= 1:
        return 1
    
    # If there are more known than unknowns, the distinct knowns
    if len(known) >= len(barcode) - len(known):
        return len(distinct)
        
    if len(known) == len(barcode):
        # Let's count how many minimum we need to get all distinct values
        minimum = len(distinct)
        while minimum < len(barcode):
            currents = set(barcode[:minimum])
            if len(currents) == minimum:
                break
            minimum += 1
        
        return minimum
    
    changes = int(barcode[0] in known)
    for idx in range(0, len(barcode) - 1):
        if sum(c == '?' for c in barcode[idx:idx+2]) == 1:
            changes += 1
            
    return max(changes, len(known))
    

def count_minimum_instructions_comb(barcode: str) -> int:
    barcode_length = len(barcode)
    seen = set()
    seen_add = seen.add
    known = [c for c in barcode if c != '?' and not (c in seen or seen_add(c))]
    print(barcode)
    print(known)
    distinct = "".join((known))
    
    if len(distinct) <= 1:
        # print(distinct)
        return 1
        
    # If there are more known than unknowns, the distinct knowns
    # if len(known) >= len(barcode) - len(known):
    #     return len(distinct)
    
    min_instructions = max(len(distinct), 0)
    
    # print(f"Min instructions starting with {min_instructions}")
    while min_instructions <= barcode_length:
        # Generate every combination of instructions of len min_instructions
        # And we'll just try to brute force by checking if the combination
        # passess the barcode pattern
        print(f"Trying with {min_instructions=}")
        
        for combination in product(distinct, repeat=min_instructions):
           if not all(d in combination for d in distinct):
               continue
           # For each combination we repeat the pattern and zip with the barcode
           pattern_to_check = "".join("".join(combination) * ((barcode_length // min_instructions) + 1))
           
           debug_cond = barcode == '??bg?v??' and min_instructions >= 4
           debug_cond = False
           
           if debug_cond:
               print(f"-----DEBUG ??bg?v?? min {min_instructions} ------")
               print(distinct)
               print("".join(combination))
               print((barcode_length // min_instructions))
               print("".join(pattern_to_check))
           
           # Check the pattern
           for pattern_char, barcode_char in zip(pattern_to_check, barcode):
               if not (pattern_char == barcode_char or barcode_char == '?'):
                   break
           else:
               print(f"Pattern {pattern_to_check} Combination {''.join(combination)} of length {min_instructions} against {barcode}")
               return min_instructions
            
        min_instructions += 1
    
    raise ValueError("no comb found!")
    return min_instructions
    

def count_minimum_instructions_comb_v2(barcode: str, min_to_try: int = 0) -> int:
    barcode_length = len(barcode)
    seen = set()
    seen_add = seen.add
    known = [c for c in barcode if c != '?' and not (c in seen or seen_add(c))]
    not_known_len = len([c for c in barcode if c == '?'])
    # print(barcode)
    # print(known)
    distinct = "".join((known))
    n_distinct = len(distinct)
    
    if n_distinct <= 1:
        # print(distinct)
        return 1
        
    # If there are more known than unknowns, the distinct knowns
    # if len(known) >= len(barcode) - len(known):
    #     return len(distinct)
    
    min_instructions = min_to_try
    n_unknowns = len([c for c in barcode[:min_instructions] if c == '?'])
    
    # print(f"Min instructions starting with {min_instructions}")
    while min_instructions < barcode_length:
        # Start the counter
        min_instructions += 1
        
        # Increase number of unknowns if current is
        if min_instructions > 10:
            print(min_instructions)
        n_unknowns += int(barcode[min_instructions-1] == '?')
        
        # Take the slice of min instructions
        min_instructions_slice = barcode[:min_instructions]
        min_instructions_slice_known_list = list(c for c in min_instructions_slice if c != '?')
        
        n_current_distincts = len(set(min_instructions_slice_known_list))
        
        if n_current_distincts + n_unknowns < n_distinct:
            continue
        
        # For the unknowns in the slice, we generate all combinations from the distinct set
        for unknown_combination in product(distinct, repeat=n_unknowns):
            # print(f"Unknown combination {unknown_combination}")
            # Build the full pattern by filling the unknowns
            unknown_combination_list = deque(unknown_combination)
            min_instructions_slice_known = deque(min_instructions_slice_known_list)
           
            n_new_distincts = len(set(unknown_combination))
            
            if n_current_distincts + n_new_distincts < n_distinct:
                continue 
           
            pattern_to_check = []
            for idx in range(min_instructions):
                if min_instructions_slice[idx] == '?':
                    pattern_to_check.append(unknown_combination_list.popleft())
                else:
                    pattern_to_check.append(min_instructions_slice_known.popleft())
            
            # Check the pattern
            pattern_to_check_whole = "".join("".join(pattern_to_check) * ((barcode_length // min_instructions) + 1))
            # print(f"Pattern to check {pattern_to_check}, whole {pattern_to_check_whole}")
            
            for pattern_char, barcode_char in zip(pattern_to_check_whole, barcode):
                if not (pattern_char == barcode_char or barcode_char == '?'):
                    break
            else:
                # print(f"Pattern {pattern_to_check} Combination {''.join(pattern_to_check)} of length {min_instructions} against {barcode}")
                return min_instructions 
        
    
    raise ValueError("no comb found!")
    
def count_minimum_instructions_linear(barcode: str, min_to_try: int = 1) -> int:
    barcode_length = len(barcode)
    seen = set()
    seen_add = seen.add
    known = [c for c in barcode if c != '?']
    
    n_distinct = len(set([c for c in barcode if c != '?']))
    if n_distinct <= 1:
        # print(distinct)
        return 1
    
    # If there are more known than unknowns, the distinct knowns
    if len(known) >= len(barcode) - len(known):
        return n_distinct
    
    # print(f"Barcode {barcode}")
    
    
    for min_instructions in range(n_distinct, barcode_length):
        # print(f"Testing with {min_instructions}")
        # min_instructions = N iff all the k·N elements in the barcode
        # are the same colour or the '?'
        
        valid = True
        for start_position in range(0, barcode_length):
            if not valid:
                break
            # print(f"Checking from start position {start_position}")
            
            colour_seen: str = None
            for pos_to_check in range(start_position, barcode_length, min_instructions):
                # print(f"Checking {pos_to_check} -> {barcode[pos_to_check]}, {colour_seen=}")
                if colour_seen is None and barcode[pos_to_check] != '?':
                    colour_seen = barcode[pos_to_check]
                elif colour_seen is not None and barcode[pos_to_check] != colour_seen and barcode[pos_to_check] != '?':
                    # print(f"Breaking? {colour_seen=} - {barcode[pos_to_check]=}")
                    valid = False
                    break
                else:
                    pass
                    # print(f"What happens here? {colour_seen=} - {barcode[pos_to_check]=}")
        
        if valid:
            return min_instructions
            
    print(f"Barcode {barcode} not with solution????")
                

@timer()
def part1(input_data: str) -> str:
    parsed_input = parse_input(input_data)
    
    all_mins = [
        count_minimum_instructions_comb_v2(line)
        for line in parsed_input
    ]
    
    # print(all_mins)

    return str(sum(all_mins))


@timer()
def part2(input_data: str) -> str:
    parsed_input = "".join(parse_input(input_data))
    
    
    all_mins = [
        count_minimum_instructions_linear(parsed_input)
    ]
    
    # print(all_mins)

    return str(sum(all_mins))


def main(submit: bool = False):
    part_functions = [
        part1, 
        part2,
    ]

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
