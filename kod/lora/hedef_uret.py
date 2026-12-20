# qlora eğitim hedeflerini üretir (gpu gerekir)
# öğretmen: aynı temel model (qwen3-4b, 4 bit), ham large-v3 görünümünden özet ve soru üretir
# bu bir öz-damıtmadır (self-distillation): model gürültüsüz görünümdeki kendi çıktısını
# gürültülü görünümlerden de üretmeyi öğrenir. altın transkript eğitim videolarında yoktur,
# bu yüzden hedefler large-v3 hatalarını da içerebilir; bu sınırlılık raporda belirtilir
# kalite süzgeci: geçersiz soru çıktısı (3 soru değil, kopya, uzunluk) ve kopyalanmış özet atılır
# çalıştırma: python kod/lora/hedef_uret.py

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("uretim", "deney", "metrikler"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from istemler import build_prompt  # noqa: E402
from llm import LocalLLM  # noqa: E402
from olcutler import longest_common_run, question_validity  # noqa: E402
from on_isleme import normalize_text  # noqa: E402

DATA_DIR = ROOT / "veri" / "lora"
SUMMARY_COPY_LIMIT = 15


def main():
    inputs = [json.loads(line) for line in (DATA_DIR / "girdiler.jsonl").read_text(encoding="utf-8").splitlines()]
    raw = [e for e in inputs if e["gorunum"] == "ham"]
    output_path = DATA_DIR / "hedefler.jsonl"
    done = set()
    if output_path.exists():
        done = {json.loads(line)["parca"] for line in output_path.read_text(encoding="utf-8").splitlines()}
    todo = [e for e in raw if e["parca"] not in done]
    print(f"{len(todo)} parça için hedef üretilecek")
    if todo:
        llm = LocalLLM(batch_size=8)
        for start in range(0, len(todo), 16):
            batch = todo[start:start + 16]
            summaries = llm.generate([build_prompt("ozet", e["metin"]) for e in batch])
            questions = llm.generate([build_prompt("soru", e["metin"]) for e in batch])
            with open(output_path, "a", encoding="utf-8") as file:
                for e, s, q in zip(batch, summaries, questions):
                    valid_q, _, reasons = question_validity(q, e["metin"])
                    copied = longest_common_run(normalize_text(s), normalize_text(e["metin"])) >= SUMMARY_COPY_LIMIT
                    file.write(json.dumps({"parca": e["parca"], "kume": e["kume"], "ozet": s, "sorular": q,
                                           "ozet_gecerli": bool(s.strip()) and not copied,
                                           "soru_gecerli": valid_q, "soru_hata": reasons},
                                          ensure_ascii=False) + "\n")
            print(f"{min(start + 16, len(todo))}/{len(todo)}")

    targets = [json.loads(line) for line in output_path.read_text(encoding="utf-8").splitlines()]
    for kume in ("egitim", "dogrulama"):
        group = [t for t in targets if t["kume"] == kume]
        print(f"{kume}: {len(group)} parça, geçerli özet {sum(t['ozet_gecerli'] for t in group)}, "
              f"geçerli soru {sum(t['soru_gecerli'] for t in group)}")


if __name__ == "__main__":
    main()
