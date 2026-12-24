# NLP_Final_Sunumu.pptx (16:9). sayılar ve grafikler sonuç dosyalarından gelir

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

import bulgular as B
import veri

INK = RGBColor(0x1F, 0x27, 0x33)
MUTED = RGBColor(0x5B, 0x66, 0x75)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
GREEN = RGBColor(0x00, 0xB8, 0x94)
LIGHT = RGBColor(0xF3, 0xF6, 0xFA)
PEND = RGBColor(0xFF, 0xF4, 0xD6)
W, H = Inches(13.333), Inches(7.5)


def text_box(slide, x, y, w, h, lines, size=18, color=INK, bold_first=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        bullet = line.startswith("• ")
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold_first and i == 0
        p.space_after = Pt(8 if bullet else 4)
    return box


def base(prs, title, kicker=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), H)
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    if kicker:
        text_box(slide, Inches(0.6), Inches(0.35), Inches(12), Inches(0.4), [kicker.upper()], 12, BLUE)
    text_box(slide, Inches(0.6), Inches(0.65), Inches(12.2), Inches(0.9), [title], 30, INK, bold_first=True)
    return slide


def card(slide, x, y, w, h, title, body, color=BLUE, fill=LIGHT, size=14):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = color
    shape.line.width = Pt(1.25)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.18)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.bold = True
    r.font.size = Pt(size + 2)
    r.font.color.rgb = color
    for line in body:
        q = tf.add_paragraph()
        s = q.add_run()
        s.text = line
        s.font.size = Pt(size)
        s.font.color.rgb = INK


def picture(slide, path, x, y, w=None, h=None):
    if path is None:
        card(slide, x, y, w or Inches(6), h or Inches(3), "Bekliyor", ["GPU deneyinden sonra oluşur."], ORANGE, PEND)
        return
    slide.shapes.add_picture(str(path), x, y, width=w, height=h)


