# NLP_Final_Teknik_Calisma_Raporu.docx üretimi
# amaç: projeyi baştan sona öğretmek ve sözlü savunmaya hazırlamak. sayılar sonuç dosyalarından okunur

import datetime

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

import bulgular as B
import veri
from docx_araclari import (bullets, code, figure, fmt, formula, new_document, note_box, numbered, para, pending,
                           table)

QUESTIONS = ["Sistemde önceden ne vardı?", "Hangi eksiklik tespit edildi?", "Sisteme ne ekledik?",
             "Neden bu geliştirmeyi yaptık?", "Nasıl gerçekleştirdik?", "Hangi algoritmayı kullandık?",
             "Algoritmanın çalışma mantığı nedir?", "Neden bu algoritmayı tercih ettik?",
             "Hangi Python kütüphanelerini kullandık?", "Hangi dosyaları oluşturduk veya değiştirdik?",
             "Hangi parametreleri kullandık?", "Nasıl test ettik?", "Hangi sonuçları elde ettik?"]


def developments():
    llm = veri.llm_done()
    methods = veri.methods_done()
    sel = veri.selection()
    hist = veri.lora_history()
    pending_text = "GPU deneyi henüz çalıştırılmadı; `python kod/deneyleri_calistir.py` sonrası bu belge yeniden üretilince doldurulur."
    return [
        ("Parçalama ve örneklem büyüklüğünün yeniden belirlenmesi", [
            "Vizede özet ve sorular en fazla 7,5 dakikalık 8 parça üzerinde üretiliyordu (6'sı test).",
            "8 parçayla %80 güç ve α=0,05 için ancak d_z ≥ 1,16 büyüklüğünde etkiler saptanabilir; bu çok büyük bir etki eşiğidir. Ayrıca 9/32 soru çıktısı bozuktu.",
            "Altın transkriptin 45 sn'lik bölümlerini 3'erli birleştiren parçalama (≈2,25 dk, ort. 300 kelime): 24 parça, 18 test + 6 geliştirme.",
            "İstatistiksel güç olmadan hipotez testi anlamsızdır; parça sayısı 3 kat artınca saptanabilir etki d_z 0,70'e iner.",
            "`parcalar.py` altın bölümleri video sırasına göre gruplar; video sonunda kalan 1–2 bölüm son parçaya eklenir.",
            "Güç analizi: eşleştirilmiş t-testi için Cohen d_z ile en küçük saptanabilir etki (MDE).",
            "Güç = P(H0 reddedilir | etki d_z). n arttıkça standart hata 1/√n ile küçülür, MDE ≈ (z₁₋α/₂ + z₁₋β)/√n.",
            "Wilcoxon testi için kapalı formül yoktur; normal dağılımda Wilcoxon'un göreli verimi ≈0,95 olduğundan t-testi gücü iyi bir yaklaşımdır.",
            "statsmodels (TTestPower).",
            "Yeni: `kod/enjeksiyon/parcalar.py`, `docs/deney_tasarimi.md` (güç tablosu).",
            "Parça = 3 bölüm; α=0,05; güç=0,80; Holm ile 4 karşılaştırmada α=0,0125.",
            "`testler/test_ayrim.py`: her parçanın tek konuşmacıdan geldiği ve test/geliştirme ayrımının bozulmadığı denetlenir.",
            "n=18 için MDE d_z=0,70 (Holm ile 0,87); n=8 için 1,16. Tablo 2.1'e bakınız.",
        ]),
        ("Seed'li kontrollü hata enjeksiyonu", [
            "Vizede yalnızca gerçek Whisper çıktıları vardı; hata miktarı ve türü kontrol edilemiyordu.",
            "H3 (doz-yanıt) ve H4 (terim vs. terim dışı) için hata miktarı ve türünün bağımsız değişken olarak değiştirilmesi gerekir; gerçek ASR çıktısıyla bu yapılamaz.",
            "Altın transkripte silme, ekleme, değiştirme, karma, terim ve eşleşik terim dışı hata ekleyen seed'li bir enjektör.",
            "Shapira vd. (2025) ve Martucci vd. (2021) gibi çalışmalar kontrollü gürültünün etkiyi ayrıştırmak için en güvenilir yol olduğunu gösterir; nedensel çıkarım için bağımsız değişken deneyci tarafından ayarlanmalıdır.",
            "Her (seed, parça, tür, seviye) için ayrı `random.Random` nesnesi kurulur; işlemler önce planlanır, sonra sağdan sola uygulanır, böylece konumlar kaymaz.",
            "Seed'li örnekleme (rastgele konum seçimi) + kural tabanlı bozma (Türkçe okunuş, ses benzerliği, sözcük karışması).",
            "Hedef WER × kelime sayısı kadar işlem seçilir. Karma türde işlem tipleri large-v3'ün geliştirme bölümlerinde ölçülen S:D:I=138:48:65 oranıyla çekilir. Terim türünde seçilen terimlerin %75'i Türkçe okunuşla yazılır (char→çar), %25'i silinir; kontrol koşulunda aynı sayıda terim dışı kelime aynı oranlarla bozulur.",
            "Gerçek hataya benzeyen ama tamamen tekrarlanabilir bir gürültü verir; S:D:I oranı ve değiştirme sözlüğü yalnızca geliştirme konuşmacılarından alındığı için test verisi sızmaz.",
            "Standart kütüphane (random, re, csv, json); ölçümde jiwer yerine projenin kendi Levenshtein hizalaması (`hesapla.py`).",
            "Yeni: `kod/enjeksiyon/hata_enjeksiyonu.py`, `kosul_uret.py`, `parcalar.py`; çıktılar `veri/enjeksiyon/kosullar.jsonl` (2112 satır), `sonuclar/enjeksiyon/gerceklesen_hata.csv`.",
            "Seed'ler 13, 42, 2026; WER seviyeleri %5/10/15/20/30; terim seviyeleri %25/50/75/100; terim silme olasılığı 0,25.",
            "`testler/test_enjeksiyon.py` (20+ test): aynı seed aynı çıktı, farklı seed farklı çıktı, tek örnek metinde WER hedefe ±5 puan içinde, kontrol koşulunda tüm terimler korunur, değiştirme yeni bir terim üretmez.",
            "Silme, ekleme ve değiştirmede ortalama WER hedefe 0,1 puandan yakın; karma türde hedefin altında (%30 hedefte %28,1) (Tablo 4.3, Şekil 4.1). 24 parça × 88 koşul = 2112 metin üretildi.",
        ]),
        ("Terim sözlüğünde sızıntı denetimi", [
            "93 terimlik tek bir sözlük vardı; kaynağı belirtilmiyordu.",
            "Git geçmişi incelendiğinde 38 terimin altın transkript (test videoları dahil) hazırlanırken eklendiği görüldü. Bu terimler RAG ipucu olarak kullanılsaydı test bilgisi yönteme sızardı.",
            "`terimler.csv` dosyasına `kaynak` sütunu: `on_sozluk` (55) ve `altin_sonrasi` (38).",
            "Telafi yönteminin test verisinden bilgi alması sonuçları iyimser yapar (veri sızıntısı).",
            "Sözlüğün ff6d752 commit'indeki hâli ile güncel hâli karşılaştırıldı; RAG yalnızca `on_sozluk` terimlerini kullanır.",
            "Git geçmişi karşılaştırması (küme farkı).",
            "Erken sözlükte bulunan terim → ön bilgi; sonradan eklenen → altın transkriptten türemiş.",
            "En basit ve denetlenebilir yöntemdir; elle etiketleme gerektirmez.",
            "csv, subprocess (git show).",
            "Değişen: `veri/sozluk/terimler.csv`; kullanan: `kod/rag/getirici.py`.",
            "–",
            "Vize metrikleri (WER/CER/THO) bu değişiklikten sonra yeniden hesaplandı ve birebir aynı çıktı (yalnızca satır sonu farkı).",
            "Ölçüm değişmedi; telafi yöntemi sızıntıdan arındırıldı.",
        ]),
        ("İstem iyileştirmesi ve soru geçerliliği", [
            "Tek bir istemle özet ve 3 soru üretiliyordu.",
            "32 soru çıktısının 9'u soru değildi (model transkripti kopyaladı); large-v3'te parça başına ortalama 1,75 soru üretildi.",
            "Görevler ayrıldı; soru istemi \"tam 3 soru, numaralı, metinden kopyalama yok\" kuralları ve olumsuz örnekle sıkılaştırıldı. Biçim denetleyen bir geçerlilik ölçütü eklendi.",
            "Bozuk çıktılar ROUGE'u anlamsız kılar; biçim başarısı ders notu için ayrı bir kalite boyutudur.",
            "`istemler.py` şablonları; `olcutler.py` içinde `question_validity`.",
            "Kural tabanlı doğrulama.",
            "Geçerli = tam 3 soru, her biri 4–35 kelime ve girdiden ≥8 kelimelik ardışık kopya yoktur.",
            "Şeffaf ve tekrarlanabilir; LLM-yargıç gerektirmez.",
            "re.",
            "Yeni: `kod/uretim/istemler.py`, `kod/uretim/llm.py`, `kod/deney/olcutler.py`.",
            "Açgözlü çözme (do_sample=False), en çok 400 yeni token, `enable_thinking=False`.",
            "Birim testleri ve vize çıktılarıyla elle karşılaştırma.",
            ("Soru geçerliliği sonuçları Bölüm 4.5'te." if llm else pending_text),
        ]),
        ("Yeni değerlendirme ölçütleri: chrF++, BERTScore, HAO", [
            "ROUGE-1/2, terim koruma ve soru benzerliği vardı.",
            "Eklemeli Türkçede kelime düzeyi ROUGE ek farklarını tam hata sayar; anlamsal eşdeğerliği ölçmez; ASR hatasının çıktıya aynen taşınıp taşınmadığını gösteren bir ölçüt yoktu.",
            "ROUGE-L, chrF++, BERTScore (çok dilli) ve Hata Aktarım Oranı (HAO).",
            "Her ölçüt farklı bir soruyu yanıtlar: yüzey örtüşmesi (ROUGE), karakter düzeyi örtüşme (chrF++), anlam (BERTScore), hatanın sindirilmesi (HAO).",
            "HAO: girdiye enjekte edilen yanlış kelimelerin (temiz metinde olmayan) kaçının çıktıda aynen göründüğü sayılır.",
            "ROUGE-L: en uzun ortak alt dizi; chrF++: karakter 6-gram + kelime 2-gram F-skoru (β=2); BERTScore: bağlamsal gömmelerin açgözlü kosinüs eşleşmesi.",
            "HAO = |{yanlış kelime w : w çıktıda}| / |{yanlış kelime}|. Düşük HAO, modelin hatayı çıktıya taşımadığını gösterir.",
            "chrF++ Türkçe gibi zengin biçimbilimli dillerde insan yargısıyla daha yüksek korelasyon gösterir (Popović 2015, 2017); HAO özgün katkıdır.",
            "sacrebleu, bert-score, kendi Türkçe ROUGE uygulamamız.",
            "Yeni: `kod/deney/olcutler.py`, `kod/deney/degerlendir.py`.",
            "chrF++: char_order=6, word_order=2; BERTScore: lang=tr (bert-base-multilingual-cased).",
            "Ekstraktif taban çizgisinde temiz girdi için tüm ölçütlerin 1,0 verdiği denetlendi.",
            "Ekstraktif sonuçlar Bölüm 4'te; LLM sonuçları " + ("Bölüm 4'te." if llm else "bekliyor."),
        ]),
        ("Materyal-RAG (Slayt-RAG yerine)", [
            "Telafi yöntemi yoktu.",
            "Dört altın videonun hocalarına ait slayt veya ders notu bulunamadı (web ve GitHub araması). Gerçek slayt olmadan Slayt-RAG raporlanamaz.",
            "Açık lisanslı (CC BY-SA 4.0) Vikipedi/Vikikitap metinlerinden oluşan bir materyal deposu, yoğun (e5) ve seyrek (BM25) getirici, ve `on_sozluk` terim ipuçları.",
            "Gürültülü transkriptteki yanlış terimler, doğru yazımlı dış metinle bağlamlandığında modelin terimi düzeltmesi beklenir (Lewis vd., 2020).",
            "Sayfalar video başlıklarındaki konulara göre seçildi ve MediaWiki API ile indirildi; 120 kelimelik, 30 kelime örtüşmeli pasajlara bölündü. Sorgu = gürültülü parça metni; en benzer k pasaj istemin başına eklenir.",
            "Yoğun getirme (multilingual-e5-base, kosinüs) ve BM25 (ablation).",
            "e5: metin → 768 boyutlu normalize vektör; benzerlik = iç çarpım. BM25: terim sıklığını belge uzunluğuyla normalize eden olasılıksal puan.",
            "e5 çok dilli ve Türkçede iyi sonuç verir; BM25 güçlü ve klasik bir karşılaştırma noktasıdır.",
            "sentence-transformers, requests, numpy.",
            "Yeni: `kod/rag/materyal_indir.py`, `kod/rag/getirici.py`; veri: `veri/materyal/`.",
            ("k=" + str(sel.get("secilen_k")) + " (geliştirme parçalarında seçildi)" if sel else "k ∈ {1,3,5} yalnızca 6 geliştirme parçasında seçilir") + "; BM25 k1=1,5, b=0,75.",
            "Getirici birim testi ve elle inceleme; seçim test verisi görmeden yapılır.",
            ("Sonuçlar Bölüm 4.6'da." if methods else pending_text),
        ]),
        ("QLoRA ile gürültüye dayanıklı ince ayar", [
            "Model ince ayarsız kullanılıyordu.",
            "Gürültülü girdide modelin hatayı çıktıya taşıması ve biçim bozulması.",
            "Qwen3-4B üzerinde 4-bit QLoRA adaptörü; hedef = aynı modelin ham large-v3 girdisinden ürettiği çıktı (öz-damıtma), girdi = ham, karma %10 ve terim %50 görünümleri.",
            "Eğitim verisinde altın transkript olmadığından gürültüsüz hedef üretilemez; öz-damıtma modeli \"ek gürültü altında aynı çıktıyı ver\" yönünde eğitir (tutarlılık eğitimi).",
            "`veri_hazirla.py` konuşmacı ayrımını kurar, `hedef_uret.py` hedefleri üretir, `egit.py` Hugging Face Trainer ile eğitir; en iyi checkpoint NEÜ doğrulama kaybıyla seçilir.",
            "LoRA (düşük ranklı uyarlama) + NF4 4-bit nicemleme (QLoRA).",
            "W' = W + (α/r)·B·A; W donuk kalır, yalnızca A (r×d) ve B (d×r) öğrenilir. Taban model 4-bit NF4'te saklanır, hesaplama fp16'da yapılır.",
            "8 GB VRAM'de 4B parametreli modeli eğitmenin tek pratik yolu; LoRA küçük veriyle aşırı öğrenmeye daha az açıktır.",
            "transformers, peft, bitsandbytes, accelerate.",
            "Yeni: `kod/lora/veri_hazirla.py`, `hedef_uret.py`, `egit.py`; veri: `veri/lora/`.",
            "r=16, α=32, dropout=0,05, tüm projeksiyon katmanları; lr=2e-4 (kosinüs, %5 ısınma), batch 1 × birikim 16, en çok 3 epoch, max 1536 token, paged_adamw_8bit, erken durdurma sabrı 3.",
            "`test_ayrim.py`: test konuşmacıları ve altın geliştirme videosu eğitimde yok.",
            (f"Eğitim tamamlandı; en iyi checkpoint: {hist.get('en_iyi')}." if hist else pending_text),
        ]),
        ("İstatistiksel analiz modülü", [
            "Yalnızca bölüm düzeyinde bootstrap GA vardı.",
            "Yöntem karşılaştırması, çoklu karşılaştırma düzeltmesi, doz-yanıt analizi ve etki büyüklüğü yoktu.",
            "Bootstrap %95 GA, Wilcoxon işaretli sıralar, sıra-iki serili r, Holm düzeltmesi, Spearman ρ ve karma etkili model.",
            "Küçük n ve normal olmayan farklar için parametrik olmayan testler daha güvenilirdir (Dror vd., 2018).",
            "Analiz birimi parçadır; 3 seed önce parça içinde ortalanır (sahte tekrar önlenir).",
            "Yüzdelik bootstrap, Wilcoxon, Holm-Bonferroni, MixedLM.",
            "Bkz. Bölüm 3.13–3.14.",
            "Varsayımları az, NLP'de yaygın ve savunması kolay.",
            "scipy, statsmodels, numpy.",
            "Yeni: `kod/deney/istatistik.py`.",
            "2000 bootstrap tekrarı, seed 42, α=0,05.",
            "Ekstraktif sonuçlarla uçtan uca çalıştırıldı.",
            "Ekstraktif H3/H4 sonuçları Bölüm 4'te.",
        ]),
        ("Profesyonel grafikler", [
            "Vize raporunda grafik yoktu.",
            "Hata yayılımı eğrileri değerlendirme ölçütünde açıkça isteniyor.",
            "Yayılım eğrisi (GA bantlı), H4 farkı, enjeksiyon kalibrasyonu, RTF ve yöntem karşılaştırma grafikleri.",
            "Okuyucunun eğilimi tek bakışta görmesi için.",
            "Renk körlüğüne uygun doğrulanmış palet, doğrudan etiketleme (lejant yerine), 300 dpi.",
            "–", "–", "–",
            "matplotlib.",
            "Yeni: `kod/deney/grafikler.py`, `kod/rapor/sema.py`.",
            "300 dpi PNG.",
            "Görsel olarak incelendi; çakışan etiketler düzeltildi.",
            "Şekiller Bölüm 4'te.",
        ]),
        ("İnsan referans özetleri hazırlama süreci", [
            "Referans olarak temiz transkriptten üretilen model çıktısı (gümüş referans) kullanılıyordu.",
            "Gümüş referans mutlak kaliteyi değil yalnızca değişimi ölçer.",
            "24 parça için referans tablosu (`referanslar.tsv`), yazım kılavuzu ve durum alanı (bekliyor / dogrulandi).",
            "İnsan referansı olmadan \"özet iyi mi?\" sorusu yanıtlanamaz.",
            "Betik model taslağını tabloya koyar; insan kılavuza göre düzeltir ve `durum=dogrulandi` yapar. Değerlendirme yalnızca doğrulanmış satırları kullanır.",
            "–", "–", "–",
            "csv.",
            "Yeni: `kod/veri/referans_hazirla.py`, `veri/referans_ozet/kilavuz.md`, `referanslar.tsv`.",
            "–",
            "Hiçbir satırın otomatik olarak doğrulanmadığı denetlendi.",
            "Şu an 24 satırın tamamı `bekliyor` durumundadır; insan doğrulaması proje sahibi tarafından yapılmalıdır.",
        ]),
        ("Konuşmacıdan bağımsız ayrım", [
            "Kanal düzeyinde geliştirme/test ayrımı vardı.",
            "LoRA için eğitim/doğrulama ayrımı ve otomatik denetim yoktu.",
            "Eğitim = Murat Özalp (altın video hariç), doğrulama = NEÜ, test = Recai Oktaş + Berk Bayar; otomatik test.",
            "Aynı konuşmacının hem eğitimde hem testte olması başarıyı şişirir.",
            "`veri_hazirla.py` ayrımı `ayrim.csv` dosyasına yazar; `test_ayrim.py` kesişimin boş olduğunu doğrular.",
            "–", "–", "–",
            "pytest.",
            "Yeni: `veri/lora/ayrim.csv`, `testler/test_ayrim.py`.",
            "Eğitim 163 parça / 489 örnek / 42.794 kelime; doğrulama 40 / 120 / 9.755.",
            "pytest (26/26 test geçti).",
            "Hiçbir konuşmacı iki kümede yok.",
        ]),
        ("Veri kartı ve lisans kontrolü", [
            "Lisans bilgisi `videolar.csv` dosyasında vardı.",
            "Veri kartı, türetilmiş verilerin lisansı ve kişisel veri değerlendirmesi yoktu.",
            "Gebru vd. (2021) şablonunda veri kartı.",
            "Değerlendirme ölçütü (veri katkısı, 15 puan).",
            "Bileşen, ayrım, lisans, sınırlılık ve kişisel veri başlıkları yazıldı.",
            "–", "–", "–", "–",
            "Yeni: `veri/VERI_KARTI.md`.",
            "–", "Elle gözden geçirildi.",
            "Videolar CC BY (kanal beyanı); Vikipedi CC BY-SA 4.0; ses dosyaları paylaşılmaz; kod için LICENSE önerilir.",
        ]),
        ("RTF ölçümü", [
            "Vizede yaklaşık hız katları verilmişti.",
            "Değerlendirme ölçütü RTF'nin raporlanmasını istiyor.",
            "ASR günlüklerinden video bazında RTF; demo için uçtan uca işlem hattı RTF'si.",
            "Sistemin sınıfta pratik kullanılabilirliği hızına bağlıdır.",
            "RTF = işlem süresi / ses süresi; 24 video toplanır.",
            "–", "–", "–", "json, csv.",
            "Yeni: `kod/asr/rtf.py`; çıktı `sonuclar/rtf/asr_rtf.csv`.",
            "RTX 4060, fp16, beam 5.", "Günlük süreleri elle doğrulandı.",
            "small 0,051 (19,6×), medium 0,072 (13,9×), large-v3 0,096 (10,4×).",
        ]),
        ("Uçtan uca demo", [
            "Adımlar ayrı betiklerdi.",
            "Tek komutla video → ders notu çalışan bir demo yoktu.",
            "`demo.py`: YouTube indirme, ffmpeg kesme, Whisper, (isteğe bağlı) RAG, Qwen3 özet + sorular, Markdown ders notu ve RTF.",
            "Tekrarlanabilirlik ve sunum için.",
            "Her aşamanın süresi ölçülür ve `islem_hatti_rtf.csv` dosyasına yazılır.",
            "–", "–", "–", "yt-dlp, faster-whisper, transformers.",
            "Yeni: `kod/demo/demo.py`.",
            "Varsayılan: large-v3, 5:00–7:15 arası.", "Bilgisayarda çalıştırılacak.",
            ("Demo çıktısı `sonuclar/demo/` klasöründe." if veri.demo_note() else pending_text),
        ]),
        ("Orkestratör, Colab defteri ve LLM'siz taban çizgisi", [
            "Deneyler elle tek tek çalıştırılıyordu.",
            "Uzun deneylerde kaldığı yerden devam edememe; GPU olmadan işlem hattının sınanamaması.",
            "`deneyleri_calistir.py` (adım adım, devam edebilir), Colab defteri, ekstraktif taban çizgisi.",
            "Tekrarlanabilirlik ve kesintiye dayanıklılık.",
            "Her çıktı JSONL'ye satır satır yazılır; yeniden başlatınca var olan satırlar atlanır.",
            "Ekstraktif özet: metni 18 kelimelik pencerelere böler, eşit aralıklı 5 pencere seçer (Lead-k benzeri).",
            "–", "LLM'den bağımsız bir alt sınır ve GPU'suz sınama sağlar.",
            "–",
            "Yeni: `kod/deneyleri_calistir.py`, `notebooks/final_deneyler_colab.ipynb`.",
            "–", "Ekstraktif yöntemle tüm işlem hattı (enjeksiyon → ölçüm → istatistik → grafik) çalıştırıldı.",
            "Ekstraktif sonuçlar gerçek ve Bölüm 4'te raporlanmıştır.",
        ]),
    ]


