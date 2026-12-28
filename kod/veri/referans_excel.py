# referans özetler için doldurması kolay excel dosyası üretir ve doldurulmuş dosyayı referanslar.tsv'ye aktarır
# llm taslağı bilerek konmaz: taslaktan yola çıkan referans baseline'ı kayırır
# oluşturma: python kod/veri/referans_excel.py
# aktarma  : python kod/veri/referans_excel.py --aktar referans_ozetler.xlsx

import argparse
import csv
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "enjeksiyon"))

TSV = ROOT / "veri" / "referans_ozet" / "referanslar.tsv"
XLSX = ROOT / "veri" / "referans_ozet" / "referans_ozetler.xlsx"
HEADER = ["Sıra", "Parça", "Küme", "Videoyu aç", "Ders metni", "Özet (en fazla 5 cümle)", "Soru 1", "Soru 2", "Soru 3",
          "Bitti mi?", "Not"]
DONE = "Evet"
FIRST = 4  # ilk veri satırı


def font(**kwargs):
    return Font(name="Arial", size=kwargs.pop("size", 11), **kwargs)


def create(path):
    from parcalar import load_chunks
    chunks = sorted(load_chunks(), key=lambda c: c["ayrim"] != "test")  # önce test parçaları
    book = Workbook()
    sheet = book.active
    sheet.title = "Özetler"
    last = FIRST + len(chunks) - 1
    sheet["A1"] = "Referans özetler: yalnızca sarı kutuları doldur"
    sheet["A1"].font = font(size=14, bold=True)
    sheet["A2"] = f'="Biten: "&COUNTIF(J{FIRST}:J{last},"{DONE}")&" / {len(chunks)}   (test: "&COUNTIFS(J{FIRST}:J{last},"{DONE}",C{FIRST}:C{last},"test")&" / {sum(c["ayrim"] == "test" for c in chunks)})"'
    sheet["A2"].font = font(bold=True, color="1F5FA8")
    yellow, grey = PatternFill("solid", fgColor="FFF9DB"), PatternFill("solid", fgColor="F3F4F6")
    line = Border(*[Side(style="thin", color="C9CDD3")] * 4)
    for column, title in enumerate(HEADER, 1):
        cell = sheet.cell(FIRST - 1, column, title)
        cell.font, cell.fill, cell.border = font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F5FA8"), line
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for index, chunk in enumerate(chunks, 1):
        row = FIRST + index - 1
        video = chunk["parca"].rsplit("_", 1)[0]
        values = [index, chunk["parca"], "test" if chunk["ayrim"] == "test" else "geliştirme", "Videoyu aç", chunk["metin"]]
        for column in range(1, len(HEADER) + 1):
            cell = sheet.cell(row, column, values[column - 1] if column <= len(values) else None)
            cell.font, cell.border = font(size=10 if column == 5 else 11), line
            cell.fill = yellow if column >= 6 else grey
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        link = sheet.cell(row, 4)
        link.hyperlink = f"https://www.youtube.com/watch?v={video}&t={int(float(chunk['baslangic']))}s"
        link.font = font(color="0563C1", underline="single")
        sheet.row_dimensions[row].height = min(409, 14 * (len(chunk["metin"]) // 115 + 2))  # excel üst sınırı 409
    for letter, width in zip("ABCDEFGHIJK", (6, 19, 12, 13, 110, 50, 30, 30, 30, 10, 20)):
        sheet.column_dimensions[letter].width = width
    choice = DataValidation(type="list", formula1=f'"{DONE},Hayır"', allow_blank=True)
    sheet.add_data_validation(choice)
    choice.add(f"J{FIRST}:J{last}")
    sheet.conditional_formatting.add(f"A{FIRST}:D{last}", FormulaRule(
        formula=[f'$J{FIRST}="{DONE}"'], fill=PatternFill("solid", bgColor="C9F0DC")))
    sheet.freeze_panes = f"C{FIRST}"
    sheet.page_setup.orientation, sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = "landscape", 1, 0
    sheet.sheet_properties.pageSetUpPr.fitToPage = True

    guide = book.create_sheet("Nasıl doldurulur")
    guide.column_dimensions["A"].width, guide.column_dimensions["B"].width = 24, 100
    rows = [
        ("Ne yapacağım?", "Her satırda dersin yaklaşık 2 dakikalık metni var. Metni oku, kendi cümlelerinle özetle ve 3 soru yaz."),
        ("Hangi kutular?", "Yalnızca sarı kutular: Özet, Soru 1, Soru 2, Soru 3, Bitti mi?, Not. Gri kutulara dokunma."),
        ("Özet", "En fazla 5 cümle. Anlatılan kavramları yaz. Teknik terimleri doğru yazımıyla kullan (pointer, printf). Derste geçmeyen bilgi ekleme."),
        ("Sorular", "3 soru. Cevabı o metinde bulunmalı. Hocanın cümlesini kopyalama."),
        ("Bitti mi?", "Satır tamamsa Evet seç. Yalnızca Evet olan satırlar kullanılır."),
        ("Sıra", "İlk 18 satır test parçasıdır, en önemlileri onlar. Son 6 satır zaman kalırsa."),
        ("Yapay zekâ", "Özetleri yapay zekâya yazdırma. Bu tablo insan referansı olarak raporlanacak."),
        ("", ""),
        ("ÖRNEK (uydurma)", "Projede böyle bir parça yok, yalnızca biçimi gösterir."),
        ("Özet", "Bu bölümde while döngüsü anlatılıyor. Döngü, koşul doğru olduğu sürece çalışır. Sayaç artırılmazsa döngü sonsuza kadar sürer."),
        ("Soru 1", "while döngüsü ne zaman sona erer?"),
        ("Soru 2", "Sayacın artırılmaması neye yol açar?"),
        ("Soru 3", "Koşul baştan yanlışsa döngü kaç kez çalışır?"),
    ]
    for r, (title, text) in enumerate(rows, 1):
        guide.cell(r, 1, title).font = font(bold=True)
        guide.cell(r, 2, text).font = font()
        for c in (1, 2):
            guide.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
    book.save(path)
    print(f"{len(chunks)} parça yazıldı: {path}")


def transfer(path, author, approval=None):
    sheet = load_workbook(path, data_only=True)["Özetler"]
    filled, problems = {}, []
    for row in sheet.iter_rows(min_row=FIRST, values_only=True):
        if not row[1] or (not approval and str(row[9] or "").strip() != DONE):
            continue
        summary, questions = str(row[5] or "").strip(), [str(q or "").strip() for q in row[6:9]]
        if not summary or not all(questions):
            problems.append(f"{row[1]}: Evet seçilmiş ama özet veya soru eksik")
            continue
        filled[row[1]] = {"ozet_insan": " ".join(summary.split()), "sorular_insan": " | ".join(questions),
                          "dogrulayan": author, "durum": "dogrulandi", "not": "; ".join(filter(None, [approval, str(row[10] or "").strip()]))}
    with open(TSV, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    unknown = set(filled) - {r["parca"] for r in rows}
    if unknown:
        raise SystemExit(f"tanınmayan parça: {sorted(unknown)}")
    for r in rows:
        r.update(filled.get(r["parca"], {}))
    with open(TSV, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print("\n".join(problems + [f"{len(filled)} parça aktarıldı"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--aktar", help="doldurulmuş excel dosyası")
    parser.add_argument("--yazar", default="Demet Aşgaroğlu")
    parser.add_argument("--onay", help="dosyanın tamamı ayrıca onaylandıysa hazırlanma ve kontrol notu (Evet sütunu aranmaz)")
    args = parser.parse_args()
    if args.aktar:
        transfer(args.aktar, args.yazar, args.onay)
    else:
        if XLSX.exists():
            raise SystemExit(f"{XLSX} zaten var; içindeki yazılar silinmesin diye üzerine yazılmadı")
        create(XLSX)


if __name__ == "__main__":
    main()
