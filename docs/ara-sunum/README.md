# Ara Sunum

**Linux Kernel Sunum Ara Sunum Çalışması · 1–15. haftalar**  
**Konu:** Linux çekirdeğinde x86-64 işlemci yönetimi ve gecikme odaklı CPU zamanlama  
**Öğrenci:** Burak Şanlı · 210504018 · Harran Üniversitesi Bilgisayar Mühendisliği  
**Danışman:** Prof. Dr. Dursun Akaslan

[**PowerPoint (.pptx)**](210504018_BurakSanli_CPU.pptx) · [**PDF**](210504018_BurakSanli_CPU.pdf) · [Haftalık belge dizini](../belge-dizini.md)

Bu sayfa, 15 slaytlık sunumun yazılı teknik karşılığıdır. Sıra donanımdan başlar: Linux işlemciyi nasıl bulur, çalıştırır ve yönetir? Ardından dönemin bireysel katkısı olan P0 zamanlama politikası, uygulamalı kanıt ve deney sonuçları gelir. Bu çalışma bütün bir işletim sistemi yazımı değil; mevcut Linux zamanlama altyapısında sınırları tanımlanmış bir CPU politikası geliştirme çalışmasıdır.

## 01–02 · Konu ve araştırma sorusu

x86-64 CPU komutları yürütür; çekirdek ise çalıştırılabilir görevlerin hangi mantıksal CPU’ya, ne zaman yerleştirileceğini belirler. Araştırma sorusu: **Kısa işlerin uyanma gecikmesini azaltırken arka plan işlerinin ilerlemesini koruyabilir miyiz?** Bir işin daha hızlı başlaması tek başına yeterli değildir; tamamlanmayan işler veya gerileyen arka plan da ölçülmelidir.

## 03 · İşlemci mimarisi ve Linux topolojisi

Paket, fiziksel çekirdek, mantıksal CPU ve NUMA düğümü aynı şey değildir. Bir fiziksel çekirdek SMT ile birden fazla mantıksal CPU sunabilir; bunlar bazı yürütme kaynaklarını paylaşır. Linux görevleri mantıksal CPU’lara planlar, yerleştirme kararında topolojiyi dikkate alabilir. NUMA düğümü CPU–bellek yakınlığıyla ilgilidir. QEMU’da görünen topoloji, konuğun gördüğü sanal topolojidir; fiziksel bilgisayar hakkında sonuç çıkarılmaz.

## 04 · x86-64 komutunun yürütülmesi

İşlemci, komut adresindeki veriyi getirir, kodunu çözer, uygun yürütme kaynaklarına gönderir ve mimari sonucu işler. Bellek erişiminde MMU sanal adresi çevirir; TLB bu çevirilerin önbelleğidir. Çekirdek tek tek komut yürütmez: çalıştırılacak görevi, adres uzayını, yetkileri ve kesme/hata işleyicilerini hazırlar. Geçersiz ya da hazır olmayan bir eşleme, sayfa hatası yoluyla denetimi çekirdeğe döndürebilir.

## 05 · Firmware’den Linux CPU aygıtına

**ACPI MADT → x86 tanıma → SMP başlatma → Linux CPU kaydı.** Firmware’in MADT tablosu işlemci/APIC girdilerini ve kesme altyapısını bildirir. x86 çekirdek kodu, CPUID özellikleri ve topoloji bilgileriyle mimari görünümü oluşturur. Açılış CPU’su ikincil işlemcileri devreye alır; Linux, mümkün, mevcut ve çevrimiçi CPU kümelerini ayrı izler. Bu durumlar `/sys/devices/system/cpu/` üzerinden incelenebilir.

## 06 · Zamanlayıcı alt sistemi: uyanmadan bağlam değişimine

