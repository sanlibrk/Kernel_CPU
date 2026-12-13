# 13 Aralık 2026, ikinci gerçek stok Linux A/A

İlk A/A dizininden ayrı, aynı sabit protokol ve aynı tohumla yürütülen yeni ölçüm. İki ısınmanın ardından 16 yeni çift ölçüldü; hiçbir koşuda P0 kullanılmadı.

- İlk ölçülen pencere sonucu 18:09:35,431618 UTC, son pencere sonucu 18:10:09,942596 UTC.
- 32 stok pencere: 3.200 sunulan, 3.193 tamamlanan, 7 kaçan, 0 yarım kalan.
- Uyanma P95’i mutlak göreli fark P90’ı %32,431; arka plan birimi için %15,379. Bunlar aynı politikanın betimleyici farklarıdır.
- [Ham ölçüm](raw.json) · [Türetilen özet](summary.json) · [SHA-256](sha256sums.txt) · [İlk seri](../2026-12-13-stock-aa/README.md) · [Yorum ve A/B kabul sözleşmesi](../../../docs/hafta15/README.md)

```sh
python3 scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa-repeat
```
