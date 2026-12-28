# uçtan uca demo: ses -> whisper -> (isteğe bağlı materyal-rag) -> llm -> ders notu (özet + sorular)
# her aşamanın süresi ölçülür ve gerçek zaman çarpanı (rtf) raporlanır
# örnek: python kod/demo/demo.py --ses veri/ses/EEFm-EhVjTk.m4a --baslangic 300 --bitis 435
#        python kod/demo/demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435   (sesi yt-dlp ile indirir)
# çıktı: sonuclar/demo/<ad>.md ve sonuclar/rtf/islem_hatti_rtf.csv

import argparse
import csv
import json
import multiprocessing
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("uretim", "rag", "metrikler", "asr"):
    sys.path.insert(0, str(ROOT / "kod" / sub))

from istemler import build_prompt  # noqa: E402


SAMPLE_RATE = 16000


def say(text=""):
    print(text, flush=True)


def step(number, title, explanation):
    say("\n" + "=" * 78)
    say(f"  ADIM {number}/3: {title}")
    say(f"  {explanation}")
    say("=" * 78)


def transcribe_clip(source, start, end, model_name):
    """sesin istenen aralığını yazıya çevirir. ses faster-whisper'ın çözücüsüyle okunur, ffmpeg kurulumu gerekmez."""
    from whisper_calistir import COMPUTE_TYPE, SETTINGS, add_gpu_libraries
    add_gpu_libraries()  # windows'ta cuda kütüphanelerinin yeri
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio

    audio = decode_audio(source, sampling_rate=SAMPLE_RATE)
    clip = audio[int(start * SAMPLE_RATE):int(end * SAMPLE_RATE)]
    if not len(clip):
        raise ValueError(f"ses {len(audio) / SAMPLE_RATE:.0f} sn sürüyor, {start:.0f}. saniyeden sonrası yok")
    began = time.perf_counter()
    model = WhisperModel(model_name, device="cuda", compute_type=COMPUTE_TYPE)
    load = time.perf_counter() - began
    began = time.perf_counter()
    segments, _ = model.transcribe(clip, **SETTINGS)
    say(f"  Model hazır ({load:.0f} sn). Duyulanlar yazılıyor:\n")
    pieces = []
    for segment in segments:  # segmentler çözüldükçe gelir, ekranda canlı görünür
        pieces.append(segment.text.strip())
        say(f"  [{int(start + segment.start) // 60}:{int(start + segment.start) % 60:02d}] {pieces[-1]}")
    text = " ".join(pieces)
    return {"metin": text, "sure": len(clip) / SAMPLE_RATE, "yukleme": load, "asr": time.perf_counter() - began}


def run_isolated(function, *args):
    # whisper ayrı süreçte çalışır: bitince ekran kartı belleği tamamen boşalır ve llm 8 gb karta sığar
    with multiprocessing.get_context("spawn").Pool(1) as pool:
        return pool.apply(function, args)


def chosen_k():
    path = ROOT / "sonuclar" / "secim.json"
    return json.loads(path.read_text(encoding="utf-8"))["secilen_k"] if path.exists() else 3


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
            subprocess.run([sys.executable, "-m", "yt_dlp", "-f", "bestaudio[ext=m4a]/bestaudio", "-o", str(source),
                            f"https://www.youtube.com/watch?v={args.video}"], check=True)
    if source is None:
        raise SystemExit("--ses veya --video gerekli")

    if not source.exists():
        raise SystemExit(f"ses dosyası bulunamadı: {source}")

    name = f"{source.stem}_{int(args.baslangic)}"
    end = args.bitis if args.bitis else args.baslangic + 135
    say("DEMO: ders sesinden ders notu")
    say(f"Ses: {source.name}, {int(args.baslangic) // 60}:{int(args.baslangic) % 60:02d} - {int(end) // 60}:{int(end) % 60:02d}")
    step(1, "SES -> YAZI", f"Whisper {args.whisper} sesi dinleyip yazıya çeviriyor (model yükleniyor)")
    asr = run_isolated(transcribe_clip, str(source), args.baslangic, end, args.whisper)
    transcript, duration = asr["metin"], asr["sure"]
    if not transcript.strip():
        raise SystemExit("bu aralıkta konuşma bulunamadı, başka bir aralık seçin")
    timings = {"whisper_yukleme": asr["yukleme"], "asr": asr["asr"]}

    context = hints = None
    if args.rag:
        from getirici import Retriever
        began = time.perf_counter()
        retriever = Retriever()
        timings["rag_yukleme"] = time.perf_counter() - began
        began = time.perf_counter()
        found = retriever.search(transcript, k=chosen_k())
        context = "\n---\n".join(p["metin"] for p in found)
        hints = retriever.term_hints(found)
        timings["rag"] = time.perf_counter() - began
        del retriever

    step(2, "YAZI -> ÖZET", "Qwen3-4B metni okuyup özetliyor (model yükleniyor, yaklaşık 1 dakika)")
    from llm import LocalLLM
    began = time.perf_counter()
    llm = LocalLLM(adapter=args.adaptor, batch_size=1)
    timings["llm_yukleme"] = time.perf_counter() - began
    llm.show_live()
    say(f"  Model hazır ({timings['llm_yukleme']:.0f} sn). Özet yazılıyor:\n")
    began = time.perf_counter()
    summary = llm.generate([build_prompt("ozet", transcript, context, hints)])[0]
    timings["ozet"] = time.perf_counter() - began
    step(3, "YAZI -> SORULAR", "Aynı model bu bölümden 3 sınav sorusu yazıyor")
    began = time.perf_counter()
    questions = llm.generate([build_prompt("soru", transcript, context, hints)])[0]
    timings["soru"] = time.perf_counter() - began

    stages = [("ASR (Whisper " + args.whisper + ")", timings["asr"])]
    if args.rag:
        stages.append(("Materyal-RAG getirme", timings["rag"]))
    stages += [("LLM özet", timings["ozet"]), ("LLM soru", timings["soru"])]
    total = sum(t for _, t in stages)
    stages.append(("Toplam işlem hattı (yükleme hariç)", total))

    note = [f"# Ders notu: {source.stem} ({int(args.baslangic)}-{int(args.baslangic + duration)} sn)", "",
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
    say("\n" + "=" * 78)
    say("  BİTTİ")
    say("=" * 78)
    for label, t in stages:
        say(f"  {label:<38} {t:6.1f} sn")
    say(f"\n  {duration:.0f} saniyelik ses {total:.0f} saniyede ders notuna dönüştü (model yükleme hariç).")
    say(f"  Kaydedildi: {work / (name + '.md')}")


if __name__ == "__main__":
    main()
