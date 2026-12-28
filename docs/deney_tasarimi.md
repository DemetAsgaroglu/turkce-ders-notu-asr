# Final Deney Tasarımı ve Bilimsel Gerekçeler

## 1. Araştırma soruları ve hipotezler

- **H1 (vize, tekrar):** Code-switching içeren bölümlerde ve İngilizce terimlerde THO daha yüksektir.
- **H2 (vize, tekrar):** Model büyüdükçe WER azalır; THO'daki göreli iyileşme daha sınırlıdır. Vizede bu hipotez desteklenmedi.
- **H3:** WER ve THO arttıkça özet ve soru kalitesi düşer (doz-yanıt ilişkisi).
- **H4:** Aynı sayıda kelime bozulduğunda terim hataları, terim dışı hatalara göre daha fazla kalite kaybına yol açar.
- **H5 (telafi):** Materyal-RAG, QLoRA ve ikisinin birleşimi, gürültülü girdide baseline'a göre özet ve soru kalitesini artırır.

## 2. Örneklem büyüklüğünün yeniden değerlendirilmesi

Vizede özet değerlendirmesi 7,5 dakikalık **8 parça** üzerinde yapıldı. Bunların 6'sı test konuşmacılarındandı. Eşleştirilmiş t-testinde %80 güç ve α = 0,05 için saptanabilen en küçük etki büyüklüğü (Cohen d_z):

| Parça sayısı (n) | En küçük d_z (α = 0,05) | En küçük d_z (Holm, 4 karşılaştırma, α = 0,0125) |
|---|---|---|
| 6 (vize test) | 1,43 | 2,01 |
| 8 (vize tümü) | 1,16 | 1,53 |
| **18 (final test)** | **0,70** | **0,87** |
| 24 (final tümü) | 0,60 | 0,73 |

(`statsmodels.stats.power.TTestPower`. Wilcoxon testinin göreli verimi normal dağılımda yaklaşık 0,95 olduğundan değerler yaklaşık olarak geçerlidir.)

**Karar:** Parça uzunluğu 3 bölüme (yaklaşık 2,25 dakika, ortalama ~300 kelime) indirildi. Video sonunda kalan 2 bölüm son parçaya eklendi. Sonuç: 24 parça, bunların 18'i test. Daha kısa parça (2 bölüm = 90 sn, ~200 kelime) 3 soru ve 5 cümlelik özet için fazla kısa kalırdı. Bu nedenle 3 bölüm bir uzlaşmadır.

**Ek güç kaynakları:**

1. Doz-yanıt analizinde (H3) 6 hata seviyesi × 24 parça × 3 seed kullanılır. Karma etkili model (parça rastgele etki) tüm gözlemleri birlikte modeller.
2. Eşleştirilmiş tasarım: her parça kendi temiz sürümüyle karşılaştırılır, böylece parçalar arası varyans ortadan kalkar.

**Kalan sınırlılık:** 18 test parçası 3 videodan ve 2 konuşmacıdan gelir. Aynı videodaki parçalar tam bağımsız değildir. Video düzeyinde kümelenmiş bootstrap bu kadar az küme (3) ile güvenilir değildir; bu nedenle konuşmacı bazında ayrı sonuçlar da raporlanır ve genellenebilirlik sınırlılıklarda tartışılır.

## 3. Seed'ler ve bağımsızlık

Seed'ler 13, 42 ve 2026'dır. Her (seed, parça, hata türü, seviye) için `random.Random(f"{seed}|{parça}|{tür}|{seviye}")` kullanılır. Böylece:

- aynı girdi her makinede ve her çalıştırmada aynı çıktıyı verir,
- bir koşulun eklenmesi diğer koşulların rastgele konumlarını değiştirmez.

Üç seed bağımsız örnek sayılmaz. Önce parça içinde ortalama alınır, testler parça düzeyinde yapılır. Seed'ler arası standart sapma ayrıca raporlanır; bu değer enjeksiyon rastgeleliğinden gelen belirsizliği gösterir.

## 4. Hata enjeksiyonu tasarımı

