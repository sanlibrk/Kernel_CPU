# Hafta 9 · İlk özel sched_ext prototipi: iki yalıtılmış misafir açılışı

6 Aralık 2026 UTC. QEMU 10.0.13 (tek iş parçacıklı TCG), Q35, 1 vCPU,
4096 MiB, Ubuntu 7.0.0-14-generic, BusyBox geçici initramfs. Sanal ağ kartı,
disk ve host dizini paylaşımı yoktur. Misafire özel çekirdek işaretçisi
kernel_week9_lab=isolated-single-vcpu ve yalnız CPU 0 baştan denetlenir.
Ana sistemde sadece derleme, konsol okuma ve yükleyicinin ek güvenlik
ret kontrolü yapılmıştır. Ana sistemde BPF politikası yüklenmemiştir;
ret çıkışı 78, libbpf açılmadan öncedir. Misafirdeki root yetkisi hosta
taşınmaz. Bu guard, güvenlik sınırı veya kötü niyetli yöneticiye karşı
bir koruma iddiası değildir; yalıtım QEMU düzeniyle sağlanır.

| Birincil kayıt | İçerik |
|---|---|
| [guest-a.log](guest-a.log) | İlk açılış: 23:18:59–23:19:09 UTC, üç tam döngü |
| [guest-b.log](guest-b.log) | Aynı initramfs ve çekirdekle soğuk tekrar: 23:19:09–23:19:19 UTC, üç tam döngü |
| [build.txt](build.txt), [inputs.json](inputs.json) | Derleyiciler, gerçek BPF ELF, kaynak ve girdi SHA-256 değerleri |
| [summary.json](summary.json) | Ham seriden çıkarılan kanıt ve sayaçlar |
| [host-guard.txt](host-guard.txt), [tests.txt](tests.txt) | Yalıtım ret kodu, tam test günlüğü |
| [sha256sums.txt](sha256sums.txt) | Arşiv dosyalarının mühürleri |

Seri konsol metninde CRLF satır sonları LF’ye çevrilmiş, satır sonu boşlukları alınmış; host dosya
önekleri LAB/BUILD olarak gösterilmiştir. Başka satır çıkarılmadı. Binary,
initramfs ve paketler arşive eklenmedi; denetlenebilir derleme tarifleri
ve bit düzeyi giriş/çıktı hash'leri kayda eklendi.

## Yeniden üretim: yalnız izole QEMU

İlk olarak [Hafta 4 laboratuvar hazırlığını](../../hafta4/2026-12-06-vm/README.md)
ayrı bir çalışma dizinine kopyalayın. Deney paketinin dışında ve Linux
x86-64 ortamında, o kopyada bootstrap.sh ile paketleri ve Linux v7.0
başlıklarını hazırlayın. LAB yolu bu hazırlanmış klasörü göstermeli.
Yayıncı indeksleri değişebilir; Week 4 paket listesi ve bu haftanın
inputs.json değerleri, karşılaştırılması gereken gerçek girdilerdir.
Bağlanan misafire internet verilmez.

Kök proje dizininde:

```bash
LAB=/path/to/prepared-week4-lab
BUILD=/path/to/new-week9-build
bash scripts/hafta9/build.sh "$LAB" "$BUILD"
python3 scripts/hafta9/mkinit.py "$LAB" "$BUILD"
bash scripts/hafta9/run_guest.sh "$LAB" "$BUILD" "$BUILD/guest-a.log"
bash scripts/hafta9/run_guest.sh "$LAB" "$BUILD" "$BUILD/guest-b.log"
python3 scripts/verify_week9_guest.py --derive "$BUILD"
```

Tam QEMU argümanları run_guest.sh'de, çekirdek girdi kimliği build/inputs
kayıtlarında. Başka dizine derleme, gömülü debug yolları ve host kütüphaneleri
sebebiyle farklı binary hash'i oluşturabilir. Yeni iki açılış arasındaki
artifact hash'leri aynı olmalı; sayaçlar ve PID'ler farklı çıkabilir.
Arşiv doğrulama donanım çalıştırmaz:

```bash
make test
(cd experiments/hafta9/2026-12-06-guest && sha256sum -c sha256sums.txt)
python3 scripts/verify_week9_guest.py experiments/hafta9/2026-12-06-guest
```
