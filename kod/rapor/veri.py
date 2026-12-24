# belge üretimi için sonuç dosyalarını okur
# her fonksiyon dosya yoksa None döndürür. belgeler bu durumda "bekliyor" kutusu basar,
# böylece gpu deneyleri bittiğinde aynı betik yeniden çalıştırılınca tablolar gerçek sayılarla dolar

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "sonuclar"
FIG = RES / "grafikler"


def read_csv(path):
    path = Path(path)
    if not path.exists():
        return None
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    return rows or None


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def fig(name):
    path = FIG / name
    return path if path.exists() else None


# ---------------- vize (altın transkript) ----------------
def gold_summary():
    rows = read_csv(RES / "altin" / "ozet.csv")
    return {r["model"]: r for r in rows if r["grup"] == "tum"} if rows else None


def gold_test():
    rows = read_csv(RES / "altin" / "ozet.csv")
    return {r["model"]: r for r in rows if r["grup"] == "test"} if rows else None


def h1():
    rows = read_csv(RES / "altin" / "h1.csv")
    return {r["model"]: r for r in rows} if rows else None


def h2():
    rows = read_csv(RES / "altin" / "h2.csv")
    return rows[0] if rows else None


def rtf():
    return read_csv(RES / "rtf" / "asr_rtf.csv")


def pipeline_rtf():
    return read_csv(RES / "rtf" / "islem_hatti_rtf.csv")


def calibration():
    return read_csv(RES / "enjeksiyon" / "gerceklesen_hata.csv")


# ---------------- deney istatistikleri ----------------
def stats(name, table):
    return read_csv(RES / "istatistik" / name / f"{table}.csv")


def propagation(name, metric):
    rows = stats(name, "yayilim")
    if not rows:
        return None
    rows = [r for r in rows if r["olcut"] == metric]
    return rows or None


def propagation_value(name, metric, kosul, seviye=None):
    rows = propagation(name, metric) or []
    for r in rows:
        if r["kosul"] == kosul and (seviye is None or abs((num(r["seviye"]) or 0) - seviye) < 1e-9):
            return r
    return None


def h3(name, metric):
    rows = stats(name, "h3")
    return [r for r in rows if r["olcut"] == metric] if rows else None


def h4(name, metric):
    rows = stats(name, "h4")
    return [r for r in rows if r["olcut"] == metric] if rows else None


def comparison(name, metric=None):
    rows = stats(name, "karsilastirma")
    if not rows:
        return None
    if metric:
        rows = [r for r in rows if r["olcut"] == metric]
    return rows or None


def selection():
    path = RES / "secim.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def lora_history():
    for path in sorted(ROOT.glob("modeller/**/egitim_gecmisi.json")):
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return None


def demo_note():
    files = sorted((RES / "demo").glob("*.md")) if (RES / "demo").exists() else []
    return files[0].read_text(encoding="utf-8") if files else None


def experiment_rows(name):
    path = RES / "deney" / f"{name}.jsonl"
    if not path.exists():
        return None
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def llm_done():
    return propagation("baseline_yayilim", "gumus_rougeL") is not None


def methods_done():
    return comparison("baseline_yayilim") is not None


def ablation_done():
    return comparison("rag_telafi") is not None


def references():
    """rapor/kaynaklar.md tablolarındaki kaynakları sırasıyla döndürür: (no, künye, bağlantı)."""
    refs = []
    for line in (ROOT / "rapor" / "kaynaklar.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].isdigit():
            refs.append((int(cells[0]), cells[1], cells[2]))
    return refs


QUICK_NOTE = ("Hesaplama süresi nedeniyle LLM deneylerinde tek hata türlü koşullar (silme, ekleme, değiştirme) tek seed "
              "(42) ve üç seviyeyle (WER %10, %20, %30), karma, terim ve terim dışı koşullar ise üç seed ve tüm seviyelerle "
              "çalıştırılmıştır; QLoRA 1 epoch eğitilmiştir.")


def quick_mode():
    """baseline yayılım çıktısında seed 13 ile silme koşulu yoksa deney hızlı düzende çalıştırılmıştır."""
    rows = experiment_rows("baseline_yayilim")
    if not rows:
        return False
    return not any(r["kosul"] == "silme" and str(r["seed"]) == "13" for r in rows)