def section1(doc):
    doc.add_heading("Bölüm 1: Final Öncesinde Mevcut Sistem", 1)
    doc.add_heading("1.1 Projenin amacı ve problem tanımı", 2)
    para(doc, "Ders kayıtlarından otomatik ders notu üretimi iki aşamalıdır: ses önce otomatik konuşma tanıma (ASR) ile "
              "yazıya çevrilir, sonra bu metinden büyük dil modeliyle (LLM) özet ve sınav soruları üretilir. Birinci "
              "aşamanın hataları ikinci aşamanın girdisi olur. Buna **hata yayılımı** denir. Türkçe teknik derslerde "
              "konuşmacılar sık sık İngilizce terim kullanır (code-switching); Whisper bu terimleri Türkçe okunuşuyla "
              "yazabilir (char → çar). Bir terim hatası toplam WER içinde küçük görünür ama dersin anlamını bozabilir.",
         align="justify")
    para(doc, "**Araştırma sorusu:** Whisper hataları, özellikle terim hataları, üretilen özet ve soruların kalitesini ne "
              "ölçüde bozar ve bu bozulma hangi yöntemlerle telafi edilebilir?", align="justify")
    doc.add_heading("1.2 Vizede yapılan çalışmalar", 2)
    bullets(doc, [
        "4 kanaldan CC BY lisanslı 24 Türkçe ders videosu (12,45 saat) seçildi; lisans bilgileri `veri/lisans/videolar.csv`.",
        "Whisper small, medium ve large-v3 ile tüm videolar yazıya çevrildi (faster-whisper, RTX 4060).",
        "1 saatlik altın transkript sesi dinlenerek elle hazırlandı (80 bölüm × 45 sn, 7214 kelime, 748 terim).",
        "93 terimlik Türkçe/İngilizce terim sözlüğü hazırlandı.",
        "WER, CER ve özgün Terim Hata Oranı (THO) hesaplayan kod yazıldı.",
        "Qwen3-4B (4-bit) ile özet ve soru baseline'ı kuruldu; H1 ve H2 için ön bulgu verildi.",
    ])
    doc.add_heading("1.3 Mevcut sistem mimarisi", 2)
    para(doc, "Vize sistemi doğrusal bir işlem hattıdır: video → ses (yt-dlp, ffmpeg) → Whisper → normalizasyon → "
              "metrik hesabı (altın transkriptle hizalama) → Qwen3 ile özet/soru → ROUGE ile gümüş referansa karşı ölçüm. "
              "Final sistemi bu hattı korur ve üzerine enjeksiyon, telafi ve istatistik katmanlarını ekler (Şekil 1.1).")
    figure(doc, veri.fig("mimari.png"), "Şekil 1.1. Final sistem mimarisi (turuncu: final eklemeleri).", 16)
    doc.add_heading("1.4 Kullanılan modeller ve algoritmalar", 2)
    table(doc, ["Bileşen", "Model / algoritma", "Ayar"], [
        ["ASR", "Whisper small / medium / large-v3 (faster-whisper 1.2.1, CTranslate2)", "fp16, beam 5, VAD, kelime zamanları, dil=tr"],
        ["Özet ve soru", "Qwen3-4B, bitsandbytes 4-bit NF4", "açgözlü çözme, düşünme kapalı"],
        ["Hizalama", "Levenshtein düzenleme uzaklığı (dinamik programlama)", "kelime ve karakter düzeyi"],
        ["Terim eşleme", "Kök eşleme + varyant sözlüğü", "Türkçe ekler kesilir"],
        ["GA", "Yüzdelik bootstrap", "bölüm düzeyinde"],
    ], caption="Tablo 1.1. Vize sisteminin bileşenleri")
    doc.add_heading("1.5 Veri setleri", 2)
    table(doc, ["Kanal", "Video", "Süre (sa)", "Lisans", "Ayrım"], [
        ["Murat Özalp", "17", "6,53", "CC BY", "geliştirme"], ["NEÜ Bilişim Topluluğu", "3", "1,52", "CC BY", "geliştirme"],
        ["Recai Oktaş", "2", "3,53", "CC BY", "test"], ["Berk Bayar", "2", "0,87", "CC BY", "test"],
    ], caption="Tablo 1.2. Veri kümesi")
    doc.add_heading("1.6 Kullanılan metrikler", 2)
    para(doc, "WER, CER, THO (yanlış tanınan terim / referanstaki terim), ROUGE-1/2, terim koruma oranı ve soru benzerliği. "
              "Ayrıntılı tanımlar Bölüm 3'tedir.")
    doc.add_heading("1.7 Mevcut deney sonuçları", 2)
    t = B.asr_table()
    if t:
        table(doc, *t, caption="Tablo 1.3. Altın transkript (1 saat) üzerinde ASR sonuçları ve RTF")
    text = B.h1_h2_text()
    if text:
        para(doc, text, align="justify")
    para(doc, "Vize özet/soru baseline'ı (8 parça, gümüş referans): ROUGE-1 small 0,502, medium 0,508, large-v3 0,549; "
              "terim koruma 0,768 / 0,739 / 0,838; soru benzerliği 0,268 / 0,286 / 0,170.")
    doc.add_heading("1.8 Final öncesindeki eksiklikler", 2)
    table(doc, ["Final ölçütü", "Vizedeki durum", "Eksik"], [
        ["Hata enjeksiyonu", "Yok", "Seed'li, türlere ayrılmış, seviyeli enjeksiyon"],
        ["Telafi (Slayt-RAG, LoRA)", "Yok", "RAG, QLoRA, birleşimi, ablation"],
        ["Deneysel titizlik", "8 parça, test yok", "Güç, 3 seed, anlamlılık testleri, Holm"],
        ["Veri katkısı", "Altın transkript, sözlük", "Referans özetler, veri kartı, sızıntı denetimi"],
        ["Hata analizi", "Tablo I örnekleri", "Örnekli, türlere göre analiz ve öneriler"],
        ["Tekrarlanabilirlik", "Ayrı betikler", "Orkestratör, demo, RTF, testler"],
        ["Makale", "27 kaynak, grafik yok", "≥25 doğrulanmış kaynak, yayılım eğrileri"],
    ], caption="Tablo 1.4. Vize ve final ölçütleri karşılaştırması")


