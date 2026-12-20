# whisper çıktılarındaki süre bilgilerinden gerçek zaman çarpanını (rtf) hesaplar
# rtf = işleme süresi / ses süresi; 1'den küçükse sistem gerçek zamandan hızlıdır
# sonuç sonuclar/rtf/asr_rtf.csv dosyasına yazılır
# not: vizede small ve medium koşularının bir bölümünde gpu başka bir işle paylaşıldı,
# bu yüzden o iki modelin rtf değeri üst sınır olarak yorumlanmalıdır
# çalıştırma: python kod/asr/rtf.py

import csv
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))

from hesapla import ASR_DIR, MODELS  # noqa: E402


def main():
    rows, summary = [], []
    for model in MODELS:
        values = []
        for path in sorted((ASR_DIR / model).glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            rtf = data["elapsed_sec"] / data["duration_sec"]
            values.append((data["duration_sec"], data["elapsed_sec"], rtf))
            rows.append({"model": model, "video_id": data["video_id"], "ses_sn": data["duration_sec"],
                         "islem_sn": data["elapsed_sec"], "rtf": rtf})
        total_audio = sum(v[0] for v in values)
        total_elapsed = sum(v[1] for v in values)
        summary.append({
            "model": model,
            "video": len(values),
            "ses_saat": total_audio / 3600,
            "islem_saat": total_elapsed / 3600,
            "rtf_toplam": total_elapsed / total_audio,
            "rtf_ortanca": statistics.median(v[2] for v in values),
            "hiz_kat": total_audio / total_elapsed,
        })

    out = ROOT / "sonuclar" / "rtf"
    out.mkdir(parents=True, exist_ok=True)
    for name, table in (("asr_rtf_video.csv", rows), ("asr_rtf.csv", summary)):
        with open(out / name, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(table[0].keys()))
            writer.writeheader()
            writer.writerows(table)
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