Bir olay bekleyen görevi uyandırdığında `try_to_wake_up()` yolu görevi çalıştırılabilir hâle getirir. CPU yakınlık maskesi yerleştirilebileceği işlemcileri sınırlar; görev ilgili CPU’nun çalıştırma kuyruğuna alınır. Zamanlama noktasında `__schedule()` uygun sınıftan görevi seçer. Görev değişirse `context_switch()` mimariye özgü yürütme bağlamını devreye sokar. **Kesme bir olayı bildirir; tek başına “başka görev çalıştı” anlamına gelmez.**

## 07 · Aygıt sürücüleri: CPUFreq ve CPUIdle

CPUFreq, işlemcinin performans düzeyinin yönetildiği altyapıdır. Desteklenen platformlarda `intel_pstate` veya `amd-pstate`; bazı platformlarda `acpi-cpufreq` gibi sürücüler kullanılır. CPUIdle ise boşta kalma durumlarını yönetir; örnek sürücüler `intel_idle` ve `acpi_idle`’dır. Sürücü, hangi durumların kullanılabilir olduğunu bildirir; uygun durumda governor seçim yapar. CPU’yu başlatan mimari kod, çalışan görevi seçen zamanlayıcı ve güç durumunu yöneten sürücü farklı katmanlardır.

## 08 · Kernel–donanım iletişimi

- **CPUID:** Mimari özellik ve topoloji bilgisi okur.
- **MSR:** Uygun işlemcilerde ayrıcalıklı kontrol ve performans yazmaçlarına erişim sağlar.
- **Local APIC / IPI:** Kesme iletimi ve CPU’lar arası bildirim sağlar. xAPIC ve x2APIC erişim biçimleri farklıdır.
- **CR3 / TLB:** Çekirdek adres uzayı bağlamını yönetir; PCID desteklendiğinde çevirileri ayırt etmeye yardımcı olur.

CPU bir PCI çevre birimi gibi keşfedilmez; erişim mimari komutlara, yazmaçlara ve platformun sağladığı yapılara dayanır.

## 09 · Kesme, zaman kaynağı, bellek ve DMA

APIC, kesmeyi hedef CPU’ya iletir; CPU, IDT’deki giriş üzerinden çekirdek işleyicisine geçer. **Clocksource** zamanı okumak, **clockevent** ileri bir zamanda olay üretmek içindir. Örneğin TSC zaman kaynağı olabilirken yerel APIC zamanlayıcısı bir olay üretebilir. DMA, çevre biriminin bellekle veri taşımasına yarar; CPU algılaması veya sıradaki görevin seçimi değildir. Sunumdaki terminal deneyi DMA, fiziksel zamanlayıcı ya da görev göç süresi ölçümü yapmaz.

## 10 · Linux kaynak kodu ve P0’ın bağlandığı yer