def section2(doc):
    doc.add_heading("Bölüm 2: Final Kapsamında Yapılan Geliştirmeler", 1)
    para(doc, "Her geliştirme aynı 13 soruyla açıklanmıştır. \"–\" işareti sorunun o geliştirme için geçerli olmadığını gösterir.")
    for i, (title, answers) in enumerate(developments(), 1):
        doc.add_heading(f"2.{i} {title}", 2)
        table(doc, ["Soru", "Cevap"], list(zip(QUESTIONS, answers)), size=9, widths=[4.5, 12])
        if i == 1:
            table(doc, ["Parça sayısı (n)", "MDE d_z (α=0,05)", "MDE d_z (Holm, 4 karş.)"], [
                ["6 (vize test)", "1,43", "2,01"], ["8 (vize tümü)", "1,16", "1,53"],
                ["**18 (final test)**", "**0,70**", "**0,87**"], ["24 (final tümü)", "0,60", "0,73"],
            ], caption="Tablo 2.1. Güç analizi (%80 güç)")
        if i == 2:
            code(doc, '''generator = random.Random(f"{seed}|{key}|{error_type}|{level}")
tokens = text.split()
count = round(level * len(tokens))                    # hedef WER kadar işlem
if error_type == "karma":
    kinds = generator.choices(["S", "D", "I"], weights=(138, 48, 65), k=count)
positions = generator.sample(plain_positions, count)  # terim dışı konumlar
# işlemler sağdan sola uygulanır, böylece önceki konumlar kaymaz''')
        if i == 6:
            note_box(doc, "Dürüstlük notu:", "Bu yöntem gerçek ders slaytlarıyla yapılmadığı için **Slayt-RAG olarak "
                     "raporlanmamaktadır**. Gerçek slaytlar bulunursa `veri/materyal/` klasörüne eklenip aynı kodla "
                     "Slayt-RAG deneyi yapılabilir.", color="FDECEA")


