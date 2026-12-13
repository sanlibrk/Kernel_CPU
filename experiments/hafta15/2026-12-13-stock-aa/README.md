# 13 Aralık 2026, gerçek stok Linux A/A

- **Kapsam:** Aynı `SCHED_OTHER` ile iki kol, 16 çift × 2 pencere; iki ısınma kullanılmadı. `A` ve `B` ayrı zamanlayıcıları göstermez.
- **Zaman:** İlk ölçülen pencere 18:08:24,995983 UTC; son pencere 18:08:59,498637 UTC (ölçüm sonucu zaman damgaları).
- **Sonuç:** 3.200 sunulan, 3.193 tamamlanan, 7 kaçan, 0 yarım kalan. P0 koşusu 0.
- **Kimlik:** x86_64 Linux 6.18.64, Python 3.12.16, mantıksal CPU 0. Görünür `sched_ext` durumu veya cgroup-kök CPU kotası yok; bunların hostta yapılandırılmadığı sonucu çıkarılmadı.
- [`raw.json`](raw.json): Isınma ve tüm çiftlerin istek zamanlamaları, işçi ilerlemesi, kaynak karmaları ve koşu sırası.
- [`summary.json`](summary.json): Ham veriden hesaplanan per-kol, per-çift ve tüm koşu özetleri.
- [`sha256sums.txt`](sha256sums.txt): İki veri dosyasının bütünlüğü.
- [Hafta 15 raporu ve A/B kabul sözleşmesi](../../../docs/hafta15/README.md).

```sh
python3 scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa
```

Arşiv doğrulayıcısı Linux politikası bağlamaz veya yeni ölçüm çalıştırmaz; bu dosyaların P0’a ait performans kanıtı olduğunu iddia etmez.
