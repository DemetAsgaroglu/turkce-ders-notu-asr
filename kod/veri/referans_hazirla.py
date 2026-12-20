# insan referans özet ve soruları için doldurulacak tabloyu hazırlar
# her parça için altın transkript metni verilir; özet ve sorular insan tarafından yazılır veya
# llm taslağı insan tarafından okunup düzeltilir. durum sütunu yalnızca insan "dogrulandi" yazarsa
# değerlendirmeye girer. bu betik hiçbir satırı doğrulanmış olarak işaretlemez
# taslak sütunları baseline temiz çıktısından doldurulur (varsa) ve açıkça "llm taslağı" olarak adlandırılır
# çalıştırma: python kod/veri/referans_hazirla.py

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))
sys.path.insert(0, str(ROOT / "kod" / "enjeksiyon"))

from parcalar import load_chunks  # noqa: E402

OUTPUT = ROOT / "veri" / "referans_ozet" / "referanslar.tsv"
FIELDS = ["parca", "ayrim", "kanal", "baslangic", "bitis", "altin_metin", "llm_taslak_ozet", "llm_taslak_sorular",
          "ozet_insan", "sorular_insan", "dogrulayan", "tarih", "durum", "not"]


def main():
    existing = {}
    if OUTPUT.exists():
        with open(OUTPUT, encoding="utf-8-sig", newline="") as file:
            existing = {r["parca"]: r for r in csv.DictReader(file, delimiter="\t")}
    drafts = {}
    draft_path = ROOT / "sonuclar" / "deney" / "baseline_yayilim.jsonl"
    if draft_path.exists():
        for line in draft_path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["kosul"] == "temiz":
                drafts[row["parca"]] = row

    rows = []
    for chunk in load_chunks():
        old = existing.get(chunk["parca"], {})
        draft = drafts.get(chunk["parca"], {})
        rows.append({
            "parca": chunk["parca"], "ayrim": chunk["ayrim"], "kanal": chunk["kanal"],
            "baslangic": chunk["baslangic"], "bitis": chunk["bitis"], "altin_metin": chunk["metin"],
            "llm_taslak_ozet": old.get("llm_taslak_ozet") or draft.get("ozet", "").replace("\n", " "),
            "llm_taslak_sorular": old.get("llm_taslak_sorular") or " | ".join(
                q.strip() for q in draft.get("sorular", "").splitlines() if q.strip()),
            # insan sütunları korunur, betik bunları asla doldurmaz
            "ozet_insan": old.get("ozet_insan", ""), "sorular_insan": old.get("sorular_insan", ""),
            "dogrulayan": old.get("dogrulayan", ""), "tarih": old.get("tarih", ""),
            "durum": old.get("durum", "bekliyor"), "not": old.get("not", ""),
        })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    done = sum(r["durum"] == "dogrulandi" for r in rows)
    print(f"{len(rows)} parça, {done} doğrulanmış, {sum(bool(r['llm_taslak_ozet']) for r in rows)} taslak var")


if __name__ == "__main__":
    main()
