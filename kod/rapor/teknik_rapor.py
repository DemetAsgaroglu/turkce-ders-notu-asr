# NLP_Final_Teknik_Calisma_Raporu.docx üretimi
# amaç: projeyi baştan sona öğretmek ve sözlü savunmaya hazırlamak. sayılar sonuç dosyalarından okunur

import datetime

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

import bulgular as B
import veri
from docx_araclari import (bullets, code, figure, fmt, formula, new_document, note_box, para,
                           table)

QUESTIONS = ["Sistemde önceden ne vardı?", "Hangi eksiklik tespit edildi?", "Sisteme ne ekledik?",
             "Neden bu geliştirmeyi yaptık?", "Nasıl gerçekleştirdik?", "Hangi algoritmayı kullandık?",
             "Algoritmanın çalışma mantığı nedir?", "Neden bu algoritmayı tercih ettik?",
             "Hangi Python kütüphanelerini kullandık?", "Hangi dosyaları oluşturduk veya değiştirdik?",
             "Hangi parametreleri kullandık?", "Nasıl test ettik?", "Hangi sonuçları elde ettik?"]


def developments():
    methods = veri.methods_done()
    sel = veri.selection()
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
            ("Soru çıktılarının geçerlilik oranı vizede %72 (23/32) idi; finalde baseline'da %85 (1248 koşul), RAG'de %90, QLoRA'da %88. Parça uzunluğu da değiştiği için artışın tamamı isteme bağlanamaz." if methods else pending_text),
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
            "chrF++: char_order=6, word_order=2; BERTScore: lang=tr (dbmdz/bert-base-turkish-cased, yani BERTurk).",
            "Ekstraktif taban çizgisinde temiz girdi için tüm ölçütlerin 1,0 verdiği denetlendi.",
            "Ölçütler aynı yönde sonuç verdi. HAO düşük çıktı (%2–12): model yanlış kelimelerin çoğunu kopyalamıyor. Ayrıca gümüş referansın yöntem karşılaştırmasında baseline'ı kayırdığı görüldü; bunun için sonradan kaynak desteği ve konu dışı terim ölçütleri eklendi (`kod/deney/ek_analiz.py`).",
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
            ("**İyileşme sağlamadı.** 35 sayfa (yaklaşık 17.500 kelime) indirildi, k=5 seçildi. RAG özetleri dersten uzaklaşıp getirilen metne kaydı: ders metninde geçen kelime oranı 9–15 puan azaldı (Bölüm 4.6)." if methods else pending_text),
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
            "r=16, α=32, dropout=0,05, tüm projeksiyon katmanları; lr=2e-4 (kosinüs, %5 ısınma), batch 1 × birikim 16, 1 epoch (süre nedeniyle; plan 3 epoch idi), max 1536 token, paged_adamw_8bit, erken durdurma sabrı 3.",
            "`test_ayrim.py`: test konuşmacıları ve altın geliştirme videosu eğitimde yok.",
            ("**Anlamlı bir fark yaratmadı.** 903 geçerli örnekle 1 epoch (57 adım, T4'te 1 saat) eğitildi. Doğrulama kaybı 0,2816 → 0,2809 → 0,2787; yani model hedefe zaten yakındı ve az şey öğrendi (Bölüm 4.6)." if methods else pending_text),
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
            "H3 desteklendi ama etki küçük, H4 kısmen desteklendi, H5 desteklenmedi (Bölüm 4).",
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
        ("Kontrol edilmiş referans özetler ve sorular", [
            "Referans olarak temiz transkriptten üretilen model çıktısı (gümüş referans) kullanılıyordu.",
            "Gümüş referans mutlak kaliteyi değil yalnızca değişimi ölçer ve yöntem karşılaştırmasında baseline'ı kayırır.",
            "24 parçanın her biri için bir özet ve 3 soru içeren, hiçbir yöntemin çıktısı olmayan ikinci bir referans.",
            "\"Özet gerçekten iyi mi?\" ve \"RAG gerçekten kötü mü?\" soruları tarafsız bir referans olmadan yanıtlanamaz.",
            "Taslaklar yapay zekâ ile yazıldı, iki kişi ders metniyle karşılaştırarak kontrol etti. Excel dosyası `referans_excel.py --aktar` ile `referanslar.tsv` tablosuna geçirildi; değerlendirme yalnızca `durum=dogrulandi` satırlarını kullanır.",
            "Aynı ölçütler ve aynı testler (ROUGE-L, chrF++, terim koruma, soru benzerliği; Wilcoxon + Holm).",
            "Her çıktı, kendi parçasının kontrol edilmiş özetiyle karşılaştırılır; yöntemler parça bazında eşleştirilir.",
            "Sıfırdan insan yazımı daha güçlü olurdu ama zaman alıcıdır. Taslak + insan kontrolü yaygın bir uzlaşmadır; açıkça belirtilmelidir.",
            "openpyxl, csv.",
            "Yeni: `kod/veri/referans_excel.py`, `kod/veri/referans_hazirla.py`, `kod/deney/kontrollu_referans.py`, `veri/referans_ozet/`.",
            "24 parça (18 test), parça başına 1 özet ve 3 soru.",
            "Excel'den aktarma denendi; ders metinlerinin değişmediği denetlendi. Kontrol edenler arası uyum ölçülmedi.",
            "RAG'in zararı doğrulandı, QLoRA yine etkisiz. H3 ve H4 etkileri gümüş referanstakinden çok daha küçük (Bölüm 4.4–4.6).",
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
            "`demo.py`: YouTube indirme, Whisper (ayrı süreçte; ffmpeg kurulumu gerekmez), (isteğe bağlı) RAG, Qwen3 özet + sorular, Markdown ders notu ve RTF.",
            "Tekrarlanabilirlik ve sunum için.",
            "Her aşamanın süresi ölçülür ve `islem_hatti_rtf.csv` dosyasına yazılır.",
            "–", "–", "–", "yt-dlp, faster-whisper, transformers.",
            "Yeni: `kod/demo/demo.py`.",
            "Varsayılan: large-v3, 5:00–7:15 arası.", "RTX 4060'lı Windows bilgisayarda gerçek modellerle (Whisper large-v3 ve Qwen3-4B) hatasız çalıştı; tekrar için `DEMO.bat`.",
            "135 saniyelik ses 50,8 saniyede ders notuna dönüştü (RTF 0,376; model yükleme hariç). Çıktı `sonuclar/demo/EEFm-EhVjTk_300.md` (Bölüm 4.8).",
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
            "Yeni: `kod/deneyleri_calistir.py`, `notebooks/final_deneyler_kaggle*.ipynb`, `notebooks/final_deneyler_colab.ipynb`.",
            "–", "Ekstraktif yöntemle tüm işlem hattı (enjeksiyon → ölçüm → istatistik → grafik) çalıştırıldı.",
            "Tüm deneyler Kaggle'da üç oturumda tamamlandı; her oturum öncekinin kaldığı yerden devam etti.",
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
         "Soru benzerliği: her üretilen soru için en benzer referans sorunun ROUGE-L değerinin ortalaması. Kaynak desteği "
         "(ek analiz): özetteki en az 4 harfli kelimelerin, ilk 5 harfe göre, temiz ders metninde geçme oranı. Konu dışı "
         "terim: özetteki sözlük terimlerinden derste hiç geçmeyenlerin payı."),
        ("3.12 Ablation study", [
            "Bir sistemin bileşenlerini tek tek çıkararak her birinin katkısını ölçmek.",
            "Projede: (1) getirici: e5 yerine BM25, (2) bağlam: yalnızca materyal, (3) yalnızca terim ipucu, (4) k değeri "
            "(1 ve 3; seçilen 5). Ablation sonuçları test parçalarında raporlanır ama hiçbir ayar seçimi için kullanılmaz.",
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
    para(doc, "Karma türde gerçekleşen WER hedefin altında kalır, çünkü komşu bir ekleme ve silme hizalamada tek değiştirme "
              "sayılabilir. Analizlerde bu yüzden hedef değil gerçekleşen WER kullanılır.", align="justify")

    note_box(doc, "Sonuçların özeti:", "**H1** terim dili düzeyinde desteklendi. **H2** desteklenmedi (beklentinin tersi). "
             "**H3** desteklendi: hata arttıkça çıktı değişiyor, referansa göre kayıp ise küçük. **H4** kısmen desteklendi: terim "
             "hataları çıktıyı daha fazla değiştiriyor ve özetten terimleri siliyor, genel benzerlikteki ek zarar anlamlı değil. **H5** "
             "desteklenmedi: RAG özetleri dersten uzaklaştırdı, QLoRA fark yaratmadı.")

    doc.add_heading("4.4 Hata yayılımı (H3)", 2)
    figure(doc, veri.fig("baseline_yayilim_yayilim_gumus_chrf.png"),
           "Şekil 4.2. Qwen3-4B: hata oranına göre özet benzerliği (chrF++, 24 parça, %95 GA).", 14.5)
    for metric in ("gumus_rougeL", "gumus_chrf", "gumus_bertscore", "gumus_soru_benzerlik", "hao"):
        table(doc, *B.propagation_matrix("baseline_yayilim", metric), size=8.5, caption=f"Qwen3-4B yayılım: {B.OLCUT_AD[metric]}")
    para(doc, "**Nasıl okunur?** Temiz girdide benzerlik tanım gereği 1'dir, çünkü referans modelin kendi temiz çıktısıdır. "
              f"%5 karma hatada chrF++ hemen {B.prop('gumus_chrf', 'karma', 0.05)} düzeyine iner; %30'da "
              f"{B.prop('gumus_chrf', 'karma', 0.3)} olur. İlk büyük düşüşün bir bölümü kalite kaybı değildir: açgözlü "
              "çözmede girdideki tek kelime bile modeli başka ama geçerli bir ifadeye götürebilir. Asıl doz-yanıt ilişkisini "
              "görmek için eğim temiz nokta çıkarılarak yeniden hesaplandı (Tablo 4.4). Eğim yarıya iner ama anlamlı kalır.",
         align="justify")
    table(doc, *B.h3_dual_table(), caption="Tablo 4.4. Karma hatada 10 puanlık WER artışı başına değişim")
    table(doc, *B.h3_table("baseline_yayilim", "gumus_chrf"), caption="Tablo 4.5. H3: hata türlerine göre (chrF++, temiz nokta dahil)")
    para(doc, "Gerçek Whisper çıktıları yapay karma eğrinin biraz altındadır; yani yapay hata gerçek hatanın etkisini biraz "
              "küçük gösterir. HAO'nun düşük olması (karma %2–4, Whisper %7–12) modelin yanlış kelimelerin çoğunu "
              "kopyalamadığını gösterir.", align="justify")
    table(doc, *B.checked_h3_table(), caption="Kontrol edilmiş referansa göre karma hatanın eğimi (24 parça)")
    para(doc, "**Kontrol edilmiş referansa göre** kayıp çok daha küçüktür: chrF++ temiz girdide "
              f"{B.checked_level('temiz', None)}, %30 karma hatada {B.checked_level('karma', 0.3)}, gerçek large-v3 çıktısında "
              f"{B.checked_level('asr_large-v3', None)}. Eğim anlamlıdır ama gümüş referanstakinin beşte biri kadardır. Yani hata, "
              "modelin ne yazdığını çok değiştiriyor, yazdığının doğruya yakınlığını az değiştiriyor.", align="justify")
    para(doc, "**LLM'siz taban çizgisi.** " + (B.extractive_summary() or ""), align="justify")
    figure(doc, veri.fig("ekstraktif_yayilim_yayilim_gumus_rougeL.png"), "Şekil 4.3. Ekstraktif yöntemde yayılım (ROUGE-L).", 12)

    doc.add_heading("4.5 Terim hataları (H4)", 2)
    figure(doc, veri.fig("baseline_yayilim_h4_gumus_chrf.png"), "Şekil 4.4. Terim hatası ve eşit sayıda terim dışı hata.", 12)
    for metric in ("gumus_chrf", "gumus_rougeL", "gumus_bertscore", "gumus_soru_benzerlik"):
        table(doc, *B.h4_table("baseline_yayilim", metric), size=8.5, caption=f"H4: terim hatasının ek kaybı ({B.OLCUT_AD[metric]})")
    para(doc, "Pozitif değer, terim hatasının aynı sayıda terim dışı hatadan daha fazla zarar verdiğini gösterir. chrF++'ta "
              "dört seviyede de anlamlıdır; %25 seviyesinde ROUGE-L ve BERTScore'da anlamlı değildir. Terim koruma ölçütü "
              "bozulan terimleri doğrudan saydığı için H4'e kanıt sayılmadı.", align="justify")
    table(doc, *B.h4_group_table(), size=8.5, caption="Tablo 4.6. H4'ün test kümesinde ve konuşmacı bazında yinelenmesi (chrF++)")
    table(doc, *B.checked_h4_table(), caption="H4, kontrol edilmiş referansa göre ek kayıp (* Holm p<0,05)")
    para(doc, "**Kontrol edilmiş referansa göre** terim hatasının ek zararı ROUGE-L ve chrF++'ta düzeltmeden sonra anlamlı "
              "değildir. Terim korumada %75 ve %100, soru benzerliğinde %100 seviyesinde anlamlıdır. Bu yüzden H4 \"kısmen "
              "desteklendi\" diye raporlanır.", align="justify")
    real, fake = B.repair("gercek_whisper"), B.repair("yapay_terim_100")
    para(doc, f"**Terim onarımı.** Whisper çıktısında hiç doğru geçmeyen {real[0]} terimden yalnızca {real[1]} tanesi (%{real[2]}) "
              f"özet veya sorularda doğru yazıldı. Yapay terim hatasında bu {fake[1]}/{fake[0]} (%{fake[2]}). Yani gerçek terim "
              "hataları yapay olanlardan daha zor onarılıyor; H4'teki etki gerçekte daha büyük olabilir.", align="justify")

    doc.add_heading("4.6 Telafi yöntemlerinin karşılaştırılması (H5)", 2)
    sel = veri.selection()
    scores = "; ".join(f"k={k}: {fmt(v, 3)}" for k, v in sel["rag_k_skorlari"].items())
    para(doc, f"k yalnızca 6 geliştirme parçasında seçildi ({scores}); seçilen k = {sel['secilen_k']}.")
    para(doc, "**Planlanan karşılaştırma.** Aşağıdaki tablolarda referans baseline'ın temiz çıktısıdır. * işareti baseline'dan "
              "Holm düzeltmeli p < 0,05 ile farkı gösterir.")
    for metric in ("gumus_chrf", "gumus_bertscore", "gumus_terim_koruma", "hao"):
        table(doc, *B.planned_table(metric), size=8.5, caption=f"Telafi yöntemleri: {B.OLCUT_AD[metric]} (18 test parçası)")
    figure(doc, veri.fig("baseline_yayilim_karsilastirma_gumus_chrf.png"), "Şekil 4.5. Yöntem karşılaştırması (chrF++; çubuklar farkın %95 GA'sı).", 14)
    for metric in ("chrf", "rougeL", "terim_koruma", "soru_benzerlik"):
        table(doc, *B.checked_table(metric), size=8.5, caption=f"Kontrol edilmiş referansa göre: {B.REF_AD[metric]} (18 test parçası)")
    para(doc, "**Kontrol edilmiş referansla sonuç değişmedi:** chrF++'ta RAG ve RAG+QLoRA, temiz girdi dahil, small dışındaki "
              "bütün koşullarda anlamlı biçimde daha düşük; QLoRA hiçbir koşulda farklı değil. Yani RAG'in düşük puanı yalnızca "
              "ölçüm yanlılığı değilmiş.", align="justify")
    note_box(doc, "Ölçüm yanlılığı:", "Gümüş referans baseline'ın kendi çıktısı olduğu için bu karşılaştırma baseline'ı kayırır. RAG "
             "temiz girdide bile farklı ifade kullandığından düşük puan alır. Bu sorun sonuçlar incelenirken fark edildi ve "
             "referansa dayanmayan üç ölçüt eklendi. Sonradan eklendikleri için **keşifsel** olarak raporlanır.", color="FDECEA")
    figure(doc, veri.fig("sadakat.png"), "Şekil 4.6. Özetlerin ders metnine sadakati (18 test parçası).", 15)
    for metric, label in B.SADAKAT:
        table(doc, *B.fidelity_table(metric), size=8.5, caption=f"Ek analiz: {label}")
    para(doc, "**RAG:** Özetlerde ders metninde geçen kelimelerin oranı gürültülü koşullarda 9–15 puan azaldı, derste hiç "
              "geçmeyen terimlerin payı %5–11'den %22–32'ye çıktı: "
              "model bazen dersi değil getirilen metni özetliyor. HAO'nun RAG'de düşmesi bu yüzden bir başarı sayılmaz; "
              "model dersten uzaklaşınca dersin hataları da çıktıda görünmez.", align="justify")
    para(doc, "**QLoRA:** Gürültülü koşullarda planlanan ölçütlerin hiçbirinde anlamlı fark yok. Kendi temiz çıktısına benzerliği her gürültülü "
              "koşulda 0,01–0,04 daha yüksek, fakat düzeltmeden sonra anlamlı değil. En olası neden eğitim hedefidir: "
              "öz-damıtma hatayı düzeltmeyi değil, aynı çıktıyı korumayı öğretir.", align="justify")

    doc.add_heading("4.7 Ablation sonuçları", 2)
    for metric in ("gumus_chrf", "gumus_terim_koruma"):
        table(doc, *B.ablation_matrix(metric), size=8.5, caption=f"RAG ablation: {B.OLCUT_AD[metric]} (* tam RAG'den Holm p<0,05 ile farklı)")
    para(doc, "Getirilen metin çıkarılıp yalnızca terim ipucu bırakıldığında chrF++ yapay hata koşullarında yükselir (terim "
              "%100'de anlamlı). Bu, zararın uzun materyalden geldiği yorumuyla uyumludur. BM25 ile yoğun getirme ve farklı k "
              "değerleri arasında chrF++'ta anlamlı fark yoktur.", align="justify")

    doc.add_heading("4.8 Whisper modelleri ve hız (RTF)", 2)
    table(doc, *B.asr_table(), caption="Tablo 4.7. Whisper modelleri (altın transkript) ve RTF (RTX 4060)")
    figure(doc, veri.fig("rtf.png"), "Şekil 4.7. ASR hızı.", 12)
    para(doc, "LLM adımı Tesla T4'te 8'li gruplarla 135 saniyelik parça başına ortalama 10,2 saniye sürdü (RTF ≈ 0,08); RAG ile "
              "27,8 saniye (RTF ≈ 0,21). Bu süreler farklı bir ekran kartında ve toplu üretimde ölçüldüğü için ASR RTF'siyle "
              "toplanmaz.", align="justify")
    table(doc, *B.pipeline_table(), caption="Uçtan uca demo: 135 saniyelik ders bölümü, RTX 4060 (EEFm-EhVjTk, 5:00–7:15)")
    para(doc, "Uçtan uca demoda bütün aşamalar aynı bilgisayarda ölçüldü. 135 saniyelik ses 50,8 saniyede işlendi (RTF 0,376), yani "
              "sistem gerçek zamandan yaklaşık 2,7 kat hızlıdır. Model yükleme süreleri (Whisper 9,3 sn, Qwen3 56,4 sn) dahil "
              "değildir. ASR'nin RTF'si burada Tablo 4.7'dekinden yüksektir (0,143'e karşı 0,096); ölçüm tek bir kısa bölümden gelir.", align="justify")
    para(doc, "Demo çıktısı da modelin sınırlarını gösterir. Özette 3 elemanlı dizi için \"3 boyutlu\" denmiştir, bu yanlıştır. "
              "Ayrıca en fazla 5 cümle istenmesine rağmen 6 cümle yazılmıştır. Çıktı düzeltilmeden bırakılmıştır.", align="justify")

    doc.add_heading("4.9 Hata örnekleri", 2)
    table(doc, ["Doğru", "Whisper çıktısı", "Tür"], [
        ["char", "çar", "Türkçe okunuş"], ["discard", "diskart", "Türkçe okunuş"], ["ampersand", "ampercent / sant", "ses benzerliği"],
        ["printf", "pirin / printef", "ses benzerliği"], ["ram'de", "rende / remde", "terim + ek"], ["float", "flowout / flow out", "ses benzerliği"],
    ], caption="Tablo 4.8. Gerçek Whisper terim hataları")
    table(doc, ["Örüntü", "Girdi", "Üretilen çıktı", "Yorum"], [
        ["Aktarım (Whisper medium)", "Ampercent", "\"Dizinin adres değeri, ampercent operatörü ile kontrol edilebilir.\"", "Öğrenci bu adı kaynaklarda bulamaz"],
        ["Aktarım (Whisper small)", "çar", "\"Normalde çar değişken tipinde tek bir karakter…\" (soru)", "Hatalı terim soruya taşınmış"],
        ["Yanlış anlam (yapay terim hatası)", "iıldız (yıldız)", "\"İıldız operatörünün anlamı nedir?\"", "Model var olmayan bir operatör üretmiş"],
        ["Onarım (Whisper medium)", "flow out", "float", "Nadir: 64 terimin 4'ü"],
        ["Materyale kayma (RAG)", "İşaretçi dersi", "\"Dizi, bellekte ardışık gözeneklerin toplamına denir.\"", "Ders değil Vikikitap özetlenmiş"],
        ["Dil kayması (QLoRA)", "İşaretçi dersi", "Cümle sonunda Çince karakterler", "Çıktıların %2'si; baseline'da %0,8"],
    ], size=8.5, caption="Tablo 4.9. LLM çıktılarında gözlenen örüntüler (gerçek çıktılar)")
    para(doc, "**Eğitim teknolojisi önerileri:** (1) Ders öncesi terim listesi Whisper'a başlangıç istemi olarak verilmeli, çünkü "
              "en büyük kaybı terim hataları oluşturuyor. (2) Üretilen notta derste geçmeyen terimler işaretlenmeli. (3) Dış "
              "kaynak kullanılırsa özetin kaynağa sadakati ayrıca denetlenmeli; genel ansiklopedi metni yerine dersin kendi "
              "slaytları kullanılmalı. (4) Sorular öğrenciye verilmeden önce hoca onayından geçmeli.", align="justify")
    doc.add_heading("4.10 Karşılaşılan problemler ve çözümleri", 2)
    table(doc, ["Problem", "Çözüm"], [
        ["Vizede 9/32 soru çıktısı bozuktu", "Ayrı ve sıkı soru istemi + geçerlilik ölçütü"],
        ["8 parça ile yetersiz güç", "3 bölümlük parçalar: 24 parça"],
        ["Sözlükte test kaynaklı terimler", "`kaynak` sütunu; RAG yalnızca ön sözlüğü kullanır"],
        ["Değiştirme yanlışlıkla yeni terim üretti (\"bellek\")", "`is_term` denetimi ve yeniden deneme"],
        ["H4'te HAO temiz satırlarda tanımsız", "Analiz terim parçaları üzerinden yapıldı; yön düzeltmesi"],
        ["Gerçek slayt bulunamadı", "Açık lisanslı Materyal-RAG; Slayt-RAG olarak adlandırılmadı"],
        ["Tam deney tek oturuma sığmıyordu", "Kısaltılmış düzen (tek hata türlerinde 1 seed, 3 seviye) ve Kaggle'da ücretsiz T4 GPU"],
        ["İlk çalıştırmada 14 sayfanın 6'sı inmedi (yanlış ad, HTTP 429)", "Sayfa adları düzeltildi, bekleyip yeniden deneme eklendi; RAG deneyleri sonuçlarına bakılmadan baştan yapıldı"],
        ["RAG istemleri uzun olduğu için GPU belleği yetmedi", "Bellek yetmediğinde grup ikiye bölünüp yeniden deneniyor"],
        ["Gümüş referans baseline'ı kayırıyor", "24 kontrol edilmiş referansla yineleme; ayrıca referanstan bağımsız ek ölçütler (keşifsel)"],
    ], caption="Tablo 4.10. Problemler ve çözümler")
    doc.add_heading("4.11 Sınırlılıklar", 2)
    bullets(doc, [
        "Altın transkript 1 saattir ve tek yorumcu tarafından hazırlanmıştır; yorumcular arası uyum ölçülmemiştir. İçinde az sayıda düzeltilmemiş yazım hatası vardır (örneğin \"Elaman\").",
        "Kısaltılmış düzende silme, ekleme ve değiştirme tek seed ile çalıştırılmıştır; QLoRA 3 yerine 1 epoch eğitilmiştir.",
        "Kaynak desteği ve konu dışı terim ölçütleri sonuçlar görüldükten sonra eklenmiştir (keşifsel) ve doğruluğu değil örtüşmeyi ölçer.",
        "18 test parçası 3 video ve 2 konuşmacıdan gelir; parçalar tam bağımsız değildir.",
        "Gümüş referans mutlak kaliteyi değil değişimi ölçer. Kontrol edilmiş referansların taslağı yapay zekâ ile yazılmıştır, parça başına tek referans vardır ve kontrol edenler arası uyum ölçülmemiştir.",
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
├── sonuclar/   altin, deney, istatistik (ek_analiz dahil), grafikler, rtf
├── testler/    test_enjeksiyon.py, test_ayrim.py, test_materyal.py, test_uretim.py
├── notebooks/  final_deneyler_kaggle*.ipynb, final_deneyler_colab.ipynb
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
python kod/deneyleri_calistir.py --hizli               # kısaltılmış düzen (rapordaki sonuçlar bununla üretildi)
python kod/rapor/belge_uret.py --masaustu              # rapor, makale (docx+pdf) ve sunumu yeniden üret''')
    table(doc, ["Adım", "Ne yapar", "Süre (T4, --hizli)"], [
        ["materyal", "35 Vikipedi/Vikikitap sayfasını indirir", "3 dk"],
        ["yayilim", "1248 koşul × özet + soru", "3,6 sa"],
        ["hedef", "LoRA hedeflerini üretir", "0,6 sa"],
        ["egitim", "QLoRA eğitimi (1 epoch)", "1 sa"],
        ["secim", "RAG k seçimi (geliştirme)", "yaklaşık 2 sa"],
        ["telafi", "RAG, LoRA, RAG+LoRA (test)", "6,6 sa"],
        ["ablation", "Ablation deneyleri", "1,7 sa"],
        ["analiz", "Ölçüm, istatistik, grafik", "2 dk"],
        ["demo", "Uçtan uca demo (RTX 4060)", "2 dk"],
    ], caption="Tablo 5.1. Orkestratör adımları ve ölçülen süreler")
    doc.add_heading("5.4 Kaggle ve Google Colab kullanımı", 2)
    para(doc, "Rapordaki LLM sonuçları Kaggle'da üretildi. Defter Kaggle'a yüklenir (File → Import Notebook), Settings'ten GPU T4 x2 "
              "ve internet açılır, Save Version → Save & Run All ile başlatılır; bilgisayar kapalıyken de çalışır. Önceki "
              "oturumun çıktısı Add Input ile eklenirse defter kaldığı yerden devam eder. Aynı işi yapan Colab defteri de "
              "`notebooks/` klasöründedir, ancak Colab'da tarayıcı sekmesi açık kalmalıdır.")
    doc.add_heading("5.5 Demo kullanımı", 2)
    code(doc, '''python kod/demo/demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435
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
         "test parça düzeyinde (n=18). Karma ve terim koşullarında 3 seed kullandım; süre nedeniyle silme, ekleme ve değiştirme tek seed ile çalıştı, bunu sınırlılıklarda yazdım."),
        ("Gümüş referans nedir, neden kullandınız?",
         "Aynı modelin temiz transkriptten ürettiği çıktı. Yayılımı, yani girdideki hatanın çıktıyı ne kadar değiştirdiğini ölçer. "
         "Mutlak kaliteyi ölçmez ve yöntem karşılaştırmasında baseline'ı kayırır. Bu yüzden 24 kontrol edilmiş referansla "
         "değerlendirmeyi yineledim."),
        ("Referans özetleri kim yazdı?",
         "Taslaklar yapay zekâ ile yazıldı, iki kişi ders metniyle karşılaştırarak kontrol etti. Bunu makalede açıkça yazdım. "
         "Referanslar değerlendirilen Qwen3 modelinin çıktısı değil, bu yüzden baseline'ı kayırmıyor. Sınırlılığı: parça başına "
         "tek referans var ve kontrol edenler arası uyumu ölçmedim."),
        ("İki referans neden farklı büyüklükte sonuç verdi?",
         "Gümüş referans modelin kendi cümlelerine benzerliği ölçer; aynı bilgi farklı cümleyle yazılınca da düşer. Kontrol "
         "edilmiş referans bilginin doğru özete yakınlığını ölçer ve orada fark küçük çıktı. Bu yüzden H3'ün etkisi küçük, H4 "
         "ise kısmen desteklendi diyorum."),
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
         "yeterli bulunmuştur (LIMA). 903 geçerli eğitim örneği, farklı konuşmacıdan doğrulama ve erken durdurma kullandım."),
        ("Öz-damıtmanın sınırı nedir?",
         "Hedef, modelin ham large-v3 girdisinden ürettiği çıktıdır; yani Whisper'ın kendi hataları hedefte kalabilir. Model "
         "hatayı düzeltmeyi değil, ek gürültüde aynı çıktıyı vermeyi öğrenir. Bunu sınırlılık olarak raporladım."),
        ("H2 neden desteklenmedi?",
         "Beklentim büyük modelin terimlerde az kazanmasıydı. Tersine THO %47, WER %25,7 iyileşti; GA sıfırı içermiyor. Büyük "
         "model çok dilli verideki İngilizce terimleri daha iyi öğrenmiş görünüyor. Beklenmeyen sonucu olduğu gibi raporladım."),
        ("RAG neden işe yaramadı?",
         "Getirilen Vikikitap metni düzgün ve tanım biçiminde, ders konuşması ise dağınık ve hatalı. 4B'lik model bazen kolay "
         "olanı, yani getirilen metni özetledi. İstemde \"materyali yalnızca terimleri anlamak için kullan\" dememe rağmen buna "
         "her zaman uymadı. Kanıtım: özetlerde derste geçmeyen terimlerin payı %5–11'den %22–32'ye çıktı ve ablation'da uzun "
         "metin çıkarılıp yalnızca terim ipucu verilince sonuç iyileşti."),
        ("QLoRA neden fark yaratmadı?",
         "Hedefim öz-damıtmaydı: model hatayı düzeltmeyi değil, aynı çıktıyı korumayı öğrendi. Doğrulama kaybı da baştan "
         "düşüktü ve çok az azaldı (0,2816 → 0,2787). Ayrıca süre nedeniyle 1 epoch eğittim. Temiz transkriptten üretilmiş "
         "veya insan yazımı hedefler gerekirdi."),
        ("Yöntemler iyileşme sağlamadıysa projenin katkısı ne?",
         "Asıl katkı ölçümde: terim hatalarının çıktıyı eşit sayıdaki diğer hatalardan daha fazla değiştirdiğini ve özetten terimleri sildiğini kontrollü biçimde gösterdim. "
         "Telafi sonuçları da bilgi veriyor: genel materyalle RAG'in özetleri dersten uzaklaştırabildiğini ve benzerlik ölçütünün "
         "tek başına bunu açıklayamadığını gösterdim."),
        ("Kaynak desteği ölçütünü sonuçları gördükten sonra mı eklediniz? Bu doğru mu?",
         "Evet, sonradan ekledim ve raporda keşifsel olarak işaretledim. Nedeni, planladığım referansın baseline'ın kendi çıktısı "
         "olması ve karşılaştırmada onu kayırması. H5 kararını yine planlanan analize göre verdim; ek ölçütler yalnızca nedenini "
         "açıklıyor. Doğrulamak için yeni veride tekrarlanmalı."),
        ("%5 hatada benzerlik neden birden 1'den 0,58'e düşüyor?",
         "1 değeri tanım gereğidir, çünkü referans aynı modelin temiz çıktısıdır. Açgözlü çözmede tek kelime değişince model başka "
         "ama geçerli bir cümle kurabilir. Bu yüzden eğimi temiz nokta olmadan da hesapladım: yarıya iniyor ama anlamlı kalıyor."),
        ("Ekstraktif yöntemde silme neden %5'te bile büyük düşüş yaptı?",
         "Yöntem sabit konumlu pencereler seçer; tek bir silme sonraki tüm pencerelerin sınırlarını kaydırır. Bu, yöntemin konum "
         "duyarlılığıdır, anlam kaybı değildir."),
        ("RTF ne anlama geliyor?",
         "large-v3'ün RTF'si 0,096: 1 saatlik ders yaklaşık 6 dakikada yazıya dökülür. Özet ve sorular dahil uçtan uca demoda RTF "
         "0,376 çıktı, yani 1 saatlik ders kabaca 23 dakikada ders notuna dönüşür. Sınıf sonrası not üretimi için yeterli."),
        ("Bootstrap GA nasıl hesaplanır?",
         "18 parçadan yerine koyarak 18 parça 2000 kez çekilir; her seferin ortalaması alınır; %2,5 ve %97,5 yüzdelikleri GA'dır."),
        ("Karma etkili model neden?",
         "Her parçanın kendi zorluğu var. Parçayı rastgele etki olarak modelleyince WER'in etkisi parçalar arası farktan ayrılır."),
        ("Çalışmanın özgün katkısı nedir?",
         "(1) Türkçe ders kayıtlarında terim düzeyinde hata yayılımını kontrollü enjeksiyonla ölçmesi (taramamda benzerine rastlamadım); (2) THO ve HAO ölçütleri; "
         "(3) eşleşik terim/terim dışı kontrollü enjeksiyon (H4); (4) lisanslı, veri kartlı altın transkript ve sözlük."),
        ("Sonuçlar genellenebilir mi?",
         "Sınırlı: 2 test konuşmacısı, dar konu alanı (veri yapıları/C). Yöntem ve kod genellenebilir; bulguların genellenmesi için daha çok konuşmacı ve alan gerekir."),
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
    note_box(doc, "Belgenin durumu:", "Bütün deney sonuçları gerçektir ve sonuç dosyalarından okunur. Referans "
             "özetlerin taslağı yapay zekâ ile yazılmış, iki kişi tarafından kontrol edilmiştir.")
    doc.add_page_break()
    for builder in (section1, section2, section3, section4, section5, section6):
        builder(doc)
        doc.add_page_break()
    doc.save(path)
