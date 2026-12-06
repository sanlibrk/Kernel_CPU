# Hafta 10 — İki temiz açılışta yükleyici sonlandırma arşivi

6 Aralık 2026 UTC. QEMU 10.0.13, Q35, TCG, tek vCPU, 4096 MiB; ağ, disk ve paylaşılan dizin yok. Prototipin BPF ve C kaynakları Hafta 9 ile aynıdır. Sinyaller yalnız yeni konuğun başlattığı yükleyiciye verildi.

- [A açılışı](boot-a.log) · [B açılışı](boot-b.log): tam seri kayıt; LF normalleştirmesi, satır sonu boşlukları temizliği ve SOURCE/LAB/BUILD dizin takma adları dışında değişiklik yok.
- [Ham kayıttan türetilen özet](summary.json) · [Kaynak ve ikili kimlikleri](inputs.json) · [Derleme günlüğü](build.txt)
- [82 testin günlüğü](tests.txt) · [SHA-256 listesi](sha256sums.txt)

İki açılışta da sinyal sırası TERM, KILL, KILL, TERM. Her KILL, dönüş kodu 137 ve temiz kapanış telemetrisi olmamasıyla ayırt edilir. Aynı PID, etkin sınıfın değişmesi ve doğrulanmış iş çıktısı kayıttadır. KILL sonrasındaki tekrar bağlanmalar otomatik yeniden başlatma değil, koşucu tarafından başlatılan yeni yükleyicilerdir.

Arşiv doğrulaması (salt okunur):

```sh
make week10-verify
(cd experiments/hafta10/2026-12-06-recovery && sha256sum -c sha256sums.txt)
```

Canlı tekrar için [Hafta 4 x86-64 QEMU laboratuvarını](../../hafta4/2026-12-06-vm/README.md) ayrı dizinde kurun. Depo kökünde:

```sh
LAB=/path/to/prepared-week4-lab
BUILD=/path/to/new-week10-build
bash scripts/hafta10/run_recovery.sh "$LAB" "$BUILD"
python3 scripts/verify_week10_recovery.py --derive "$BUILD"
```

Yeni seri kayıtlar BUILD'e yazılır; arşiv değişmez. Yeniden derleme farklı mutlak yollar veya paketler nedeniyle farklı ikili karmalar üretebilir. Aynı deneye ait iki açılışın ikili karmaları eşleşmelidir. Bu deney zamanlayıcı performansı ölçmez.
