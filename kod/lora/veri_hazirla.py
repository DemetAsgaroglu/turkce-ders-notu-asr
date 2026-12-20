# qlora eğitimi için girdi parçalarını hazırlar (gpu gerektirmez)
# eğitim: murat özalp videoları, altın geliştirme videosu (lXHvHFOFric) hariç
# doğrulama: neü bilişim topluluğu videoları (eğitimde olmayan konuşmacı, erken durdurma için)
# test konuşmacıları (recai oktaş, berk bayar) hiçbir şekilde kullanılmaz
# her parça için üç görünüm üretilir: ham large-v3, karma %10 hata, terim %50 hata
# hedef özet ve sorular gpu'da öğretmen modelle ham görünümden üretilir (kod/lora/hedef_uret.py)
# çalıştırma: python kod/lora/veri_hazirla.py

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("metrikler", "enjeksiyon"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from hata_enjeksiyonu import Injector  # noqa: E402
from hesapla import ASR_DIR  # noqa: E402
from kosul_uret import development_sdi_ratio, development_vocabulary  # noqa: E402
from parcalar import video_info  # noqa: E402

OUTPUT_DIR = ROOT / "veri" / "lora"
WINDOW_SECONDS = 135          # altın parçalarla aynı uzunluk (3 x 45 sn)
MIN_WORDS = 120               # sessiz veya çok kısa pencereler alınmaz
GOLD_DEV_VIDEO = "lXHvHFOFric"
VIEWS = [("ham", None, None), ("karma", "karma", 0.10), ("terim", "terim", 0.50)]
AUGMENT_SEED = 7              # deney seed'lerinden (13, 42, 2026) farklı tutulur


def split_of(row):
    if row["ayrim"] == "test":
        return "test"
    if row["video_id"] == GOLD_DEV_VIDEO:
        return "gelistirme_altin"
    return "dogrulama" if row["kanal"].startswith("NEÜ") else "egitim"


def windows(video_id):
    data = json.loads((ASR_DIR / "large-v3" / f"{video_id}.json").read_text(encoding="utf-8"))
    words = [w for s in data["segments"] for w in s["words"]]
    if not words:
        return []
    end_time = words[-1]["end"]
    result, start = [], 0.0
    while start < end_time:
        text = " ".join(w["word"].strip() for w in words if start <= w["start"] < start + WINDOW_SECONDS)
        if len(text.split()) >= MIN_WORDS:
            result.append((start, text))
        start += WINDOW_SECONDS
    return result


def main():
    videos = video_info()
    injector = Injector(development_vocabulary(), sdi_ratio=development_sdi_ratio())
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    split_rows, examples = [], []
    for video_id, row in sorted(videos.items()):
        kume = split_of(row)
        split_rows.append({"video_id": video_id, "kanal": row["kanal"], "kume": kume})
        if kume not in ("egitim", "dogrulama"):
            continue
        for start, text in windows(video_id):
            chunk_id = f"{video_id}_{int(start)}"
            for view, error_type, level in VIEWS:
                noisy = text if error_type is None else injector.inject(text, error_type, level, AUGMENT_SEED, chunk_id)[0]
                examples.append({"id": f"{chunk_id}_{view}", "parca": chunk_id, "video_id": video_id,
                                 "kanal": row["kanal"], "kume": kume, "gorunum": view, "metin": noisy})

    with open(OUTPUT_DIR / "ayrim.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["video_id", "kanal", "kume"])
        writer.writeheader()
        writer.writerows(split_rows)
    with open(OUTPUT_DIR / "girdiler.jsonl", "w", encoding="utf-8") as file:
        for example in examples:
            file.write(json.dumps(example, ensure_ascii=False) + "\n")

    for kume in ("egitim", "dogrulama"):
        chunks = {e["parca"] for e in examples if e["kume"] == kume}
        words = sum(len(e["metin"].split()) for e in examples if e["kume"] == kume and e["gorunum"] == "ham")
        print(f"{kume}: {len(chunks)} parça, {len(chunks) * len(VIEWS)} örnek, {words} kelime")


if __name__ == "__main__":
    main()
