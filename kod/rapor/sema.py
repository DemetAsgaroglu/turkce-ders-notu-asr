# mimari ve deney akışı şemaları (matplotlib). çıktı: sonuclar/grafikler/mimari.png, deney_akisi.png

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from veri import FIG

BLUE, ORANGE, GREEN, GREY, INK = "#257de0", "#f47230", "#00b894", "#8a94a6", "#1f2733"


def box(ax, x, y, w, h, text, color, fill=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.4, edgecolor=color, facecolor=matplotlib.colors.to_rgba(color, fill)))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9, color=INK, linespacing=1.3)


def arrow(ax, a, b, color=GREY, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=12, linewidth=1.3, color=color))


def architecture():
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0.9, 4.3)
    ax.axis("off")
    box(ax, 0.1, 3.2, 1.6, 0.9, "Ders videosu\n(YouTube, CC BY)", GREY)
    box(ax, 2.0, 3.2, 1.8, 0.9, "Whisper ASR\nsmall / medium /\nlarge-v3", BLUE)
    box(ax, 4.1, 3.2, 1.8, 0.9, "Transkript\n(gürültülü)", BLUE)
    box(ax, 4.1, 1.75, 1.8, 0.9, "Altın transkript\n+ seed'li hata\nenjeksiyonu", ORANGE)
    box(ax, 6.2, 3.2, 2.7, 0.9, "Qwen3-4B (4-bit NF4)\nözet + 3 soru", GREEN)
    box(ax, 6.2, 1.75, 1.3, 0.9, "QLoRA\nadaptörü", GREEN)
    box(ax, 7.6, 1.75, 1.3, 0.9, "Materyal-RAG\n(e5 / BM25)", ORANGE)
    box(ax, 9.2, 3.2, 1.7, 0.9, "Ders notu\nözet + sorular", GREY)
    box(ax, 9.2, 1.75, 1.7, 0.9, "Değerlendirme\nROUGE, chrF++,\nBERTScore, HAO", BLUE)
    arrow(ax, (1.7, 3.65), (2.0, 3.65))
    arrow(ax, (3.8, 3.65), (4.1, 3.65))
    arrow(ax, (5.0, 2.65), (5.0, 3.2), ORANGE)
    arrow(ax, (5.9, 3.65), (6.2, 3.65))
    arrow(ax, (8.9, 3.65), (9.2, 3.65))
    arrow(ax, (6.85, 2.65), (6.85, 3.2), GREEN)
    arrow(ax, (8.25, 2.65), (8.25, 3.2), ORANGE)
    arrow(ax, (10.05, 3.2), (10.05, 2.65), BLUE)
    ax.text(0.1, 2.2, "Turuncu: final eklemeleri\n(enjeksiyon, RAG)\nYeşil: üretim ve QLoRA\n"
            "Mavi: ASR ve değerlendirme", fontsize=8.5, color=INK, va="center")
    fig.tight_layout()
    fig.savefig(FIG / "mimari.png", dpi=220)
    plt.close(fig)


def experiment_flow():
    fig, ax = plt.subplots(figsize=(11, 2.4))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 2.4)
    ax.axis("off")
    steps = [("Parçalama\n24 parça (18 test)", GREY), ("Enjeksiyon\n6 tür × seviye\n× 3 seed", ORANGE),
             ("Üretim\nbaseline / RAG /\nLoRA / RAG+LoRA", GREEN), ("Ölçüm\ngümüş + kontrollü\nreferans", BLUE),
             ("İstatistik\nbootstrap GA,\nWilcoxon + Holm", BLUE), ("Grafik ve\ntablolar", GREY)]
    w = 1.6
    for i, (text, color) in enumerate(steps):
        x = 0.15 + i * 1.8
        box(ax, x, 0.6, w, 1.2, text, color)
        if i:
            arrow(ax, (x - 0.2, 1.2), (x, 1.2))
    fig.tight_layout()
    fig.savefig(FIG / "deney_akisi.png", dpi=220)
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    architecture()
    experiment_flow()


if __name__ == "__main__":
    main()
