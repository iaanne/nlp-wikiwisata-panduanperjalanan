import torch

from wikiwisata.experiments.train_lora import assemble_example


def test_assemble_example_mempertahankan_label_jawaban() -> None:
    prompt = list(range(100))
    answer = list(range(1000, 1010))

    input_ids, labels = assemble_example(prompt, answer, max_length=128)

    assert input_ids.shape == labels.shape
    assert input_ids.tolist()[0] == prompt + answer + answer[-1:]
    masked = [value for value in labels.tolist()[0] if value == -100]
    assert len(masked) == len(prompt)
    assert labels.tolist()[0][len(prompt) :] == answer + answer[-1:]


def test_assemble_example_memotong_prompt_di_tengah() -> None:
    prompt = list(range(2000))
    answer = list(range(5000, 5100))

    input_ids, labels = assemble_example(prompt, answer, max_length=256)

    tokens = input_ids.tolist()[0]
    assert len(tokens) == 256
    assert tokens[:50] == prompt[:50]
    assert tokens[len(tokens) - len(answer) - 1 :] == answer + answer[-1:]
    assert torch.equal(labels, torch.tensor([[-100] * (256 - len(answer) - 1) + answer + answer[-1:]]))


def test_assemble_example_menolak_jawaban_terlalu_panjang() -> None:
    assert assemble_example([1, 2, 3], list(range(200)), max_length=128) is None
