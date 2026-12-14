from pathlib import Path
from logs.analyze import Event, analyze, fast, nested, parse


def test_file():
    path = Path(__file__).parents[1] / "logs" / "example.txt"
    with path.open(encoding="utf-8") as f:
        assert analyze(f, True) == {"errors":{"web":2,"db":1},"skipped":1}


def test_invalid():
    assert parse("wrong ERROR db failure") is None
    assert parse("2026-10-12 OTHER web ok") is None
    assert analyze([]) == {"errors":{},"skipped":0}


def test_zero_errors():
    rows = [Event("INFO","db"),Event("ERROR","web")]
    assert nested(rows) == fast(rows) == {"web":1,"db":0}
