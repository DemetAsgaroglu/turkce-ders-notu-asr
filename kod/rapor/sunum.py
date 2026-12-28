# NLP_Final_Sunumu.pptx (16:9). sayılar ve grafikler sonuç dosyalarından gelir

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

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
        ("Kontrollü enjeksiyon", ["6 hata türü, farklı seviyeler, seed'li", "Eşleşik terim / terim dışı kontrol (H4)"], ORANGE),
        ("Yeni ölçütler", ["THO: terim hata oranı", "HAO: hatanın çıktıya aktarım oranı"], BLUE),
        ("Telafi testi", ["Materyal-RAG ve QLoRA", "RAG'in dersten sapmasının ölçümü"], GREEN),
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
        "+ ön sözlük terim ipuçları", "35 sayfa; k=5 yalnızca geliştirmede seçildi"], ORANGE, size=15)
    card(s, Inches(6.8), Inches(1.8), Inches(5.9), Inches(4.6), "QLoRA (Qwen3-4B, 4-bit NF4)", [
        "W' = W₀ + (α/r)·B·A,  r=16, α=32", "Öz-damıtma: hedef = ham girdi çıktısı",
        "Girdi: ham, karma %10, terim %50", "903 geçerli örnek; doğrulama NEÜ",
        "lr 2e-4, birikim 16, 1 epoch", "8 GB VRAM'e sığar"], GREEN, size=15)

    s = base(prs, "Deney tasarımı ve istatistik", "Titizlik")
    picture(s, veri.fig("deney_akisi.png"), Inches(0.6), Inches(1.6), w=Inches(12.1))
    text_box(s, Inches(0.6), Inches(4.4), Inches(12), Inches(3), [
        "• 24 parça (18 test); güç: n=18'de MDE d_z = 0,70 (vizede 1,16)",
        "• Ölçütler: ROUGE-L, chrF++, BERTScore, terim koruma, HAO, soru geçerliliği",
        "• Bootstrap %95 GA · Wilcoxon + Holm · Spearman + karma etkili model",
        "• Süre nedeniyle: silme/ekleme/değiştirme 1 seed; karma ve terim koşulları 3 seed"], 18)

    s = base(prs, "ASR sonuçları, H1 ve H2", "Bulgular")
    t = B.asr_table()
    if t:
        grid(s, t[0], t[1], Inches(0.6), Inches(1.8), Inches(12), 14)
    text_box(s, Inches(0.6), Inches(3.6), Inches(12), Inches(3), [
        "• H1 ✔ (terim dili): İngilizce terim THO'su Türkçe terimlerden ~10 puan yüksek",
        "• H2 ✘: THO %47 iyileşti, WER %25,7 → büyük model en çok terimlerde kazanıyor",
        "• large-v3: 1 saatlik ders ≈ 6 dakikada yazıya dökülür (RTF 0,096)"], 18)

    s = base(prs, "Hata arttıkça çıktı değişiyor (H3 ✔, etki küçük)", "Bulgular")
    picture(s, veri.fig("baseline_yayilim_yayilim_gumus_chrf.png"), Inches(0.6), Inches(1.6), h=Inches(5.3))
    card(s, Inches(9.3), Inches(1.8), Inches(3.6), Inches(4.8), "Ne görüyoruz?", [
        f"%5 hatada {B.prop('gumus_chrf', 'karma', 0.05)}, %30'da {B.prop('gumus_chrf', 'karma', 0.3)} (karma)",
        "Kaybın çoğu ilk hatalarda", "",
        f"Kontrol edilmiş referansa göre kayıp küçük: {B.checked_level('temiz', None)} → {B.checked_level('karma', 0.3)} (yine anlamlı)"], BLUE, size=15)
    notes(s, "Temiz girdideki 1 değeri tanım gereğidir: referans modelin kendi temiz çıktısıdır. İlk düşüşün bir bölümü "
             "kalite kaybı değil, modelin başka ama geçerli bir ifade seçmesidir.")

    s = base(prs, "Terim hataları çıktıyı daha çok bozuyor (H4 kısmen ✔)", "Bulgular")
    picture(s, veri.fig("baseline_yayilim_h4_gumus_chrf.png"), Inches(0.6), Inches(1.6), h=Inches(5.0))
    t = B.h4_table("baseline_yayilim", "gumus_chrf")
    grid(s, ["Bozulan terim", "Ek kayıp", "Holm p"], [[r[0], r[2], r[6]] for r in t[1]], Inches(8.2), Inches(1.9), Inches(4.6), 14)
    real = B.repair("gercek_whisper")
    text_box(s, Inches(8.2), Inches(4.2), Inches(4.6), Inches(2.8), [
        "• Aynı sayıda kelime bozuldu, tek fark terim olması",
        "• Kontrol edilmiş referansta: terim kaybı anlamlı, genel benzerlik farkı anlamlı değil",
        f"• Whisper'ın kaybettiği {real[0]} terimden yalnızca {real[1]}'ü çıktıda düzeldi"], 16)
    notes(s, "ROUGE-L, BERTScore ve soru benzerliği de aynı yönde. Test kümesinde %50 ve üzeri seviyelerde sonuç korunuyor.")

    s = base(prs, "Telafi yöntemleri iyileşme sağlamadı (H5 ✘)", "Bulgular")
    t = B.checked_table("chrf")
    grid(s, t[0], t[1], Inches(0.6), Inches(1.8), Inches(7.6), 14)
    text_box(s, Inches(0.6), Inches(6.0), Inches(7.6), Inches(0.8),
             ["chrF++, kontrol edilmiş referansa göre, 18 test parçası. * baseline'dan anlamlı farklı (Holm p < 0,05)"], 12, MUTED)
    card(s, Inches(8.6), Inches(1.8), Inches(4.2), Inches(4.6), "Yorum", [
        "QLoRA: hiçbir koşulda anlamlı fark yok", "RAG: small dışında her koşulda anlamlı düşüş",
        "Gümüş referansla da aynı sonuç", "Neden? → sonraki slayt"], ORANGE, size=16)

    s = base(prs, "RAG özetleri dersten uzaklaştırdı", "Bulgular")
    picture(s, veri.fig("sadakat.png"), Inches(0.6), Inches(1.6), w=Inches(8.0))
    card(s, Inches(8.9), Inches(1.8), Inches(4.0), Inches(3.6), "Referanstan bağımsız ölçüm", [
        "Derste geçen kelime oranı 9–15 puan azaldı", "Derste geçmeyen terim: %5–11 → %22–32",
        "Sonradan eklendi (keşifsel)"], ORANGE, size=16)
    text_box(s, Inches(0.6), Inches(5.6), Inches(12.2), Inches(1.4), [
        "• Örnek: işaretçi dersinin RAG özeti “Dizi, bellekte ardışık gözeneklerin toplamına denir” diye başlıyor",
        "• Neden: getirilen ansiklopedi metni düzgün, ders konuşması dağınık; 4B model kolay olanı özetliyor"], 17)

    s = base(prs, "Demo: sesten ders notuna 51 saniye", "Demo")
    t = B.pipeline_table()
    grid(s, t[0], t[1], Inches(0.6), Inches(1.8), Inches(6.6), 15)
    text_box(s, Inches(0.6), Inches(4.4), Inches(6.6), Inches(2.4), [
        "• 135 sn ders bölümü, RTX 4060, tek komut (DEMO.bat)", "• Gerçek zamandan yaklaşık 2,7 kat hızlı (yükleme hariç)"], 18)
    card(s, Inches(7.6), Inches(1.8), Inches(5.2), Inches(4.8), "Üretilen çıktıdan", [
        "Özet: “Dizi elemanları sırasıyla 5, 15 ve 35 olarak atanır.”",
        "Soru: “Dizi 1’in adres değerini nasıl alabiliriz?”", "",
        "Hata: 3 elemanlı dizi için “3 boyutlu” demiş → hoca onayı gerekli"], GREEN, size=16)

    s = base(prs, "Hata analizi ve eğitim teknolojisi önerileri", "Tartışma")
    grid(s, ["Referans", "Whisper", "Tür"], [["char", "çar", "Türkçe okunuş"], ["discard", "diskart", "Türkçe okunuş"],
         ["ampersand", "ampercent", "ses benzerliği"], ["printf", "pirin", "ses benzerliği"], ["float", "flow out", "ses benzerliği"]],
         Inches(0.6), Inches(1.8), Inches(5.6), 15)
    text_box(s, Inches(6.7), Inches(1.8), Inches(6), Inches(5), [
        "• Terim listesini Whisper'a istem olarak ver", "• RAG gerekiyorsa genel metin değil, dersin slaytları",
        "• Notta derste geçmeyen terimleri işaretle", "• Soruları yayın öncesi hoca onaylasın",
        "• small: hızlı taslak · large-v3: nihai not"], 18)

    s = base(prs, "Sınırlılıklar", "Dürüstlük")
    text_box(s, Inches(0.6), Inches(1.8), Inches(12), Inches(5), [
        "• Altın transkript 1 saat, tek yorumcu",
        "• Test: 3 video, 2 konuşmacı, dar konu alanı",
        "• Referans özetlerin taslağı yapay zekâ ile yazıldı, iki kişi kontrol etti; parça başına tek referans",
        "• Gerçek slayt yok → Materyal-RAG, Slayt-RAG değil",
        "• QLoRA öz-damıtma: Whisper hatasını düzeltmeyi öğretmez; 1 epoch",
        "• Sadakat ölçütleri sonradan eklendi (keşifsel)",
        "• Yapay hata akustik bağlamı taşımaz → gerçek Whisper çıktıları da raporlandı"], 20)

    s = base(prs, "Sonuç ve gelecek çalışmalar", "Kapanış")
    text_box(s, Inches(0.6), Inches(1.8), Inches(12), Inches(5), [
        "• Terim hataları çıktıyı eşit sayıda diğer hatadan daha çok değiştiriyor ve özetten terimleri siliyor",
        "• Genel materyalle RAG özetleri dersten uzaklaştırdı; QLoRA fark yaratmadı",
        "• Sonuç: telafi genel hataya değil terimlere odaklanmalı, RAG'de sadakat ayrıca ölçülmeli",
        "• Gelecek: Whisper'a terim istemi, dersin kendi slaytlarıyla Slayt-RAG, baştan insan yazımı referanslar",
        "", "github.com/DemetAsgaroglu/turkce-ders-notu-asr  ·  Teşekkürler"], 20)
    prs.save(path)