| İşlev | İncelenecek kod |
| --- | --- |
| İkincil CPU açılışı ve genel yaşam döngüsü | [`arch/x86/kernel/smpboot.c`](https://github.com/torvalds/linux/blob/v7.0/arch/x86/kernel/smpboot.c), [`kernel/cpu.c`](https://github.com/torvalds/linux/blob/v7.0/kernel/cpu.c) |
| Uyanma, seçim, bağlam değişimi ve fair sınıf | [`kernel/sched/core.c`](https://github.com/torvalds/linux/blob/v7.0/kernel/sched/core.c), [`kernel/sched/fair.c`](https://github.com/torvalds/linux/blob/v7.0/kernel/sched/fair.c) |
| CPUFreq sürücüsünün kaydı | [`drivers/cpufreq/intel_pstate.c`](https://github.com/torvalds/linux/blob/v7.0/drivers/cpufreq/intel_pstate.c) |
| Bireysel P0 prototipi | [`kcpu_p0.bpf.c`](../../src/hafta9/kcpu_p0.bpf.c), [Hafta 12: karar sözleşmesi](../hafta12/README.md) |

P0 bir `.ko` donanım sürücüsü değildir. Kullanıcı alanı yükleyicisi, BPF `struct_ops` politikasını `sched_ext` altyapısına bağlar. `enqueue` görevi iki dağıtım kuyruğundan (DSQ) birine 4 ms dilimle yerleştirir; prototipte `nice ≤ 0` etkileşimli sınıfı seçer. `dispatch`, 20 ms yaşlandırma ve 20 ms pencere içindeki 8 ms tercih bütçesini değerlendirir. `running` başlangıcı kaydeder, `stopping` pencereyle kesişen çalışma süresini hesaplar. Bu tercih bütçesi sert bir CPU kotası değildir; yalnız bir kuyruk doluysa prototip boşta beklemeyi zorlamaz.

## 11 · Uygulamalı Linux incelemesi

Sunumdaki uygulama 17 Aralık 2026’da **QEMU q35/TCG, x86-64 Linux 7.0.0-14-generic, iki sanal CPU** ile yapıldı. Açılış mesajlarında ACPI MADT’nin kullanıldığı ve çekirdeğin iki CPU’yu başlattığı görüldü. Sysfs iki CPU’yu çevrimiçi gösterdi; aynı sürecin izinli CPU maskesinin `taskset` ile önce CPU 1’e, sonra CPU 0’a daraldığı `/proc` üzerinden doğrulandı. Bu gözlem izinli maskeyi kanıtlar, görevin fiilen hangi anda çalıştığını veya göç gecikmesini ölçmez. Seçili gerçek terminal çıktıları **sunumun 11. slaydında** yer alır.

## 12 · Performans sonucu ve güvenli test

Hafta 15’in QEMU A/B pilotu, aynı konukta iki temiz açılış ve sekiz eşlenmiş çiftten oluşur. Her kolda 240/240 iş tamamlandı. Uyanma gecikmesi, planlanan gelişten çalışmanın başlangıcına kadar geçen süredir.

| Ölçü | Sonuç |
| --- | ---: |
| Varsayılan Linux uyanma P95 medyanı | **0,939 ms** |
| P0 uyanma P95 medyanı | **4,743 ms** |
| Eşlenmiş farkların medyanı (P0 − stok) | **+3,714 ms** |
| P0 P95’inin daha yüksek olduğu çiftler | **8/8** |

Son satırdaki eşlenmiş fark ayrı ayrı çiftlerden hesaplanır; tablodaki iki medyanın farkıyla aynı olmak zorunda değildir. **A/A**, P0 yüklenmeden yapılan ayrı stok serileridir; uyanma P95’inin göreli mutlak çift farkında P90 değerleri %37,9 ve %32,4’tür. Bu ölçüler değişkenliği gösterir, hız farkının nedenini tek başına açıklamaz. A/B koşusu tek vCPU, tek sentetik yük ve kısa gözlem penceresiyle sınırlıdır. Yükleyici durması ve stok sınıfa dönüş ayrı işlevsel deneylerde incelendi. BPF doğrulaması performans garantisi vermez; canlı politika ana sistem yerine yalıtılmış QEMU konuğunda denendi.

## 13 · EEVDF, sched_ext ve 15 haftalık kanıt zinciri

EEVDF, Linux’un fair sınıfında uygun görevler arasında sanal son tarihe göre seçim yapar. `sched_ext`, BPF ile ayrı bir politika denemeyi sağlayan mekanizmadır. P0’da açık `SCHED_EXT` katılımı kullanılır; bütün sistemin varsayılan politikası olarak değerlendirilmez.

| Hafta | Yapılan çalışma |
| --- | --- |
| [01](../hafta1/README.md) | Araştırma sorusu, kapsam, gecikme ve arka plan ölçütleri. |
| [02](../hafta2/README.md) | C prototipi ve başlangıç Linux gözlemi. |
| [03](../hafta3/README.md) | Karar izi ve zamanlama parametrelerinin ilk pilotu. |
| [04](../hafta4/README.md) | Sabit pencereli Linux ölçümü; 25/25 iş tamamlandı, yanıt P95’i 3,940 ms. |
| [05](../hafta5/README.md) | Model kapsamı, 21 politika koşusu ve stok A/A kontrolü. |
| [06](../hafta6/README.md) | C modelinde 9.216 çalıştırmayla sınır denetimi. |
| [07](../hafta7/README.md) | Görülmemiş yüklerde 84 model ve referans koşusu, parametre ödünleşimleri. |
| [08](../hafta8/README.md) | Faz duyarlılığı ve yük baskısı: 150 ana, 30 doğrulama vakası. |
| [09](../hafta9/README.md) | İlk çalışır `sched_ext` prototipi; iki açılışta altı normal döngü. |
| [10](../hafta10/README.md) | Yükleyici kaybında stok politikaya dönüş: 4 TERM ve 4 KILL. |
| [11](../hafta11/README.md) | Duraklatma sonrası aynı PID ve `enable_seq` ile iki devam gözlemi; dört TERM geri dönüşü. |
| [12](../hafta12/README.md) | Karar sözleşmesi: bağımsız oracle ile 1.632/1.632 sınır vakası. |
| [13](../hafta13/README.md) | Model–prototip karşı örnekleri: beş uyum, dört ayrışma tanığı. |
| [14](../hafta14/README.md) | 25 farklı faz × nice hücresi, iki açılışta toplam 50 işlevsel gözlem. |
| [15](../hafta15/README.md) | İki ayrı stok A/A serisi ve ayrı bir sekiz çiftli QEMU A/B pilotu. |

## 14 · Sonuç ve sonraki deney

P0’ın Linux’a bağlanması, görevlerin ilerlemesi, belirli sınır kararları ve geri dönüş yolları işlevsel olarak sınandı. **İlk A/B pilotu P0’ın hız hedefini desteklemedi.** Sonraki karşılaştırmada hedef ortamda A/A ile oynaklık ölçülmeli, daha çok eşlenmiş tekrar ve farklı iş yükleri kullanılmalı; kaçan istekler ve arka plan ilerlemesi de raporlanmalı. Önceden belirlenen ölçütler birlikte değerlendirilir: **P0/stok uyanma P95 ≤ 0,80** ve **P0/stok arka plan ilerlemesi ≥ 0,90**. Bunlar elde edilmiş sonuçlar değil, kabul hedefleridir.

## 15 · Kaynakça ve teslim

- [Linux Kernel: x86 Topology](https://docs.kernel.org/arch/x86/topology.html)
- [Linux Kernel: CPU hotplug](https://docs.kernel.org/core-api/cpu_hotplug.html)
- [Torvalds ve katkıcılar: Linux v7.0 kaynak kodu](https://github.com/torvalds/linux/tree/v7.0)
- [Linux Kernel: EEVDF Scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html)
- [Linux Kernel: Extensible Scheduler Class](https://docs.kernel.org/scheduler/sched-ext.html)
- [Linux Kernel: CPU Performance Scaling](https://docs.kernel.org/admin-guide/pm/cpufreq.html)
- [Linux Kernel: CPU Idle Time Management](https://docs.kernel.org/admin-guide/pm/cpuidle.html)
- [Burak Şanlı: Kernel_CPU, 1–15. hafta arşivi](https://github.com/sanlibrk/Kernel_CPU/blob/main/docs/belge-dizini.md)
- [Burak Şanlı: Hafta 15 A/B ham deneyleri](https://github.com/sanlibrk/Kernel_CPU/tree/main/experiments/hafta15/2026-12-13-guest)
- [Intel: Intel 64 and IA-32 Architectures SDM](https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html)
- [I. Stoica ve H. Abdel-Wahab: EEVDF](https://people.eecs.berkeley.edu/~istoica/papers/eevdf-tr-95.pdf)

Kaynak erişimi: **17 Aralık 2026**. [A/B ham deneyleri](../../experiments/hafta15/2026-12-13-guest/) · [Çalıştırma rehberi](../hafta11-15-calistirma.md).

**Teslim:** 15 slayt, aynı içerikle PPTX ve PDF. PowerPoint’te yaklaşık 10,5 dakikalık konuşmacı notları bulunur. **UZEM son teslim: 25 Aralık 2026, 23.59 (TSİ).**
