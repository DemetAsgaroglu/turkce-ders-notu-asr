# makale ve rapor grafikleri (png, 300 dpi, açık zemin)
# renkler sabit kategorik sırayla atanır; her seri doğrudan etiketlenir, ızgara geri planda kalır
# çalıştırma: python kod/deney/grafikler.py --girdi baseline_yayilim --olcut gumus_rougeL

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "sonuclar" / "grafikler"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
TYPE_LABELS = {"silme": "Silme", "ekleme": "Ekleme", "degistirme": "Değiştirme", "karma": "Karma (S/D/I)",
               "terim": "Terim hatası", "terim_disi": "Terim dışı (eşleşik)"}
METRIC_LABELS = {"gumus_rougeL": "ROUGE-L (gümüş referans)", "gumus_chrf": "chrF++ (gümüş referans)",
                 "gumus_terim_koruma": "Terim koruma oranı", "hao": "Hata aktarım oranı (HAO)",
                 "gumus_bertscore": "BERTScore F1 (gümüş referans)", "soru_gecerli": "Geçerli soru çıktısı oranı",
                 "gumus_soru_benzerlik": "Soru benzerliği (ROUGE-L)"}


def style(ax, xlabel, ylabel):
    ax.set_xlabel(xlabel, color=TEXT, fontsize=9)
    ax.set_ylabel(ylabel, color=TEXT, fontsize=9)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bbbbbb")
    ax.tick_params(colors=MUTED, labelsize=8)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def num(value):
    return None if value in ("", None, "None") else float(value)


