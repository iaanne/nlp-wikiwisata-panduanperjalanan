import json

from scripts.upgrade_b5_dataset import (
    build_abstain_completion,
    contains_answer,
    make_block,
    question_from_tail,
    split_prompt,
)


def _prompt(blocks: list[str], question: str = "Di mana letak Arang?") -> str:
    return (
        "Aturan\n\nPassage:\n"
        + "\n\n".join(blocks)
        + f"\n\nPertanyaan: {question}\nTanggal perjalanan: 2026-07-29\n"
    )


def test_split_prompt_memecah_passage_dan_pertanyaan() -> None:
    blocks = [
        "[1] passage_id=1 | title=Arang | section=Pahami | lastedit=2026-07-29\nKota Arang di Chhattisgarh.",
    ]
    head, parsed, tail = split_prompt(_prompt(blocks))

    assert head == "Aturan\n\n"
    assert parsed == blocks
    assert question_from_tail(tail) == "Di mana letak Arang?"


def test_make_block_menomori_ulang() -> None:
    block = "[3] passage_id=3 | title=Arang | section=Pahami\nTeks passage."

    assert make_block(1, block) == "[1] passage_id=3 | title=Arang | section=Pahami\nTeks passage."


def test_contains_answer_mendeteksi_kebocoran() -> None:
    block = "[1] passage_id=1 | title=Arang | section=Pahami\nKota Arang terkenal dengan kuil Jain dan Hindu."

    assert contains_answer(block, "Kota Arang terkenal dengan kuil Jain")
    assert not contains_answer(block, "Pantai di Bali cocok untuk menyelam")


def test_abstain_completion_mengikuti_skema() -> None:
    completion = build_abstain_completion()

    assert completion["verdict"] == "abstain"
    assert completion["claims"] == []
    assert completion["abstain_reason"]
    assert json.dumps(completion)
