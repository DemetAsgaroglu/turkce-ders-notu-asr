# deney çıktılarını değerlendirir ve satır düzeyinde ölçüt tablosu yazar
# iki referans türü vardır:
#   gumus  : aynı parçanın temiz (altın) transkriptinden baseline ile üretilen çıktı. hata yayılımını ölçer;
#            insan referansı değildir, mutlak kaliteyi göstermez
#   insan  : veri/referans_ozet/referanslar.tsv içinde durum=dogrulandi olan insan özet ve soruları
# çalıştırma: python kod/deney/degerlendir.py --girdi baseline_yayilim [--bertscore]

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("metrikler", "deney"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from olcutler import (best_match_similarity, chrf, error_transfer, ngram_f1, question_validity,  # noqa: E402
                      rouge_l, split_questions, term_retention)
from on_isleme import load_terms, normalize_text  # noqa: E402

RESULT_DIR = ROOT / "sonuclar" / "deney"
CONDITIONS = ROOT / "veri" / "enjeksiyon" / "kosullar.jsonl"
HUMAN_REFS = ROOT / "veri" / "referans_ozet" / "referanslar.tsv"
SILVER_SOURCES = ["baseline_yayilim", "baseline_telafi", "baseline_secim"]


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


# gümüş referans: baseline'ın temiz girdideki çıktısı
def silver_references(sources=SILVER_SOURCES):
    refs = {}
    for name in sources:
        path = RESULT_DIR / f"{name}.jsonl"
        if path.exists():
            for row in read_jsonl(path):
                if row["kosul"] == "temiz":
                    refs.setdefault(row["parca"], row)
    return refs


def human_references():
    if not HUMAN_REFS.exists():
        return {}
    with open(HUMAN_REFS, encoding="utf-8-sig", newline="") as file:
        return {r["parca"]: r for r in csv.DictReader(file, delimiter="\t") if r.get("durum") == "dogrulandi"}


def score(candidate, reference_summary, reference_questions, terms, prefix):
    cand, ref = normalize_text(candidate["ozet"]), normalize_text(reference_summary)
    kept, total = term_retention(ref, cand, terms)
    questions = split_questions(candidate["sorular"])
    return {
        f"{prefix}_rouge1": ngram_f1(ref, cand, 1),
        f"{prefix}_rouge2": ngram_f1(ref, cand, 2),
        f"{prefix}_rougeL": rouge_l(ref, cand),
        f"{prefix}_chrf": chrf(reference_summary, candidate["ozet"]),
        f"{prefix}_terim_kept": kept,
        f"{prefix}_terim_toplam": total,
        f"{prefix}_terim_koruma": kept / total if total else None,
        f"{prefix}_soru_benzerlik": best_match_similarity(reference_questions, questions),
    }


def add_bertscore(rows, outputs, references, prefix):
    from bert_score import score as bert
    targets = [(row, o["ozet"].strip(), references[o["parca"]].strip())
               for row, o in zip(rows, outputs) if o["parca"] in references]
    filled = [t for t in targets if t[1] and t[2]]
    for row, _, _ in targets:  # boş özetin benzerliği 0'dır; kütüphane boş metinde hata verir
        row[f"{prefix}_bertscore"] = 0.0
    if not filled:
        return
    _, _, f1 = bert([t[1] for t in filled], [t[2] for t in filled], lang="tr", rescale_with_baseline=False,
                    batch_size=16)
    for (row, _, _), value in zip(filled, f1.tolist()):
        row[f"{prefix}_bertscore"] = value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--girdi", required=True, nargs="+")
    parser.add_argument("--bertscore", action="store_true")
    parser.add_argument("--gumus", nargs="+", default=SILVER_SOURCES,
                        help="gümüş referansın alınacağı çıktı dosyaları (temiz koşul)")
    args = parser.parse_args()

    terms = load_terms()
    conditions = {f"{r['parca']}|{r['kosul']}|{r['seviye']}|{r['seed']}": r for r in read_jsonl(CONDITIONS)}
    clean_text = {r["parca"]: r["metin"] for r in conditions.values() if r["kosul"] == "temiz"}
    silver, human = silver_references(args.gumus), human_references()

    for name in args.girdi:
        outputs = read_jsonl(RESULT_DIR / f"{name}.jsonl")
        rows = []
        for out in outputs:
            source = conditions[out["id"]]["metin"]
            valid, questions, reasons = question_validity(out["sorular"], source)
            moved, injected = error_transfer(clean_text[out["parca"]], source, out["ozet"] + " " + out["sorular"])
            row = {k: out[k] for k in ("id", "parca", "ayrim", "kanal", "kosul", "seviye", "seed", "wer", "tho",
                                         "yontem")}
            row.update({"ozet_kelime": len(normalize_text(out["ozet"])), "soru_sayisi": len(questions),
                        "soru_gecerli": int(valid), "soru_hata": ";".join(reasons),
                        "hao_aktarilan": moved, "hao_toplam": injected,
                        "hao": moved / injected if injected else None, "sure_sn": out.get("sure_sn")})
            if out["parca"] in silver:
                ref = silver[out["parca"]]
                row.update(score(out, ref["ozet"], split_questions(ref["sorular"]), terms, "gumus"))
            if out["parca"] in human:
                ref = human[out["parca"]]
                row.update(score(out, ref["ozet_insan"], [q for q in ref["sorular_insan"].split(" | ") if q],
                                 terms, "insan"))
            rows.append(row)
        if args.bertscore:
            add_bertscore(rows, outputs, {p: r["ozet"] for p, r in silver.items()}, "gumus")
            add_bertscore(rows, outputs, {p: r["ozet_insan"] for p, r in human.items()}, "insan")

        fields = sorted({k for row in rows for k in row}, key=lambda k: list(rows[0].keys()).index(k)
                        if k in rows[0] else 999)
        path = RESULT_DIR / f"{name}_olcut.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        print(f"{name}: {len(rows)} satır -> {path}")


if __name__ == "__main__":
    main()
