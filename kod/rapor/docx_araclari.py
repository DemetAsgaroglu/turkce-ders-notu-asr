# python-docx yardımcıları: başlık, paragraf, tablo, şekil, formül, kod ve "bekliyor" kutusu

import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ACCENT = RGBColor(0x25, 0x7D, 0xE0)
PENDING = "FFF4D6"


def new_document(font="Calibri", size=11, margins_cm=2.2):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = font
    style.font.size = Pt(size)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    style.paragraph_format.space_after = Pt(4)
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(margins_cm)
        section.top_margin = section.bottom_margin = Cm(margins_cm)
    for level in range(1, 4):
        h = doc.styles[f"Heading {level}"]
        h.font.name = font
        h.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    return doc


def shade(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def add_rich(paragraph, text, size=None):
    """**kalın**, *italik* ve `kod` işaretlerini biçimlendirir."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
        elif part.startswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(part)
        if size:
            run.font.size = Pt(size)
    return paragraph


def para(doc, text, size=None, align=None, style=None):
    p = doc.add_paragraph(style=style)
    add_rich(p, text, size)
    if align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def bullets(doc, items, size=None):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        add_rich(p, item, size)


def numbered(doc, items, size=None):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        add_rich(p, item, size)


def formula(doc, text, size=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.name = "Cambria Math"
    if size:
        run.font.size = Pt(size)
    return p


def code(doc, text, size=8.5):
    table = doc.add_table(rows=1, cols=1)
    cell = table.rows[0].cells[0]
    shade(cell, "F2F4F7")
    cell.paragraphs[0].text = ""
    for i, line in enumerate(text.strip("\n").splitlines()):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(size)
    doc.add_paragraph()


def fit_width(t, total_cm, header, rows):
    """tablo genişliğini sabitler; sütunlar en uzun hücre metnine göre orantılı paylaştırılır."""
    lengths = [max([len(str(header[i]))] + [len(str(r[i] or "")) for r in rows]) for i in range(len(header))]
    lengths = [min(max(n, 9), 13) for n in lengths]
    widths = [total_cm * n / sum(lengths) for n in lengths]
    t.autofit = False
    tbl_pr = t._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblW")):
        tbl_pr.remove(old)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(int(total_cm * 567)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)
    for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


def table(doc, header, rows, size=9, widths=None, caption=None, caption_above=True, total_cm=None):
    if caption and caption_above:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.font.size = Pt(size)
        r.bold = True
        cap.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(h))
        run.bold = True
        run.font.size = Pt(size)
        shade(cell, "DCE9F9")
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            add_rich(cells[i].paragraphs[0], "" if value is None else str(value), size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    elif total_cm:
        fit_width(t, total_cm, header, rows)
    if not widths and len(rows) <= 12:  # küçük tablolar sütun veya sayfa sonunda bölünmesin
        for row in t.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(doc, path, caption, width_cm=15, size=9):
    if path is None:
        pending(doc, f"Şekil bekliyor: {caption}")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    p.paragraph_format.keep_with_next = True
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    r.font.size = Pt(size)
    r.italic = True


def pending(doc, text, size=9.5, total_cm=None):
    t = doc.add_table(rows=1, cols=1)
    if total_cm:
        fit_width(t, total_cm, ["x"], [])
    t.style = "Table Grid"
    cell = t.rows[0].cells[0]
    shade(cell, PENDING)
    cell.text = ""
    run = cell.paragraphs[0].add_run("BEKLİYOR (GPU deneyi): ")
    run.bold = True
    run.font.size = Pt(size)
    add_rich(cell.paragraphs[0], text, size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def note_box(doc, title, text, color="E8F5EE", size=9.5):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    cell = t.rows[0].cells[0]
    shade(cell, color)
    cell.text = ""
    run = cell.paragraphs[0].add_run(title + " ")
    run.bold = True
    run.font.size = Pt(size)
    add_rich(cell.paragraphs[0], text, size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def set_columns(section, count, space_cm=0.6):
    sect_pr = section._sectPr
    for old in sect_pr.findall(qn("w:cols")):
        sect_pr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), str(int(space_cm * 567)))
    sect_pr.append(cols)


def new_section(doc, columns):
    section = doc.add_section(WD_SECTION.CONTINUOUS)
    set_columns(section, columns)
    return section


def fmt(value, digits=3, pct=False, sign=False):
    if value is None or value == "":
        return "–"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return str(value)
    if v != v:
        return "–"
    if pct:
        v *= 100
    text = f"{v:+.{digits}f}" if sign else f"{v:.{digits}f}"
    return text.replace(".", ",").replace("-", "−")


def pfmt(value):
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "–"
    if v != v:
        return "–"
    if v < 0.001:
        return "<0,001"
    return f"{v:.3f}".replace(".", ",")


def tr_upper(text):
    return text.replace("i", "İ").replace("ı", "I").upper()