def propagation_figure(name, metric):
    rows = [r for r in read(ROOT / "sonuclar" / "istatistik" / name / "yayilim.csv") if r["olcut"] == metric]
    clean = next((r for r in rows if r["kosul"] == "temiz"), None)
    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=300)
    ends = []
    for index, kosul in enumerate(["silme", "ekleme", "degistirme", "karma"]):
        group = sorted([r for r in rows if r["kosul"] == kosul], key=lambda r: num(r["gerceklesen_wer"]))
        if not group:
            continue
        if clean:
            group = [clean] + group
        x = [100 * num(r["gerceklesen_wer"]) for r in group]
        y = [num(r["ortalama"]) for r in group]
        low = [num(r["ga_alt"]) for r in group]
        high = [num(r["ga_ust"]) for r in group]
        ax.fill_between(x, low, high, color=SERIES[index], alpha=0.15, linewidth=0)
        ax.plot(x, y, color=SERIES[index], linewidth=2, marker="o", markersize=4, label=TYPE_LABELS[kosul])
        ends.append([x[-1], y[-1], TYPE_LABELS[kosul], SERIES[index]])
    # gerçek whisper çıktıları ayrı işaretle gösterilir
    for kosul, marker, offset in (("asr_small", "s", (7, 6)), ("asr_medium", "D", (7, -12)),
                                  ("asr_large-v3", "^", (-62, 8))):
        row = next((r for r in rows if r["kosul"] == kosul), None)
        if row:
            x, y = 100 * num(row["gerceklesen_wer"]), num(row["ortalama"])
            ax.errorbar(x, y, yerr=[[y - num(row["ga_alt"])], [num(row["ga_ust"]) - y]], fmt=marker,
                        color=TEXT, markersize=6, capsize=2, linewidth=1, zorder=5)
            ax.annotate("Whisper " + kosul.split("_")[1], (x, y), textcoords="offset points", xytext=offset,
                        fontsize=7, color=TEXT, bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none",
                                                      "alpha": 0.8})
    # doğrudan etiketler üst üste binmesin diye dikey olarak aralanır
    ends.sort(key=lambda e: e[1])
    span = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.06
    for i in range(1, len(ends)):
        if ends[i][1] - ends[i - 1][1] < span:
            ends[i][1] = ends[i - 1][1] + span
    for x, y, label, color in ends:
        ax.annotate(label, (x, y), textcoords="offset points", xytext=(6, 0), va="center", fontsize=7.5,
                    color=TEXT)
        ax.plot([x], [y], marker="o", markersize=0, color=color)
    style(ax, "Gerçekleşen kelime hata oranı, WER (%)", METRIC_LABELS.get(metric, metric))
    ax.set_xlim(right=max(ax.get_xlim()[1], 40))
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout()
    out = FIG_DIR / f"{name}_yayilim_{metric}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def h4_figure(name, metric):
    rows = [r for r in read(ROOT / "sonuclar" / "istatistik" / name / "yayilim.csv") if r["olcut"] == metric]
    clean = next((r for r in rows if r["kosul"] == "temiz"), None)
    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=300)
    ends = []
    for index, kosul in enumerate(["terim", "terim_disi"]):
        group = sorted([r for r in rows if r["kosul"] == kosul], key=lambda r: num(r["seviye"]))
        if not group:
            continue
        x = [0] + [100 * num(r["seviye"]) for r in group] if clean else [100 * num(r["seviye"]) for r in group]
        series = ([clean] if clean else []) + group
        y = [num(r["ortalama"]) for r in series]
        ax.fill_between(x, [num(r["ga_alt"]) for r in series], [num(r["ga_ust"]) for r in series],
                        color=SERIES[index], alpha=0.15, linewidth=0)
        ax.plot(x, y, color=SERIES[index], linewidth=2, marker="o", markersize=4, label=TYPE_LABELS[kosul])
        ends.append([x[-1], y[-1], TYPE_LABELS[kosul]])
    ends.sort(key=lambda e: e[1])
    span = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.07
    for i in range(1, len(ends)):
        if ends[i][1] - ends[i - 1][1] < span:
            ends[i][1] = ends[i - 1][1] + span
    for x, y, label in ends:
        ax.annotate(label, (x, y), textcoords="offset points", xytext=(5, 0), va="center", fontsize=7.5,
                    color=TEXT)
    style(ax, "Bozulan terim oranı (%) — kontrolde aynı sayıda terim dışı kelime",
          METRIC_LABELS.get(metric, metric))
    ax.set_xlim(-5, 135)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout()
    out = FIG_DIR / f"{name}_h4_{metric}.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def calibration_figure():
    rows = read(ROOT / "sonuclar" / "enjeksiyon" / "gerceklesen_hata.csv")
    fig, ax = plt.subplots(figsize=(4.4, 3.6), dpi=300)
    for index, kosul in enumerate(["silme", "ekleme", "degistirme", "karma"]):
        group = sorted([r for r in rows if r["kosul"] == kosul], key=lambda r: float(r["seviye"]))
        ax.plot([100 * float(r["seviye"]) for r in group], [100 * float(r["wer_ort"]) for r in group],
                color=SERIES[index], linewidth=2, marker="o", markersize=4, label=TYPE_LABELS[kosul])
    ax.plot([0, 32], [0, 32], color=MUTED, linewidth=1, linestyle="--")
    style(ax, "Hedef WER (%)", "Gerçekleşen WER (%)")
    ax.legend(frameon=False, fontsize=7.5)
    fig.tight_layout()
    out = FIG_DIR / "enjeksiyon_kalibrasyon.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def rtf_figure():
    rows = read(ROOT / "sonuclar" / "rtf" / "asr_rtf.csv")
    extra = ROOT / "sonuclar" / "rtf" / "islem_hatti_rtf.csv"
    labels = [f"Whisper {r['model']}" for r in rows]
    values = [float(r["rtf_toplam"]) for r in rows]
    if extra.exists():
        for r in read(extra):
            labels.append(r["asama"])
            values.append(float(r["rtf"]))
    fig, ax = plt.subplots(figsize=(5.2, 0.5 + 0.45 * len(labels)), dpi=300)
    bars = ax.barh(labels, values, color=SERIES[0], height=0.55)
    for bar, value in zip(bars, values):
        ax.annotate(f"{value:.3f}", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    textcoords="offset points", xytext=(4, 0), va="center", fontsize=7.5, color=TEXT)
    ax.invert_yaxis()
    style(ax, "Gerçek zaman çarpanı (RTF = işlem süresi / ses süresi)", "")
    ax.set_xlim(0, max(values) * 1.25)
    fig.tight_layout()
    out = FIG_DIR / "rtf.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def comparison_figure(name, metric, conditions):
    rows = [r for r in read(ROOT / "sonuclar" / "istatistik" / name / "karsilastirma.csv") if r["olcut"] == metric]
    methods = sorted({r["yontem"] for r in rows})
    labels = [c[1] for c in conditions]
    width = 0.8 / (len(methods) + 1)
    fig, ax = plt.subplots(figsize=(6.8, 3.8), dpi=300)
    for m_index, method in enumerate(["baseline"] + methods):
        values, errors_low, errors_high = [], [], []
        for (kosul, level), _ in conditions:
            row = next((r for r in rows if r["kosul"] == kosul and (num(r["seviye"]) == level)
                        and (method == "baseline" or r["yontem"] == method)), None)
            if row is None:
                values.append(0); errors_low.append(0); errors_high.append(0)
                continue
            value = num(row["baseline"]) if method == "baseline" else num(row["yontem_ort"])
            values.append(value)
            if method == "baseline":
                errors_low.append(0); errors_high.append(0)
            else:
                errors_low.append(num(row["fark"]) - num(row["ga_alt"]))
                errors_high.append(num(row["ga_ust"]) - num(row["fark"]))
        positions = [i + (m_index - len(methods) / 2) * width for i in range(len(conditions))]
        ax.bar(positions, values, width=width * 0.92, color=SERIES[m_index], label=method,
               yerr=[errors_low, errors_high] if method != "baseline" else None, capsize=2,
               error_kw={"linewidth": 0.8, "ecolor": TEXT})
    ax.set_xticks(range(len(conditions)))
    ax.set_xticklabels(labels, fontsize=7.5, rotation=20, ha="right")
    style(ax, "", METRIC_LABELS.get(metric, metric))
    ax.legend(frameon=False, fontsize=7.5, ncol=len(methods) + 1, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    out = FIG_DIR / f"{name}_karsilastirma_{metric}.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--girdi", default=None)
    parser.add_argument("--olcut", nargs="+", default=["gumus_rougeL", "gumus_chrf", "gumus_terim_koruma", "hao"])
    args = parser.parse_args()
    print(calibration_figure())
    print(rtf_figure())
    if args.girdi:
        for metric in args.olcut:
            print(propagation_figure(args.girdi, metric))
            print(h4_figure(args.girdi, metric))
        comparison = ROOT / "sonuclar" / "istatistik" / args.girdi / "karsilastirma.csv"
        if comparison.exists():
            conditions = [(("asr_large-v3", None), "Whisper large-v3"), (("karma", 0.1), "Karma %10"),
                          (("karma", 0.2), "Karma %20"), (("karma", 0.3), "Karma %30"), (("terim", 0.5), "Terim %50"),
                          (("terim", 1.0), "Terim %100")]
            for metric in ("gumus_chrf", "gumus_terim_koruma"):
                if metric in args.olcut:
                    print(comparison_figure(args.girdi, metric, conditions))


if __name__ == "__main__":
    main()
