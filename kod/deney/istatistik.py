# istatistiksel analiz: hata yayılımı eğrileri, h3, h4 ve telafi yöntemi karşılaştırmaları
# analiz birimi parçadır. aynı parçanın üç seed'i bağımsız gözlem değildir, önce parça içinde ortalaması alınır
# güven aralığı: parçalar yeniden örneklenerek %95 yüzdelik bootstrap (2000 tekrar)
# eşleştirilmiş testler: wilcoxon işaretli sıralar testi; çoklu karşılaştırmada holm düzeltmesi
# h3: spearman korelasyonu ve parça rastgele etkili karma model (ölçüt ~ wer + (1|parça))
# çalıştırma: python kod/deney/istatistik.py --girdi baseline_yayilim --olcut gumus_rougeL

import argparse
import csv
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULT_DIR = ROOT / "sonuclar" / "deney"
BOOTSTRAP = 2000
SEED = 42
GENERAL_TYPES = ["silme", "ekleme", "degistirme", "karma"]
# düşük değerin iyi olduğu ölçütler (hao: hata aktarım oranı)
LOWER_IS_BETTER = {"hao"}


def read_rows(name):
    with open(RESULT_DIR / f"{name}_olcut.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        for key, value in row.items():
            if value in ("", "None"):
                row[key] = None
            elif key not in ("id", "parca", "ayrim", "kanal", "kosul", "yontem", "soru_hata", "seed"):
                try:
                    row[key] = float(value)
                except ValueError:
                    pass
    return rows


def level_of(row):
    return None if row["seviye"] is None else round(float(row["seviye"]), 2)


# parça x koşul x seviye için seed'lerin ortalaması
def chunk_means(rows, metric, filters=None):
    groups = defaultdict(list)
    for row in rows:
        if row.get(metric) is None:
            continue
        if filters and not filters(row):
            continue
        groups[(row["parca"], row["kosul"], level_of(row))].append(row[metric])
    return {key: sum(v) / len(v) for key, v in groups.items()}


def bootstrap_ci(values, statistic=lambda v: sum(v) / len(v), seed=SEED):
    if not values:
        return (None, None)
    generator = random.Random(seed)
    samples = sorted(statistic([generator.choice(values) for _ in values]) for _ in range(BOOTSTRAP))
    return samples[int(0.025 * BOOTSTRAP)], samples[int(0.975 * BOOTSTRAP) - 1]


def wilcoxon(differences):
    from scipy.stats import wilcoxon as test
    nonzero = [d for d in differences if abs(d) > 1e-12]
    if len(nonzero) < 5:
        return None, None
    result = test(nonzero)
    n = len(nonzero)
    # eşleştirilmiş sıra-iki serili korelasyon (etki büyüklüğü)
    ranks = sorted(range(n), key=lambda i: abs(nonzero[i]))
    rank_of = {i: r + 1 for r, i in enumerate(ranks)}
    positive = sum(rank_of[i] for i in range(n) if nonzero[i] > 0)
    negative = sum(rank_of[i] for i in range(n) if nonzero[i] < 0)
    return result.pvalue, (positive - negative) / (n * (n + 1) / 2)


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i] if pvalues[i] is not None else 2)
    adjusted, running = [None] * len(pvalues), 0.0
    m = sum(p is not None for p in pvalues)
    for rank, i in enumerate(order):
        if pvalues[i] is None:
            continue
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def write(path, rows):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


