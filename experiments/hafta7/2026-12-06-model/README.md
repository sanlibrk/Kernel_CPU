# Hafta 7 · Kalibrasyon ve ayrılmış sınama arşivi

6 Aralık 2026 UTC tarihli 84 deterministik model koşusu: üç yük ailesi × kalibrasyon ve sınama × (11 politika + 3 eşleşen RR). Çekirdek çalıştırması veya duvar saati ölçümü değildir.

- [Girdi anlık görüntüleri](inputs/) ve [girdi üreticisi](../../../scripts/generate_week7_workloads.py)
- [Koşuların özeti](ozet.csv), [önceden sabitlenen kuralın çıktısı](karar.json), [görev CSV'leri ve her adıma ait izler](ham-izler.zip)
- [Kaynak, ikili, girdi ve çıktı karmaları](manifest.json), [54 testin kaydı](tests.txt)
- [Teknik analiz ve yayın dosyaları](../../../docs/hafta7/README.md)

Arşivdeki özet ve karar, depo kökünden kaynakları derlemeden denetlenebilir:

    python3 scripts/run_week7_model.py --verify experiments/hafta7/2026-12-06-model

Yeni bir hedefte C modelini baştan çalıştırmak için:

    make all
    python3 scripts/run_week7_model.py --output /tmp/kernel-hafta7-yeni