| Tür | Uygulandığı yer | Seviyeler | Amaç |
|---|---|---|---|
| Silme | Terim dışı kelimeler | WER %5, 10, 15, 20, 30 | Tek hata türünün etkisi |
| Ekleme | Rastgele konum (tekrar veya dolgu kelimesi) | Aynı | Tek hata türünün etkisi |
| Değiştirme | Terim dışı kelimeler (ek hatası, ses benzerliği, sözcük karışması) | Aynı | Tek hata türünün etkisi |
| Karma | Tüm kelimeler; S:D:I = 138:48:65 (large-v3, geliştirme altın bölümleri) | Aynı | Gerçekçi ASR hatası |
| Terim | Yalnızca terimler (%75 Türkçe okunuşla yazım, %25 silme) | Terimlerin %25, 50, 75, 100'ü | H4 |
| Terim dışı (eşleşik) | Aynı sayıda terim dışı kelime, aynı işlem oranıyla | Aynı | H4 kontrol koşulu |

Gerçek Whisper çıktıları (small, medium, large-v3) da aynı parçalarda değerlendirilir. Böylece yapay hata eğrisinin gerçek hatayı ne ölçüde temsil ettiği görülebilir.

**Sızıntı önlemi:** Değiştirme sözlüğü ve S/D/I oranı yalnızca geliştirme konuşmacılarından çıkarılır. Terim bozma kuralları (Türkçe okunuş) veriden değil dil bilgisinden gelir.

**Doğrulama:** Silme, ekleme ve değiştirmede ortalama WER hedefe 0,1 puandan yakındır; karma türde hedefin altında kalır (%30 hedefte %28,1) (`sonuclar/enjeksiyon/gerceklesen_hata.csv`, `testler/test_enjeksiyon.py`).

## 5. Ölçütler

| Ölçüt | Neden |
|---|---|
| ROUGE-1/2/L (Türkçe kelime ayırıcı) | Vizeyle karşılaştırılabilirlik, alanda standart |
| chrF++ | Eklemeli Türkçede kelime eşleşmesi ek farklarını cezalandırır; karakter n-gram'ları daha duyarlıdır |
| BERTScore (çok dilli BERT) | Anlamsal benzerlik; eş anlamlı ifadeleri ROUGE'dan daha iyi yakalar |
| Terim koruma | Ders notunun asıl değeri olan terimlerin korunması (vize ölçütü) |
| **HAO, hata aktarım oranı (yeni)** | Girdiye giren yanlış kelimelerin çıktıda aynen görünme oranı. Hatanın modelce "sindirilip sindirilmediğini" doğrudan ölçer |
| Soru geçerliliği | Vizede çıktıların %28'i soru değildi; biçim başarısı ayrı bir kalite boyutudur |
| Soru benzerliği | En benzer referans soruya ROUGE-L |

**Referans türleri:** (1) Gümüş referans, yani aynı modelin temiz transkriptten ürettiği çıktı. Yayılımı ölçer ama mutlak kaliteyi ölçmez. (2) İnsan referansı: `veri/referans_ozet/`; yalnızca `durum=dogrulandi` satırlar kullanılır.

## 6. İstatistik

- **Güven aralığı:** Parçalar yeniden örneklenerek %95 yüzdelik bootstrap (2000 tekrar, seed 42).
- **Eşleştirilmiş karşılaştırma:** Wilcoxon işaretli sıralar testi; etki büyüklüğü olarak eşleştirilmiş sıra-iki serili korelasyon (r).
- **Çoklu karşılaştırma:** Aynı ölçüt ailesinde Holm-Bonferroni düzeltmesi.
- **H3:** Spearman ρ ve karma etkili doğrusal model `ölçüt ~ WER + (1 | parça)`. Eğim, 10 puanlık WER artışı başına raporlanır.

## 7. LoRA eğitim verisinin yeterliliği

| Küme | Konuşmacı | Parça (135 sn) | Görünüm | Örnek (özet + soru) |
|---|---|---|---|---|
| Eğitim | Murat Özalp (altın video hariç 16 video) | 163 | ham, karma %10, terim %50 | ≤ 978 |
| Doğrulama | NEÜ (eğitimde olmayan konuşmacı) | 40 | aynı | ≤ 240 |

