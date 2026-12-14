# 11–15. haftalar: danışman için çalıştırma

Her haftada bir akademik rapor, bir güncel sunum ve ayrı deney kayıtları vardır. C kaynak kodu, testler, protokoller ve ham veriler aynı GitHub deposundadır. İndirilen işletim sistemi paketleri ve derlenmiş ikililer depoya eklenmez.

## VS Code veya Ubuntu terminalinde hızlı gösterim

Linux x86_64 veya Windows’ta WSL 2 / Ubuntu kullanın. Python 3.11 veya üzeri gerekir. WSL eklentisiyle Ubuntu terminalinden `code .` komutuyla klasörü VS Code’da açabilirsiniz. Aşağıdaki doğrulama için QEMU gerekmez.

```bash
sudo apt update
sudo apt install -y git build-essential python3 make tzdata
git clone https://github.com/sanlibrk/Kernel_CPU.git
cd Kernel_CPU
python3 --version
make verify-weeks-11-15
```

`make verify-weeks-11-15`, `make test` adımını zaten çalıştırır: iki C aracı derlenir, 124 otomatik test yürütülür ve ham deney kayıtları doğrulanır. Yeni bir QEMU konuğu açılmaz. Komut temiz GitHub kopyasında Python 3.11 ile doğrulandı; her Windows/WSL kurulumu için ayrı sonuç iddia edilmez.

Ubuntu 22.04’te `python3` hâlâ 3.10 ise ayrı kurulu Python 3.11 ile `make PYTHON=python3.11 verify-weeks-11-15` çalıştırın. Yeni WSL kurulumlarında Ubuntu 24.04 LTS kullanılabilir.

```bash
make week12-contract     # P0 C başlığının sınır deneyi
make week13-crosswalk    # Model ve P0 karşı örnekleri
make week15-stock-pilot  # Kendi ortamında yalnız stok Linux A/A
```

VS Code’da **Terminal → Run Task → Kernel CPU: 11–15. hafta kanıtlarını doğrula (QEMU gerekmez)** aynı doğrulamayı başlatır. Görev varsayılan `python3`’ü kullanır; terminalin WSL/Ubuntu olduğunu ve Python sürümünü kontrol edin.

Yeni sonuçlar Git tarafından izlenmeyen `results/` altında ayrı dizinlere yazılır. Canlı ölçümlerin süreleri kendi makinenize göre değişebilir.

## İzole QEMU konuğunda canlı tekrar

[Hafta 4 laboratuvarı](../experiments/hafta4/2026-12-06-vm/README.md) konuk çekirdeğini, BTF ve QEMU girdilerini tarif eder. Hazırlık internete ve birkaç GB boş alana ihtiyaç duyar. Başlatılan tek vCPU’lu konuğa ağ, kalıcı disk veya host dizini bağlanmaz. Ana makinenin çekirdeğine P0 yüklemeyin.

```bash
sudo apt install -y curl dpkg-dev binutils gzip xz-utils zstd
LAB="$(mktemp -d)"
cp -a experiments/hafta4/2026-12-06-vm/. "$LAB/"
bash "$LAB/bootstrap.sh"
mkdir -p results
make week11-live LAB="$LAB" OUT="$PWD/results/danisman-hafta11"
make week14-live LAB="$LAB" OUT="$PWD/results/danisman-hafta14"
make week15-live LAB="$LAB" OUT="$PWD/results/danisman-hafta15"
```

`OUT` henüz bulunmayan bir dizin olmalıdır. Yayıncının paket sürümü artık bulunamıyorsa kurulum durabilir; sessizce başka sürüm kullanmak aynı deney değildir. Bu durumda arşiv doğrulaması yine çalışır.

| Komut | Canlı deney | Sınır |
|---|---|---|
| `make week11-live` | Duraklatma, devam ve temiz ayrılma | Watchdog ve toparlanma süresi ölçülmez. |
| `make week14-live` | İki açılışta 25 farklı işlevsel hücre / 50 gözlem | Tek vCPU; SMP ve canlı kanca zamanlaması kapsam dışında. |
| `make week15-live` | Sekiz eşlenmiş varsayılan Linux/P0 çifti | Bir profillik fizibilite pilotu; ana deney değil. |

## Teknik rapor ve sunumların kaynağı

Markdown rapor metni ve sunum verileri depodadır. İsteğe bağlı PDF üretimi:

```bash
sudo apt install -y pandoc python3-venv fonts-dejavu-core libpango-1.0-0 libpangoft2-1.0-0
python3 -m venv .venv
. .venv/bin/activate
pip install -r scripts/belgeler/requirements.txt
mkdir -p results
python3 scripts/belgeler/build.py --weeks 11-15 --output results/danisman-pdf
```

Yazı tipi ve üretici sürümüne göre PDF baytları farklı olabilir. Yöntem ve sayısal içerik aynı kalır.

[Haftalık belgeler](README.md) · [Deney arşivi](../experiments/README.md) · [Birleşik test günlüğü](../experiments/hafta15/2026-12-13-release-check/tests.txt)