def section3(doc):
    doc.add_heading("Bölüm 3: Algoritmalar ve Teknik Kavramlar", 1)
    items = [
        ("3.1 Whisper ve ASR", [
            "ASR, ses sinyalini metne çevirir. Whisper bir kodlayıcı-çözücü Transformer'dır: ses 16 kHz'e örneklenir, 25 ms "
            "pencerelerle 80 kanallı log-Mel spektrogramına çevrilir; kodlayıcı bu spektrogramı temsillere dönüştürür, "
            "çözücü metni token token üretir. 680.000 saatlik zayıf denetimli veriyle eğitilmiştir.",
            "**Işın araması (beam=5):** her adımda en olası 5 kısmi dizi tutulur; açgözlüden daha iyi sonuç verir.",
            "**Projede:** üç model boyutu (244M, 769M, 1,55B parametre) aynı ayarlarla çalıştırıldı; H2 model boyutunun "
            "etkisini test eder. VAD (ses etkinliği algılama) sessiz kısımları atar ve uydurma (hallucination) riskini azaltır.",
        ], None, None),
        ("3.2 Code-switching", [
            "Aynı konuşma içinde iki dil arasında geçiş. Örnek: \"Bu array'in ilk elemanını pointer ile gösteriyoruz.\"",
            "ASR için sorun: model dil=tr ile çalışırken İngilizce kelimeyi Türkçe ses kurallarıyla yazar: char → çar, "
            "discard → diskart, printf → pirin.",
            "**Projede:** THO terimleri dile göre ayırır (THO-EN, THO-TR). Enjeksiyonda terim bozma bu gerçek örüntüyü taklit eder.",
        ], None, None),
        ("3.3 WER, CER ve THO", [
            "Hipotez ile referans arasındaki en az düzenleme (Levenshtein) dinamik programlamayla bulunur:",
        ], "D[i][j] = min(D[i−1][j] + 1,  D[i][j−1] + 1,  D[i−1][j−1] + [r_i ≠ h_j])\nWER = (S + D + I) / N        CER: aynı hesap karakter düzeyinde\nTHO = yanlış tanınan terim / referanstaki terim",
         "Örnek: referans \"bu char tipi bir değişken\" (5 kelime), hipotez \"bu çar tipi değişken\": 1 değiştirme + 1 silme → "
         "WER = 2/5 = %40. Referansta 1 terim (char) var ve yanlış → THO = 1/1 = %100. WER 1'i geçebilir (çok ekleme varsa)."),
        ("3.4 Hata enjeksiyonu", [
            "Temiz metne bilinen miktarda ve türde hata eklemek. Böylece hata bağımsız değişken olur ve nedensel etki ölçülebilir.",
            "Türler: silme (D), ekleme (I: tekrar veya dolgu kelimesi), değiştirme (S: ek hatası, ses benzerliği, sözcük "
            "karışması), karma (gerçek S:D:I oranı), terim (yalnızca terimler) ve terim dışı (eşleşik kontrol).",
            "Örnek (değiştirme, %20): \"dizinin ilk elemanı sıfırıncı indekstedir\" → \"dizinin ilk elemanı sıfırıncı indekste\" "
            "(ek hatası) gibi.",
        ], None, None),
        ("3.5 Random seed", [
            "Sözde rastgele sayı üreteci, başlangıç değerine (seed) göre her zaman aynı diziyi üretir. Aynı seed aynı "
            "hata konumlarını verir; bu yüzden deney birebir tekrarlanabilir.",
            "**Neden 3 seed?** Tek bir enjeksiyon şanslı veya şanssız konumlara denk gelebilir. 3 seed bu rastlantısallığın "
            "etkisini gösterir (seed SD). Seed'ler bağımsız örnek sayılmaz; önce parça içinde ortalanır.",
            "**Neden anahtar dizesi?** `Random(f\"{seed}|{parça}|{tür}|{seviye}\")` her koşula bağımsız bir akış verir; "
            "yeni bir koşul eklemek diğerlerinin konumlarını değiştirmez.",
        ], None, None),
        ("3.6 Hata yayılımı", [
            "ASR hatasının sonraki aşamaya etkisi. Yayılım eğrisi: x ekseni WER, y ekseni çıktı kalitesi. Eğim ne kadar "
            "dikse sistem hataya o kadar duyarlıdır.",
            "**HAO** yayılımın doğrudan ölçüsüdür: girdideki yanlış kelimenin çıktıda aynen görünme oranı.",
        ], "HAO = |{w ∈ yanlış kelimeler : w ∈ çıktı}| / |yanlış kelimeler|", None),
        ("3.7 Embedding ve benzerlik araması", [
            "Embedding, metni anlamı koruyan sabit uzunlukta bir vektöre çevirir. Benzer anlamlı metinler yakın vektörler verir.",
            "multilingual-e5-base 768 boyutlu vektör üretir; e5 sorgu için \"query:\", belge için \"passage:\" öneki ister.",
        ], "cos(q, p) = (q · p) / (‖q‖ ‖p‖)      (normalize vektörlerde yalnızca iç çarpım)",
         "BM25 (seyrek alternatif): skor(q,d) = Σ IDF(w) · tf·(k1+1) / (tf + k1·(1 − b + b·|d|/avgdl)),  k1=1,5, b=0,75."),
        ("3.8 RAG ve Slayt-RAG", [
            "RAG: üretimden önce dış bilgi kaynağından ilgili pasajları getirip isteme eklemek. Modelin bilmediği veya "
            "girdide bozulmuş bilgiyi tamamlamasını sağlar.",
            "Slayt-RAG: dış kaynak dersin kendi slaytlarıdır; terimlerin doğru yazımını içerdiği için ASR hatasını düzeltmede çok uygundur.",
            "**Projede:** gerçek slayt bulunamadığından aynı konulardaki açık lisanslı Vikipedi/Vikikitap metinleri kullanıldı "
            "(Materyal-RAG) ve isteme ayrıca ön sözlükten (`on_sozluk`) parçada geçen terimler ipucu olarak eklendi.",
        ], None, None),
        ("3.9 LoRA ve QLoRA", [
            "Tam ince ayar tüm ağırlıkları günceller (4B parametre → onlarca GB). LoRA ağırlık güncellemesinin düşük ranklı "
            "olduğunu varsayar ve yalnızca küçük iki matrisi öğrenir:",
        ], "W' = W₀ + ΔW = W₀ + (α / r) · B · A,     A ∈ ℝ^{r×k}, B ∈ ℝ^{d×r}, r ≪ min(d, k)",
         "r=16 ile 4096×4096'lık bir katmanda 16,8M yerine 131k parametre öğrenilir (%0,8). QLoRA, donuk W₀'ı 4-bit NF4 "
         "biçiminde saklar; geri yayılım bu nicemlenmiş ağırlıklardan geçerek yalnızca A ve B'yi günceller. Böylece 4B model "
         "8 GB VRAM'e sığar."),
        ("3.10 Quantization (nicemleme)", [
            "Ağırlıkları daha az bitle göstermek. NF4 (NormalFloat-4), normal dağılımlı ağırlıklar için bilgi açısından "
            "en uygun 16 seviyeli bir kodlamadır. Bellek fp16'ya göre ~4 kat azalır; doğruluk kaybı küçüktür.",
            "Projede hem çıkarımda hem QLoRA eğitiminde 4-bit NF4 + çift nicemleme + fp16 hesaplama kullanıldı.",
        ], None, None),
        ("3.11 ROUGE ve diğer değerlendirme ölçütleri", [
            "**ROUGE-N:** n-gram örtüşmesinin F-skoru. **ROUGE-L:** en uzun ortak alt dizi (LCS) tabanlı F-skoru; sırayı dikkate alır.",
        ], "ROUGE-L: P = LCS/|ç|, R = LCS/|r|, F = 2PR/(P+R)\nchrF++ = (1+β²)·chrP·chrR / (β²·chrP + chrR),  β = 2\nBERTScore R = (1/|r|) Σ_{x∈r} max_{y∈ç} cos(x, y)",
         "Terim koruma: referans özetteki terimlerden çıktıda korunanların oranı. Soru geçerliliği: tam 3 geçerli soru. "
         "Soru benzerliği: her üretilen soru için en benzer referans sorunun ROUGE-L değerinin ortalaması."),
        ("3.12 Ablation study", [
            "Bir sistemin bileşenlerini tek tek çıkararak her birinin katkısını ölçmek.",
            "Projede: (1) getirici: e5 yerine BM25, (2) bağlam: yalnızca materyal, (3) yalnızca terim ipucu, (4) k değeri "
            "(seçilmeyen k'lar). Ablation sonuçları test parçalarında raporlanır ama hiçbir ayar seçimi için kullanılmaz.",
        ], None, None),
        ("3.13 İstatistiksel anlamlılık testleri", [
            "**Wilcoxon işaretli sıralar testi:** eşleştirilmiş farkların medyanının sıfır olup olmadığını test eder. "
            "Farklar mutlak değerine göre sıralanır; pozitif ve negatif sıraların toplamı karşılaştırılır. Normallik varsaymaz.",
            "**Etki büyüklüğü (sıra-iki serili r):** r = (W⁺ − W⁻) / (W⁺ + W⁻), −1 ile 1 arası.",
            "**Holm düzeltmesi:** m test için p değerleri sıralanır; i. en küçük p, α/(m−i+1) ile karşılaştırılır. Bonferroni'den güçlüdür, aile hata oranını korur.",
            "**Spearman ρ:** sıra korelasyonu; doğrusal olmayan ama monoton ilişkileri yakalar.",
            "**Karma etkili model:** `ölçüt ~ WER + (1 | parça)`; her parçanın kendi temel düzeyi (rastgele kesişim) modellenir, eğim tüm parçalar için ortaktır.",
        ], None, None),
        ("3.14 Güven aralığı", [
            "%95 GA, aynı deney tekrarlansa gerçek değeri %95 olasılıkla kapsayacak aralıktır.",
            "**Yüzdelik bootstrap:** n parçadan yerine koyarak n parça 2000 kez çekilir, her seferinde ortalama hesaplanır; "
            "bu 2000 değerin %2,5 ve %97,5 yüzdelikleri GA'yı verir. Dağılım varsayımı gerektirmez.",
        ], None, None),
        ("3.15 RTF", [
            "Gerçek zaman faktörü: işlem süresinin ses süresine oranı. RTF < 1 ise sistem gerçek zamandan hızlıdır.",
        ], "RTF = işlem süresi / ses süresi;   hız katı = 1 / RTF",
         "Örnek: 1 saatlik ders large-v3 ile 0,096 × 60 ≈ 5,8 dakikada yazıya çevrilir."),
    ]
    for title, paragraphs, form, after in items:
        doc.add_heading(title, 2)
        for p in paragraphs:
            para(doc, p, align="justify")
        if form:
            for line in form.split("\n"):
                formula(doc, line)
        if after:
            para(doc, after, align="justify")
    code(doc, '''# bootstrap güven aralığı (kod/deney/istatistik.py)
def bootstrap_ci(values, statistic=lambda v: sum(v) / len(v), seed=42):
    generator = random.Random(seed)
    samples = sorted(statistic([generator.choice(values) for _ in values]) for _ in range(2000))
    return samples[int(0.025 * 2000)], samples[int(0.975 * 2000) - 1]''')


