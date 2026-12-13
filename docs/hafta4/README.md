# Hafta 4 — Sabit pencereli Linux ölçüm düzeneği

[Proje ana sayfası](../../README.md) · [Haftalık dizin](../README.md) · [Hafta 3](../hafta3/README.md) · [Hafta 5](../hafta5/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_04_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · Harran Üniversitesi, Bilgisayar Mühendisliği Bitirme Projesi**
**Burak Şanlı · Danışman: Prof. Dr. Dursun Akaslan**

Üçüncü haftanın ayrık C modelinden gerçek Linux üzerinde ölçüm düzenine geçildi. İP1 kapsamında iki ayrı iş tamamlandı: **paylaşımlı Linux'ta 500 ms'lik ölçüm pilotu** ve **yalıtılmış QEMU konuğunda resmî `scx_simple` örneğinin yüklenmesi ve normal biçimde kaldırılması**. Özel proje zamanlayıcısı yüklenmedi ve bir performans karşılaştırması yapılmadı. Kamuoyuna açık kanıtlar 6 Aralık 2026 UTC tarihlidir; hafta numarası çalışmanın proje sırasını gösterir.

| Bu hafta neyi doğruladı? | Sonuç |
|---|---|
| Sabit pencerede bütün gelişleri sayma | 25 sunulan / 25 tamamlanan / 0 kaçan / 0 bitmemiş |
| Ön plan ve arka planı aynı anda ölçme | Yanıt p95 3,940184 ms; iki işçide 830 ve 806 iş birimi |
| Örnek politikadan varsayılana dönme | İlk açılışta 3/3 normal çıkış; temiz açılışta aynı 3 kontrol tekrar geçti |
| Projenin özel politikasının gecikme etkisi | Bu hafta ölçülmedi |

**Okuma sırası:** [Deney tasarımı](#paylaşımlı-linux-pilotu-tasarım-ve-ölçüm) · [Bulgular](#paylaşımlı-linux-pilotu-bulgular) · [Konuk doğrulaması](#yalıtılmış-qemu-konuğunda-örnek-politika) · [Yeniden üretim](#doğrulama-ve-yeniden-üretim)

## Rapor, sunum ve deney dosyaları

[Rapor PDF (9 sayfa)](Burak_Sanli_Hafta4_Rapor.pdf) · [Rapor metni](rapor.md) · [Sunum PDF (14 slayt)](Burak_Sanli_Hafta4_CPU_Zamanlama.pdf) · [Konuşma metni](sunum_metni.md)

[Paylaşımlı Linux arşivi](../../experiments/hafta4/2026-12-06-cloud/README.md) · [Yalıtılmış QEMU kanıtı](../../experiments/hafta4/2026-12-06-vm/README.md)

## İP1 kabul ölçütleri

2209/A önerisi, Bölüm 3.1, İP 1'i 1–4. haftalar için deney ortamı ve örnek politika doğrulaması olarak tanımlar. Kabul için özellik/araç/yetki kaydı, geri yüklenebilir VM ve üç başarılı yükleme, kaldırma ve dönüş denemesi gerekir. Bölüm 3.2, mevcut sistem uygun değilse ayrı misafir, uygun çekirdek yapılandırması ve aynı kaynak ağacındaki örneği öngörür. Paylaşımlı pilot bunların yerine geçmez. Ayrı misafir kaydı bu eksikliği ayrı bir deneyle ele alır. Aşama numarası proje sırasını, 6 Aralık arşivin gerçek tarihini gösterir.

| Plan / kabul | Paylaşımlı pilot | Ayrı QEMU misafiri |
|---|---|---|
| Ortam, yetki ve araç envanteri | Süreç kapsamıyla sınırlı | Çekirdek, BTF, yetki ve derleme kayıtlı |
| Ayrı ve geri yüklenebilir misafir | Yok | Disksiz RAM sistemi; temiz açılışa dönülebilir |
| Uygun sched_ext/BTF zinciri | Görünür değil | Yapılandırma, gerçek BTF ve örnek yükleme doğrulandı |
| Örnek politika ve varsayılana dönüş | Denenmedi: 0 doğrulanmış | Aynı açılışta 3/3 geçiş doğrulandı |
| Ana deney ölçüm sözleşmesi | Tek 500 ms karma pilot | İşlev kontrolü; gecikme ölçülmedi |
| Özel politika / varsayılan karşılaştırması | Karşılaştırma yok | Projeye özgü politika yüklenmedi |

Öneride seyrek karma yük için 20/10 ms, yoğun karma yük için 5/2 ms periyot; kısa iş için başlangıçta 500 µs süreç CPU zamanı hedefi ve gecikme koşusu başına en az 1.000 kısa iş öngörülür. Bu pilotta yalnız 20 ms ve iki işçi vardır; sabit iterasyonlar 500 µs CPU hedefi olarak kalibre edilmemiştir. 25 iş ana deney kabulünü karşılamaz. Önerideki gecikme ve ilerleme eşikleri ölçülmüş kazanım değildir.

## Paylaşımlı Linux pilotu: tasarım ve ölçüm

| Kayıt | Değer / gerekçe |
|---|---|
| Zaman ve sistem | 2026-12-06 22:43:50,694260 UTC; Linux 6.18.64, x86_64, Python 3.12.16 |
| CPU ve zamanlayıcı | İzin verilen 0–8 mantıksal CPU içinden CPU 0; süreçte SCHED_OTHER |
| Koşu türü | Sıradan kullanıcı, paylaşımlı bulut Linux; WSL veya ayrılmış misafir değil |
| Profil | W = 500 ms, P = 20 ms, 2 işçi; ön plan 2.000, işçi birimi 4.000 iterasyon |
| Saat ve birim | time.monotonic_ns(); ham değer ns, ms = ns / 1.000.000 |

**Sentetik yük.** Her birim n = 1'den başlar ve n ← (1664525 × n + 1013904223) mod 2³² adımını uygular. İşçi birimi bu döngünün 4.000 iterasyonluk parçasıdır; CPU-ms veya gerçek bir uygulamanın işlem hacmi değildir. Ön plan aynı döngünün 2.000 iterasyonunu çalıştırır. Affinity aynı mantıksal CPU'yu paylaştırır; CPU'yu sistemdeki başka faaliyete kapatmaz.

**Akış.** Ana süreç zamanlama sınıfı ve görünür sched_ext durumunu denetler, eski affinity maskesini kaydeder. Seçilen CPU'ya sabitlenir, fork ile işçileri başlatır. Borulardan hazır işaretlerini toplar; monoton saate 100 ms ekleyip ortak başlangıcı duyurur. Başlatma ve hazır olma pencere dışındadır. Ölçüm tamamlandığında sonuçlar borulardan alınır. Hata durumunda yaşayan işçiler sonlandırılır; finally eski affinity maskesini geri yükler. Bu scheduler geri dönüş deneyi değildir.

**Ön kontrol.** euid 1000, etkin yetki maskesi 0. CAP_BPF, CAP_PERFMON, CAP_SYS_ADMIN etkin değildi. /proc/config.gz: CONFIG_BPF=y, CONFIG_BPF_SYSCALL=y, CONFIG_BPF_JIT=n, CONFIG_DEBUG_INFO_BTF=n. CONFIG_SCHED_CLASS_EXT kayıtta yoktur; null değeri kapalı kabul edilmez. /sys/kernel/sched_ext/state ve /sys/kernel/btf/vmlinux süreçten görünmedi. gcc 14.2.0 ve pkg-config 1.8.1 bulundu. clang, bpftool, qemu-system-x86_64 ve qemu-img PATH'te yoktu; libbpf sürümü doğrulanmadı. unprivileged_bpf_disabled=0 tek başına sched_ext yükleme yetkisi kanıtı değildir.

### Sayaçlar, gecikmeler ve işçi ilerlemesi

**Geliş planı.** S başlangıç, E = S + W bitiş, P periyot. Planlı geliş tᵢ = S + iP ve tᵢ < E. Sunulan iş sayısı ⌈W/P⌉, bu pilotta 25'tir (0, 20, …, 480 ms). İlk gözlem sᵢ ≥ min(tᵢ + P, E) ise iş missed olur; gecikmiş gelişler için sıkıştırılmış iş kümesi çalıştırılmaz. Başlayabilen işin bitişi fᵢ ≤ E ise complete, fᵢ > E ise unfinished. Bir iş, sonraki gelişten sonra bitse de E'yi aşmazsa tamamlanmış sayılabilir. Kaçan iş sayısı klasik son-tarih ihlali ölçütü değildir.

**Gecikmeler.** Uyanma uᵢ = sᵢ − tᵢ; yanıt rᵢ = fᵢ − tᵢ. Uyanma paydası tamamlanan + bitmemiş işler; yanıt paydası yalnız tamamlanan işler. Kaçanda iki değer, bitmemişte yanıt null kalır. Uyanma, kernel runnable→running beklemesini doğrudan ölçmez; kullanıcı alanı göstergesidir. rᵢ − uᵢ hesap ve olası kesintileri içeren duvar zamanıdır, süreç CPU süresi değildir.

**Yüzdelik.** Yüzdelik sıra ⌈np/100⌉; değer sıralanan örneğin bu sıradaki elemanıdır (1 tabanlı nearest rank). 25 gözlemde p50 sıra 13, p95 sıra 24'tür. Boş örnek kümesinde null döner. Sunulan = tamamlanan + kaçan + bitmemiş eşitliği korunur; yüzdelikler bu sayaçlarla birlikte okunur.

**Arka plan.** j işçisinin pencere içi tamamlanmaları artan sıraya dizilir; başa S, sona E eklenir. Gⱼ, ardışık iki değer arasındaki en büyük farktır. Hiç birim bitirmeyen işçide Gⱼ = W; hiç işçi yoksa işçiler arası maksimum null. Bu arşiv, her arka plan biriminin damgasını saklamaz; Gⱼ değerleri işçi özetinden gelir ve yeniden hesaplanamaz.

**Koruma.** Okunabilir sched_ext durumu açık veya disabled dışında bir değer ise betik koşuyu reddeder. Yolun görünmemesi, hostta destek bulunmadığına veya durumun kapalı olduğuna pozitif kanıt değildir. Bu arşiv doğrulanmış kapalı A kolu değil, gözlenen SCHED_OTHER pilotudur.

## Paylaşımlı Linux pilotu: bulgular

### Ön plan yanıtı ve uyanma

| Ölçüt | Örnek | En küçük | p50 | p95 | En büyük |
|---|---:|---:|---:|---:|---:|
| Yanıt (ms) | 25 tamamlanan | 0,212788 | 0,216583 | 3,940184 | 7,906751 |
| Uyanma (ms) | 25 başlayan | 0,070794 | 0,073294 | 3,769842 | 7,753514 |

![Şekil 1. Planlanan gelişlere göre uyanma ve yanıt](grafikler/on_plan_zaman.png)

**Şekil 1.** Noktalar aynı planlı geliş için eşleşir. Yanıtın 1 ms'yi aştığı dört geliş: 0, 20, 60 ve 340 ms. 60 ms'deki en büyük yanıt ve uyanma 7,906751 ve 7,753514 ms; fark 0,153237 ms. Olayın gecikmesinin büyük kısmı ölçülen başlangıca kadar geçmiştir. Nedenin hangi çekirdek kararı, CPU kotası veya eşzamanlı host etkinliği olduğu bu kayıttan belirlenemez.

25 örnekte p95 ikinci en büyük değerdir. Tipik süreler medyan çevresinde toplansa da uç gözlemler p95'i yükseltir. 25/25 tamamlanma ve sıfır kayıp, daha uzun koşu için gecikme veya tamamlanma garantisi değildir.

### Arka plan ilerlemesi

| Birim | Tamamlanan döngü parçası | Pay | En uzun ilerlemesiz süre |
|---|---:|---:|---:|
| İşçi 0 | 830 | %50,73 | 6,272543 ms |
| İşçi 1 | 806 | %49,27 | 8,331485 ms |
| Koşu | 1.636 | %100,00 | 8,331485 ms (işçiler arası maksimum) |

![Şekil 2. İşçi bazında toplam ve en uzun ilerlemesiz süre](grafikler/arka_plan.png)

**Şekil 2.** Toplamlar yakın görünürken işçi 1'in en uzun aralığı 2,058942 ms daha uzundur. Fark tek pencerenin betimleyici gözlemidir ve adalet kanıtı değildir. Birim/saniye olarak 1.636 / 0,5 = 3.272, yalnız bu sentetik iş ve pencere için geçerlidir. Toplam üretim tek başına ilerlemesiz aralıkları gizler.

## Yalıtılmış QEMU konuğunda örnek politika

**Ortam.** 6 Aralık 2026 UTC 23:02:59'da QEMU 10.0.13 TCG ile Ubuntu 7.0.0-14-generic x86_64 misafiri başlatıldı (2 vCPU, 4.096 MiB RAM, ağ kartı ve kalıcı disk yok). Ayrı çekirdek ve initramfs, host çekirdek durumunu değiştirmeden başlatıldı. BPF, BPF_SYSCALL, BPF_JIT, SCHED_CLASS_EXT ve DEBUG_INFO_BTF ayarları y; gerçek /sys/kernel/btf/vmlinux dosyasının özeti seri çıktıda. Misafirin gerçek BTF'sine karşı Linux v7.0 kaynak ağacındaki değişmemiş scx_simple örneği; Clang 19, GCC, bpftool ve birlikte derlenen libbpf ile hazırlandı. Örnek yalnız misafirde scx_simple -f ile çalıştırıldı ve SIGTERM ile ayrıldı. Bu örnek “simple” adıyla kayıt olur ve projenin bütçe/yaşlandırma politikası değildir.

| Deneme | Başlangıç | Örnek yüklenince | Ayırınca |
|---|---|---|---|
| 1 | disabled; seq=0 | enabled; ops=simple; seq=1 | disabled; seq=1 |
| 2 | disabled; seq=1 | enabled; ops=simple; seq=2 | disabled; seq=2 |
| 3 | disabled; seq=2 | enabled; ops=simple; seq=3 | disabled; seq=3 |

**İşlev denetimi.** Her yüklemede çekirdek kaydı ve sysfs durumuna ek olarak eylem kontrolü kullanıldı: sabit SCHED_OTHER deneme sürecinde ext.enabled değeri örnek etkinken 1, ayırınca 0; 100.000 birim ilerleme ve 694140833 kontrol toplamı her iki durumda eşit. Bu, örnekten varsayılan sınıfın çalıştığı duruma dönüşü destekler. Süre veya adalet karşılaştırması yapmaz. Seri logtaki local/global sayıları görev yönlendirme gözlemidir; performans ölçüsü olarak kullanılmamıştır.

**Geri yükleme sınırı.** Misafir RAM'de çalışır; kapatıp aynı çekirdek/initramfs girdileriyle açmak temiz başlangıç sağlar. 23:03:15 UTC'de aynı initramfs ile soğuk açılışta enable_seq 0'dan başladı ve üç döngü yeniden geçti. Bu bir disk snapshot'ından geri dönüş değil, disksiz misafirin yeniden açılmasıdır. Paylaşımlı 500 ms pilotun ölçümleri bu misafire atfedilemez. VM kabulü ve stok örnek geçişleri ayrı kanıttır; projeye özgü çekirdek politikasının doğrulanması sonraki iş paketine aittir. Bkz. [VM deney paketi](../../experiments/hafta4/2026-12-06-vm/README.md) ve [seri konsol](../../experiments/hafta4/2026-12-06-vm/guest-trials.log).

## Doğrulama ve yeniden üretim

Arşivde make test 36/36 geçmiştir (0,306 s). Bu, o günkü paket sayısıdır. Hafta 4'e özgü beş kontrol:

| Test | Sınadığı davranış |
|---|---|
| test_counts_completed_missed_and_unfinished | Sahte monoton saatle üç durum, null alanları ve uyanma |
| test_gap_includes_first_and_last_interval | Pencere kenarları ve hiç ilerleme olmayan tam pencere |
| test_gap_rejects_outside_and_unsorted | Sıra dışı veya pencere dışı damganın reddi |
| test_percentile_nearest_rank | Boş, küçük ve 100 gözlemli örnekte doğru sıra |
| test_enabled_sched_ext_refused_before_affinity_change | Açık sched_ext görünüyorsa affinity öncesi durma |

Kök dizinde aşağıdaki komutlar pilotu veya belgeleri yeniden üretir. Yeni çalışma tarihli arşivi değiştirmez; results/hafta4 altına yazılır. Ortam değişirse gecikme sayılarının aynı kalması beklenmez.

```bash
make test
make kernel-check
make week4
# Aynı profili parametrelerle açıkça seçmek için:
python3 scripts/run_week4.py --window-ms 500 --period-ms 20 --workers 2
(cd experiments/hafta4/2026-12-06-cloud && sha256sum -c sha256sums.txt)
python3 -m pip install -r requirements-presentation.txt
python3 scripts/build_week4_materials.py
```

**Arşiv:** [Karma yük](../../experiments/hafta4/2026-12-06-cloud/mixed.json), [ön kontrol](../../experiments/hafta4/2026-12-06-cloud/preflight.json), [test günlüğü](../../experiments/hafta4/2026-12-06-cloud/tests.txt), [SHA-256](../../experiments/hafta4/2026-12-06-cloud/sha256sums.txt). Kayda giren ölçüm betiği özeti: b68e0f0eb081a0132fd630c5a0de02882d0108efc43dbd3a3d22f8f2f7990661. Grafikler, ham ön plan değerleri ve arka plan işçi özetlerinden hesaplanır.

Ayrı QEMU doğrulaması, seri günlüklerini yeniden çalıştırmadan kontrol eder:

```bash
(cd experiments/hafta4/2026-12-06-vm && \
  sha256sum -c sha256sums.txt && \
  python3 verify_traces.py guest-trials.log guest-cold-replay.log)
```

Konuğu yeniden önyüklemek için [yeniden üretim rehberindeki](../../experiments/hafta4/2026-12-06-vm/README.md#yeniden-üretim) ön koşulları izleyin; arşiv dizini dışında `bootstrap.sh` ve `run-vm.sh` çalıştırılır. Yayımlanmış paket sürümleri değişebilir.

## Sınırlılıklar ve İP1 kararı

**İç ve dış geçerlilik.** Tek 500 ms pencerenin 25 işi, 25 bağımsız koşu değildir. Aksi yorum sözde tekrar üretir. Affinity; cgroup kotası, host etkinliği, CPU frekansı veya çekirdek parametrelerini kontrol etmez. Kullanıcı alanı ve Python ölçüm maliyeti sonuca dahildir. Sabit iterasyon, farklı ortamda aynı süreç CPU süresini garanti etmez. Ham arka plan zaman serisi ve çekirdek yürütme izi olmadığından uç gözlemin nedeni ve ilerlemenin tam çizgisi çıkartılamaz.

**Seçim etkisi.** Tamamlananlar üzerinde p95, kaçan ve bitmemiş iş artarken düşebilir. Bu yüzden tamamlama oranı, durum sayaçları, yüzdelik paydaları ve işçi bazında ilerleme birlikte kaydedilmelidir. Eksik gecikmeler sıfır sayılamaz.

**Karar.** Paylaşımlı pilot ölçüm düzeneğinin çalışırlığını, ayrı QEMU misafiri ise özgün İP 1'in örnek politika ve varsayılana dönüş ölçütünü gösterdi. Bunlar ayrı deneylerdir. Sonraki adım, aynı destekli altyapıda projeye özgü politika ve göreve özgü işlev testleridir. Özel politikanın kazancı veya adaleti ancak kalibre edilmiş, eşlenmiş gerçek karşılaştırmayla değerlendirilebilir. Pilot ana veri setine otomatik olarak eklenmez.

**Birincil kaynaklar ve depo kayıtları**

- [2209/A Araştırma Önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), Bölüm 2/Çizelge 4, Bölüm 3.1–3.2 (İP 1 ve risk planı).
- [Hafta 2: değerlendirme](../hafta2/degerlendirme_ve_sonraki_adimlar.md), [Hafta 3: izlenebilir model](../hafta3/README.md).
- [Linux Kernel: sched_ext](https://docs.kernel.org/scheduler/sched-ext.html), özellik ve ayrılma bağlamı.
- [Ölçüm betiği](../../scripts/run_week4.py), [ön kontrol](../../scripts/check_kernel_support.py), [test sözleşmesi](../../tests/test_week4.py), [6 Aralık arşivi](../../experiments/hafta4/2026-12-06-cloud/README.md).

[← Hafta 3](../hafta3/README.md) · [Haftalık dizin](../README.md) · [Hafta 5 →](../hafta5/README.md)
