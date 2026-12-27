# deney koşullarında özet ve soru üretir; kaldığı yerden devam eder
# yöntemler: baseline, rag (materyal-rag), lora, rag_lora, ekstraktif (llm'siz, cpu)
# koşul kümeleri:
#   yayilim : 24 parça x tüm enjeksiyon koşulları (hata yayılımı, h3, h4) - yalnızca baseline
#   secim   : 6 geliştirme parçası; rag ve lora ayarları yalnızca burada seçilir
#   telafi  : 18 test parçası; yöntem karşılaştırması (seçilen ayarlarla tek sefer)
#   ablation: 18 test parçası x 3 temsilci koşul
# örnek: python kod/deney/calistir.py --yontem baseline --kume yayilim
#        python kod/deney/calistir.py --yontem rag --kume telafi --k 3
#        python kod/deney/calistir.py --yontem lora --kume telafi --adaptor modeller/lora/final

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("uretim", "rag", "metrikler"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from istemler import build_prompt  # noqa: E402

CONDITIONS = ROOT / "veri" / "enjeksiyon" / "kosullar.jsonl"
OUTPUT_DIR = ROOT / "sonuclar" / "deney"

TELAFI_CONDITIONS = (
    [("temiz", 0.0)] + [(f"asr_{m}", None) for m in ("small", "medium", "large-v3")]
    + [("karma", lv) for lv in (0.1, 0.2, 0.3)] + [("terim", lv) for lv in (0.5, 1.0)]
)
ABLATION_CONDITIONS = [("asr_large-v3", None, None), ("karma", 0.2, 42), ("terim", 1.0, 42)]
# hızlı final: tek hata türlü koşullar (silme, ekleme, değiştirme) yalnızca seed 42 ve wer %10/20/30.
# karma, terim ve terim dışı koşullar (h3/h4'ün asıl testleri) 3 seed ve tüm seviyelerle kalır
QUICK_SINGLE_TYPES = ("silme", "ekleme", "degistirme")
QUICK_LEVELS = (0.1, 0.2, 0.3)
QUICK_SEED = 42


def row_id(row):
    return f"{row['parca']}|{row['kosul']}|{row['seviye']}|{row['seed']}"


def quick_keep(row):
    if row["kosul"] not in QUICK_SINGLE_TYPES:
        return True
    return int(row["seed"]) == QUICK_SEED and any(abs(float(row["seviye"]) - lv) < 1e-9 for lv in QUICK_LEVELS)


def select_rows(kume, quick=False):
    rows = [json.loads(line) for line in CONDITIONS.read_text(encoding="utf-8").splitlines()]
    if kume == "yayilim":
        return [r for r in rows if quick_keep(r)] if quick else rows
    if kume in ("secim", "telafi"):
        split = "gelistirme" if kume == "secim" else "test"
        wanted = set(TELAFI_CONDITIONS)
        return [r for r in rows if r["ayrim"] == split and (r["kosul"], r["seviye"]) in wanted]
    if kume == "ablation":
        wanted = set(ABLATION_CONDITIONS)
        return [r for r in rows if r["ayrim"] == "test" and (r["kosul"], r["seviye"], r["seed"]) in wanted]
    raise ValueError(kume)


def make_llm(args):
    from llm import ExtractiveBaseline, LocalLLM
    if args.yontem == "ekstraktif":
        return ExtractiveBaseline()
    adapter = args.adaptor if args.yontem in ("lora", "rag_lora") else None
    if args.yontem in ("lora", "rag_lora") and not adapter:
        raise SystemExit("lora yöntemleri için --adaptor gerekir")
    return LocalLLM(adapter=adapter, batch_size=args.batch)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--yontem", required=True, choices=["baseline", "rag", "lora", "rag_lora", "ekstraktif"])
    parser.add_argument("--kume", required=True, choices=["yayilim", "secim", "telafi", "ablation"])
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--getirici", default="yogun", choices=["yogun", "bm25"])
    parser.add_argument("--baglam", default="ikisi", choices=["materyal", "terim", "ikisi"])
    parser.add_argument("--adaptor", default=None)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--ad", default=None, help="çıktı dosyası adı (varsayılan: yontem_kume)")
    parser.add_argument("--hizli", action="store_true", help="yayilim kümesinde kısaltılmış koşul seti")
    args = parser.parse_args()

    name = args.ad or f"{args.yontem}_{args.kume}"
    output = OUTPUT_DIR / f"{name}.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    settings = {"k": args.k, "getirici": args.getirici, "baglam": args.baglam} \
        if args.yontem in ("rag", "rag_lora") else {}
    if output.exists():
        first = output.read_text(encoding="utf-8").split("\n", 1)[0].strip()
        if first and json.loads(first).get("ayar", {}) != settings:
            # farklı ayarla üretilmiş satırlar bu deneye karışmasın
            output.replace(output.with_name(output.name + ".eski"))
            print(f"{name}: ayar değişmiş, eski çıktı ayrıldı")
    if output.exists():
        done = {json.loads(line)["id"] for line in output.read_text(encoding="utf-8").splitlines() if line.strip()}

    rows = [r for r in select_rows(args.kume, args.hizli) if row_id(r) not in done]
    print(f"{name}: {len(rows)} koşul kaldı ({len(done)} tamam)")
    if not rows:
        return

    uses_rag = args.yontem in ("rag", "rag_lora")
    retriever = None
    if uses_rag:
        from getirici import Retriever
        retriever = Retriever(method=args.getirici)
    llm = make_llm(args)

    # bellek ve kesinti güvenliği için küçük gruplar halinde üretilir ve her grup diske yazılır
    group = max(args.batch, 8)
    for start in range(0, len(rows), group):
        batch = rows[start:start + group]
        contexts, hints, sources = [], [], []
        for r in batch:
            if retriever:
                found = retriever.search(r["metin"], k=args.k)
                contexts.append("\n---\n".join(p["metin"] for p in found) if args.baglam != "terim" else None)
                hints.append(retriever.term_hints(found) if args.baglam != "materyal" else None)
                sources.append([{"kaynak": p["kaynak"], "skor": round(p["skor"], 4)} for p in found])
            else:
                contexts.append(None)
                hints.append(None)
                sources.append(None)
        began = time.perf_counter()
        summaries = llm.generate([build_prompt("ozet", r["metin"], c, h) for r, c, h in zip(batch, contexts, hints)])
        questions = llm.generate([build_prompt("soru", r["metin"], c, h) for r, c, h in zip(batch, contexts, hints)])
        elapsed = (time.perf_counter() - began) / len(batch)
        with open(output, "a", encoding="utf-8") as file:
            for r, s, q, src, h in zip(batch, summaries, questions, sources, hints):
                record = {"id": row_id(r), **{k: r[k] for k in ("parca", "ayrim", "kanal", "kosul", "seviye",
                                                                   "seed", "wer", "tho")},
                          "yontem": args.yontem, "ayar": settings,
                          **llm.describe(), "ozet": s, "sorular": q, "getirilen": src, "terim_ipucu": h,
                          "sure_sn": elapsed}
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"{name}: {min(start + group, len(rows))}/{len(rows)}")


if __name__ == "__main__":
    main()
