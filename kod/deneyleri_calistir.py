# final deneylerini sırayla çalıştırır; her adım tamamlandıysa atlanır, kesintide kaldığı yerden devam eder
# adımlar (gpu: g):
#   1  materyal   açık lisanslı ders materyalini indir
#   2  yayilim  g baseline: 24 parça x 88 koşul (hata yayılımı, h3, h4)
#   3  hedef    g lora öğretmen hedefleri (yalnızca geliştirme konuşmacıları)
#   4  egitim   g qlora eğitimi
#   5  secim    g geliştirme parçalarında rag k seçimi (1, 3, 5) - test kullanılmaz
#   6  telafi   g test parçalarında rag, lora, rag_lora (seçilen ayarla, tek sefer)
#   7  ablation g getirici (bm25), bağlam türü (materyal/terim), k
#   8  analiz     değerlendirme (+bertscore), istatistik, grafikler
#   9  demo     g uçtan uca demo ve işlem hattı rtf'si
# çalıştırma: python kod/deneyleri_calistir.py            (hepsi)
#             python kod/deneyleri_calistir.py --adim analiz

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
RESULTS = ROOT / "sonuclar" / "deney"
ADAPTER = "modeller/lora/r16/final"
LOG = ROOT / "sonuclar" / "calisma_gunlugu.txt"
QUICK = False  # --hizli: kısaltılmış yayılım koşulları ve 1 epoch qlora


def run(*args):
    command = [PY, *map(str, args)]
    print(">>", " ".join(command), flush=True)
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(" ".join(command) + "\n")
    subprocess.run(command, check=True, cwd=ROOT)


def mean_metric(name, metric):
    path = RESULTS / f"{name}_olcut.csv"
    with open(path, encoding="utf-8-sig", newline="") as file:
        values = [float(r[metric]) for r in csv.DictReader(file) if r.get(metric) not in ("", None, "None")
                  and r["kosul"] != "temiz"]
    return sum(values) / len(values)


def step_materyal():
    if not list((ROOT / "veri" / "materyal").glob("*.txt")):
        run("kod/rag/materyal_indir.py")


def step_yayilim():
    run("kod/deney/calistir.py", "--yontem", "baseline", "--kume", "yayilim", *(["--hizli"] if QUICK else []))
    run("kod/veri/referans_hazirla.py")


def step_hedef():
    run("kod/lora/hedef_uret.py")


def step_egitim():
    if not (ROOT / ADAPTER).exists():
        run("kod/lora/egit.py", "--cikti", "modeller/lora/r16", *(["--epoch", 1] if QUICK else []))


def step_secim():
    scores = {}
    for k in (1, 3, 5):
        name = f"rag_k{k}_secim"
        run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "secim", "--k", k, "--ad", name)
        run("kod/deney/degerlendir.py", "--girdi", name)
        # seçim ölçütü: chrf ve terim korumanın ortalaması (geliştirme parçaları, gümüş referans)
        scores[k] = (mean_metric(name, "gumus_chrf") + mean_metric(name, "gumus_terim_koruma")) / 2
    best = max(scores, key=scores.get)
    (ROOT / "sonuclar" / "secim.json").write_text(json.dumps({"rag_k_skorlari": scores, "secilen_k": best},
                                                             indent=1), encoding="utf-8")
    print("seçilen k:", best)


def chosen_k():
    path = ROOT / "sonuclar" / "secim.json"
    if not path.exists():
        raise SystemExit("k henüz geliştirme kümesinde seçilmedi, önce --adim secim çalıştırılmalı")
    return json.loads(path.read_text(encoding="utf-8"))["secilen_k"]


def step_telafi():
    k = chosen_k()
    run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "telafi", "--k", k)
    run("kod/deney/calistir.py", "--yontem", "lora", "--kume", "telafi", "--adaptor", ADAPTER)
    run("kod/deney/calistir.py", "--yontem", "rag_lora", "--kume", "telafi", "--k", k, "--adaptor", ADAPTER)


def step_ablation():
    k = chosen_k()
    run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "ablation", "--k", k, "--getirici", "bm25",
        "--ad", "abl_bm25")
    run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "ablation", "--k", k, "--baglam", "materyal",
        "--ad", "abl_yalniz_materyal")
    run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "ablation", "--k", k, "--baglam", "terim",
        "--ad", "abl_yalniz_terim")
    for other in (1, 3, 5):
        if other != k:
            run("kod/deney/calistir.py", "--yontem", "rag", "--kume", "ablation", "--k", other, "--ad",
                f"abl_k{other}")


def step_analiz():
    names = [p.stem for p in RESULTS.glob("*.jsonl") if not p.stem.startswith("ekstraktif")]
    if names:
        run("kod/deney/degerlendir.py", "--girdi", *names, "--bertscore")
    metrics = ["gumus_rougeL", "gumus_chrf", "gumus_bertscore", "gumus_terim_koruma", "hao", "soru_gecerli",
               "gumus_soru_benzerlik"]
    if (RESULTS / "baseline_yayilim_olcut.csv").exists():
        others = [n for n in ("rag_telafi", "lora_telafi", "rag_lora_telafi") if (RESULTS / f"{n}.jsonl").exists()]
        run("kod/deney/istatistik.py", "--girdi", "baseline_yayilim", "--olcut", *metrics,
            *(["--karsilastir", *others] if others else []))
        ablations = [p.stem for p in RESULTS.glob("abl_*.jsonl")]
        if ablations:
            run("kod/deney/istatistik.py", "--girdi", "rag_telafi", "--olcut", *metrics,
                "--karsilastir", *ablations)
        if len(others) == 3:
            run("kod/deney/ek_analiz.py")
        run("kod/deney/grafikler.py", "--girdi", "baseline_yayilim", "--olcut", *metrics)


def step_demo():
    run("kod/demo/demo.py", "--video", "EEFm-EhVjTk", "--baslangic", 300, "--bitis", 435, "--rag")


STEPS = {"materyal": step_materyal, "yayilim": step_yayilim, "hedef": step_hedef, "egitim": step_egitim,
         "secim": step_secim, "telafi": step_telafi, "ablation": step_ablation, "analiz": step_analiz,
         "demo": step_demo}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adim", nargs="*", choices=list(STEPS), default=list(STEPS))
    parser.add_argument("--hizli", action="store_true", help="kısaltılmış final düzeni (bkz. docs/deney_tasarimi.md)")
    args = parser.parse_args()
    global QUICK
    QUICK = args.hizli
    LOG.parent.mkdir(parents=True, exist_ok=True)
    for name in args.adim:
        print(f"===== {name} =====", flush=True)
        STEPS[name]()


if __name__ == "__main__":
    main()
