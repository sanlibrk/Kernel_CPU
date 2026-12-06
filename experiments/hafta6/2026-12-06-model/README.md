# Hafta 6 · Sonlu model sözleşmesi arşivi

6 Aralık 2026 UTC. İş paketi İP 2; uygulama mevcut C kullanıcı alanı modeli.
Bu arşiv Linux performansı, sched_ext ya da özel çekirdek politikası ölçmez.

| Dosya | Kapsam |
|---|---|
| [cases.csv](cases.csv) | 324 benzersiz sıralı görev çifti × dört profil × iki politika = 2.592 temel kayıt |
| [witnesses.json](witnesses.json) | Dört iddia için seçilen küçük örnek; girdi, görev ölçüleri ve tam model izi |
| [manifest.json](manifest.json) | Profil, kapsam, kaynak karmaları, ortam ve yürütüm sayıları |
| [tests.txt](tests.txt) | 56 birim/entegrasyon testinin yürütüm günlüğü |
| [replay.txt](replay.txt) | Aynı tablo ve tanıkların tekrar yürütülüp bayt eşitliğinin kontrolü |
| [sha256sums.txt](sha256sums.txt) | Arşiv bütünlüğü |

Dönüşüm denetimleri için 5.184, RR karşılaştırması için 1.296 ve tek görev
için 144 ek çağrı yapıldı. Toplam 9.216 C çağrısı. Her iddia için payda
1.296 etkileşimli temel olgudur; karşı örnek kümeleri örtüşebilir.

Yeniden üretim: kökte önce `make all`, ardından:
```bash
python3 scripts/run_week6_model.py --output results/hafta6/replay \
  --verify experiments/hafta6/2026-12-06-model
```