- **Görev türü:** LoRA burada yeni bilgi öğretmek için değil, gürültüye dayanıklılık ve biçim uyumu için kullanılır. Bu tür hizalama ve biçim uyarlamalarında birkaç yüz ile bin arası örneğin yeterli olduğu bildirilmiştir (LIMA, Zhou vd., 2023). Ayrıca LoRA'nın küçük rankla etkili olduğu gösterilmiştir (Hu vd., 2022).
- **Hedefler:** Eğitim videolarında altın transkript yoktur. Hedef, aynı temel modelin ham large-v3 görünümünden ürettiği çıktıdır (öz-damıtma). Model, ek gürültü altında da aynı çıktıyı vermeyi öğrenir. Whisper'ın kendi hatalarını düzeltmeyi öğrenmesi beklenmez. Bu durum açık bir sınırlılıktır.
- **Kalite süzgeci:** Geçersiz soru çıktıları ve girdiden kopyalanmış özetler eğitimden çıkarılır.
- **Aşırı öğrenme denetimi:** Farklı konuşmacıdan gelen doğrulama kaybıyla erken durdurma uygulanır (sabır 3 değerlendirme).
- **Test bağımsızlığı:** Test konuşmacıları ve altın geliştirme videosu eğitime girmez (`testler/test_ayrim.py`).

## 8. Seçim ve test protokolü

1. RAG'in k değeri (1, 3, 5) yalnızca 6 geliştirme parçasında seçilir. Ölçüt chrF ile terim korumanın ortalamasıdır.
2. LoRA'nın en iyi checkpoint'i yalnızca NEÜ doğrulama kaybıyla seçilir.
3. Seçilen ayarlar sabitlendikten sonra test parçaları tek sefer çalıştırılır.
4. Ablation deneyleri test parçalarında raporlanır ama hiçbir ayar seçimi için kullanılmaz.

## 9. Slayt-RAG ve gerçek slaytların durumu

Gerçek ders slaytları bulunamadı:

- Web aramasında dört altın videonun hocalarına ait slayt veya ders notu çıkmadı.
- Recai Oktaş'ın GitHub hesabında `roktas/pr1` adlı açıklamasız bir depo var; içeriği bu oturumda incelenemedi.
- Murat Özalp'in GitHub hesabında bu derslere ait slayt bulunamadı.

Bu nedenle yöntem **Slayt-RAG olarak raporlanmaz**. Yerine **Materyal-RAG** kullanılır: konuyla ilgili açık lisanslı (CC BY-SA 4.0) Vikipedi ve Vikikitap metinleri. Sayfalar yalnızca video başlıklarındaki konulara göre seçilmiştir. Gerçek slaytlar bulunursa `veri/materyal/` klasörüne eklenip aynı kodla gerçek Slayt-RAG deneyi yapılabilir.

## 10. Uygulamada plandan sapmalar

Bu bölüm deneyler tamamlandıktan sonra eklenmiştir.

1. **Kısaltılmış düzen:** Hesaplama süresi nedeniyle silme, ekleme ve değiştirme yalnızca seed 42 ve WER %10, 20, 30 ile çalıştırıldı (1248 koşul). Karma, terim ve terim dışı koşullar planlandığı gibidir. QLoRA 1 epoch eğitildi. Bu karar sonuçlar görülmeden alındı.
2. **RAG'in yeniden çalıştırılması:** İlk çalıştırmada 14 sayfanın 6'sı inmedi (iki yanlış sayfa adı, dört HTTP 429). RAG deneylerinin tamamı, sonuçlarına bakılmadan, 35 sayfalık tam materyalle yeniden yapıldı.
3. **Ek ölçütler (keşifsel):** Gümüş referans baseline'ın kendi çıktısı olduğu için yöntem karşılaştırmasında baseline'ı kayırır. Bu, sonuçlar incelenirken fark edildi. Kaynak desteği, konu dışı terim oranı ve yöntemin kendi temiz çıktısına benzerliği sonradan eklendi. H5 kararı planlanan karşılaştırmaya dayanır.
4. **H3'ün temiz nokta olmadan yinelenmesi:** Temiz girdide benzerlik tanım gereği 1'dir ve eğimi büyütür. Eğim bu nokta çıkarılarak da hesaplandı.
5. **Kontrol edilmiş referans:** Bölüm 5'te planlanan insan referansı sıfırdan yazılmadı. Taslak yapay zekâ ile hazırlandı, iki kişi ders metniyle karşılaştırarak kontrol etti. Referanslar deneyler tamamlandıktan sonra hazırlandı. Sonuçlar `sonuclar/istatistik/kontrollu_referans/` altındadır.
