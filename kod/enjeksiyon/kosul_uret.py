# tüm deney koşullarının girdi metinlerini üretir ve veri/enjeksiyon/kosullar.jsonl dosyasına yazar
# her satır: parça, koşul türü, seviye, seed, metin ve gerçekleşen wer/tho
# değiştirme sözlüğü ve s/d/i oranı yalnızca geliştirme konuşmacılarından çıkarılır (test sızıntısı yok)
# çalıştırma: python kod/enjeksiyon/kosul_uret.py

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))
sys.path.insert(0, str(ROOT / "kod" / "enjeksiyon"))

from hata_enjeksiyonu import SEEDS, TERM_LEVELS, WER_LEVELS, Injector  # noqa: E402
from hesapla import ASR_DIR, MODELS, edit_operations  # noqa: E402
from on_isleme import load_terms, match_terms, normalize_text  # noqa: E402
from parcalar import load_chunks, video_info  # noqa: E402

OUTPUT = ROOT / "veri" / "enjeksiyon" / "kosullar.jsonl"
GENERAL_TYPES = ["silme", "ekleme", "degistirme", "karma"]
TERM_TYPES = ["terim", "terim_disi"]


# değiştirme için gerçek kelime havuzu: geliştirme konuşmacılarının large-v3 çıktıları
def development_vocabulary():
    videos = video_info()
    counts = Counter()
    for video_id, row in videos.items():
        if row["ayrim"] != "gelistirme":
            continue
        data = json.loads((ASR_DIR / "large-v3" / f"{video_id}.json").read_text(encoding="utf-8"))
        for segment in data["segments"]:
            counts.update(normalize_text(segment["text"]))
    # tek geçen kelimeler çoğunlukla asr hatasıdır, havuza alınmaz
    return [word for word, count in counts.items() if count >= 2 and len(word) >= 3]


# whisper large-v3'ün geliştirme altın bölümlerindeki s, d, i oranı
def development_sdi_ratio():
    path = ROOT / "sonuclar" / "altin" / "bolum_sonuclari.csv"
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = [r for r in csv.DictReader(file) if r["model"] == "large-v3" and r["ayrim"] == "gelistirme"]
    return tuple(sum(int(r[key]) for r in rows) for key in ("s", "d", "i"))


# temiz metne göre gerçekleşen wer ve tho
def realized(clean, noisy, terms):
    reference, hypothesis = normalize_text(clean), normalize_text(noisy)
    s, d, i, _ = edit_operations(reference, hypothesis)
    reference_terms, hypothesis_terms = match_terms(reference, terms), match_terms(hypothesis, terms)
    errors = sum(max(c - hypothesis_terms[t], 0) for t, c in reference_terms.items())
    total = sum(reference_terms.values())
    return {"wer": (s + d + i) / len(reference), "tho": errors / total if total else 0.0,
            "terim_sayisi": total}


def build_conditions():
    terms = load_terms()
    sdi = development_sdi_ratio()
    injector = Injector(development_vocabulary(), sdi_ratio=sdi)
    rows = []
    for chunk in load_chunks():
        base = {key: chunk[key] for key in ("parca", "video_id", "kanal", "ayrim", "baslangic", "bitis")}

        def add(kosul, level, seed, text):
            rows.append({**base, "kosul": kosul, "seviye": level, "seed": seed, "metin": text,
                         **realized(chunk["metin"], text, terms)})

        add("temiz", 0.0, None, chunk["metin"])
        for model in MODELS:
            add(f"asr_{model}", None, None, chunk["asr"][model])
        for seed in SEEDS:
            for error_type in GENERAL_TYPES:
                for level in WER_LEVELS:
                    text, _, _ = injector.inject(chunk["metin"], error_type, level, seed, key=chunk["parca"])
                    add(error_type, level, seed, text)
            for error_type in TERM_TYPES:
                for level in TERM_LEVELS:
                    text, _, _ = injector.inject(chunk["metin"], error_type, level, seed, key=chunk["parca"])
                    add(error_type, level, seed, text)
    return rows, sdi


def main():
    rows, sdi = build_conditions()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")

    # hedef ve gerçekleşen hata oranlarının özeti
    summary = {}
    for row in rows:
        key = (row["kosul"], row["seviye"])
        summary.setdefault(key, []).append(row)
    table = []
    for (kosul, level), group in summary.items():
        table.append({"kosul": kosul, "seviye": level, "n": len(group),
                      "wer_ort": sum(r["wer"] for r in group) / len(group),
                      "tho_ort": sum(r["tho"] for r in group) / len(group)})
    out = ROOT / "sonuclar" / "enjeksiyon"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "gerceklesen_hata.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(table[0].keys()))
        writer.writeheader()
        writer.writerows(table)
    print(f"s/d/i (gelistirme, large-v3): {sdi}")
    print(f"{len(rows)} koşul satırı yazıldı: {OUTPUT}")
    for row in table:
        print(row)


if __name__ == "__main__":
    main()
