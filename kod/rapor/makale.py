# NLP_Final_Makale.docx (IEEE konferans biçimi, iki sütun, Times New Roman 10 pt)
# atıflar metinde [@n] ile rapor/kaynaklar.md numarasına göre yazılır; ilk geçiş sırasına göre yeniden numaralanır

import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import bulgular as B
import veri
from docx_araclari import add_rich, figure, fmt, formula, new_document, new_section, table, tr_upper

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
    p.paragraph_format.keep_with_next = True
    run = p.add_run(tr_upper(text) if level == 1 else text)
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

    if not veri.methods_done():
        raise SystemExit("makale için LLM ve telafi sonuçları gerekir (python kod/deneyleri_calistir.py)")
    abstract = (
        "Bu çalışma, Türkçe teknik ders kayıtlarından ders notu üreten bir işlem hattında konuşma tanıma (ASR) hatalarının "
        "özet ve sorulara nasıl yayıldığını ve bu etkinin telafi edilip edilemeyeceğini inceler. Elle hazırlanan 1 saatlik "
        "altın transkripte silme, ekleme, değiştirme, karma ve terim hataları kontrollü olarak eklenmiş, özet ve sorular 4 "
        "bit Qwen3-4B ile üretilmiştir. Çıktılar hem modelin temiz girdideki çıktısıyla hem de 24 kontrol edilmiş referans özetle "
        "karşılaştırılmıştır. Hata oranı arttıkça çıktılar temiz çıktıdan uzaklaşmış, ancak referansa göre kayıp küçük kalmıştır. "
        "Terim hataları çıktıyı aynı sayıda terim dışı hatadan daha fazla değiştirmiş ve terimlerin yarısından fazlası "
        "bozulduğunda özetlerde belirgin terim kaybına yol açmıştır. Denenen telafi yöntemleri iyileşme sağlamamıştır: açık "
        "lisanslı metinlerle geri getirmeyle artırılmış üretim (RAG) her iki ölçümde de kaliteyi düşürmüş ve özetleri dersten "
        "uzaklaştırmış, QLoRA ise anlamlı bir fark göstermemiştir. Bulgular, telafinin genel hata oranına değil terimlere "
        "odaklanması ve RAG'de kaynağa sadakatin ayrıca ölçülmesi gerektiğini gösterir.")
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
         "yöntemlerinin konuşmacıdan bağımsız test kümesinde karşılaştırılması ve RAG'in kaynaktan sapmasının ölçülmesi; (5) lisanslı, veri kartlı altın "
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
    body(doc, cite, "Özet ve tam 3 soru, 4-bit NF4 nicemlenmiş Qwen3-4B [@27] ile açgözlü çözmeyle üretilir (en çok 400 token).")
    heading(doc, "C. Materyal-RAG", 2)
    body(doc, cite, "Gerçek ders slaytları bulunamadığından yöntem Slayt-RAG olarak değil, Materyal-RAG olarak adlandırılmıştır. "
         "Kaynak, video konularına göre seçilmiş CC BY-SA 4.0 lisanslı 35 Vikipedi/Vikikitap sayfasıdır (yaklaşık 17.500 kelime). Pasajlar (120 kelime, "
         "30 örtüşme) multilingual-e5-base [@31] ile gömülür ve kosinüs benzerliğiyle getirilir [@30], [@44]; BM25 [@32] "
         "ablation olarak kullanılır. İsteme ayrıca altın transkriptten önce hazırlanmış ön sözlükteki terimler ipucu olarak "
         "eklenir; böylece test verisinden bilgi sızmaz.")
    heading(doc, "D. QLoRA", 2)
    body(doc, cite, "LoRA [@28] ağırlık güncellemesini düşük ranklı iki matrisle öğrenir; QLoRA [@29] taban modeli 4-bit NF4'te "
         "tutar. Eğitim verisinde altın transkript olmadığından hedef, aynı modelin ham large-v3 girdisinden ürettiği çıktıdır "
         "(öz-damıtma); girdi olarak ham, karma %10 ve terim %50 görünümleri kullanılır. Bu, küçük ama nitelikli veriyle "
         "biçim ve tutarlılık uyarlamasının mümkün olduğu bulgusuna dayanır [@40]. Geçersiz hedefler ayıklandıktan sonra 903 "
         "örnekle 1 epoch eğitim yapılmış, farklı konuşmacıdan gelen doğrulama kaybı 0,282'den 0,279'a inmiştir.")
    formula(doc, "W' = W₀ + (α/r)·B·A,   r = 16, α = 32", SIZE)
    heading(doc, "E. Ölçütler", 2)
    body(doc, cite, "Gümüş referansa (temiz transkriptten üretilen çıktı) karşı ROUGE-L [@25], chrF++ [@33], [@34], BERTScore [@26] "
         "(BERTurk, dbmdz/bert-base-turkish-cased), "
         "terim koruma ve soru benzerliği hesaplanır. Soru geçerliliği tam 3 soru, 4–35 kelime ve girdiden 8 kelimeden uzun "
         "kopya olmamasıdır. HAO, girdiye eklenen yanlış kelimelerin çıktıda aynen görünme oranıdır:")
    formula(doc, "HAO = |{w ∈ E : w ∈ çıktı}| / |E|", SIZE)
    body(doc, cite, "Gümüş referans baseline'ın kendi temiz çıktısı olduğundan yayılımı ölçmeye uygundur, ancak yöntem "
         "karşılaştırmasında baseline'ı kayırır: başka bir yöntem temiz girdide bile farklı ifade kullandığı için düşük puan "
         "alır. Bu nedenle ikinci bir referans kullanılmıştır: 24 parçanın her biri için hazırlanan, hiçbir yöntemin çıktısı "
         "olmayan özet ve 3 soru. Bu referansların taslağı yapay zekâ ile yazılmış, iki kişi tarafından ders metniyle "
         "karşılaştırılarak kontrol edilmiştir (*kontrol edilmiş referans*). Ayrıca sonuçlar incelenirken referanstan bağımsız üç ölçüt **sonradan (keşifsel "
         "olarak)** eklenmiştir: *kaynak desteği* (özetteki en az 4 harfli kelimelerin, ilk 5 harfe göre, temiz ders "
         "metninde geçme oranı), *konu dışı terim oranı* (özetteki sözlük terimlerinden derste hiç geçmeyenlerin payı) ve "
         "yöntemin *kendi temiz çıktısına* chrF++ benzerliği.")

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
         "ASR bir NVIDIA RTX 4060 (8 GB), LLM üretimi ve QLoRA eğitimi bir Tesla T4 (16 GB, Kaggle) üzerinde "
         "çalıştırılmıştır." +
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
    body(doc, cite, "Silme, ekleme ve değiştirmede gerçekleşen ortalama WER hedefe 0,1 puandan yakındır. Karma türde ise "
         "hedefin altında kalır (%30 hedefte %28,1), çünkü komşu ekleme ve silmeler hizalamada tek değiştirme sayılabilir. "
         "Bu nedenle analizlerde gerçekleşen WER kullanılır.")

    heading(doc, "C. Hata Yayılımı (H3)", 2)
    figure(doc, veri.fig("baseline_yayilim_yayilim_gumus_chrf.png"),
           "Şekil 2. Hata oranına göre özet benzerliği (24 parça, %95 GA). Temiz girdi referansın kendisidir.", 8.4, size=8)
    small_table(doc, *B.h3_dual_table(), "TABLO III. Karma Hatada 10 Puan WER Başına Değişim")
    body(doc, cite, "Karma hatada bütün benzerlik ölçütleri WER ile birlikte düşer (Tablo III). Düşüş doğrusal değildir: "
         f"chrF++ temiz girdideki 1 değerinden %5 WER'de {B.prop('gumus_chrf', 'karma', 0.05)} düzeyine iner, sonra %30'da "
         f"{B.prop('gumus_chrf', 'karma', 0.3)} olur. İlk düşüşün bir bölümü hatanın kendisinden değil, girdideki küçük bir "
         "değişikliğin bile modeli başka bir ifadeye götürmesinden kaynaklanır. Bu yüzden eğim, temiz nokta çıkarılarak da "
         "hesaplanmıştır; küçülür ama beş ölçütün hepsinde anlamlı kalır. H3 desteklenmiştir, ancak %5 ile %30 arasındaki "
         "ek kayıp sınırlıdır. Soru biçiminin geçerliliği WER ile değişmemiştir "
         f"(eğim {B.slope('soru_gecerli', 'karma')}).")
    body(doc, cite, "Kontrol edilmiş referansa göre düşüş çok daha küçüktür: karma hatada chrF++ temiz girdideki "
         f"{B.checked_level('temiz', None)} değerinden %30'da {B.checked_level('karma', 0.3)} değerine iner. Eğim 10 puan WER başına "
         f"{fmt(B._pick(veri.stats('kontrollu_referans', 'h3'), olcut='chrf')['egim_10puan_wer'], 3)}'dir ve anlamlıdır (p<0,001); terim "
         "korumada anlamlı bir eğim yoktur. Yani hata, modelin ne yazdığını belirgin biçimde değiştirmekte, yazılanın referansa "
         "yakınlığını ise az azaltmaktadır. Gerçek Whisper çıktılarında referansa göre anlamlı bir kayıp görülmemiştir (large-v3 "
         f"chrF++ {B.checked_level('asr_large-v3', None)}).")

    heading(doc, "D. Terim Hataları (H4)", 2)
    figure(doc, veri.fig("baseline_yayilim_h4_gumus_chrf.png"),
           "Şekil 3. Terim hatası ile eşit sayıda terim dışı hatanın etkisi.", 7.6, size=8)
    h, rows = B.h4_table("baseline_yayilim", "gumus_chrf")
    small_table(doc, ["Bozulan terim", "Ek kayıp", "%95 GA", "r", "Holm p"], [[r[0], r[2], r[3], r[5], r[6]] for r in rows],
                "TABLO IV. H4: Terim Hatasının Ek Kaybı (chrF++, 24 parça)")
    body(doc, cite, "Aynı sayıda kelime bozulduğunda terim hataları dört seviyede de daha fazla kayba yol açmıştır (Tablo IV). "
         f"Fark ROUGE-L ve BERTScore'da da aynı yöndedir; tüm terimler bozulduğunda BERTScore farkı {B.h4_value('gumus_bertscore', 1.0)}, "
         f"soru benzerliği farkı {B.h4_value('gumus_soru_benzerlik', 1.0)} olmuştur. %25 seviyesinde ROUGE-L ve BERTScore farkı "
         "anlamlı değildir. Terim koruma, bozulan terimleri doğrudan saydığı için burada kanıt olarak kullanılmamıştır. "
         "Yalnızca test parçalarında sonuç %50 ve üzeri seviyelerde korunur, yönü iki test konuşmacısında da aynıdır. "
         "Tüm bu sonuçlar çıktının ne kadar değiştiğini gösterir.")

    small_table(doc, *B.checked_h4_table(), "TABLO V. H4, Kontrol Edilmiş Referansa Göre Ek Kayıp (*Holm p<0,05)")
    body(doc, cite, "Kontrol edilmiş referansa göre farkların çoğu aynı yöndedir ama küçüktür (Tablo V). ROUGE-L ve chrF++ farkları "
         "düzeltmeden sonra anlamlı değildir. Terim korumada %75 ve %100, soru benzerliğinde %100 seviyesinde terim hatasının ek "
         "kaybı anlamlıdır. H4 bu nedenle **kısmen desteklenmiştir**: terim hataları çıktıyı daha fazla değiştirir ve özetlerden "
         "terimleri siler, fakat özetin genel benzerliğine ek zararı bu örneklemde gösterilememiştir.")

    heading(doc, "E. Hata Aktarımı", 2)
    body(doc, cite, "Yanlış kelimelerin çoğu özete taşınmaz. HAO karma hatada %2–4, gerçek Whisper çıktılarında %7–12'dir "
         f"(small {B.prop('hao', 'asr_small')}, medium {B.prop('hao', 'asr_medium')}, large-v3 {B.prop('hao', 'asr_large-v3')}). "
         f"Terim hatalarında oran, bütün terimler bozulduğunda {B.prop('hao', 'terim', 1.0)}, eşleşik kontrolde "
         f"{B.prop('hao', 'terim_disi', 1.0)}'dur. Gerçek ASR'de HAO, *indeks/index* gibi kabul edilebilir yazım farklarını da "
         "saydığından bir üst sınırdır. Kalite kaybı bu nedenle daha çok hatanın kopyalanmasından değil, bozulan içeriğin "
         "atlanması veya farklı yorumlanmasından kaynaklanıyor görünmektedir.")

    heading(doc, "F. Telafi Yöntemleri (H5)", 2)
    small_table(doc, *B.planned_table("gumus_chrf"), "TABLO VI. Gümüş Referansa Göre chrF++ (18 test parçası; *Holm p<0,05)")
    small_table(doc, *B.checked_table("chrf"), "TABLO VII. Kontrol Edilmiş Referansa Göre chrF++ (18 test parçası; *Holm p<0,05)")
    small_table(doc, *B.fidelity_table("kaynak_destegi"), "TABLO VIII. Kaynak Desteği (keşifsel; *Holm p<0,05)")
    figure(doc, veri.fig("sadakat.png"), "Şekil 4. Özetlerin ders metnine sadakati (18 test parçası).", 8.4, size=8)
    body(doc, cite, "RAG'in k değeri geliştirme parçalarında 5 olarak seçilmiştir. Gümüş referansa göre RAG ve RAG+QLoRA, "
         "small dışındaki tüm koşullarda baseline'ın anlamlı biçimde altındadır; QLoRA hiçbir gürültülü koşulda "
         "farklılaşmamıştır (Tablo VI). Gümüş referans baseline'ı kayırdığından karşılaştırma kontrol edilmiş referansla "
         "yinelenmiştir. Sonuç değişmemiştir (Tablo VII): RAG ve RAG+QLoRA, temiz girdi dahil, small dışındaki tüm koşullarda "
         "anlamlı biçimde daha düşüktür, QLoRA'nın ise hiçbir koşulda anlamlı etkisi yoktur.")
    body(doc, cite, "Referanstan bağımsız ölçütler düşüşün nedenine işaret eder. RAG özetlerinde ders "
         "metninde geçen kelimelerin oranı 9–15 puan azalmış (Tablo VIII), derste hiç geçmeyen terimlerin payı %5–11'den "
         "%22–32'ye çıkmıştır (Şekil 4). RAG, kendi temiz çıktısına göre de baseline'dan daha dayanıklı değildir (hiçbir "
         "koşulda anlamlı fark yoktur). QLoRA'da kendi temiz çıktısına benzerlik bütün koşullarda 0,01–0,04 daha yüksektir, "
         "fakat düzeltmeden sonra anlamlı değildir. **H5 desteklenmemiştir.**")
    small_table(doc, *B.ablation_matrix("gumus_chrf"), "TABLO IX. RAG Ablation: Gümüş chrF++ (*tam RAG'den Holm p<0,05 ile farklı)")
    body(doc, cite, "Ablation (Tablo IX) sorunun kaynağına işaret eder: getirilen metin çıkarılıp yalnızca terim ipucu "
         "verildiğinde benzerlik yapay hata koşullarında yükselir (terim %100'de anlamlı), ama yine baseline'ın altında kalır. "
         "BM25 ile yoğun getirme arasında ve farklı k değerleri arasında anlamlı bir chrF++ farkı bulunmamıştır.")

    heading(doc, "G. Uçtan Uca Çalışma Süresi", 2)
    total = {r["asama"].split(" (")[0]: r for r in veri.pipeline_rtf()}
    body(doc, cite, "Ses dosyasından ders notuna giden hattın tamamı RTX 4060 üzerinde 135 saniyelik bir bölümle denenmiştir. İşlem "
         f"{fmt(total['Toplam işlem hattı']['sure_sn'], 1)} saniye sürmüştür (RTF {fmt(total['Toplam işlem hattı']['rtf'], 3)}, model "
         f"yükleme hariç; ASR {fmt(total['ASR']['rtf'], 3)}, özet {fmt(total['LLM özet']['rtf'], 3)}, sorular "
         f"{fmt(total['LLM soru']['rtf'], 3)}). Ölçüm tek bölüme dayanır.")

    heading(doc, "VIII. Hata Analizi")
    small_table(doc, ["Referans", "Whisper", "Tür"], [
        ["char", "çar", "Türkçe okunuş"], ["discard", "diskart", "Türkçe okunuş"], ["ampersand", "ampercent / sant", "ses benzerliği"],
        ["printf", "pirin", "ses benzerliği"], ["ram'de", "rende / remde", "terim + ek"], ["float", "flowout", "ses benzerliği"],
    ], "TABLO X. Gerçek Terim Hataları")
    real, fake = B.repair("gercek_whisper"), B.repair("yapay_terim_100")
    body(doc, cite, "Üretilen çıktılar okunarak dört örüntü belirlenmiştir. **(1) Aktarım:** Whisper'ın *ampercent*, *amper* "
         "ve *çar* yazımları bazı özet ve sorulara aynen geçmiştir. Yapay terim hatasında *yıldız* yerine *iıldız* yazıldığında "
         "model bunu gerçek bir operatör sanmış ve \"İıldız operatörünün anlamı nedir?\" sorusunu üretmiştir. "
         f"**(2) Sınırlı onarım:** *flow out* özette *float* olarak düzelmiştir, ancak bu nadirdir. Whisper çıktısında hiç "
         f"doğru geçmeyen {real[0]} terimden yalnızca {real[1]}'ü özet veya sorularda doğru yazılmıştır (%{real[2]}); yapay "
         f"terim hatasında bu oran %{fake[2]}'tür ({fake[1]}/{fake[0]}). Gerçek terim hataları yapay olanlardan daha zor "
         "onarıldığı için H4'teki etki gerçekte daha büyük olabilir. "
         "**(3) Materyale kayma (RAG):** işaretçilerin anlatıldığı bir parçada RAG özeti \"Dizi, bellekte ardışık "
         "gözeneklerin toplamına denir\" diye başlamış, yani dersi değil getirilen Vikikitap metnini özetlemiştir. "
         "**(4) Dil kayması:** baseline çıktılarının %0,8'inde, QLoRA çıktılarının %2'sinde Çince veya Kiril harfli "
         "kelimeler görülmüştür.")
    body(doc, cite, "**Eğitim teknolojisi önerileri:** (a) terim listesi ASR'ye istem olarak verilmeli [@43], çünkü özetlerdeki "
         "belirgin kayıp terimlerdedir; (b) üretilen notlarda sözlükte olmayan ve derste geçmeyen terimler işaretlenmeli; "
         "(c) dış kaynak kullanılıyorsa özetin kaynağa sadakati ayrıca denetlenmeli; (d) sorular öğrenciye verilmeden önce "
         "hoca onayından geçmelidir.")

    heading(doc, "IX. Tartışma")
    body(doc, cite, "Terim hatalarının çıktı üzerindeki orantısız etkisi, Shapira vd.'nin hata türlerinin görevleri farklı etkilediği bulgusuyla [@9] "
         "uyumludur ve Türkçe-İngilizce ders konuşmasına özgü bir kaynak gösterir: İngilizce terimler hem daha sık yanlış "
         "tanınmakta (H1) hem de yanlış tanındıklarında çıktıyı daha fazla değiştirmektedir (H4). Büyük Whisper modelinin kazancının "
         "terimlerde yoğunlaşması (H2) bu nedenle pratik bir önem taşır.")
    body(doc, cite, "İki referansın farklı büyüklükte sonuç vermesi yöntemsel açıdan önemlidir. Modelin kendi temiz çıktısına göre "
         "ölçüm, ASR hatasının etkisini olduğundan büyük gösterebilir, çünkü farklı ama aynı ölçüde geçerli ifadeleri de kayıp "
         "sayar. Kontrol edilmiş referansta ise benzerlik düzeyi baştan düşüktür (chrF++ yaklaşık 0,35), bu da küçük farkların "
         "görülmesini zorlaştırır. Gerçek etki muhtemelen iki ölçümün arasındadır.")
    body(doc, cite, "RAG'in başarısızlığı için en olası açıklama, getirilen ansiklopedik metnin düzgün ve tanım biçiminde "
         "yazılmış olması, ders konuşmasının ise dağınık ve hatalı olmasıdır. İstemde materyalin yalnızca terimleri anlamak "
         "için kullanılması istenmiş, 4B boyutundaki model bu sınıra her zaman uymamıştır. Bu sonuç, dersin kendi slaytlarıyla "
         "yapılacak bir Slayt-RAG'in de başarısız olacağı anlamına gelmez; oradaki metin dersle aynı içeriği taşır. QLoRA'nın "
         "etkisizliği eğitim hedefiyle açıklanabilir: öz-damıtma modele hatayı düzeltmeyi değil, aynı çıktıyı korumayı öğretir "
         "ve hedefler de Whisper hatası içerir.")

    heading(doc, "X. Sınırlılıklar")
    body(doc, cite, "Altın transkript 1 saattir, tek kişi tarafından hazırlanmıştır ve az sayıda "
         "düzeltilmemiş yazım hatası içerir (örneğin *Elaman*); bu, WER'i bir miktar yüksek gösterebilir. Test kümesi 3 video ve 2 konuşmacıdan "
         "oluşur; aynı videodaki parçalar tam bağımsız değildir. "
         "Kontrol edilmiş referansların taslağı yapay zekâ ile hazırlanmıştır; iki kişi kontrol etmiş, bağımsız ikinci bir "
         "referans yazılmadığı için uyum ölçülmemiştir. Parça başına tek referans vardır. "
         "Kaynak desteği ve konu dışı terim ölçütleri sonuçlar görüldükten sonra eklenmiştir, bu nedenle keşifseldir. Gerçek "
         "slaytlar bulunamamıştır. RAG materyali ilk çalıştırmada eksik indiği için RAG deneyleri, sonuçları incelenmeden, "
         "tam materyalle yeniden yapılmıştır. Kaynak desteği kelime örtüşmesine dayanır, doğruluğu ölçmez." +
         (" Silme, ekleme ve değiştirme koşulları tek seed ile çalıştırıldığından bu eğrilerde seed belirsizliği ölçülmemiştir."
          if veri.quick_mode() else ""))

    heading(doc, "XI. Sonuç ve Gelecek Çalışmalar")
    body(doc, cite, "Türkçe ders kayıtlarında ASR hatası üretilen özet ve soruları değiştirmekte, bu değişim terim hatalarında daha büyük olmaktadır. "
         "Kontrol edilmiş referansa göre genel kalite kaybı küçüktür, asıl kayıp terimlerdedir. "
         "Model yanlış kelimelerin çoğunu kopyalamamakta, ancak Whisper'ın kaybettiği terimleri de nadiren geri getirmektedir. "
         "Denenen iki telafi yöntemi iyileşme sağlamamış, genel materyalle RAG özetleri dersten uzaklaştırmıştır. Gelecekte "
         "hataların kaynağında azaltılması için Whisper'a terim istemi verilmesi, dersin kendi slaytlarıyla Slayt-RAG, "
         "baştan insan tarafından yazılmış çoklu referanslar ve çok yorumculu altın transkript planlanmaktadır. Kod ve veri: "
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
