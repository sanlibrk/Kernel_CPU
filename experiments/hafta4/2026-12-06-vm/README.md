# Hafta 4 · Yalıtılmış sched_ext konuğu ve örnek politika

6 Aralık 2026 UTC, QEMU 10.0.13 sistem emülasyonu (TCG), Q35, 2 vCPU, 4096
MiB. **Ağ kartı yok** (`-nic none`); bağlanan disk veya paylaşılan ana
bilgisayar dizini yok. Linux 7.0.0-14-generic, Ubuntu'nun yayımladığı 26.04
taban paketinden önyüklendi. Kullanıcı alanı BusyBox initramfs'idir: bu,
kurulmuş Ubuntu dağıtımı, Burak'ın WSL'si ya da fiziksel bilgisayar değildir.
Ana bilgisayarda sudo kullanılmadı; host çekirdeğinde politika/öncelik,
aygıt veya yapılandırma değişmedi. Deneydeki yönetici yetkisi yalnızca
konuğun süreçlerine aitti.

Konuğun yapılandırmasında sched_ext, BPF, sistem çağrısı, JIT ve BTF etkindir;
`/sys/kernel/btf/vmlinux` 7.058.083 bayt ve okunabilirdir. Çekirdeğin
önyükleme dosyasındaki BTF ile resmî Linux v7.0 ağacındaki değişmemiş
`tools/sched_ext/scx_simple` örneği derlendi; Ubuntu çekirdeği downstream
Ubuntu paketidir, kaynak tarball'ından aynı Ubuntu çekirdeği derlenmiş
değildir. Clang 19, GCC 14, bpftool 7.5.0 ve v7.0 ağacının libbpf
1.7.0'ı kullanıldı. Derleyici ve bpftool hostta yalnızca kullanıcı alanı
derleme/girdi işlemlerinde çalıştı.

## Üç normal yükle–kaldır–geri dön kontrolü

| Deneme | Başlangıç | Bağlandı | SIGTERM ve normal kapanma sonrası | `enable_seq` |
|---|---|---|---|---|
| 1 | disabled | enabled / simple | disabled, süreç ilerledi | 0 → 1 → 1 |
| 2 | disabled | enabled / simple | disabled, süreç ilerledi | 1 → 2 → 2 |
| 3 | disabled | enabled / simple | disabled, süreç ilerledi | 2 → 3 → 3 |

Her denemede `ext.enabled`, örnek politika etkin iken 1, varsayılan
zamanlamaya dönüldüğünde 0 olarak gözlendi. Kısa `SCHED_OTHER` iş yükü
100.000 deterministik adımı bitirdi (checksum 694140833). Başlangıçta
bir ve her denemede iki olmak üzere yedi ilerleme kontrolü geçti.
`SCHED_OTHER` tek başına sched_ext üyeliğini göstermez; bunu ayrı
`ext.enabled` satırı belirtir. Resmî `scx_simple -f` FIFO örneği
bu konuğun içinde genel olarak yüklenmiştir; Burak'ın etkileşimli
politikasının kodu değildir. Başarım kıyaslaması yapılmamıştır.

## Yeniden başlatma ve sınır

Aynı değiştirilmemiş önyükleme çekirdeği ve initramfs ile ikinci soğuk
başlatma `state=disabled, enable_seq=0` ile başladı, aynı üç kontrolü
geçti ve kapandı. Bu, **kalıcı diski olmayan temiz başlangıcın tekrar
üretimidir**; QEMU disk snapshot'ı, disk durumu geri yükleme, zorla
öldürme/hata geri dönüşü veya kişisel WSL yüklemesi değildir.
İki başlatma farklı yürütümlerdir; altı kontrol performans örneği
olarak değerlendirilmez.

## Yeniden üretim

Linux x86-64, Bash, Python 3.11+ (`hashlib.file_digest`), curl, dpkg-deb,
make, GCC ve geliştirme başlıkları, readelf, gzip, zstd, xz ve QEMU
çalıştırılabilirliği gerekir. Birkaç GB boş alan planlayın. Aşağıdaki
indirme/bootstrap işlemi internete erişir fakat önyüklenen misafire ağ
bağlantısı vermez. Boot/dosya hazırlığı için ana bilgisayarda root
yetkisi gerekmez. Bu dizini, değiştirilmeyecek kanıt arşivi dışında ayrı
bir çalışma dizinine kopyalayın:

```sh
bash bootstrap.sh
bash run-vm.sh > run-new.log
python3 verify_traces.py run-new.log
```

Resmî indeksler ve paket sürümleri zaman içinde değişebilir. Tam girdiler
`packages-sha256.txt` ve `build-and-inputs.txt` içinde yer alır.
Bootstrap, paket SHA-256 değerlerini yayıncıların güncel HTTPS
indeksleriyle ve kaynak arşivi değerini yayımlanan kernel.org
SHA-256 listesiyle denetler. Binary, initramfs ve indirilen paketler
bu arşive eklenmedi. Bu arşive doğrulama için ayrı olarak:

```sh
sha256sum -c sha256sums.txt
python3 verify_traces.py guest-trials.log guest-cold-replay.log
```

Konuk seri çıktıları ham kayıttır; derleme günlüğünde yalnızca
yerel çalışma dizini çıkarılmıştır. Ayrı
[sabit-pencereli bulut deneyi](../2026-12-06-cloud/README.md) bu
konuk verileriyle birleştirilmez.

[Linux v7.0 sched_ext belgesi](https://www.kernel.org/doc/html/v7.0/scheduler/sched-ext.html) ·
[Ubuntu paket arşivi](https://archive.ubuntu.com/ubuntu/) ·
[Debian paket arşivi](https://deb.debian.org/debian/) ·
[Linux v7.0 kaynak arşivi](https://cdn.kernel.org/pub/linux/kernel/v7.x/)
