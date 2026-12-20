# final belgelerini üretir: teknik rapor (docx), makale (docx + pdf), sunum (pptx)
# sayılar sonuç dosyalarından okunur; gpu deneyleri bittikten sonra yeniden çalıştırılınca belgeler güncellenir
# çalıştırma: python kod/rapor/belge_uret.py [--masaustu]
#   --masaustu: dosyaları ayrıca Masaüstü\NLP_Final_Projesi klasörüne kopyalar

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import makale  # noqa: E402
import sema  # noqa: E402
import sunum  # noqa: E402
import teknik_rapor  # noqa: E402
from veri import ROOT  # noqa: E402

NAMES = {"rapor": "NLP_Final_Teknik_Calisma_Raporu.docx", "makale": "NLP_Final_Makale.docx",
         "pdf": "NLP_Final_Makale.pdf", "sunum": "NLP_Final_Sunumu.pptx"}


def to_pdf(docx_path):
    for exe in ("soffice", "libreoffice", r"C:\Program Files\LibreOffice\program\soffice.exe"):
        try:
            subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(docx_path.parent), str(docx_path)],
                           check=True, capture_output=True, timeout=300)
            return docx_path.with_suffix(".pdf")
        except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            continue
    try:  # windows'ta word yüklüyse
        from docx2pdf import convert
        convert(str(docx_path), str(docx_path.with_suffix(".pdf")))
        return docx_path.with_suffix(".pdf")
    except Exception as error:  # noqa: BLE001
        print(f"PDF üretilemedi ({error}); Word'de açıp 'PDF olarak kaydet' kullanın.")
        return None


def desktop():
    home = Path.home()
    for candidate in (home / "Desktop", home / "OneDrive" / "Desktop", home / "OneDrive" / "Masaüstü", home / "Masaüstü"):
        if candidate.exists():
            return candidate
    return home / "Desktop"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cikti", default="rapor/final")
    parser.add_argument("--masaustu", action="store_true")
    args = parser.parse_args()
    out = ROOT / args.cikti
    out.mkdir(parents=True, exist_ok=True)

    sema.main()
    teknik_rapor.build(out / NAMES["rapor"])
    count = makale.build(out / NAMES["makale"])
    print(f"makale: {count} kaynak")
    to_pdf(out / NAMES["makale"])
    sunum.build(out / NAMES["sunum"])

    if args.masaustu:
        target = desktop() / "NLP_Final_Projesi"
        target.mkdir(parents=True, exist_ok=True)
        for name in NAMES.values():
            if (out / name).exists():
                shutil.copy2(out / name, target / name)
        print(f"kopyalandı: {target}")
    print(f"yazıldı: {out}")


if __name__ == "__main__":
    main()
