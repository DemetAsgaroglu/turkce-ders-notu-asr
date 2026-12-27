# Referans Özet ve Soru Hazırlama Kılavuzu

Bu klasördeki `referanslar.tsv`, 24 altın transkript parçası (her biri 3 bölüm, yaklaşık 2,25 dakika) için insan referans özetini ve sorularını tutar. Değerlendirme betiği (`kod/deney/degerlendir.py`) yalnızca `durum` sütunu `dogrulandi` olan satırları insan referansı olarak kullanır.

## Neden gerekli?

Vizede referans olarak temiz transkriptten LLM ile üretilen çıktı kullanıldı. Bu "gümüş referans" hata yayılımını ölçmek için uygundur: aynı model temiz ve bozuk girdiyle karşılaştırılır. Ancak mutlak kaliteyi göstermez ve telafi yöntemlerini baseline'ın kendi çıktısına göre ödüllendirir. İnsan referansı bu yanlılığı giderir.

## Kurallar

1. Önce `altin_metin` sütunu okunur. Gerekirse videonun ilgili aralığı izlenir.
2. **Özet:** En fazla 5 cümle, Türkçe. Parçada anlatılan kavramlar ve işlemler yazılır. Teknik terimler derste kullanıldığı biçimde yazılır (`pointer`, `array'in`, `bubble sort`). Derste geçmeyen bilgi eklenmez.
3. **Sorular:** Tam 3 soru. Her soru kavramı ölçer ve parçadaki bilgiyle cevaplanabilir. Konuşmacının cümlesi kopyalanmaz. Sorular ` | ` ile ayrılarak tek hücreye yazılır.
4. `llm_taslak_*` sütunları yalnızca yardımcıdır. Taslak kullanılırsa her cümle altın metinle karşılaştırılır ve yanlışlar düzeltilir. Taslağı okumadan kopyalamak doğrulama sayılmaz. Taslaklar baseline çıktısı olduğundan onlardan yola çıkan referans yine baseline'ı kayırır; mümkünse özet taslağa bakmadan yazılır.
5. `dogrulayan` sütununa hazırlayan kişinin adı, `tarih` sütununa tarih yazılır. Satır bitince `durum` = `dogrulandi` yapılır.
6. Mümkünse ikinci bir kişi 6 parçayı (en az 4'ü test) bağımsız olarak hazırlar. Bu satırlar `not` sütununda `ikinci_yorumcu` diye işaretlenir. İki referans arasındaki ROUGE-L ve BERTScore, yorumcular arası uyum olarak raporlanır.

## Sızıntı uyarısı

Test parçalarının (`ayrim=test`) referansları yalnızca son değerlendirmede kullanılır. RAG ve LoRA ayarları seçilirken bunlara bakılmaz.