def section4(doc):
    doc.add_heading("Bölüm 4: Deneyler ve Sonuçlar", 1)
    doc.add_heading("4.1 Deney tasarımı", 2)
    figure(doc, veri.fig("deney_akisi.png"), "Şekil 4.0. Deney akışı.", 16)
    table(doc, ["Hipotez", "Bağımsız değişken", "Bağımlı değişken", "Test"], [
        ["H1", "Terim dili (EN/TR)", "THO", "Bootstrap GA"],
        ["H2", "Whisper boyutu", "WER/THO göreli iyileşme", "Bootstrap GA"],
        ["H3", "Enjekte WER (%0–30)", "ROUGE-L, chrF++, BERTScore, terim koruma, HAO", "Spearman, karma model"],
        ["H4", "Terim vs. eşleşik terim dışı hata", "Kalite kaybı farkı", "Wilcoxon + Holm"],
        ["H5", "Telafi yöntemi", "Baseline'a göre fark", "Wilcoxon + Holm, bootstrap GA"],
    ], caption="Tablo 4.1. Hipotezler ve testler")
    if veri.quick_mode():
        note_box(doc, "Hızlı final düzeni:", veri.QUICK_NOTE, color="FDECEA")
    doc.add_heading("4.2 Eğitim, geliştirme ve test ayrımı", 2)
    table(doc, ["Küme", "Konuşmacı", "Kullanım"], [
        ["LoRA eğitim", "Murat Özalp (altın video hariç)", "163 parça × 3 görünüm"],
        ["LoRA doğrulama", "NEÜ", "Erken durdurma, checkpoint seçimi"],
        ["Geliştirme (altın)", "Murat Özalp, video lXHvHFOFric", "6 parça: RAG k seçimi"],
        ["Test (altın)", "Recai Oktaş, Berk Bayar", "18 parça: yalnızca son değerlendirme"],
    ], caption="Tablo 4.2. Konuşmacıdan bağımsız ayrım")
    doc.add_heading("4.3 Hata seviyeleri ve enjeksiyon kalibrasyonu", 2)
    t = B.calibration_table()
    if t:
        table(doc, *t, caption="Tablo 4.3. Hedef ve gerçekleşen hata (24 parça × 3 seed ortalaması)")
    figure(doc, veri.fig("enjeksiyon_kalibrasyon.png"), "Şekil 4.1. Enjeksiyon kalibrasyonu: hedef ve gerçekleşen WER.", 12)
    doc.add_heading("4.4 Üç seed ile yayılım deneyleri", 2)
    para(doc, "**(a) LLM'siz ekstraktif taban çizgisi (gerçek sonuç, bu oturumda üretildi).** Bu yöntem modelden bağımsız "
              "bir alt sınırdır ve işlem hattının uçtan uca çalıştığını gösterir.", align="justify")
    t = B.propagation_matrix("ekstraktif_yayilim", "gumus_rougeL")
    if t:
        table(doc, *t, caption="Tablo 4.4. Ekstraktif yöntem: gümüş ROUGE-L (24 parça, 3 seed)")
    s = B.extractive_summary()
    if s:
        para(doc, s, align="justify")
    figure(doc, veri.fig("ekstraktif_yayilim_yayilim_gumus_rougeL.png"),
           "Şekil 4.2. Ekstraktif yöntemde hata yayılımı eğrileri (ROUGE-L, %95 GA).", 15)
    t = B.h3_table("ekstraktif_yayilim", "gumus_rougeL")
    if t:
        table(doc, *t, caption="Tablo 4.5. Ekstraktif yöntem H3: doz-yanıt (ROUGE-L)")
    t = B.h4_table("ekstraktif_yayilim", "gumus_rougeL")
    if t:
        table(doc, *t, caption="Tablo 4.6. Ekstraktif yöntem H4: terim kaybı − kontrol kaybı (ROUGE-L)")
        para(doc, "Ekstraktif yöntem metni değiştirmeden kopyaladığı için terim ve terim dışı hatalar çıktıya aynı oranda "
                  "taşınır; bu yüzden H4 farkı burada anlamsızdır (Holm p > 0,05). H4'ün asıl testi, terimleri anlamlandıran "
                  "LLM ile yapılır.", align="justify")
    para(doc, "**(b) Qwen3-4B baseline.**")
    if veri.llm_done():
        for metric in ("gumus_rougeL", "gumus_chrf", "gumus_bertscore", "gumus_terim_koruma", "hao"):
            t = B.propagation_matrix("baseline_yayilim", metric)
            if t:
                table(doc, *t, caption=f"Qwen3-4B: {B.OLCUT_AD[metric]}")
        figure(doc, veri.fig("baseline_yayilim_yayilim_gumus_rougeL.png"), "Şekil 4.3. Qwen3-4B yayılım eğrileri (ROUGE-L).", 15)
        for metric in ("gumus_rougeL", "gumus_terim_koruma"):
            t = B.h3_table("baseline_yayilim", metric)
            if t:
                table(doc, *t, caption=f"H3 ({B.OLCUT_AD[metric]})")
            t = B.h4_table("baseline_yayilim", metric)
            if t:
                table(doc, *t, caption=f"H4 ({B.OLCUT_AD[metric]})")
        figure(doc, veri.fig("baseline_yayilim_h4_gumus_rougeL.png"), "Şekil 4.4. H4: terim ve terim dışı hata.", 13)
    else:
        pending(doc, "Qwen3-4B ile 2112 koşulun üretimi (`--adim yayilim`). Tablolar ve Şekil 4.3–4.4 bu adımdan sonra oluşur.")
    doc.add_heading("4.5 Model karşılaştırmaları (Whisper)", 2)
    t = B.asr_table()
    if t:
        table(doc, *t, caption="Tablo 4.7. Whisper modelleri (altın transkript) ve RTF")
    figure(doc, veri.fig("rtf.png"), "Şekil 4.5. Doğruluk–hız ödünleşimi.", 12)
    doc.add_heading("4.6 Telafi yöntemlerinin karşılaştırılması", 2)
    sel = veri.selection()
    if sel:
        para(doc, f"Geliştirme parçalarında seçilen k: {sel.get('secilen_k')} (puanlar: {sel.get('rag_k_skorlari')}).")
    t = B.methods_table()
    if t:
        table(doc, *t, size=8, caption="Tablo 4.8. Telafi yöntemleri: baseline'a göre fark (test, 18 parça)")
        for line in B.method_sentences() or []:
            para(doc, line)
        figure(doc, veri.fig("baseline_yayilim_karsilastirma_gumus_chrf.png"), "Şekil 4.6. Yöntem karşılaştırması (chrF++).", 14)
    else:
        pending(doc, "Baseline, Materyal-RAG, QLoRA ve RAG+QLoRA test karşılaştırması (`--adim secim telafi analiz`).")
    doc.add_heading("4.7 Ablation sonuçları", 2)
    t = B.ablation_table()
    if t:
        table(doc, *t, caption="Tablo 4.9. Ablation")
    else:
        pending(doc, "BM25 getirici, yalnızca materyal, yalnızca terim ipucu ve k ablation'ları (`--adim ablation analiz`).")
    doc.add_heading("4.8 İstatistiksel test sonuçlarının özeti", 2)
    para(doc, "Ekstraktif yöntemde tüm genel hata türlerinde Spearman ρ negatif ve anlamlıdır (p < 0,001); değiştirme ve karma "
              "türlerinde ilişki çok güçlüdür (ρ ≈ −0,94 ve −0,82). Bu, H3'ün yöntem bağımsız bir alt sınırda desteklendiğini gösterir. "
              "LLM ve telafi testleri GPU deneyinden sonra bu bölüme eklenir.", align="justify")
    doc.add_heading("4.9 Hata örnekleri", 2)
    table(doc, ["Referans", "Whisper", "Hata türü", "Ders notuna olası etkisi"], [
        ["char", "çar", "Terim, Türkçe okunuş", "Soru \"çar veri tipi\" diye üretilir; öğrenci terimi arayamaz"],
        ["discard", "diskart", "Terim, Türkçe okunuş", "Terim korunmaz, özette anlamsız kelime"],
        ["ampersand", "ampercent / sant", "Terim, ses benzerliği", "Adres operatörü açıklaması kaybolur"],
        ["printf", "pirin", "Terim, ses benzerliği", "Kod örneği anlaşılmaz"],
        ["ram'de", "rende / remde", "Terim + ek", "Bellek kavramı kaybolur"],
        ["float", "flowout", "Terim", "Veri tipi yanlış öğretilir"],
    ], caption="Tablo 4.10. Gerçek Whisper hata örnekleri (altın transkript)")
    para(doc, "**Eğitim teknolojisi önerileri:** (1) Ders öncesi terim listesi Whisper'a başlangıç istemi (initial prompt) "
              "olarak verilmeli; (2) üretilen ders notlarında terimler sözlükle denetlenip şüpheli kelimeler vurgulanmalı; "
              "(3) hoca slaytları RAG kaynağı olarak sisteme yüklenmeli; (4) sorular yayımlanmadan önce hoca onayından geçmeli; "
              "(5) küçük model (small) hızlı taslak için, large-v3 nihai not için kullanılmalı.", align="justify")
    doc.add_heading("4.10 Karşılaşılan problemler ve çözümleri", 2)
    table(doc, ["Problem", "Çözüm"], [
        ["Vizede 9/32 soru çıktısı bozuktu", "Ayrı ve sıkı soru istemi + geçerlilik ölçütü"],
        ["8 parça ile yetersiz güç", "3 bölümlük parçalar: 24 parça"],
        ["Sözlükte test kaynaklı terimler", "`kaynak` sütunu; RAG yalnızca ön sözlüğü kullanır"],
        ["Değiştirme yanlışlıkla yeni terim üretti (\"bellek\")", "`is_term` denetimi ve yeniden deneme"],
        ["H4'te HAO temiz satırlarda tanımsız", "Analiz terim parçaları üzerinden yapıldı; yön düzeltmesi"],
        ["Gerçek slayt bulunamadı", "Açık lisanslı Materyal-RAG, dürüstçe raporlandı"],
        ["Bulut ortamında GPU ve Hugging Face erişimi yok", "Deneyler kullanıcının RTX 4060'ında; Colab yedek defteri"],
    ], caption="Tablo 4.11. Problemler ve çözümler")
    doc.add_heading("4.11 Sınırlılıklar", 2)
    bullets(doc, [
        "Altın transkript 1 saattir ve tek yorumcu tarafından hazırlanmıştır; yorumcular arası uyum ölçülmemiştir.",
        "18 test parçası 3 video ve 2 konuşmacıdan gelir; parçalar tam bağımsız değildir.",
        "Gümüş referans mutlak kaliteyi değil değişimi ölçer; insan referansları henüz doğrulanmamıştır.",
        "Gerçek slayt yoktur; Materyal-RAG gerçek Slayt-RAG'in yerini tutmaz.",
        "QLoRA hedefleri öz-damıtmadır; model Whisper hatalarını düzeltmeyi değil tutarlı kalmayı öğrenir.",
        "Yapay hata gerçek ASR hatasının tüm özelliklerini (ör. akustik bağlam) taşımaz; bu nedenle gerçek Whisper çıktıları da raporlanır.",
    ])


