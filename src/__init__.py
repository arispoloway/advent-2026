import importlib
import re
import sys
import time
from pathlib import Path


def _run_module_on_input(module, path: Path, header: str | None = None) -> float:
    start = time.perf_counter()
    print("-" * 20)
    if header:
        print(header)

    with open(path) as f:
        lines = [x.strip() for x in f]
        if lines and lines[-1] == "":
            lines.pop()

    answers = module.main(lines)
    for a in answers:
        print(a)

    duration = time.perf_counter() - start
    print(f"(in {duration:.03f}s)")
    return duration


def run_day():
    if len(sys.argv) < 2:
        print("Usage: uv run solve <day>")
        sys.exit(1)
    day = int(sys.argv[1])

    input_dir = Path(f"inputs/day{day:02d}")
    main_input = input_dir / f"day{day:02d}.txt"
    sample_inputs = sorted(
        p for p in input_dir.iterdir() if p.is_file() and p.name != main_input.name
    )

    module = importlib.import_module(f"src.day{day:02d}")

    for input_file in sample_inputs:
        _run_module_on_input(module, input_file, header=str(input_file))

    _run_module_on_input(module, main_input)


def run_all():
    src_dir = Path("src")
    day_pattern = re.compile(r"^day(\d+)\.py$")

    days = sorted(
        int(match.group(1))
        for path in src_dir.iterdir()
        if (match := day_pattern.match(path.name))
    )

    total_duration = 0.0
    for day in days:
        main_input = Path(f"inputs/day{day:02d}/day{day:02d}.txt")
        if not main_input.exists():
            print("-" * 20)
            print(f"Day {day:02d} (skipped: {main_input} not found)")
            continue

        module = importlib.import_module(f"src.day{day:02d}")
        total_duration += _run_module_on_input(
            module, main_input, header=f"Day {day:02d}"
        )

    print("=" * 20)
    print(f"Total: {total_duration:.03f}s")
