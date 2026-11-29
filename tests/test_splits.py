from pathlib import Path

from wikiwisata.experiments.config import SPLIT_FILES
from wikiwisata.experiments.pipeline import load_split

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "data/benchmark"


def test_smoke_and_dev_files_exist() -> None:
    for split in ("smoke", "dev"):
        assert (BENCHMARK / SPLIT_FILES[split]).exists(), split


def test_load_dev_split() -> None:
    items = load_split("dev")
    assert len(items) == 25
    assert len({item["id"] for item in items}) == 25
    assert all(item.get("split") == "dev" for item in items)
    assert all("answerable" in item for item in items)
    assert all("slice" in item for item in items)