def section5(doc):
    doc.add_heading("Bölüm 5: Projenin Çalıştırılması", 1)
    doc.add_heading("5.1 Klasör yapısı", 2)
    code(doc, '''turkce-ders-notu-asr/
├── kod/
│   ├── asr/          whisper çalıştırma, rtf.py
│   ├── metrikler/    hesapla.py (WER/CER/THO), on_isleme.py
│   ├── baseline/     vize özet/soru baseline'ı
│   ├── enjeksiyon/   hata_enjeksiyonu.py, parcalar.py, kosul_uret.py
│   ├── uretim/       istemler.py, llm.py
│   ├── rag/          materyal_indir.py, getirici.py
│   ├── lora/         veri_hazirla.py, hedef_uret.py, egit.py
│   ├── deney/        calistir.py, olcutler.py, degerlendir.py, istatistik.py, grafikler.py
│   ├── demo/         demo.py
│   ├── rapor/        belge_uret.py (bu belgeyi üretir)
│   └── deneyleri_calistir.py   (tüm final deneyleri)
├── veri/   altin_transkript, asr_ciktilari, sozluk, enjeksiyon, lora, materyal, referans_ozet, VERI_KARTI.md
├── sonuclar/   altin, deney, istatistik, grafikler, rtf, demo
├── testler/    test_enjeksiyon.py, test_ayrim.py
├── notebooks/  final_deneyler_colab.ipynb
└── docs/deney_tasarimi.md''')
    doc.add_heading("5.2 Kurulum (Windows, RTX 4060)", 2)
    code(doc, '''git clone https://github.com/DemetAsgaroglu/turkce-ders-notu-asr
cd turkce-ders-notu-asr
git checkout final-gelistirme
python -m venv .venv
.venv\\Scripts\\activate
pip install torch --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
python -m pytest testler -q''')
    doc.add_heading("5.3 Deneylerin çalıştırılması", 2)
    code(doc, '''python kod/deneyleri_calistir.py                       # tüm adımlar (kaldığı yerden devam eder)
python kod/deneyleri_calistir.py --adim yayilim analiz  # yalnızca seçilen adımlar
python kod/rapor/belge_uret.py --masaustu              # rapor, makale (docx+pdf) ve sunumu yeniden üret''')
    table(doc, ["Adım", "Ne yapar", "Tahmini süre (RTX 4060)"], [
        ["materyal", "Vikipedi/Vikikitap materyalini indirir", "1 dk"],
        ["yayilim", "2112 koşul × özet + soru (Qwen3-4B)", "6–10 sa"],
        ["hedef", "LoRA hedeflerini üretir", "1–2 sa"],
        ["egitim", "QLoRA eğitimi", "2–4 sa"],
        ["secim", "RAG k seçimi (geliştirme)", "20 dk"],
        ["telafi", "RAG, LoRA, RAG+LoRA (test)", "3–5 sa"],
        ["ablation", "Ablation deneyleri", "2–3 sa"],
        ["analiz", "Ölçüm, istatistik, grafik", "20 dk"],
        ["demo", "Uçtan uca demo", "5 dk"],
    ], caption="Tablo 5.1. Orkestratör adımları")
    doc.add_heading("5.4 Google Colab kullanımı", 2)
    para(doc, "Yerel GPU yetersiz kalırsa `notebooks/final_deneyler_colab.ipynb` açılır: depo `final-gelistirme` dalından "
              "klonlanır, `sonuclar/` ve `modeller/` klasörleri Google Drive'a bağlanır. Oturum kesilirse aynı hücre "
              "yeniden çalıştırılır; tamamlanmış satırlar atlanır, LoRA son checkpoint'ten devam eder. Ücretsiz T4 GPU yeterlidir.")
    doc.add_heading("5.5 Demo kullanımı", 2)
    code(doc, '''python kod/demo/demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435 --rag
python kod/demo/demo.py --ses ders.wav --adaptor modeller/lora/r16/final''')
    para(doc, "Çıktı: `sonuclar/demo/<ad>.md` (transkript, özet, sorular) ve `sonuclar/rtf/islem_hatti_rtf.csv` (aşama süreleri).")


