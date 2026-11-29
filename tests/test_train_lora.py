from pathlib import Path

import pytest

from wikiwisata.experiments.train_lora import train

ROOT = Path(__file__).resolve().parents[1]


def test_train_rejects_empty_dataset(tmp_path: Path) -> None:
    empty = tmp_path / "b5_sft.jsonl"
    empty.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="Dataset kosong"):
        train(ROOT / "configs/experiments/b5_lora_qlora.yaml", data_path=empty)
