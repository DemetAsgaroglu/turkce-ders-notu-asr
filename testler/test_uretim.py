# bellek yetmediğinde grup bölme: çıktı sırası korunur, tek örnek de sığmazsa hata verilir (gpu gerekmez)

import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kod" / "uretim"))

from llm import LocalLLM  # noqa: E402


class OutOfMemoryError(RuntimeError):
    pass


def fake_llm(limit):
    llm = LocalLLM.__new__(LocalLLM)
    llm.batch_size = 8
    llm.torch = types.SimpleNamespace(cuda=types.SimpleNamespace(OutOfMemoryError=OutOfMemoryError,
                                                                 empty_cache=lambda: None))
    llm._format = lambda p: p

    def run(batch):
        if len(batch) > limit:
            raise OutOfMemoryError
        return [p.upper() for p in batch]
    llm._run = run
    return llm


@pytest.mark.parametrize("limit", [1, 3, 8])
def test_split_keeps_order(limit):
    prompts = [f"p{i}" for i in range(19)]
    assert fake_llm(limit).generate(prompts) == [p.upper() for p in prompts]


def test_single_prompt_too_long_raises():
    with pytest.raises(OutOfMemoryError):
        fake_llm(0).generate(["p"])
