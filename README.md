# Türkçe Ders Kayıtlarından Otomatik Ders Notu Üretimi

Konuşma tanıma hatalarının özet ve soru üretimine yayılımını inceleyen NLP 2 dönem projesi.

Ders kaydının sesi Whisper ile yazıya çevrilir, bu yazıdan LLM ile özet ve soru üretilir. Projede Whisper'ın yaptığı hataların, özellikle teknik terim hatalarının, bu çıktıları ne kadar etkilediği ölçülür.

## Klasör yapısı

```
kod/
  veri/        video tarama ve indirme
  asr/         Whisper ile yazıya çevirme
  metrikler/   WER, CER ve THO hesabı
  baseline/    özet ve soru üretimi (vize)
  enjeksiyon/  seed'li hata enjeksiyonu ve parçalama (final)
  uretim/      llm sarmalayıcısı ve istemler (final)
  rag/         materyal-rag getiricisi (final)
  lora/        qlora veri hazırlama, hedef üretimi, eğitim (final)
  deney/       deney çalıştırma, değerlendirme, istatistik, grafikler (final)
  demo/        uçtan uca demo ve rtf (final)
  deneyleri_calistir.py  tüm final deneylerini sırayla çalıştırır
testler/       birim testleri (pytest)
notebooks/     google colab yedeği
docs/          deney tasarımı ve gerekçeler
veri/
  lisans/            video listesi ve lisans bilgileri
  sozluk/            terim sözlükleri
  altin_transkript/  elle kontrol edilmiş transkriptler
  asr_ciktilari/     Whisper çıktıları
  enjeksiyon/        hata enjeksiyonu koşulları (24 parça x 88 koşul)
  referans_ozet/     kontrol edilmiş referans özet ve sorular
  lora/              qlora eğitim girdileri ve konuşmacı ayrımı
  materyal/          rag için açık lisanslı ders materyali (indirilecek)
  VERI_KARTI.md      veri kartı ve lisanslar
sonuclar/      metrik tabloları
rapor/         IEEE raporu
```

Ses dosyaları depoda tutulmaz, indirme betiğiyle alınır.

## Kurulum

PyTorch CUDA sürümü kendi adresinden kurulur, sonra diğer paketler kurulur. NVIDIA GPU gerekir, ASR RTX 4060 (8 GB), final LLM deneyleri Kaggle'da Tesla T4 (16 GB) üzerinde yapıldı.

