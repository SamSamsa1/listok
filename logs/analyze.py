"""Запуск: python -m logs.analyze logs/example.txt --compare"""
import argparse
import json
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import median
from timeit import repeat


@dataclass(frozen=True)
class Event:
    level: str
    service: str


def parse(line):
    parts = line.split(maxsplit=3)
    if len(parts) != 4 or parts[1] not in {"INFO", "WARNING", "ERROR", "DEBUG"}:
        return None
    try:
        datetime.fromisoformat(parts[0])
    except ValueError:
        return None
    return Event(parts[1], parts[2])


def nested(events):
    result = {}
    for service in sorted({e.service for e in events}):
        count = 0
        for event in events:
            if event.service == service and event.level == "ERROR":
                count += 1
        result[service] = count
    return result


def fast(events):
    counts = Counter()
    for event in events:
        counts[event.service] += int(event.level == "ERROR")
    return dict(counts)


def analyze(lines, compare=False):
    skipped = 0

    def valid():
        nonlocal skipped
        for line in lines:
            event = parse(line)
            if event is None:
                skipped += 1
            else:
                yield event

    events = list(valid()) if compare else valid()
    result = fast(events)
    if compare and result != nested(events):
        raise AssertionError("Разные результаты подсчёта")
    return {"errors": result, "skipped": skipped}


def benchmark(n=50000, k=100):
    events = [Event("ERROR" if i % 7 == 0 else "INFO", f"app{i % k}") for i in range(n)]
    assert nested(events) == fast(events)
    for fn in (nested, fast):
        times = repeat(lambda: fn(events), number=1, repeat=5)
        print(f"{fn.__name__}: {median(times)*1000:.3f} ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    if args.benchmark:
        benchmark()
    elif args.file:
        with args.file.open(encoding="utf-8") as src:
            print(json.dumps(analyze(src, args.compare), ensure_ascii=False, indent=2))
    else:
        parser.error("Укажите файл или --benchmark")