def section6(doc):
    doc.add_heading("Bölüm 6: Sözlü Savunmaya Hazırlık", 1)
    qa = [
        ("Neden gerçek ASR çıktısı yerine yapay hata kullandınız?",
         "Gerçek çıktıda hata miktarı ve türü kontrol edilemez; aynı parçada WER'i %5'ten %30'a ayarlayamam. Yapay enjeksiyon "
         "hatayı bağımsız değişken yapar ve nedensel etki ölçülür. Gerçekçiliği korumak için S:D:I oranını gerçek large-v3 "
         "hatalarından aldım ve gerçek Whisper çıktılarını da aynı eğride gösterdim."),
        ("Üç seed neden yeterli? Seed'ler bağımsız örnek mi?",
         "Seed'ler enjeksiyon rastgeleliğini ölçer, bağımsız örnek değildir. Bu yüzden önce parça içinde ortalama alıyorum; "
         "test parça düzeyinde (n=18). Seed SD'si raporlanıyor ve küçük (ekstraktif deneyde en çok ≈0,02), yani sonuç konum şansına bağlı değil."),
        ("Gümüş referans nedir, neden kullandınız?",
         "Aynı modelin temiz transkriptten ürettiği çıktı. Yayılımı, yani girdideki hatanın çıktıyı ne kadar değiştirdiğini ölçer. "
         "Mutlak kaliteyi ölçmez; bunun için insan referansı gerekir. İnsan referans süreci hazır ama doğrulama tamamlanmadan "
         "otomatik olarak doğrulanmış saymadım."),
        ("HAO neden gerekli, ROUGE yetmez mi?",
         "ROUGE çıktının referansa benzerliğini ölçer, hatanın nereden geldiğini söylemez. HAO doğrudan \"girdiye koyduğum yanlış "
         "kelime çıktıda var mı\" sorusunu yanıtlar. Yüksek ROUGE ama yüksek HAO, modelin hatayı kopyaladığını gösterir."),
        ("Neden chrF++?",
         "Türkçe eklemeli bir dildir: \"indeks\" ile \"indekste\" ROUGE'da farklı kelimedir. chrF++ karakter n-gram'larıyla bu "
         "kısmi eşleşmeyi ödüllendirir ve biçimbilimsel açıdan zengin dillerde insan yargısıyla daha uyumludur."),
        ("Neden t-testi yerine Wilcoxon?",
         "n=18 küçük ve farkların normal dağıldığını varsayamam. Wilcoxon sıralara dayanır, aykırı değerlere dayanıklıdır; "
         "normal dağılımda bile gücü t-testinin ~%95'idir."),
        ("Holm düzeltmesini neden yaptınız?",
         "Birçok koşul ve ölçütü test ettiğimde şans eseri anlamlı sonuç bulma olasılığı artar. Holm aile hata oranını α'da tutar "
         "ve Bonferroni'den daha az tutucudur."),
        ("Test verisi sızıntısını nasıl önlediniz?",
         "(1) Konuşmacı düzeyinde ayrım ve otomatik test; (2) değiştirme sözlüğü ve S:D:I oranı yalnızca geliştirme verisinden; "
         "(3) RAG terim ipuçları yalnızca altın transkriptten önce hazırlanmış ön sözlükten; (4) k ve checkpoint seçimi test "
         "görülmeden geliştirme/doğrulama verisinde."),
        ("Neden Slayt-RAG değil de Materyal-RAG?",
         "Hocaların slaytlarına ulaşamadım. Başka bir kaynağı slayt diye raporlamak bilimsel olarak yanlış olurdu. Açık lisanslı "
         "aynı konulu metin kullandım ve adını doğru koydum. Kod slaytla aynı şekilde çalışır."),
        ("LoRA eğitim verisi yeterli mi?",
         "LoRA burada yeni bilgi değil, gürültüye karşı tutarlılık ve biçim öğretir. Bu tür uyarlamalarda birkaç yüz–bin örnek "
         "yeterli bulunmuştur (LIMA). 489 eğitim örneği, farklı konuşmacıdan doğrulama ve erken durdurma kullandım."),
        ("Öz-damıtmanın sınırı nedir?",
         "Hedef, modelin ham large-v3 girdisinden ürettiği çıktıdır; yani Whisper'ın kendi hataları hedefte kalabilir. Model "
         "hatayı düzeltmeyi değil, ek gürültüde aynı çıktıyı vermeyi öğrenir. Bunu sınırlılık olarak raporladım."),
        ("H2 neden desteklenmedi?",
         "Beklentim büyük modelin terimlerde az kazanmasıydı. Tersine THO %47, WER %25,7 iyileşti; GA sıfırı içermiyor. Büyük "
         "model çok dilli verideki İngilizce terimleri daha iyi öğrenmiş görünüyor. Beklenmeyen sonucu olduğu gibi raporladım."),
        ("Ekstraktif yöntemde silme neden %5'te bile büyük düşüş yaptı?",
         "Ekstraktif yöntem sabit konumlu pencereler seçer; tek bir silme sonraki tüm pencerelerin sınırlarını kaydırır, ROUGE-L "
         "düşer. Bu yöntemin konum duyarlılığıdır, anlam kaybı değildir. Bu yüzden LLM sonuçlarıyla birlikte yorumlanmalı."),
        ("RTF ne anlama geliyor?",
         "large-v3'ün RTF'si 0,096: 1 saatlik ders yaklaşık 6 dakikada yazıya dökülür. Sınıf sonrası not üretimi için yeterli."),
        ("Bootstrap GA nasıl hesaplanır?",
         "18 parçadan yerine koyarak 18 parça 2000 kez çekilir; her seferin ortalaması alınır; %2,5 ve %97,5 yüzdelikleri GA'dır."),
        ("Karma etkili model neden?",
         "Her parçanın kendi zorluğu var. Parçayı rastgele etki olarak modelleyince WER'in etkisi parçalar arası farktan ayrılır."),
        ("Çalışmanın özgün katkısı nedir?",
         "(1) Türkçe ders kayıtlarında terim düzeyinde hata yayılımını kontrollü enjeksiyonla ölçmesi (taramamızda benzerine rastlamadık); (2) THO ve HAO ölçütleri; "
         "(3) eşleşik terim/terim dışı kontrollü enjeksiyon (H4); (4) lisanslı, veri kartlı altın transkript ve sözlük."),
        ("Sonuçlar genellenebilir mi?",
         "Sınırlı: 2 test konuşmacısı, dar konu alanı (veri yapıları/C). Yöntem ve kod genellenebilir; bulguların genellenmesi için daha çok konuşmacı ve alan gerekir."),
        ("İyileşme çıkmasaydı ne yapardınız?",
         "Gerçek sonucu raporlardım. Telafi yönteminin işe yaramaması da bilgidir: hangi koşulda yaramadığını ablation ile gösteririm."),
        ("Whisper'a terim listesi istem olarak verilseydi?",
         "Peng vd. (2023) Whisper'ın istemle yönlendirilebileceğini gösterdi. Bu, ASR aşamasında bir telafi yöntemi olur ve gelecek çalışma olarak önerilmiştir."),
    ]
    for i, (q, a) in enumerate(qa, 1):
        p = doc.add_paragraph()
        r = p.add_run(f"S{i}. {q}")
        r.bold = True
        para(doc, a, align="justify")