```
python -m venv venv
venv\Scripts\python.exe -m pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Çalıştırma

Aday videoları taramak için (video indirmez, sonucu `veri/adaylar.csv` dosyasına yazar):

```
python kod/veri/aday_tara.py
```

Seçilen videoların sesini indirmek için (`veri/lisans/videolar.csv` listesini kullanır):

```
python kod/veri/ses_indir.py
```

Sesleri Whisper ile yazıya çevirmek için (NVIDIA GPU gerekir, model ilk çalıştırmada iner):

```
python kod/asr/whisper_calistir.py --model small
python kod/asr/whisper_calistir.py --model medium
python kod/asr/whisper_calistir.py --model large-v3
```

Taslak referansı hazırlamak için (YouTube altyazısını indirir ve 45 saniyelik bölümlere ayırır):

```
python kod/veri/youtube_altyazi.py
python kod/veri/taslak_bol.py
```

Bölümlerin `cs` etiketini terim sözlüğüne göre doldurmak için:

```
python kod/veri/cs_etiketle.py veri/taslak_referans
```

WER, CER ve THO hesabı için (sonuçlar `sonuclar/` altına yazılır):

```
python kod/metrikler/hesapla.py --referans altin
```

Özet ve soru üretip değerlendirmek için (LLM bilgisayarda çalışır):

```
python kod/baseline/ozet_soru.py --referans altin
python kod/baseline/degerlendir.py --referans altin
```

## Referans durumu

`veri/altin_transkript/` sesi dinlenerek elle düzeltilmiş 1 saatlik altın transkripttir: Murat Özalp (lXHvHFOFric, geliştirme), Berk Bayar (EEFm-EhVjTk, xSD3j9aUPk8, test) ve Recai Oktaş'tan (7xrfiligjCo, test) 15'er dakika, 80 bölüm × 45 saniye. NEÜ kaydı dinlenerek de güvenilir biçimde yazılamadığı için altın transkripte alınmamıştır.

`veri/taslak_referans/` altın transkript değildir. YouTube otomatik altyazısından gelir ve sesi dinlenmeden bağlamdan düzeltilmiştir. `sonuclar/taslak/` yalnızca işlem hattının sınanması için tutulur; raporda kullanılan değerler `sonuclar/altin/` altındadır.

## Altın transkript sonuçları

| Model | WER | CER | THO | THO İngilizce | THO Türkçe |
|---|---|---|---|---|---|
| small | %20,0 | %7,4 | %13,4 | %21,9 | %7,8 |
| medium | %15,5 | %6,1 | %8,7 | %15,2 | %4,4 |
| large-v3 | %14,9 | %6,4 | %7,1 | %13,1 | %3,1 |

## Final aşaması

Deney tasarımının gerekçeleri `docs/deney_tasarimi.md`, veri ve lisans bilgileri `veri/VERI_KARTI.md` dosyasındadır. Gerçek ders slaytları bulunamadığı için RAG yöntemi açık lisanslı ders materyaliyle kurulmuştur ve "Materyal-RAG" olarak adlandırılır.

GPU gerektirmeyen adımlar:

```
python -m pytest testler -q                 # birim testleri
python kod/enjeksiyon/kosul_uret.py         # 2112 enjeksiyon koşulu (seed 13, 42, 2026)
python kod/lora/veri_hazirla.py             # qlora girdileri (yalnızca geliştirme konuşmacıları)
python kod/asr/rtf.py                       # whisper rtf tablosu
python kod/veri/referans_hazirla.py         # insan referans tablosu
```

GPU gerektiren deneylerin tamamı (kaldığı yerden devam eder):

```
python kod/deneyleri_calistir.py
python kod/deneyleri_calistir.py --adim analiz     # yalnızca değerlendirme ve grafikler
```

Uçtan uca demo:

```
python kod/demo/demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435
```

### Whisper gerçek zaman çarpanı (RTX 4060, float16)

| Model | RTF | Gerçek zamanın kaç katı |
|---|---|---|
| small | 0,051 | 19,6 |
| medium | 0,072 | 13,9 |
| large-v3 | 0,096 | 10,4 |

small ve medium koşularının bir bölümünde GPU başka bir işle paylaşıldı; bu iki değer üst sınır olarak yorumlanmalıdır.

### Final belgeleri

```bash
python kod/rapor/belge_uret.py --masaustu
```

Teknik rapor, makale (docx + pdf) ve sunum `rapor/final/` klasörüne, `--masaustu` ile ayrıca `Masaüstü/NLP_Final_Projesi` klasörüne yazılır. Sayılar sonuç dosyalarından okunur; Windows'ta `CALISTIR.bat` kurulum, testler, tüm deneyler ve belge üretimini tek seferde yapar.

### Final sonuçları (özet)

| Hipotez | Sonuç |
|---|---|
| H1: İngilizce terimlerde THO daha yüksek | Terim dili düzeyinde desteklendi |
| H2: Büyük modelin THO kazancı WER'den sınırlı | Desteklenmedi (THO %47, WER %25,7 iyileşti) |
| H3: WER arttıkça kalite düşer | Desteklendi, ancak kontrol edilmiş referansa göre etki küçük |
| H4: Terim hatası, eşit sayıda terim dışı hatadan zararlı | Kısmen: çıktıyı daha fazla değiştiriyor ve özetten terimleri siliyor; genel benzerlikte ek zarar anlamlı değil |
| H5: Materyal-RAG ve QLoRA kaliteyi artırır | Desteklenmedi: RAG özetleri dersten uzaklaştırdı, QLoRA anlamlı fark yaratmadı |

LLM deneyleri kısaltılmış düzenle (`python kod/deneyleri_calistir.py --hizli`) çalıştırıldı: silme, ekleme ve değiştirme tek seed ve üç seviye; karma, terim ve terim dışı koşullar üç seed; QLoRA 1 epoch. Kaggle defterleri `notebooks/final_deneyler_kaggle*.ipynb` dosyalarıdır. `kod/deney/ek_analiz.py` sonuçlar görüldükten sonra eklenen keşifsel analizleri üretir.

Uçtan uca demo (`DEMO.bat`) RTX 4060'ta çalıştırıldı: 135 saniyelik ses 50,8 saniyede işlendi (RTF 0,376, model yükleme hariç). Çıktı: `sonuclar/demo/EEFm-EhVjTk_300.md`.

24 referans özet ve sorunun taslağı yapay zekâ ile yazıldı, iki kişi tarafından kontrol edildi (`veri/referans_ozet/`). Bu referanslarla değerlendirme: `python kod/deney/kontrollu_referans.py`.