# her koşul ve seviyede ortalama, %95 ga ve seed'ler arası standart sapma
def propagation_table(rows, metric):
    means = chunk_means(rows, metric)
    by_condition = defaultdict(list)
    for (parca, kosul, level), value in means.items():
        by_condition[(kosul, level)].append(value)
    seed_means = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row.get(metric) is not None and row["seed"] is not None:
            seed_means[(row["kosul"], level_of(row))][row["seed"]].append(row[metric])
    realized = defaultdict(list)
    for row in rows:
        realized[(row["kosul"], level_of(row))].append((row["wer"], row["tho"]))
    table = []
    for (kosul, level), values in sorted(by_condition.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
        low, high = bootstrap_ci(values)
        per_seed = [sum(v) / len(v) for v in seed_means[(kosul, level)].values()]
        seed_sd = None
        if len(per_seed) > 1:
            mean = sum(per_seed) / len(per_seed)
            seed_sd = math.sqrt(sum((v - mean) ** 2 for v in per_seed) / (len(per_seed) - 1))
        pairs = realized[(kosul, level)]
        table.append({"kosul": kosul, "seviye": level, "parca": len(values),
                      "gerceklesen_wer": sum(p[0] for p in pairs) / len(pairs),
                      "gerceklesen_tho": sum(p[1] for p in pairs) / len(pairs),
                      "olcut": metric, "ortalama": sum(values) / len(values), "ga_alt": low, "ga_ust": high,
                      "seed_sd": seed_sd})
    return table


# h3: hata oranı arttıkça kalite düşer mi
def h3_analysis(rows, metric):
    from scipy.stats import spearmanr
    results = []
    injected = [r for r in rows if r["kosul"] in GENERAL_TYPES + ["temiz"] and r.get(metric) is not None]
    for kosul in GENERAL_TYPES + ["tum"]:
        subset = [r for r in injected if kosul == "tum" or r["kosul"] in (kosul, "temiz")]
        rho, p = spearmanr([r["wer"] for r in subset], [r[metric] for r in subset])
        slope = slope_low = slope_high = p_model = None
        try:
            import pandas as pd
            import statsmodels.formula.api as smf
            frame = pd.DataFrame({"y": [r[metric] for r in subset], "wer": [r["wer"] for r in subset],
                                  "parca": [r["parca"] for r in subset]})
            fit = smf.mixedlm("y ~ wer", frame, groups=frame["parca"]).fit(reml=True)
            slope = fit.params["wer"]
            slope_low, slope_high = fit.conf_int().loc["wer"].tolist()
            p_model = fit.pvalues["wer"]
        except Exception as error:  # model yakınsamazsa yalnızca spearman raporlanır
            print(f"karma model kurulamadı ({kosul}): {error}")
        results.append({"kosul": kosul, "olcut": metric, "n": len(subset), "spearman_rho": rho, "spearman_p": p,
                        "egim_10puan_wer": None if slope is None else slope * 0.10,
                        "egim_ga_alt": None if slope_low is None else slope_low * 0.10,
                        "egim_ga_ust": None if slope_high is None else slope_high * 0.10, "egim_p": p_model})
    return results


# h4: aynı sayıda kelime bozulduğunda terim hatası terim dışı hatadan daha fazla kalite kaybı yaratır mı
def h4_analysis(rows, metric):
    means = chunk_means(rows, metric)
    chunks = sorted({parca for (parca, kosul, _) in means if kosul == "terim"})
    levels = sorted({lv for (_, kosul, lv) in means if kosul == "terim"})
    results = []
    for level in levels:
        diffs = []
        for parca in chunks:
            term, control = means.get((parca, "terim", level)), means.get((parca, "terim_disi", level))
            if term is not None and control is not None:
                # kayıp = temiz - bozuk; fark = terim kaybı - kontrol kaybı = kontrol - terim
                diffs.append(term - control if metric in LOWER_IS_BETTER else control - term)
        p, effect = wilcoxon(diffs)
        low, high = bootstrap_ci(diffs)
        results.append({"seviye": level, "olcut": metric, "parca": len(diffs),
                        "terim_kaybi_eksi_kontrol_kaybi": sum(diffs) / len(diffs) if diffs else None,
                        "ga_alt": low, "ga_ust": high, "wilcoxon_p": p, "etki_r": effect})
    for row, adjusted in zip(results, holm([r["wilcoxon_p"] for r in results])):
        row["holm_p"] = adjusted
    return results


# telafi: her yöntem baseline ile aynı parça ve koşulda eşleştirilerek karşılaştırılır
def compare_methods(baseline_rows, method_rows_by_name, metric, conditions=None):
    base = chunk_means(baseline_rows, metric)
    results = []
    for name, rows in method_rows_by_name.items():
        other = chunk_means(rows, metric)
        by_condition = defaultdict(list)
        for key, value in other.items():
            if key in base and (conditions is None or (key[1], key[2]) in conditions):
                by_condition[(key[1], key[2])].append((base[key], value))
        for (kosul, level), pairs in sorted(by_condition.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
            diffs = [v - b for b, v in pairs]
            p, effect = wilcoxon(diffs)
            low, high = bootstrap_ci(diffs)
            results.append({"yontem": name, "kosul": kosul, "seviye": level, "olcut": metric, "parca": len(pairs),
                            "baseline": sum(b for b, _ in pairs) / len(pairs),
                            "yontem_ort": sum(v for _, v in pairs) / len(pairs),
                            "fark": sum(diffs) / len(diffs), "ga_alt": low, "ga_ust": high,
                            "wilcoxon_p": p, "etki_r": effect})
    for row, adjusted in zip(results, holm([r["wilcoxon_p"] for r in results])):
        row["holm_p"] = adjusted
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--girdi", required=True)
    parser.add_argument("--olcut", nargs="+", default=["gumus_rougeL", "gumus_chrf", "gumus_terim_koruma", "hao"])
    parser.add_argument("--karsilastir", nargs="*", default=[], help="baseline ile karşılaştırılacak çıktılar")
    args = parser.parse_args()

    rows = read_rows(args.girdi)
    out = ROOT / "sonuclar" / "istatistik" / args.girdi
    propagation, h3, h4, comparison = [], [], [], []
    for metric in args.olcut:
        propagation += propagation_table(rows, metric)
        if any(r["kosul"] in GENERAL_TYPES for r in rows):
            h3 += h3_analysis(rows, metric)
        if any(r["kosul"] == "terim" for r in rows):
            h4 += h4_analysis(rows, metric)
        if args.karsilastir:
            comparison += compare_methods(rows, {n: read_rows(n) for n in args.karsilastir}, metric)
    write(out / "yayilim.csv", propagation)
    write(out / "h3.csv", h3)
    write(out / "h4.csv", h4)
    write(out / "karsilastirma.csv", comparison)
    print(f"yazıldı: {out}")


if __name__ == "__main__":
    main()
