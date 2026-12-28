# Veri Kartı: Türkçe Teknik Ders Kayıtları ASR Hata Yayılımı Derlemi

Bu kart, Gebru vd. (2021) "Datasheets for Datasets" ve Hugging Face veri kartı şablonu temel alınarak hazırlanmıştır.

## 1. Amaç

Derlem, Türkçe teknik ders kayıtlarında otomatik konuşma tanıma (ASR) hatalarının ders notuna (özet ve soru üretimine) nasıl yayıldığını ölçmek için hazırlanmıştır. Konuşmalarda Türkçe ile İngilizce teknik terimler bir arada kullanılır (code-switching).

## 2. Bileşenler

| Bileşen | Konum | Boyut | Kim hazırladı | Durum |
|---|---|---|---|---|
| Video listesi ve lisans bilgileri | `veri/lisans/videolar.csv` | 24 video, 4 kanal, 12,45 saat | Proje yazarı | Tamam |
| Whisper çıktıları (small, medium, large-v3) | `veri/asr_ciktilari/` | 3 × 24 JSON, kelime zamanlı | Otomatik (faster-whisper 1.2.1) | Tamam |
| Altın transkript | `veri/altin_transkript/` | 4 video × 15 dk = 1 saat; 80 bölüm × 45 sn; 7214 kelime; 748 terim geçişi | Proje yazarı, sesi dinleyerek; kılavuz: `veri/duzeltme_kilavuzu.md` | Tamam, tek yorumcu |
| Taslak referans | `veri/taslak_referans/` | 5 video | YouTube otomatik altyazısı + bağlamdan düzeltme | **Altın değildir**, yalnızca işlem hattı sınaması |
| Terim sözlüğü | `veri/sozluk/terimler.csv` | 93 terim (63 İngilizce, 30 Türkçe) | Proje yazarı | Tamam |
| Hata enjeksiyonu koşulları | `veri/enjeksiyon/kosullar.jsonl` | 24 parça × 88 koşul = 2112 metin | Otomatik, seed'li (`kod/enjeksiyon/`) | Tamam |
| Referans özet ve sorular | `veri/referans_ozet/referanslar.tsv` | 24 parça: 1 özet ve 3 soru | Taslak yapay zekâ ile yazıldı; proje yazarı ve ikinci bir kişi ders metniyle karşılaştırarak kontrol etti | Tamam; tek referans, uyum ölçülmedi |
| Açık lisanslı ders materyali (RAG) | `veri/materyal/` | Vikipedi/Vikikitap sayfaları | Otomatik indirme | 35 sayfa, yaklaşık 17.500 kelime; depoda tutulmaz, betikle indirilir |
| LoRA eğitim girdileri | `veri/lora/girdiler.jsonl` | Eğitim 163 parça × 3 görünüm, doğrulama 40 × 3 | Otomatik | Tamam (hedefler `kod/lora/hedef_uret.py` ile üretilir) |

### Terim sözlüğünün kaynağı

`kaynak` sütunu terimin ne zaman eklendiğini gösterir:

- `on_sozluk` (55 terim): Transkriptlere bakmadan, konu listesinden hazırlanmış genel terimler.
- `altin_sonrasi` (38 terim, örneğin `printf`, `ampersand`, `char`): Altın transkript hazırlanırken eklenmiştir. Bunların bir kısmı test videolarından gelir.

THO ölçümünde sözlüğün tamamı kullanılır. **Telafi yöntemleri (RAG terim ipuçları) yalnızca `on_sozluk` terimlerini kullanır**; aksi halde test videolarından gelen bilgi yönteme sızardı.

## 3. Konuşmacıdan bağımsız ayrım

| Küme | Kanal (konuşmacı) | Video | Süre | Kullanım |
|---|---|---|---|---|
| Geliştirme | Murat Özalp | 17 | 6,53 sa | LoRA eğitimi (altın video lXHvHFOFric hariç), istem/RAG ayarı (altın parçalar) |
| Geliştirme | NEÜ Bilişim Topluluğu | 3 | 1,52 sa | LoRA doğrulama (erken durdurma) |
| Test | Recai Oktaş | 2 | 3,53 sa | Yalnızca son değerlendirme |
| Test | Berk Bayar | 2 | 0,87 sa | Yalnızca son değerlendirme |

Bir konuşmacı iki kümede birden yer almaz; bu durum `testler/test_ayrim.py` ile otomatik olarak denetlenir.

## 4. Lisans ve paylaşım

- **Videolar:** Kanal sahiplerinin YouTube'da beyan ettiği Creative Commons Atıf lisansıyla yayımlanmıştır (YouTube'un CC seçeneği CC BY 3.0'dır). Lisans etiketi kanal sahibinin beyanıdır ve bağımsız olarak doğrulanamaz.
- **Ses dosyaları depoya konmaz.** Video kimlikleri ve indirme betiği (`kod/veri/ses_indir.py`) paylaşılır.
- **Altın transkript, enjeksiyon koşulları ve referanslar** CC BY lisanslı kayıtlardan türetilmiştir. Bunlar atıf koşuluyla (kanal adı, video bağlantısı) paylaşılabilir. Önerilen lisans: CC BY 4.0, özgün kanallara atıf yapılarak.
- **Vikipedi/Vikikitap materyali** CC BY-SA 4.0'dır. Yeniden dağıtılırsa aynı lisansla ve kaynak bağlantısıyla dağıtılmalıdır (`veri/materyal/materyal_listesi.csv`).
- **Whisper ve Qwen3 çıktıları:** Whisper modelleri MIT, Qwen3 modelleri Apache 2.0 lisanslıdır; çıktıların araştırma amaçlı paylaşımına engel yoktur.
- **Kod:** Depoda henüz bir LICENSE dosyası yoktur. Kodun paylaşılması için bir lisans seçilmesi (örneğin MIT) önerilir; bu karar proje sahibine aittir.

## 5. Bilinen sınırlılıklar ve yanlılıklar

- Altın transkript 1 saattir ve tek kişi tarafından hazırlanmıştır. Yorumcular arası uyum ölçülmemiştir.
- Altın transkriptte az sayıda düzeltilmemiş yazım hatası vardır (örneğin "Elaman"); bunlar WER'i bir miktar yükseltebilir.
- Konu alanı dardır: veri yapıları ve C/Python programlama. Test kümesinde 2 konuşmacı ve 3 altın video vardır. Bulgular başka alanlara ve konuşmacılara genellenirken dikkatli olunmalıdır.
- Konuşmacıların hepsi erkektir ve kayıt ortamları farklıdır (sınıf, çevrim içi ders, ekran kaydı).
- NEÜ kaydı dinlenerek de güvenilir biçimde yazılamadığı için altın transkripte alınmamıştır.
- Referans özetler sıfırdan insan tarafından yazılmamıştır: taslak yapay zekâ ürünüdür, insan kontrolünden geçmiştir. Parça başına tek referans vardır.

## 6. Kişisel veri

Kayıtlarda öğrenci isimleri geçebilir (örneğin 7xrfiligjCo videosunda öğrencilere isimle hitap edilir). İsimler kamuya açık videolarda zaten bulunmaktadır; ancak türetilmiş veriler paylaşılırken öğrenci isimlerinin maskelenmesi önerilir.
