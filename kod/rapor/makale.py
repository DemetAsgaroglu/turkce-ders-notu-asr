# NLP_Final_Makale.docx (IEEE konferans biçimi, iki sütun, Times New Roman 10 pt)
# atıflar metinde [@n] ile rapor/kaynaklar.md numarasına göre yazılır; ilk geçiş sırasına göre yeniden numaralanır

import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import bulgular as B
import veri
from docx_araclari import add_rich, figure, fmt, formula, new_document, new_section, pending, set_columns, table

SIZE = 10
COL_CM = 8.3


class Citations:
    def __init__(self):
        self.order = {}

    def __call__(self, text):
        def repl(match):
            nums = []
            for key in re.findall(r"@(\d+)", match.group(0)):
                key = int(key)
                if key not in self.order:
                    self.order[key] = len(self.order) + 1
                nums.append(self.order[key])
            return "[" + "], [".join(str(n) for n in nums) + "]"
        return re.sub(r"\[(?:@\d+(?:,\s*)?)+\]", repl, text)


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8 if level == 1 else 4)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text.upper() if level == 1 else text)
    run.font.size = Pt(SIZE)
    if level == 1:
        run.font.small_caps = True
    else:
        run.italic = True


def body(doc, cite, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(0.35)
    p.paragraph_format.space_after = Pt(2)
    add_rich(p, cite(text), SIZE)
    return p


def small_table(doc, header, rows, caption):
    table(doc, header, rows, size=7, caption=caption, total_cm=COL_CM)


def build(path):
    cite = Citations()
    doc = new_document(font="Times New Roman", size=SIZE, margins_cm=1.8)
    llm, methods = veri.llm_done(), veri.methods_done()

    # başlık bloğu (tek sütun)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Türkçe Ders Kayıtlarından Otomatik Ders Notu ve Soru Üretiminde Konuşma Tanıma Hatalarının "
                  "Yayılımı ve Telafi Yöntemleri")
    r.font.size = Pt(22)
    for line, size in (("Demet Aşgaroğlu", 11), ("Bilgisayar Mühendisliği Tezli Yüksek Lisans, Kayseri Üniversitesi", 10),
                       ("Öğrenci No: 26403024002 · dasgaroglu@gmail.com", 10)):
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_after = Pt(0)
        q.add_run(line).font.size = Pt(size)
    doc.add_paragraph()
    new_section(doc, 2)

    ext = veri.propagation_value("ekstraktif_yayilim", "gumus_rougeL", "karma", 0.3)
    if methods:
        result_sentence = " ".join(B.method_sentences() or [])
    else:
        result_sentence = ("LLM tabanlı üretim ve telafi deneyleri bu sürümde henüz tamamlanmamıştır; ilgili tablolar "
                           "deneyler çalıştırıldığında aynı kodla doldurulmaktadır.")
    abstract = (
        "Bu çalışma, Türkçe teknik ders kayıtlarından otomatik ders notu üreten bir işlem hattında konuşma tanıma (ASR) "
        "hatalarının özet ve soru üretimine yayılımını ve bu yayılımın telafisini incelemektedir. CC BY lisanslı 24 video "
        "(12,45 saat) ve elle hazırlanmış 1 saatlik altın transkript üzerinde Whisper large-v3 için WER %14,9 ve Terim Hata "
        "Oranı (THO) %7,1 bulunmuştur; İngilizce terimlerin hata oranı Türkçe terimlerin yaklaşık dört katıdır. Altın "
        "transkripte silme, ekleme, değiştirme, karma ve terim hataları üç seed ile kontrollü olarak eklenmiş, yayılım "
        "24 parçada, telafi yöntemleri ise konuşmacıdan bağımsız 18 test parçasında ölçülmüştür. Hatanın çıktıya aynen taşınmasını ölçen Hata Aktarım Oranı "
        "(HAO) önerilmiştir. LLM'siz ekstraktif taban çizgisinde karma hata %30 WER'de gümüş ROUGE-L'yi "
        f"{fmt(ext['ortalama'] if ext else None)} düzeyine indirmiştir. Telafi için açık lisanslı materyalle "
        f"geri getirmeyle artırılmış üretim (Materyal-RAG) ve QLoRA karşılaştırılmıştır. {result_sentence}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("Özet—")
    r.bold = r.italic = True
    r.font.size = Pt(9)
    run = p.add_run(abstract)
    run.bold = True
    run.font.size = Pt(9)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("Anahtar Kelimeler—")
    r.bold = r.italic = True
    r.font.size = Pt(9)
    p.add_run("otomatik konuşma tanıma, Whisper, hata yayılımı, hata enjeksiyonu, code-switching, RAG, QLoRA, "
              "özetleme, soru üretimi, Türkçe").font.size = Pt(9)

    heading(doc, "I. Giriş")
    body(doc, cite, "Ders kayıtlarından otomatik ders notu üretimi iki aşamalıdır: ses önce ASR ile yazıya çevrilir, ardından "
         "büyük dil modeli (LLM) bu metinden özet ve soru üretir. Whisper [@1] gibi çok dilli modeller ince ayar gerektirmeden "
         "güçlü sonuçlar verse de Türkçe teknik derslerde konuşmacılar Türkçe cümle içinde İngilizce terim kullanır ve bu "
         "terimler sıklıkla Türkçe okunuşla yazılır (char → çar). Bir terim hatası WER içinde küçük görünür ama ders notunun "
         "anlamını bozabilir.")
    body(doc, cite, "Bu çalışmanın katkıları şunlardır: (1) Türkçe ders kayıtlarında ASR hatasının özet ve soru üretimine "
         "yayılımını terim düzeyinde ölçen kontrollü bir deney düzeni; (2) eşleşik terim/terim dışı enjeksiyonla terim "
         "hatalarının özgül etkisinin testi; (3) hata aktarımını doğrudan ölçen HAO ölçütü; (4) Materyal-RAG ve QLoRA "
         "telafi yöntemlerinin konuşmacıdan bağımsız test kümesinde karşılaştırılması; (5) lisanslı, veri kartlı altın "
         "transkript, terim sözlüğü ve tekrarlanabilir kod.")

    heading(doc, "II. Literatür Taraması")
    heading(doc, "A. Türkçe ASR ve Code-Switching", 2)
    body(doc, cite, "Türkçe ASR için açık derlemler ve çok dilli modeller [@2], dil modeli destekli sistemler [@3], öz denetimli "
         "ön eğitim [@4] ve geniş derlem toplama çalışmaları [@5] vardır. Code-switching ASR alanı sistematik olarak "
         "derlenmiş [@6]; Whisper'ın code-switching verisine uyarlanması başarımı artırmıştır [@7]. Teknik jargon içeren "
         "akademik konuşmalarda ince ayarsız modellerin daha kötü sonuç verdiği gösterilmiştir [@8]. Whisper istemle "
         "yönlendirilerek görevlere uyarlanabilir [@43].")
    heading(doc, "B. ASR Hatalarının Sonraki Görevlere Etkisi", 2)
    body(doc, cite, "Shapira vd. transkript gürültüsünün tür ve şiddetine göre etkisini ölçen bir çerçeve önermiştir [@9]; bu "
         "çalışma yöntemimizin temelidir. Konuşma tanıma hatalarının okuduğunu anlama [@10], söylem ilişkisi tanıma [@11] "
         "ve doğal dil anlama görevlerini [@12] bozduğu gösterilmiştir. Sözcük karışıklık ağlarının LLM'e verilmesi [@13], "
         "temiz metnin ASR hatalarını taklit ederek bozulması [@14] ve LLM ile ASR hipotezlerinin düzeltilmesi [@42] telafi "
         "yöntemleri olarak önerilmiştir. Bengalce konuşma belgelerinde transkripsiyon hatalarının özet kalitesini etkilediği "
         "bulunmuştur [@15].")
    heading(doc, "C. Ders Özetleme ve Soru Üretimi", 2)
    body(doc, cite, "Konuşma özetleme [@16], video transkripti özetleme veri kümeleri [@17] ve öğrenme üzerindeki etkisi [@18] "
         "incelenmiştir; Türkçe için TR-EduVSum veri kümesi sunulmuştur [@19]. Nöral soru üretimi [@20], eğitim amaçlı soru "
         "üretimi derlemesi [@21], Türkçe soru üretimi [@22], ders transkriptlerinden öğrenci sorusu üretimi [@23] ve LLM ile "
         "Türkçe konuşma verisi için soru-cevap üretimi [@24] çalışılmıştır.")
    heading(doc, "D. Araştırma Boşluğu", 2)
    body(doc, cite, "İncelenen çalışmalarda Türkçe ders kayıtlarında ASR hatasının hem özet hem soru üretimine yayılımını terim "
         "düzeyinde ve kontrollü enjeksiyonla ölçen, ayrıca telafi yöntemlerini konuşmacıdan bağımsız test eden bir çalışmaya "
         "rastlanmamıştır.")

    heading(doc, "III. Problem Tanımı ve Hipotezler")
    body(doc, cite, "Terim Hata Oranı, yanlış tanınan terim sayısının referanstaki terim sayısına oranıdır. Terimler kökten "
         "eşleştirilir; ek hataları THO'ya girmez, WER/CER'de görünür.")
    formula(doc, "WER = (S + D + I) / N,      THO = E_terim / N_terim", SIZE)
    body(doc, cite, "**H1:** İngilizce terimlerde THO Türkçe terimlerden yüksektir. **H2:** Model büyüdükçe THO'daki göreli "
         "iyileşme WER'dekinden sınırlıdır. **H3:** WER arttıkça özet ve soru kalitesi düşer. **H4:** Aynı sayıda kelime "
         "bozulduğunda terim hataları terim dışı hatalardan daha fazla kalite kaybına yol açar. **H5:** Materyal-RAG, "
         "QLoRA ve birleşimi gürültülü girdide baseline'a göre kaliteyi artırır.")

    heading(doc, "IV. Önerilen Yöntem")
    figure(doc, veri.fig("mimari.png"), "Şekil 1. Sistem mimarisi.", 8.4, size=8)
    heading(doc, "A. Kontrollü Hata Enjeksiyonu", 2)
    body(doc, cite, "Her (seed, parça, tür, seviye) dörtlüsü için bağımsız bir sözde rastgele akış kurulur; böylece sonuçlar "
         "birebir tekrarlanır ve yeni koşul eklemek diğerlerini değiştirmez. Silme, ekleme ve değiştirme yalnızca terim dışı "
         "kelimelere, WER %5–30 seviyelerinde uygulanır. Karma türde işlem tipleri large-v3'ün geliştirme bölümlerindeki "
         "S:D:I = 138:48:65 oranıyla çekilir. Terim türünde terimlerin %25–100'ü bozulur (%75 Türkçe okunuşla yazım, %25 "
         "silme); eşleşik kontrolde aynı sayıda terim dışı kelime aynı işlem oranlarıyla bozulur. Değiştirme sözlüğü yalnızca "
         "geliştirme konuşmacılarından çıkarılır [@14], [@9].")
    heading(doc, "B. Üretim", 2)
    body(doc, cite, "Özet ve tam 3 soru, 4-bit NF4 nicemlenmiş Qwen3-4B [@27] ile açgözlü çözmeyle üretilir.")
    heading(doc, "C. Materyal-RAG", 2)
    body(doc, cite, "Gerçek ders slaytları bulunamadığından yöntem Slayt-RAG olarak değil, Materyal-RAG olarak adlandırılmıştır. "
         "Kaynak, video konularına göre seçilmiş CC BY-SA 4.0 lisanslı Vikipedi/Vikikitap sayfalarıdır. Pasajlar (120 kelime, "
         "30 örtüşme) multilingual-e5-base [@31] ile gömülür ve kosinüs benzerliğiyle getirilir [@30], [@44]; BM25 [@32] "
         "ablation olarak kullanılır. İsteme ayrıca altın transkriptten önce hazırlanmış ön sözlükteki terimler ipucu olarak "
         "eklenir; böylece test verisinden bilgi sızmaz.")
    heading(doc, "D. QLoRA", 2)
    body(doc, cite, "LoRA [@28] ağırlık güncellemesini düşük ranklı iki matrisle öğrenir; QLoRA [@29] taban modeli 4-bit NF4'te "
         "tutar. Eğitim verisinde altın transkript olmadığından hedef, aynı modelin ham large-v3 girdisinden ürettiği çıktıdır "
         "(öz-damıtma); girdi olarak ham, karma %10 ve terim %50 görünümleri kullanılır. Bu, küçük ama nitelikli veriyle "
         "biçim ve tutarlılık uyarlamasının mümkün olduğu bulgusuna dayanır [@40].")
    formula(doc, "W' = W₀ + (α/r)·B·A,   r = 16, α = 32", SIZE)
    heading(doc, "E. Ölçütler", 2)
    body(doc, cite, "Gümüş referansa (temiz transkriptten üretilen çıktı) karşı ROUGE-L [@25], chrF++ [@33], [@34], BERTScore [@26], "
         "terim koruma ve soru benzerliği hesaplanır. Soru geçerliliği tam 3 soru, 4–35 kelime ve girdiden 8 kelimeden uzun "
         "kopya olmamasıdır. HAO, girdiye eklenen yanlış kelimelerin çıktıda aynen görünme oranıdır:")
    formula(doc, "HAO = |{w ∈ E : w ∈ çıktı}| / |E|", SIZE)

    heading(doc, "V. Veri Seti")
    body(doc, cite, "Veri kümesi 4 kanaldan CC BY lisanslı 24 Türkçe teknik ders videosudur (12,45 saat). Altın transkript 4 "
         "videodan 15'er dakika, 80 bölüm × 45 saniye, 7214 kelime ve 748 terim geçişi içerir; sesi dinlenerek, Whisper "
         "çıktısına bakılmadan hazırlanmıştır. Terim sözlüğü 93 terimdir (63 İngilizce, 30 Türkçe); 55'i ön sözlük, 38'i "
         "altın transkript sırasında eklenmiştir. Veri kartı [@41] lisans, ayrım ve sınırlılıkları belgeler. Ses dosyaları "
         "paylaşılmaz; video kimlikleri ve indirme betiği paylaşılır.")
    small_table(doc, ["Küme", "Konuşmacı", "Kullanım"], [
        ["LoRA eğitim", "M. Özalp*", "163 parça × 3 görünüm"], ["LoRA doğrulama", "NEÜ", "erken durdurma"],
        ["Geliştirme", "M. Özalp (altın)", "6 parça, k seçimi"], ["Test", "R. Oktaş, B. Bayar", "18 parça"],
    ], "TABLO I. Konuşmacıdan Bağımsız Ayrım (*altın video hariç)")

    heading(doc, "VI. Deneysel Tasarım")
    body(doc, cite, "Altın bölümler 3'erli birleştirilerek 24 parça (ort. 300 kelime) oluşturulmuştur; 18'i testtir. Güç analizine "
         "göre n = 18 ile %80 güçte saptanabilir en küçük etki d_z = 0,70'tir (vizedeki 8 parçada 1,16). Seed'ler 13, 42 ve "
         "2026'dır; seed'ler bağımsız örnek sayılmaz, önce parça içinde ortalanır. GA'lar parça düzeyinde yüzdelik bootstrap "
         "(2000 tekrar) [@37] ile, eşleştirilmiş karşılaştırmalar Wilcoxon işaretli sıralar testi [@35] ve Holm düzeltmesi [@36] "
         "ile yapılır [@38], [@39]. H3 için Spearman ρ ve parça rastgele etkili karma model kullanılır. RAG'in k değeri yalnızca "
         "geliştirme parçalarında, LoRA checkpoint'i yalnızca NEÜ doğrulama kaybıyla seçilir; test kümesi seçimde kullanılmaz. "
         "Deneyler NVIDIA GPU üzerinde (RTX 4060 ve/veya bulut T4) yürütülmüştür." +
         (" " + veri.QUICK_NOTE if veri.quick_mode() else ""))

    heading(doc, "VII. Bulgular")
    heading(doc, "A. ASR, H1 ve H2", 2)
    t = B.asr_table()
    if t:
        header, rows = t
        small_table(doc, ["Model", "WER", "CER", "THO", "THO-EN", "THO-TR", "RTF"], [r[:7] for r in rows],
                    "TABLO II. Altın Transkriptte ASR (%) ve RTF")
    body(doc, cite, B.h1_h2_text() or "")
    body(doc, cite, "H1 terim dili düzeyinde desteklenmiştir. H2 desteklenmemiştir: büyük modelin kazancı en çok terimlerde "
         "görülmüştür.")
    heading(doc, "B. Enjeksiyon Kalibrasyonu", 2)
    body(doc, cite, "Silme, ekleme ve değiştirmede gerçekleşen ortalama WER hedefe 0,1 puandan yakındır. Karma türde ise hedefin altında kalır ve fark seviyeyle büyür (%30 hedefte %28,1), çünkü komşu ekleme ve silmeler hizalamada tek değiştirme sayılabilir (Şekil 2). Bu nedenle analizlerde hedef değil gerçekleşen WER kullanılır.")
    figure(doc, veri.fig("enjeksiyon_kalibrasyon.png"), "Şekil 2. Hedef ve gerçekleşen WER.", 7.5, size=8)
    heading(doc, "C. Hata Yayılımı (H3)", 2)
    if llm:
        t = B.propagation_matrix("baseline_yayilim", "gumus_rougeL")
        small_table(doc, *t, "TABLO III. Qwen3-4B: Gümüş ROUGE-L")
        figure(doc, veri.fig("baseline_yayilim_yayilim_gumus_rougeL.png"), "Şekil 3. Qwen3-4B hata yayılımı eğrileri.", 8.4, size=8)
        t = B.h3_table("baseline_yayilim", "gumus_rougeL")
        small_table(doc, *t, "TABLO IV. H3: Doz-Yanıt (ROUGE-L)")
    else:
        pending(doc, "Qwen3-4B yayılım tablosu ve eğrisi.", size=8, total_cm=COL_CM)
    t = B.propagation_matrix("ekstraktif_yayilim", "gumus_rougeL")
    if t:
        small_table(doc, *t, "TABLO V. LLM'siz Ekstraktif Taban: Gümüş ROUGE-L")
    figure(doc, veri.fig("ekstraktif_yayilim_yayilim_gumus_rougeL.png"), "Şekil 4. Ekstraktif tabanda yayılım eğrileri.", 8.4, size=8)
    body(doc, cite, B.extractive_summary() or "")
    t = B.h3_table("ekstraktif_yayilim", "gumus_rougeL")
    if t:
        rows = t[1]
        body(doc, cite, "Ekstraktif tabanda tüm genel türlerde Spearman ρ negatif ve anlamlıdır (" +
             "; ".join(f"{r[0]} ρ={r[2]}" for r in rows if r[0] != "Tümü") + "; tümü p<0,001).")
    heading(doc, "D. Terim Hataları (H4)", 2)
    if llm:
        t = B.h4_table("baseline_yayilim", "gumus_rougeL")
        small_table(doc, *t, "TABLO VI. H4: Terim − Kontrol Kalite Kaybı (ROUGE-L)")
        figure(doc, veri.fig("baseline_yayilim_h4_gumus_rougeL.png"), "Şekil 5. H4 karşılaştırması.", 8.4, size=8)
    else:
        pending(doc, "Qwen3-4B ile H4 testi.", size=8, total_cm=COL_CM)
    body(doc, cite, "Ekstraktif taban metni değiştirmeden kopyaladığından terim ve terim dışı hatalar çıktıya eşit oranda taşınır; "
         "bu tabanda H4 farkı Holm düzeltmesinden sonra anlamlı değildir. H4'ün asıl testi LLM ile yapılmaktadır.")
    heading(doc, "E. Telafi Yöntemleri (H5)", 2)
    if methods:
        t = B.methods_table(metrics=("gumus_chrf", "gumus_terim_koruma"))
        small_table(doc, [h for h in t[0] if h != "Baseline"], [r[:4] + r[5:] for r in t[1]], "TABLO VII. Baseline'a Göre Fark (Test)")
        for line in B.method_sentences() or []:
            body(doc, cite, line)
        t = B.ablation_table()
        if t:
            small_table(doc, *t, "TABLO VIII. Ablation")
    else:
        pending(doc, "Baseline / Materyal-RAG / QLoRA / RAG+QLoRA karşılaştırması ve ablation.", size=8, total_cm=COL_CM)

    heading(doc, "VIII. Hata Analizi")
    small_table(doc, ["Referans", "Whisper", "Tür"], [
        ["char", "çar", "Türkçe okunuş"], ["discard", "diskart", "Türkçe okunuş"], ["ampersand", "ampercent / sant", "ses benzerliği"],
        ["printf", "pirin", "ses benzerliği"], ["ram'de", "rende / remde", "terim + ek"], ["float", "flowout", "ses benzerliği"],
    ], "TABLO IX. Gerçek Terim Hataları")
    body(doc, cite, "Kalan terim hatalarının çoğu İngilizce terimin Türkçe okunuşla yazılmasıdır. Bu hatalar özet ve sorulara "
         "aynen taşındığında öğrenci terimi kaynaklarda arayamaz; örneğin \"çar veri tipi\" şeklinde bir soru yanlış bir "
         "kavram öğretir.")
    body(doc, cite, "**Eğitim teknolojisi önerileri:** ders öncesi terim listesinin ASR'ye istem olarak verilmesi [@43], hoca "
         "slaytlarının RAG kaynağı olarak kullanılması, üretilen notlarda sözlük dışı şüpheli kelimelerin vurgulanması ve "
         "soruların yayımlanmadan önce hoca onayından geçmesi.")

    heading(doc, "IX. Tartışma")
    body(doc, cite, "Bulgular yayılımın hata türüne bağlı olduğunu göstermektedir: değiştirme ve karma hatalar kaliteyi WER ile "
         "monoton biçimde düşürür. Gerçek Whisper çıktılarının yapay karma hata eğrisine yakın düşmesi, enjeksiyonun gerçek "
         "hatayı makul ölçüde temsil ettiğini gösterir. Büyük modelin terimlerde orantısız kazanç sağlaması (H2), terim "
         "odaklı telafinin en çok küçük modellerde değerli olacağını düşündürmektedir.")

    heading(doc, "X. Sınırlılıklar")
    body(doc, cite, "Altın transkript 1 saattir ve tek yorumcu tarafından hazırlanmıştır. Test kümesi 3 video ve 2 konuşmacıdır. "
         "Gümüş referans mutlak kaliteyi ölçmez; insan referans özetleri hazırlanma sürecindedir ve doğrulanmadan "
         "kullanılmamıştır. Gerçek slaytlar bulunamamıştır. QLoRA hedefleri öz-damıtmadır." +
         (" Tek hata türlü koşullar tek seed ile çalıştırıldığından bu eğrilerde seed belirsizliği ölçülmemiştir."
          if veri.quick_mode() else ""))

    heading(doc, "XI. Sonuç ve Gelecek Çalışmalar")
    body(doc, cite, "Türkçe ders kayıtlarında ASR hatasının ders notuna yayılımını terim düzeyinde ölçen, seed'li ve konuşmacıdan "
         "bağımsız bir deney düzeni sunulmuştur. Gelecekte gerçek slaytlarla Slayt-RAG, Whisper'a terim istemi verilmesi, "
         "çok yorumculu altın transkript ve insan değerlendirmesi planlanmaktadır. Kod: "
         "https://github.com/DemetAsgaroglu/turkce-ders-notu-asr")

    heading(doc, "Kaynaklar")
    refs = {n: (text, link) for n, text, link in veri.references()}
    for old, new in sorted(cite.order.items(), key=lambda x: x[1]):
        text, link = refs[old]
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(1)
        quoted = text.replace('"', "“", 1).replace('"', "”", 1)
        run = p.add_run(f"[{new}] {quoted}, {link}.")
        run.font.size = Pt(8)
    doc.save(path)
    return len(cite.order)
