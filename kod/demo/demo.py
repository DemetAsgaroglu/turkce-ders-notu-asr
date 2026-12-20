# uçtan uca demo: ses -> whisper -> (isteğe bağlı materyal-rag) -> llm -> ders notu (özet + sorular)
# her aşamanın süresi ölçülür ve gerçek zaman çarpanı (rtf) raporlanır
# örnek: python kod/demo/demo.py --ses veri/ses/EEFm-EhVjTk.mp3 --baslangic 300 --bitis 435 --rag
#        python kod/demo/demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435   (sesi yt-dlp ile indirir)
# çıktı: sonuclar/demo/<ad>.md ve sonuclar/rtf/islem_hatti_rtf.csv

import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("uretim", "rag", "metrikler"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from istemler import build_prompt  # noqa: E402


def cut_audio(source, start, end, target):
    # ffmpeg ile istenen aralık 16 khz tek kanal wav olarak kesilir
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-to", str(end), "-i", str(source),
                    "-ac", "1", "-ar", "16000", str(target)], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ses")
    parser.add_argument("--video")
    parser.add_argument("--baslangic", type=float, default=0)
    parser.add_argument("--bitis", type=float, default=None)
    parser.add_argument("--whisper", default="large-v3", choices=["small", "medium", "large-v3"])
    parser.add_argument("--rag", action="store_true")
    parser.add_argument("--adaptor", default=None)
    args = parser.parse_args()

    work = ROOT / "sonuclar" / "demo"
    work.mkdir(parents=True, exist_ok=True)
    source = Path(args.ses) if args.ses else None
    if args.video:
        source = ROOT / "veri" / "ses" / f"{args.video}.m4a"
        if not source.exists():
            source.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, "-m", "yt_dlp", "-f", "bestaudio[ext=m4a]", "-o", str(source),
                            f"https://www.youtube.com/watch?v={args.video}"], check=True)
    if source is None:
        raise SystemExit("--ses veya --video gerekli")

    name = f"{source.stem}_{int(args.baslangic)}"
    clip = work / f"{name}.wav"
    end = args.bitis if args.bitis else args.baslangic + 135
    cut_audio(source, args.baslangic, end, clip)
    duration = end - args.baslangic
    timings = {}

    from faster_whisper import WhisperModel
    began = time.perf_counter()
    model = WhisperModel(args.whisper, device="cuda", compute_type="float16")
    timings["whisper_yukleme"] = time.perf_counter() - began
    began = time.perf_counter()
    segments, _ = model.transcribe(str(clip), language="tr", beam_size=5, vad_filter=True,
                                   condition_on_previous_text=False)
    transcript = " ".join(s.text.strip() for s in segments)
    timings["asr"] = time.perf_counter() - began
    del model

    context = hints = None
    if args.rag:
        from getirici import Retriever
        began = time.perf_counter()
        retriever = Retriever()
        timings["rag_yukleme"] = time.perf_counter() - began
        began = time.perf_counter()
        found = retriever.search(transcript, k=3)
        context = "\n---\n".join(p["metin"] for p in found)
        hints = retriever.term_hints(found)
        timings["rag"] = time.perf_counter() - began

    from llm import LocalLLM
    began = time.perf_counter()
    llm = LocalLLM(adapter=args.adaptor, batch_size=1)
    timings["llm_yukleme"] = time.perf_counter() - began
    began = time.perf_counter()
    summary = llm.generate([build_prompt("ozet", transcript, context, hints)])[0]
    timings["ozet"] = time.perf_counter() - began
    began = time.perf_counter()
    questions = llm.generate([build_prompt("soru", transcript, context, hints)])[0]
    timings["soru"] = time.perf_counter() - began

    stages = [("ASR (Whisper " + args.whisper + ")", timings["asr"])]
    if args.rag:
        stages.append(("Materyal-RAG getirme", timings["rag"]))
    stages += [("LLM özet", timings["ozet"]), ("LLM soru", timings["soru"])]
    total = sum(t for _, t in stages)
    stages.append(("Toplam işlem hattı (yükleme hariç)", total))

    note = [f"# Ders notu: {source.stem} ({int(args.baslangic)}-{int(end)} sn)", "",
            "## Özet", summary, "", "## Sorular", questions, "", "## Transkript (otomatik, hata içerebilir)",
            transcript, "", "## Süreler", "| Aşama | Süre (sn) | RTF |", "|---|---|---|"]
    note += [f"| {label} | {t:.2f} | {t / duration:.3f} |" for label, t in stages]
    note += ["", f"Ses süresi: {duration:.1f} sn. Model yükleme süreleri: " +
             ", ".join(f"{k}={v:.1f} sn" for k, v in timings.items() if k.endswith("yukleme"))]
    (work / f"{name}.md").write_text("\n".join(note), encoding="utf-8")

    rtf_path = ROOT / "sonuclar" / "rtf" / "islem_hatti_rtf.csv"
    rtf_path.parent.mkdir(parents=True, exist_ok=True)
    with open(rtf_path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["asama", "sure_sn", "ses_sn", "rtf"])
        writer.writeheader()
        for label, t in stages:
            writer.writerow({"asama": label, "sure_sn": round(t, 3), "ses_sn": duration, "rtf": t / duration})
    print("\n".join(note))


if __name__ == "__main__":
    main()
