# konuşmacıdan bağımsız ayrım ve veri sızıntısı kontrolleri
# çalıştırma: python -m pytest testler -q

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))
sys.path.insert(0, str(ROOT / "kod" / "enjeksiyon"))

from parcalar import load_chunks, video_info  # noqa: E402


def test_no_speaker_in_two_splits():
    splits = {}
    for row in video_info().values():
        splits.setdefault(row["kanal"], set()).add(row["ayrim"])
    assert all(len(values) == 1 for values in splits.values()), splits


def test_chunk_counts_and_split():
    chunks = load_chunks()
    assert len(chunks) == 24
    assert sum(c["ayrim"] == "test" for c in chunks) == 18
    assert len({c["parca"] for c in chunks}) == 24


def test_lora_split_has_no_test_speaker():
    path = ROOT / "veri" / "lora" / "ayrim.csv"
    if not path.exists():
        return
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    test_speakers = {r["kanal"] for r in video_info().values() if r["ayrim"] == "test"}
    assert not any(r["kanal"] in test_speakers for r in rows if r["kume"] in ("egitim", "dogrulama"))
