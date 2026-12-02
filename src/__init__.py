import importlib
import os
import sys
from pathlib import Path


def run_day():
    if len(sys.argv) < 2:
        print("Usage: uv run solve <day>")
        sys.exit(1)
    day = int(sys.argv[1])

    input_dir = Path(f"inputs/day{day:02d}/")
    main_input = input_dir / f"day{day:02d}.txt"
    all_inputs = [
        input_dir / x for x in sorted(os.listdir(input_dir)) if x != f"day{day:02d}.txt"
    ]

    module = importlib.import_module(f"src.day{day:02d}")

    def _run_module_on_input_file(path: Path, main: bool = False):
        if main:
            print("Main Input:")
        else:
            print(path)
        with open(path) as f:
            lines = [x.strip() for x in f]
            if lines[-1] == "":
                lines.pop()

        part1, part2 = module.main(lines)
        print(part1)
        print(part2)

    for input_file in all_inputs:
        _run_module_on_input_file(input_file)

    _run_module_on_input_file(main_input, True)
