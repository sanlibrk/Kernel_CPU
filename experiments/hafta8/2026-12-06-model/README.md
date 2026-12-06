# Hafta 8 · Model baskı deneyi ve değişmezlik kontrolleri

2026-12-06 UTC. 3 aile × 2 arka plan CPU talebi × 5 kısa iş fazı × 5 ayar = 150 baskı koşusu. 3 aile × 2 değişmezlik dönüşümü × 5 ayar = 30 kontrol. RR4 her girdide eşleşen model referansıdır.

- [Üç başlangıç girdisi](base/), [180 koşu özeti](ozet.csv), [30 kontrol](kontroller.csv), [stres hücreleri ve sonuç](dayaniklilik.json)
- [540 girdi/görev/iz CSV'si](ham-izler.zip), [kaynak, ikili, arşiv ve üye karmaları](manifest.json), [66 test kaydı](tests.txt)
- [Teknik rapor ve sunum](../../../docs/hafta8/README.md)

    python3 scripts/run_week8_model.py --verify experiments/hafta8/2026-12-06-model
    make all
    python3 scripts/run_week8_model.py --output /tmp/kernel-hafta8-yeni

Doğrulayıcı ham izleri CPU muhasebesi ve bağımsız hazır-liste yürütmesiyle kontrol eder; özet, değişmezlik ve stres kararını yeniden çıkarır. Bu işlem çekirdeğe dokunmaz veya duvar saati ölçmez.
