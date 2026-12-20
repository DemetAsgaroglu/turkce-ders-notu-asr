# altın transkript bölümlerini özet ve soru üretimi için parçalara ayırır
# vizede parça 7,5 dakikaydı ve 8 parça çıkıyordu; anlamlılık testi için bu sayı yetersizdi
# finalde parça 3 bölüm (yaklaşık 2,25 dakika, ~270 kelime) olarak alınır: 24 parça, 18'i test
# videonun sonunda 3'ten az bölüm kalırsa son parçaya eklenir, böylece kısa parça oluşmaz

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))

from hesapla import ASR_DIR, MODELS, REFERENCE_DIRS, VIDEO_LIST, read_reference, words_in_range  # noqa: E402

CHUNK_SEGMENTS = 3
SEGMENT_SECONDS = 45


def video_info():
    with open(VIDEO_LIST, encoding="utf-8-sig", newline="") as file:
        return {row["video_id"]: row for row in csv.DictReader(file)}


# art arda gelen bölümleri sabit boyutlu parçalara böler
def split_segments(segments, size=CHUNK_SEGMENTS):
    runs, current = [], []
    for segment in segments:
        gap = current and float(segment["baslangic"]) != float(current[-1]["baslangic"]) + SEGMENT_SECONDS
        if gap:
            runs.append(current)
            current = []
        current.append(segment)
    if current:
        runs.append(current)

    chunks = []
    for run in runs:
        pieces = [run[i:i + size] for i in range(0, len(run), size)]
        if len(pieces) > 1 and len(pieces[-1]) < size:
            pieces[-2].extend(pieces.pop())
        chunks.extend(piece for piece in pieces if len(piece) >= size)
    return chunks


# altın parçaları ve aynı aralığın whisper metinlerini döndürür
def load_chunks(reference="altin"):
    videos = video_info()
    chunks = []
    for path in sorted(REFERENCE_DIRS[reference].glob("*.tsv")):
        video_id = path.stem
        asr_words = {}
        for model in MODELS:
            data = json.loads((ASR_DIR / model / f"{video_id}.json").read_text(encoding="utf-8"))
            asr_words[model] = [word for segment in data["segments"] for word in segment["words"]]
        for piece in split_segments(read_reference(path)):
            start, end = float(piece[0]["baslangic"]), float(piece[-1]["bitis"])
            chunks.append({
                "parca": f"{video_id}_{int(start)}",
                "video_id": video_id,
                "kanal": videos[video_id]["kanal"],
                "ayrim": videos[video_id]["ayrim"],
                "baslangic": start,
                "bitis": end,
                "bolum_sayisi": len(piece),
                "metin": " ".join(segment["metin"] for segment in piece),
                "asr": {model: words_in_range(asr_words[model], start, end) for model in MODELS},
            })
    return chunks


if __name__ == "__main__":
    for chunk in load_chunks():
        print(chunk["parca"], chunk["ayrim"], chunk["bolum_sayisi"], len(chunk["metin"].split()))
