# Hafta 4 · Bulut Linux çalışırlık kaydı

6 Aralık 2026 UTC'de sıradan kullanıcı yetkileriyle `make test`, `make week4` ve
`scripts/check_kernel_support.py` çalıştırıldı. Ortam yerel Windows/WSL ya da
ayrılmış deney konuğu değildir. Kaynak SHA-256 değeri ölçüm JSON'unda bulunur.

| Ölçüt | Gözlem |
|---|---:|
| Sunulan / tamamlanan / kaçan / bitmemiş | 25 / 25 / 0 / 0 |
| Tamamlanan ön plan işlerinin yanıt p95'i | 3,940 ms |
| Başlamış işlerin uyanma p95'i | 3,770 ms |
| Arka plan birimleri (işçi 0 + 1) | 830 + 806 |
| En uzun ilerlemesiz süre (herhangi bir işçi) | 8,331 ms |

Linux 6.18.64 ve `SCHED_OTHER` gözlendi. Süreçten sched_ext ve BTF
arayüzleri görünmedi; özel politika, yükleme ve geri dönüş doğrulanmadı.
Tek pencere bir hız/adalet üstünlüğü iddiasını desteklemez.

[Ham koşu](mixed.json) · [Ön kontrol](preflight.json) · [36 test](tests.txt) · [SHA-256](sha256sums.txt)
