# Hafta 15: Canlı QEMU deney arşivi

Protokol koşudan önce yerel olarak sabitlendi. İki ayrı temiz açılışın seri çıktılarını `boot-a.log` ve `boot-b.log` içinde, derleme girdilerini ve host reddini `build.txt` içinde bulabilirsiniz. Bu kayıtların yalnız yerel çalışma yolu bölümleri <work> ve <lab> olarak maskelendi. Ölçüm satırları ve zamanlar değiştirilmedi. Karmalar yayımlanan kayıtların bütünlüğünü denetler.

- [Deney düzeni](protocol.json) ve [protokolün koşu öncesi yerel kaydı](protocol-before.txt)
- [A açılışı](boot-a.log), [B açılışı](boot-b.log), [açıklamalı derleme kaydı](build.txt)
- [Her iki açılıştan tekrar türetilen sonuç](summary.json) ve [SHA-256 listesi](sha256sums.txt)
- [Haftanın teknik anlatımı](../../../docs/hafta15/README.md)

Depo kökünde doğrulama:

```sh
python3 scripts/hafta15/verify_guest_pairs.py experiments/hafta15/2026-12-13-guest
(cd experiments/hafta15/2026-12-13-guest && sha256sum -c sha256sums.txt)
```