def build(path):
    doc = new_document()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("Türkçe Ders Kayıtlarından Otomatik Ders Notu ve Soru Üretiminde\nKonuşma Tanıma Hatalarının "
                      "Yayılımı ve Telafi Yöntemleri")
    r.bold = True
    r.font.size = Pt(18)
    para(doc, "Final Teknik Çalışma Raporu", align="center", size=14)
    para(doc, "Demet Aşgaroğlu · Bilgisayar Mühendisliği Tezli Yüksek Lisans, Kayseri Üniversitesi", align="center")
    para(doc, f"Belge üretim tarihi: {datetime.date.today():%d.%m.%Y}", align="center", size=9)
    status = "tamamlandı" if veri.methods_done() else "bekliyor"
    note_box(doc, "Belgenin durumu:", f"Vize sonuçları, hata enjeksiyonu, RTF ve LLM'siz ekstraktif deney sonuçları "
             f"gerçektir ve bu belgeye işlenmiştir. Qwen3-4B, Materyal-RAG ve QLoRA deneyleri: **{status}**. Sarı kutular "
             "GPU deneyiyle dolacak yerleri gösterir; `python kod/rapor/belge_uret.py` yeniden çalıştırılınca otomatik dolar.")
    doc.add_page_break()
    for builder in (section1, section2, section3, section4, section5, section6):
        builder(doc)
        doc.add_page_break()
    doc.save(path)
