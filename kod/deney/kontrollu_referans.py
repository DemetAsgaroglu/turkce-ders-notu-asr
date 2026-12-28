# kontrol edilmiş referans özet ve sorularla değerlendirme (veri/referans_ozet/referanslar.tsv, durum=dogrulandi)
# referansların taslağı yapay zekâyla hazırlanmış, insan kontrolünden geçmiştir (ayrıntı: veri/VERI_KARTI.md)
# gümüş referanstan farkı: referans hiçbir yöntemin çıktısı değildir, bu yüzden baseline'ı kayırmaz
# çıktı: sonuclar/istatistik/kontrollu_referans/{yontem,yayilim,h3,h4}.csv
# çalıştırma: python kod/deney/kontrollu_referans.py

import json
import sys
import warnings
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "deney"))

from degerlendir import human_references, score  # noqa: E402
from istatistik import bootstrap_ci, holm, wilcoxon, write  # noqa: E402
from on_isleme import load_terms  # noqa: E402

OUT = ROOT / "sonuclar" / "istatistik" / "kontrollu_referans"
METHODS = ["baseline_yayilim", "rag_telafi", "lora_telafi", "rag_lora_telafi"]
METRICS = ["rougeL", "chrf", "terim_koruma", "soru_benzerlik"]


def chunk_scores(references, terms):
    """(ölçüt, yöntem, koşul, seviye) -> {parça: seed ortalaması}"""
    values = defaultdict(lambda: defaultdict(list))
    for method in METHODS:
        for line in open(ROOT / "sonuclar" / "deney" / f"{method}.jsonl", encoding="utf-8"):
            r = json.loads(line)
            ref = references.get(r["parca"])
            if not ref:
                continue
            scores = score(r, ref["ozet_insan"], ref["sorular_insan"].split(" | "), terms, "i")
            for metric in METRICS:
                if scores[f"i_{metric}"] is not None:
                    values[(metric, method, r["kosul"], r["seviye"])][r["parca"]].append(scores[f"i_{metric}"])
    return {k: {p: sum(v) / len(v) for p, v in by.items()} for k, by in values.items()}


def paired(a, b):
    """b - a farkı, ortak parçalar üzerinde"""
    chunks = sorted(set(a) & set(b))
    diffs = [b[c] - a[c] for c in chunks]
    p, effect = wilcoxon(diffs)
    low, high = bootstrap_ci(diffs)
    return {"parca": len(chunks), "a_ort": sum(a[c] for c in chunks) / len(chunks),
            "b_ort": sum(b[c] for c in chunks) / len(chunks), "fark": sum(diffs) / len(diffs),
            "ga_alt": low, "ga_ust": high, "wilcoxon_p": p, "etki_r": effect}


def slopes(references, terms):
    """karma hatada 10 puanlık wer artışı başına değişim: ölçüt ~ wer + (1 | parça)"""
    import pandas as pd
    import statsmodels.formula.api as smf
    records = []
    for line in open(ROOT / "sonuclar" / "deney" / "baseline_yayilim.jsonl", encoding="utf-8"):
        r = json.loads(line)
        ref = references.get(r["parca"])
        if ref and r["kosul"] in ("temiz", "karma"):
            scores = score(r, ref["ozet_insan"], ref["sorular_insan"].split(" | "), terms, "i")
            records.append({"parca": r["parca"], "wer": r["wer"] * 10, **{m: scores[f"i_{m}"] for m in METRICS}})
    rows = []
    for metric in METRICS:
        data = pd.DataFrame(records).dropna(subset=[metric])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = smf.mixedlm(f"{metric} ~ wer", data, groups=data["parca"]).fit(reml=True)
        low, high = fit.conf_int().loc["wer"]
        rows.append({"olcut": metric, "n": len(data), "egim_10puan_wer": fit.params["wer"], "ga_alt": low,
                     "ga_ust": high, "p": fit.pvalues["wer"]})
    return rows


def adjusted(rows):
    for row, p in zip(rows, holm([r["wilcoxon_p"] for r in rows])):
        row["holm_p"] = p
    return rows


def main():
    references = human_references()
    if not references:
        raise SystemExit("doğrulanmış referans yok (durum=dogrulandi)")
    OUT.mkdir(parents=True, exist_ok=True)
    values = chunk_scores(references, load_terms())
    order = lambda c: (c[0], c[1] or 0)  # noqa: E731
    methods, spread, terms = [], [], []
    for metric in METRICS:
        base = {k[2:]: v for k, v in values.items() if k[:2] == (metric, METHODS[0])}
        block = []
        for method in METHODS[1:]:
            for condition in sorted((k[2:] for k in values if k[:2] == (metric, method)), key=order):
                block.append({"olcut": metric, "yontem": method, "kosul": condition[0], "seviye": condition[1],
                              **paired(base[condition], values[(metric, method, *condition)])})
        methods += adjusted(block)
        block = []
        for condition in sorted(base, key=order):
            if condition[0] != "temiz":
                block.append({"olcut": metric, "kosul": condition[0], "seviye": condition[1],
                              **paired(base[("temiz", 0.0)], base[condition])})
        spread += adjusted(block)
        terms += adjusted([{"olcut": metric, "seviye": level,
                            **paired(base[("terim", level)], base[("terim_disi", level)])}
                           for level in (0.25, 0.5, 0.75, 1.0)])
    write(OUT / "yontem.csv", methods)
    write(OUT / "yayilim.csv", spread)
    write(OUT / "h4.csv", terms)
    write(OUT / "h3.csv", slopes(references, load_terms()))
    print(f"{len(references)} referansla yazıldı: {OUT}")


if __name__ == "__main__":
    main()
