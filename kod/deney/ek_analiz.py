# ek (keşifsel) analizler. sonuçlar görüldükten sonra eklenmiştir, belgelerde böyle belirtilir
# neden: gümüş referans baseline'ın kendi temiz çıktısıdır. başka bir yöntem temiz girdide bile farklı yazdığı
#        için bu referansa göre düşük puan alır. yöntemleri karşılaştırırken bu yanlılıktan arınmış ölçütler gerekir
# 1. yontem.csv    : her yöntem kendi temiz çıktısıyla (dayanıklılık) ve altın transkriptle (sadakat) ölçülür
# 2. h3_temizsiz.csv: temiz girdide benzerlik tanım gereği 1'dir ve eğimi büyütür; h3 bu nokta çıkarılarak yinelenir
# 3. h4_ayrim.csv  : h4 yalnızca test parçalarında ve konuşmacı bazında yinelenir
# 4. terim_onarim.csv: girdide kaybolan terimlerin ne kadarı çıktıda doğru yazılıyor
# çalıştırma: python kod/deney/ek_analiz.py

import json
import sys
import warnings
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("metrikler", "deney"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from istatistik import bootstrap_ci, holm, read_rows, wilcoxon, write  # noqa: E402
from olcutler import chrf  # noqa: E402
from on_isleme import load_terms, match_terms, normalize_text  # noqa: E402

OUT = ROOT / "sonuclar" / "istatistik" / "ek_analiz"
METHODS = ["baseline_yayilim", "rag_telafi", "lora_telafi", "rag_lora_telafi"]
MIN_WORD, STEM = 4, 5  # kök karşılığı olarak ilk 5 harf; kısa kelimeler (ve, bir) sayılmaz


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def stems(text):
    return [w[:STEM] for w in normalize_text(text) if len(w) >= MIN_WORD]


def fidelity(output, clean, terms):
    """çıktının temiz ders metnine sadakati: kaynak desteği, konu dışı terim oranı, kaynak terim kapsamı."""
    source, produced = set(stems(clean)), stems(output)
    source_terms = {t for t, c in match_terms(normalize_text(clean), terms).items() if c}
    output_terms = {t for t, c in match_terms(normalize_text(output), terms).items() if c}
    return {
        "kaynak_destegi": sum(w in source for w in produced) / len(produced) if produced else None,
        "konu_disi_terim": len(output_terms - source_terms) / len(output_terms) if output_terms else None,
        "terim_kapsami": len(output_terms & source_terms) / len(source_terms) if source_terms else None,
    }


def method_rows():
    terms = load_terms()
    clean = {r["parca"]: r["metin"] for r in read_jsonl(ROOT / "veri" / "enjeksiyon" / "kosullar.jsonl")
             if r["kosul"] == "temiz"}
    values = defaultdict(lambda: defaultdict(list))
    for method in METHODS:
        rows = [r for r in read_jsonl(ROOT / "sonuclar" / "deney" / f"{method}.jsonl") if r["ayrim"] == "test"]
        own = {r["parca"]: r["ozet"] for r in rows if r["kosul"] == "temiz"}
        for r in rows:
            key = (method, r["kosul"], r["seviye"])
            scores = fidelity(r["ozet"], clean[r["parca"]], terms)
            if r["kosul"] != "temiz":
                scores["kendi_chrf"] = chrf(own[r["parca"]], r["ozet"])
            for metric, value in scores.items():
                if value is not None:
                    values[(metric, *key)][r["parca"]].append(value)
    return {k: {p: sum(v) / len(v) for p, v in by.items()} for k, by in values.items()}


def compare(values):
    conditions = sorted({k[2:] for k in values if k[1] == "rag_telafi"}, key=lambda c: (c[0], c[1] or 0))
    results = []
    for metric in ("kendi_chrf", "kaynak_destegi", "konu_disi_terim", "terim_kapsami"):
        block = []
        for method in METHODS[1:]:
            for condition in conditions:
                base, other = (values.get((metric, m, *condition)) for m in (METHODS[0], method))
                if not base or not other:
                    continue
                chunks = sorted(set(base) & set(other))
                diffs = [other[c] - base[c] for c in chunks]
                p, effect = wilcoxon(diffs)
                low, high = bootstrap_ci(diffs)
                block.append({"olcut": metric, "yontem": method, "kosul": condition[0], "seviye": condition[1],
                              "parca": len(chunks), "baseline": sum(base[c] for c in chunks) / len(chunks),
                              "yontem_ort": sum(other[c] for c in chunks) / len(chunks),
                              "fark": sum(diffs) / len(diffs), "ga_alt": low, "ga_ust": high, "wilcoxon_p": p,
                              "etki_r": effect})
        for row, adjusted in zip(block, holm([r["wilcoxon_p"] for r in block])):
            row["holm_p"] = adjusted
        results += block
    return results


def h3_without_clean(rows, metrics):
    import pandas as pd
    import statsmodels.formula.api as smf
    results = []
    for metric in metrics:
        for kind in ("silme", "ekleme", "degistirme", "karma"):
            data = pd.DataFrame([{"y": r[metric], "wer": r["wer"] * 10, "parca": r["parca"]} for r in rows
                                 if r["kosul"] == kind and r[metric] is not None])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.mixedlm("y ~ wer", data, groups=data["parca"]).fit(reml=True)
            low, high = fit.conf_int().loc["wer"]
            results.append({"olcut": metric, "kosul": kind, "n": len(data), "egim_10puan_wer": fit.params["wer"],
                            "ga_alt": low, "ga_ust": high, "p": fit.pvalues["wer"]})
    return results


def h4_by_group(rows, metrics):
    groups = {"test": lambda r: r["ayrim"] == "test", "Recai Oktaş": lambda r: r["kanal"] == "Recai Oktaş",
              "Berk Bayar": lambda r: r["kanal"] == "Berk Bayar"}
    results = []
    for metric in metrics:
        for group, keep in groups.items():
            for level in (0.25, 0.5, 0.75, 1.0):
                means = {}
                for kind in ("terim", "terim_disi"):
                    by = defaultdict(list)
                    for r in rows:
                        if keep(r) and r["kosul"] == kind and r["seviye"] == level and r[metric] is not None:
                            by[r["parca"]].append(r[metric])
                    means[kind] = {p: sum(v) / len(v) for p, v in by.items()}
                chunks = sorted(set(means["terim"]) & set(means["terim_disi"]))
                diffs = [means["terim_disi"][c] - means["terim"][c] for c in chunks]
                p, effect = wilcoxon(diffs)
                low, high = bootstrap_ci(diffs)
                results.append({"olcut": metric, "grup": group, "seviye": level, "parca": len(chunks),
                                "terim_ek_kaybi": sum(diffs) / len(diffs), "ga_alt": low, "ga_ust": high,
                                "wilcoxon_p": p, "etki_r": effect})
    return results


def term_repair():
    """temiz metinde olup gürültülü girdide hiç doğru geçmeyen terimlerden kaçı çıktıda doğru yazılmış."""
    terms = load_terms()
    conditions = read_jsonl(ROOT / "veri" / "enjeksiyon" / "kosullar.jsonl")
    key = lambda r: (r["parca"], r["kosul"], r["seviye"], r["seed"])  # noqa: E731
    noisy = {key(r): r["metin"] for r in conditions}
    clean = {r["parca"]: r["metin"] for r in conditions if r["kosul"] == "temiz"}

    def found(text):
        return {t for t, c in match_terms(normalize_text(text), terms).items() if c}

    counts = {"gercek_whisper": [0, 0], "yapay_terim_100": [0, 0]}
    for r in read_jsonl(ROOT / "sonuclar" / "deney" / "baseline_yayilim.jsonl"):
        group = "gercek_whisper" if r["kosul"].startswith("asr_") else \
            "yapay_terim_100" if r["kosul"] == "terim" and r["seviye"] == 1.0 else None
        if group:
            lost = found(clean[r["parca"]]) - found(noisy[key(r)])
            counts[group][0] += len(lost)
            counts[group][1] += len(lost & found(r["ozet"] + " " + r["sorular"]))
    return [{"grup": g, "kaybolan_terim": n, "onarilan": k, "oran": k / n} for g, (n, k) in counts.items()]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = read_rows("baseline_yayilim")
    metrics = ["gumus_rougeL", "gumus_chrf", "gumus_bertscore", "gumus_terim_koruma", "gumus_soru_benzerlik"]
    write(OUT / "yontem.csv", compare(method_rows()))
    write(OUT / "h3_temizsiz.csv", h3_without_clean(rows, metrics))
    write(OUT / "h4_ayrim.csv", h4_by_group(rows, metrics))
    write(OUT / "terim_onarim.csv", term_repair())
    print(f"yazıldı: {OUT}")


if __name__ == "__main__":
    main()