def grid(slide, header, rows, x, y, w, size=12, max_rows=10):
    rows = rows[:max_rows]
    shape = slide.shapes.add_table(len(rows) + 1, len(header), x, y, w, Inches(0.35) * (len(rows) + 1))
    t = shape.table
    for j, h in enumerate(header):
        c = t.cell(0, j)
        c.text = str(h)
        c.fill.solid()
        c.fill.fore_color.rgb = BLUE
        para = c.text_frame.paragraphs[0]
        para.runs[0].font.size = Pt(size)
        para.runs[0].font.bold = True
        para.runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = "" if v is None else str(v).replace("**", "")
            c.fill.solid()
            c.fill.fore_color.rgb = LIGHT if i % 2 else RGBColor(0xFF, 0xFF, 0xFF)
            c.text_frame.paragraphs[0].runs[0].font.size = Pt(size) if c.text else None
            if c.text:
                c.text_frame.paragraphs[0].runs[0].font.color.rgb = INK


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build(path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    llm, methods = veri.llm_done(), veri.methods_done()

    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = INK
    bg.line.fill.background()
    text_box(s, Inches(0.9), Inches(2.0), Inches(11.5), Inches(2.2),
             ["Türkçe Ders Kayıtlarından Otomatik Ders Notu ve Soru Üretiminde",
              "Konuşma Tanıma Hatalarının Yayılımı ve Telafi Yöntemleri"], 34, RGBColor(0xFF, 0xFF, 0xFF), True)
    text_box(s, Inches(0.9), Inches(4.6), Inches(11), Inches(1.2),
             ["Demet Aşgaroğlu · NLP Final Projesi", "Bilgisayar Mühendisliği Tezli Yüksek Lisans, Kayseri Üniversitesi"],
             18, RGBColor(0xC9, 0xD3, 0xE0))

    s = base(prs, "Problem: ASR hatası ders notuna taşınır", "Problem tanımı")
    text_box(s, Inches(0.6), Inches(1.7), Inches(6.4), Inches(5), [
        "• Ders notu = ASR (Whisper) → LLM (özet + soru)",
        "• Türkçe derslerde İngilizce terim (code-switching)",
        "• Whisper terimi Türkçe okunuşla yazar: char → çar, printf → pirin",
        "• Terim hatası WER'de küçük, anlamda büyük",
        "• Soru: Hata ne kadar yayılır, nasıl telafi edilir?"], 20)
    card(s, Inches(7.4), Inches(1.8), Inches(5.3), Inches(4.4), "Hipotezler", [
        "H1  İngilizce terimlerde THO daha yüksek", "H2  Büyük model THO'da sınırlı kazanır",
        "H3  WER ↑ → özet/soru kalitesi ↓", "H4  Terim hatası > aynı sayıda terim dışı hata",
        "H5  RAG / QLoRA kaliteyi geri kazandırır"], BLUE, size=16)

    s = base(prs, "Özgün katkılar", "Katkı")
    for i, (t, b, c) in enumerate([
        ("Kontrollü enjeksiyon", ["6 hata türü × 5 seviye × 3 seed", "Eşleşik terim / terim dışı kontrol (H4)"], ORANGE),
        ("Yeni ölçütler", ["THO: terim hata oranı", "HAO: hatanın çıktıya aktarım oranı"], BLUE),
        ("Telafi", ["Materyal-RAG (açık lisanslı)", "QLoRA öz-damıtma, RAG+QLoRA"], GREEN),
        ("Veri katkısı", ["1 saat altın transkript", "93 terimlik sözlük, veri kartı"], BLUE)]):
        card(s, Inches(0.6 + i * 3.1), Inches(2.0), Inches(2.9), Inches(3.2), t, b, c, size=15)
    notes(s, "Türkçe ders kayıtlarında terim düzeyinde yayılımı ölçen bir çalışmaya literatür taramamızda rastlamadık.")

    s = base(prs, "Sistem mimarisi", "Yöntem")
    picture(s, veri.fig("mimari.png"), Inches(0.6), Inches(1.7), w=Inches(12.1))

    s = base(prs, "Veri ve konuşmacıdan bağımsız ayrım", "Veri")
    grid(s, ["Kanal", "Video", "Saat", "Kullanım"], [
        ["Murat Özalp", "17", "6,53", "LoRA eğitim + geliştirme"], ["NEÜ", "3", "1,52", "LoRA doğrulama"],
        ["Recai Oktaş", "2", "3,53", "Test"], ["Berk Bayar", "2", "0,87", "Test"]], Inches(0.6), Inches(1.8), Inches(7), 15)
    card(s, Inches(8.0), Inches(1.8), Inches(4.7), Inches(4.2), "Altın transkript", [
        "4 video × 15 dk = 1 saat", "80 bölüm, 7214 kelime, 748 terim", "Sesi dinlenerek, kılavuzla",
        "Lisans: CC BY; ses paylaşılmaz", "Sözlük: 55 ön + 38 sonradan terim", "→ RAG yalnızca ön sözlüğü kullanır"], GREEN, size=15)

    s = base(prs, "Hata enjeksiyonu algoritması", "Yöntem")
    text_box(s, Inches(0.6), Inches(1.7), Inches(6.2), Inches(5), [
        "• Random(f\"{seed}|{parça}|{tür}|{seviye}\")",
        "• Seed'ler: 13, 42, 2026 → birebir tekrarlanabilir",
        "• Silme / ekleme / değiştirme: WER %5–30",
        "• Karma: gerçek S:D:I = 138:48:65",
        "• Terim: %75 Türkçe okunuş, %25 silme",
        "• Kontrol: aynı sayıda terim dışı kelime",
        "• Sözlük ve oranlar yalnızca geliştirmeden"], 18)
    picture(s, veri.fig("enjeksiyon_kalibrasyon.png"), Inches(7.0), Inches(1.7), h=Inches(5.0))

    s = base(prs, "Telafi: Materyal-RAG ve QLoRA", "Yöntem")
    card(s, Inches(0.6), Inches(1.8), Inches(5.9), Inches(4.6), "Materyal-RAG", [
        "Gerçek slayt bulunamadı → Slayt-RAG denmedi", "Vikipedi/Vikikitap, CC BY-SA 4.0",
        "Pasaj 120 kelime, 30 örtüşme", "multilingual-e5-base + kosinüs (ablation: BM25)",
        "+ ön sözlük terim ipuçları", "k yalnızca geliştirmede seçilir"], ORANGE, size=15)
    card(s, Inches(6.8), Inches(1.8), Inches(5.9), Inches(4.6), "QLoRA (Qwen3-4B, 4-bit NF4)", [
        "W' = W₀ + (α/r)·B·A,  r=16, α=32", "Öz-damıtma: hedef = ham girdi çıktısı",
        "Girdi: ham, karma %10, terim %50", "163 parça / 489 örnek; doğrulama NEÜ",
        "lr 2e-4, birikim 16, erken durdurma", "8 GB VRAM'e sığar"], GREEN, size=15)

    s = base(prs, "Deney tasarımı ve istatistik", "Titizlik")
    picture(s, veri.fig("deney_akisi.png"), Inches(0.6), Inches(1.6), w=Inches(12.1))
    text_box(s, Inches(0.6), Inches(4.4), Inches(12), Inches(3), [
        "• 24 parça (18 test); güç: n=18'de MDE d_z = 0,70 (vizede 1,16)",
        "• Ölçütler: ROUGE-L, chrF++, BERTScore, terim koruma, HAO, soru geçerliliği",
        "• Bootstrap %95 GA · Wilcoxon + Holm · Spearman + karma etkili model"], 18)

    s = base(prs, "ASR sonuçları, H1 ve H2", "Bulgular")
    t = B.asr_table()
    if t:
        grid(s, t[0], t[1], Inches(0.6), Inches(1.8), Inches(12), 14)
    text_box(s, Inches(0.6), Inches(3.6), Inches(12), Inches(3), [
        "• H1 ✔ (terim dili): İngilizce terim THO'su Türkçe terimlerden ~10 puan yüksek",
        "• H2 ✘: THO %47 iyileşti, WER %25,7 → büyük model en çok terimlerde kazanıyor",
        "• large-v3: 1 saatlik ders ≈ 6 dakikada yazıya dökülür (RTF 0,096)"], 18)

    s = base(prs, "Hata yayılımı eğrileri (H3)", "Bulgular")
    if llm:
        picture(s, veri.fig("baseline_yayilim_yayilim_gumus_rougeL.png"), Inches(0.6), Inches(1.6), h=Inches(5.6))
        picture(s, veri.fig("ekstraktif_yayilim_yayilim_gumus_rougeL.png"), Inches(6.9), Inches(1.6), h=Inches(5.6))
    else:
        picture(s, veri.fig("ekstraktif_yayilim_yayilim_gumus_rougeL.png"), Inches(0.6), Inches(1.6), h=Inches(5.6))
        card(s, Inches(8.4), Inches(1.8), Inches(4.3), Inches(4.8), "LLM'siz taban (gerçek)", [
            "Değiştirme: ROUGE-L ≈ 1 − WER", "Karma %30: " + fmt_val("karma", 0.3),
            "Spearman ρ < 0, p < 0,001", "", "Qwen3-4B eğrisi: GPU deneyi bekliyor"], ORANGE, PEND, size=15)

    s = base(prs, "Terim hataları (H4)", "Bulgular")
    if llm:
        picture(s, veri.fig("baseline_yayilim_h4_gumus_rougeL.png"), Inches(0.6), Inches(1.6), h=Inches(5.6))
        t = B.h4_table("baseline_yayilim", "gumus_rougeL")
        if t:
            grid(s, ["Seviye", "Fark", "Holm p"], [[r[0], r[2], r[6]] for r in t[1]], Inches(8.3), Inches(1.9), Inches(4.4), 13)
    else:
        picture(s, veri.fig("ekstraktif_yayilim_h4_gumus_rougeL.png"), Inches(0.6), Inches(1.6), h=Inches(5.6))
        card(s, Inches(8.4), Inches(1.8), Inches(4.3), Inches(4.8), "Yorum", [
            "Ekstraktif yöntem metni kopyalar → terim ve terim dışı eşit taşınır",
            "Fark anlamlı değil (Holm p > 0,05)", "Asıl test LLM ile: bekliyor"], ORANGE, PEND, size=15)

    s = base(prs, "Telafi yöntemleri karşılaştırması (H5)", "Bulgular")
    if methods:
        t = B.methods_table(metrics=("gumus_chrf", "gumus_terim_koruma"))
        grid(s, ["Yöntem", "Koşul", "Ölçüt", "Fark", "%95 GA", "Holm p"],
             [[r[0], r[1], r[2], r[6], r[7], r[8]] for r in t[1]], Inches(0.6), Inches(1.7), Inches(12.1), 12, 12)
    else:
        card(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(4.5), "GPU deneyi bekliyor", [
            "Baseline · Materyal-RAG · QLoRA · RAG+QLoRA (18 test parçası, karma %10/%20, terim %50, gerçek large-v3)",
            "Çalıştır: python kod/deneyleri_calistir.py  →  python kod/rapor/belge_uret.py --masaustu",
            "Beklenen iyileşme çıkmazsa gerçek sonuç raporlanacak"], ORANGE, PEND, size=16)

    s = base(prs, "Hata analizi ve eğitim teknolojisi önerileri", "Tartışma")
    grid(s, ["Referans", "Whisper", "Tür"], [["char", "çar", "Türkçe okunuş"], ["discard", "diskart", "Türkçe okunuş"],
         ["ampersand", "ampercent", "ses benzerliği"], ["printf", "pirin", "ses benzerliği"], ["ram'de", "rende", "terim + ek"]],
         Inches(0.6), Inches(1.8), Inches(5.6), 15)
    text_box(s, Inches(6.7), Inches(1.8), Inches(6), Inches(5), [
        "• Terim listesini Whisper'a istem olarak ver", "• Hoca slaytlarını RAG kaynağı yap",
        "• Sözlük dışı şüpheli kelimeleri vurgula", "• Soruları yayın öncesi hoca onaylasın",
        "• small: hızlı taslak · large-v3: nihai not"], 18)

    s = base(prs, "Sınırlılıklar", "Dürüstlük")
    text_box(s, Inches(0.6), Inches(1.8), Inches(12), Inches(5), [
        "• Altın transkript 1 saat, tek yorumcu",
        "• Test: 3 video, 2 konuşmacı, dar konu alanı",
        "• Gümüş referans değişimi ölçer; insan referansları doğrulama bekliyor (otomatik doğrulanmadı)",
        "• Gerçek slayt yok → Materyal-RAG, Slayt-RAG değil",
        "• QLoRA öz-damıtma: Whisper hatasını düzeltmeyi öğretmez",
        "• Yapay hata akustik bağlamı taşımaz → gerçek Whisper çıktıları da raporlandı"], 20)

    s = base(prs, "Sonuç ve gelecek çalışmalar", "Kapanış")
    text_box(s, Inches(0.6), Inches(1.8), Inches(12), Inches(5), [
        "• Seed'li, konuşmacıdan bağımsız, tekrarlanabilir yayılım deneyi",
        "• THO ve HAO ile terim düzeyinde ölçüm",
        "• Gelecek: gerçek Slayt-RAG, Whisper terim istemi, çok yorumculu altın veri, insan değerlendirmesi",
        "", "github.com/DemetAsgaroglu/turkce-ders-notu-asr  ·  Teşekkürler"], 20)
    prs.save(path)


def fmt_val(kosul, level):
    r = veri.propagation_value("ekstraktif_yayilim", "gumus_rougeL", kosul, level)
    return f"{float(r['ortalama']):.3f}".replace(".", ",") if r else "–"
