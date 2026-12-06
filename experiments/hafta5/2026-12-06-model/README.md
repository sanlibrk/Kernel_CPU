# Hafta 5 · İP2 referans modeli: sınır durumları ve ek parametre matrisi

Bu koşu, 6 Aralık 2026 UTC’deki [Linux A/A düzenek kontrolünden](../2026-12-06-cloud/README.md)
ayrı bir model incelemesidir. C kaynak dosyası değiştirilmedi. Üç **yeni**
deterministik girdi ailesinde P0–P6 ve aynı zaman dilimli RR2/RR4/RR8
karşılaştırmaları çalıştırıldı: 21 politika koşusu + 9 RR referansı.

| Girdi | Amacı | Kaynak |
|---|---|---|
| Eşzamanlı | Aynı anda gelen kısa ve uzun görevlerden doğan sıra ve yaşlandırma sınırı | [CSV](inputs/eszamanli.csv) |
| Seyrek | Sessiz aralıklar, ayrık gelişler ve düşük çakışma altında tercih davranışı | [CSV](inputs/seyrek.csv) |
| Küme | Üç kısa görev kümesi ile arka plan ilerlemesi ve toplam bekleme ödünleşimi | [CSV](inputs/kume.csv) |

- [Ölçüt tablosu](summary.csv) · [Kaynak ve dosya karmaları](manifest.json)
- [Ham görev ve 1 ms karar izleri (ZIP)](ham-izler.zip) · [49 test kaydı](tests.txt)
- [Arşiv SHA-256](sha256sums.txt)

Her adımın seçilen görevi, seçim gerekçesi, son hazır kuyruğa girişten beri
beklemesi ve bütçesi ayrı bir Python hazır-kuyruk yürütümüyle kontrol edildi.
İstatistiksel tekrar veya gerçek çekirdek ölçümü değildir. `background_max_ready_gap_ms`,
modelde bir arka plan görevinin CPU beklediği en uzun kesintisiz aralıktır;
Hafta 4’teki Linux işçi ilerlemesiz süresiyle aynı değişken değildir.

```bash
make test
make week5-model
python3 scripts/verify_week5_model.py experiments/hafta5/2026-12-06-model
(cd experiments/hafta5/2026-12-06-model && sha256sum -c sha256sums.txt)
```
