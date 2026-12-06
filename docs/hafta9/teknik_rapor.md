# Hafta 9 | İlk sched_ext prototipinin işlevsel doğrulaması

**Harran Üniversitesi • Bilgisayar Mühendisliği • Bitirme Projesi**

**Burak Şanlı (210504018) • Danışman: Prof. Dr. Dursun Akaslan**

**Arşiv tarihi:** 6 Aralık 2026 UTC • **İş paketi:** İP 3 başlangıcı, çekirdek prototipi

## 1. Öz ve araştırma sorusu

2209/A araştırma önerisinin İP 3'ü, 9–14. haftalarda çalışır çekirdek politikası ve işlevsel doğrulama öngörür. Hafta 9 bu paketin ilk çalışan prototipini gösterir. P0; q=4 ms, W=20 ms, B=8 ms, A=20 ms ile önceki modelin geliştirme referansıdır. Hafta 7'nin model taramasında uygun kazanan belirlenmemiştir. P0 burada karşılaştırmalı kazanç iddiası olmadan, Linux 7.0.0-14-generic misafirinde özel bir BPF zamanlayıcısı olarak çalıştırılmıştır.

**Araştırma sorusu.** Ayrı, tek vCPU'lu bir misafirde iki sınıflı özel sched_ext prototipi yüklenebilir, yalnız açıkça katılan süreçlere uygulanabilir, kısa işlerin ilerlemesi ve politika kararları gözlenebilir, normal ayrılmadan sonra aynı katılımcı ilerlemeyi sürdürebilir mi?

**Sonuç.** İki soğuk açılışta üçer döngü, toplam altı yükleme ve aynı PID geri dönüşü doğrulandı. Üç katılımcı işin her biri döngü başına 16.000.000 adım tamamladı (18 tamamlanma). Üç sıradan iş ölçümü, her döngüde sırasıyla yükleme öncesi, politika etkinken ve ayrılma sonrasında ext.enabled=0 gösterdi. Sınıfa göre ilerleme, bütçe, tercih ve arka plan yaşlandırma olayları sayaçlarda görüldü.

**Ayrım.** Hafta 4'ün çekirdek kabulünde değişmemiş Linux scx_simple örneği kullanılmıştı. Hafta 9'un kimliği kernel_cpu_p0 ve geliştirilen karar kodu farklıdır. Bu, projenin ilk çalıştırılan özel prototipidir; daha kapsamlı İP 3 kabulünü (en az 25 senaryo; görev ilerlemesi ve geri dönüş belgeleri) tek başına tamamlamaz.

## 2. İzolasyon, çekirdek ve derleme zinciri

| Bileşen | Kayıt |
|---|---|
| Ayrı misafir | QEMU 10.0.13, tek iş parçacıklı TCG, Q35, 1 vCPU, 4096 MiB |
| Önyükleme | Ubuntu 7.0.0-14-generic, x86_64, disk yazımı yok; BusyBox initramfs |
| Bağlantı | Ağ kartı yok; kalıcı disk veya host dizini paylaşımı yok |
| BTF ve yapılandırma | BPF, BPF_SYSCALL, BPF_JIT, SCHED_CLASS_EXT, DEBUG_INFO_BTF = y; vmlinux BTF özeti kaydedildi |
| Derleme | Linux v7.0 başlıkları, gerçek misafir BTF, Clang 19.1.7 BPF v3, bpftool 7.5.0, GCC 14.2.0 |
| Bağlama | Yükleyici v7.0 ağacındaki libbpf 1.7.0; bpftool kendi libbpf sürümünü 1.5 bildirir |
| Özel BPF nesnesi | Linux BPF ELF; struct_ops, haritalar ve BTF bölümleri build.txt içinde |

**Yalıtım.** Önyükleme argümanında bu deneyin işaretçisi, Q35 DMI ve CPU possible=0 beklenir. Yükleyici bu şartlar yoksa libbpf çağırmadan 78 döndürür; hostta yapılan tek yükleyici çalıştırması bu reddi doğruladı. Emülatör komutu ağ kartı, disk ve paylaşılan host dizini eklemez. Hostta ayrı BPF bağlama, sudo veya politika değişikliği yoktur. İşaretçi kontrolü kazara yüklemeyi önler; güvenlik sınırı olarak düşünülmez.

**Ölçüm birimi.** Nano saniye tabanlı parametreler Linux çekirdeğindeki monoton saati ve zaman dilimi isteğini tanımlar. TCG misafirindeki geçen zaman, performans kıyaslaması için toplanmadı. UTC saatleri iki açılışı izlemek için kullanıldı; sayaçlar mutlak süre kazanımı göstermez.

## 3. Çekirdek karar kuralı ve kapsam

**Katılım.** SCX_OPS_SWITCH_PARTIAL kullanılır. Yalnız SCHED_EXT isteyen işler prototipe gelir. Testte nice≤0 etkileşimli, nice>0 arka plan olarak seçilir; Linux 7.0 hedef çekirdeğinde prototip bunu static_prio≤120 eşlemesiyle yapar. Bu, üretimde bir işin etkileşimliliğini otomatik sınıflandıran yöntem değildir. İki FIFO dispatch kuyruğu ve BPF task storage, sıra başlarına ait giriş zamanını ve çalışan görevin başlangıcını tutar.

| Sıra | Karar | Uygulama |
|---|---|---|
| 1 | Kuyruklar boş | İş sevk etme |
| 2 | Tek sınıf | Eldeki sınıfı çalıştır; boş sınıf için CPU bekletme |
| 3 | İki sınıf, bir sıra başı A'ya ulaştı | En uzun bekleyen sıra başı; eşit zaman damgasında etkileşimli |
| 4 | İki sınıf, yaşlandırma yok, tercih bütçesi var | Etkileşimli sırayı sevk et |
| 5 | İki sınıf, yaşlandırma yok, bütçe kalmamış | Arka plan sırayı sevk et |

**Bütçe.** Monoton saatte pencere indeksi ⌊t/W⌋. Değiştiğinde hesap sıfırlanır. Etkileşimli görevin running ile stopping arasındaki [s,t] aralığının yalnız t'nin bulunduğu pencereyle kesişimi hesaba katılır: max(0, t−max(s, ⌊t/W⌋W)). Kalan tercih = max(0, B−hesap). Böylece geçmiş pencerenin payı yeni pencereye devredilmez. charged_ns yalnız bu kesilen aralıkların toplamıdır; süreç CPU zamanı, tam pencere tüketimi veya zamanlayıcının gücüyle sağlanan hız değildir.

**Modelden fark.** q=4 ms kuyrukta istenen dilimdir. Bütçe ve yaş, sonraki sevk noktasında denetlenir; modeldeki gibi bütçe tam tükendiğinde dilimi ortadan kesen kural yoktur. Kuantum kesintileri, çekirdek geri dönüş kararları, yerel sevk ve TCG etkileri birebir C modelindeki slotlar değildir. Bu sebeple çekirdek doğrudan eşdeğerliği veya sert kota ileri sürülmez.

## 4. İşlevsel deney ve doğrulama ölçütleri

İki açılış aynı çekirdek ve initramfs karmalarına sahiptir. Her açılış, state=disabled ve enable_seq=0 ile başlar. Üç döngüde prosedür sırayla tekrarlanır:

1. Sıradan süreçte policy=0 (SCHED_OTHER), ext.enabled=0 ve belirlenmiş hesap doğrulanır.
2. Yükleyici çalıştırılır; state=enabled, root/ops=kernel_cpu_p0, çekirdek partial bildirimi ve enable_seq artışı gözlenir.
3. Sıradan süreç aynı koşullarda ileri giderken, üç açık katılımcı policy=7 ve ext.enabled=1 ile ayrı ayrı 16.000.000 adım bitirir.
4. Uzun ömürlü test süreci policy=7 ile ilk 16.000.000 adımı bitirir; PID ve ext.enabled=1 kaydedilir. Süreç sinyal beklentisinde tutulur.
5. Yükleyici SIGTERM ile normal ayrılır; çekirdek unregistered, state=disabled ve enable_seq değerinin değişmediğini gösterir. Aynı PID'ye devam sinyali verilir.
6. Aynı PID policy=7 isteğini koruyup ext.enabled=0 iken ikinci 16.000.000 adımı bitirir. Ayrı SCHED_OTHER testinin de ilerlemesi doğrulanır.

**Bağımsız kontrol toplamı.** Yük, nₖ₊₁=(1664525·nₖ+1013904223) mod 2³². Üç kısa işin başlangıçları 1, 2, 3; beklenen sonlar 1428341761, 1001018370, 573694979. Yaşayan PID başlangıç 9'dan ilk bölüm sonunda 2304721929, ikinci bölüm sonunda 2231273481 değerine ulaşır. Arşiv denetleyicisi aynı sonucu bağımsız afin üs alma yöntemiyle hesaplar.

**Normal geri dönüş.** Linux belgelerine göre yüklü BPF politika yokken SCHED_EXT isteği, adil sınıfta yürütülür. Sadece policy=7 sonucuna bakmak üyeliği kanıtlamaz; ext.enabled ve aynı PID ile fiilî ilerleme esas alınır. SIGKILL, watchdog veya arıza enjeksiyonu bu protokolde yoktur.

## 5. Bulgular: iki açılış, altı tam döngü

| Misafir açılışı | UTC | Geçen döngü | Üç işlik grup |
|---|---|---:|---:|
| A | 23:18:59–23:19:09 | 3/3 | 9 tamamlanma |
| B, temiz tekrar | 23:19:09–23:19:19 | 3/3 | 9 tamamlanma |
| Toplam | 6 Aralık 2026 UTC | 6/6 aynı PID geri döndü | 18 tamamlanma |

![Şekil 1. Her döngüde aynı katılımcı için gerçek sched_ext üyeliği](grafikler/geri_donus.png)

Her açılış içinde enable_seq 0→1→2→3, her ayrıma karşı aynı değer. Katılımcı PID'leri A açılışında 153, 238, 323; B açılışında 151, 236, 323 olarak gözlendi. PID eşitliği yalnız bir döngü içindeki bağlı/ayrılmış çift için anlamlıdır; iki ayrı açılışta aynı sayı aynı süreç değildir. Altı eşleşmede de 1→0 geçişi ve iki farklı doğru kontrol toplamı bulundu. Yeni SCHED_OTHER süreçlerinin ilerlemesi, bu aynı-PID kanıtına ilavedir.

**Okuma.** Açılış süresi zamanlayıcı gecikmesi değildir. Özel politika yokken ve varken aynı kısa hesap çalıştırılmış olsa da çalışma süreleri bir karşılaştırma protokolünde toplanmamıştır. Düzeneğin amacı sadece aynı iş hacminin tamamlanmasını ve politika kapsamını doğrulamaktır.

## 6. Bulgular: karar sayaçları ve yorum sınırı

| Açılış / döngü | Etkileşimli tercih | Bütçe ile arka plan | Arka plan yaşlandırma | run_i / run_b |
|---|---:|---:|---:|---:|
| A1 | 6 | 1 | 1 | 24 / 26 |
| A2 | 0 | 0 | 0 | 14 / 26 |
| A3 | 0 | 0 | 0 | 16 / 27 |
| B1 | 9 | 1 | 1 | 25 / 31 |
| B2 | 5 | 2 | 0 | 22 / 24 |
| B3 | 1 | 0 | 0 | 19 / 23 |
| Toplam | 21 | 4 | 2 | 120 / 157 |

![Şekil 2. Üç gözlenen karar türü; başarı yüzdesi veya karşılaştırmalı süre değil](grafikler/kararlar.png)

Karar sayaçları yalnız başarılı özel kuyruk→yerel kuyruk aktarımlarını sayar. running callback'leri sayılır; bunlar ayrı iş, tam kuantum veya yeni kuyruk seçimi değildir. Yaşlandırmada arka plan dalı iki kez; etkileşimli yaşlandırma dalı bu altı döngüde sıfır kez görülmüştür. İkincisinin seçim kuralı saf C sınamasında denetlendi, canlı çekirdek kapsamı olarak sayılmaz.

A2 ve A3'te üç rekabet kararı görünmemesi, işlerin aynı anda iki kuyrukta olmasının garanti edilmemesinden ve emüle zaman/geliş sırasından etkilenebilir. Bu farkları belirli bir mekanizmaya nedensel olarak atayamıyoruz. Her döngüde iki sınıfta enqueue ve running sayacı pozitif ve tamamlama kontrolleri geçer.

## 7. Doğrulama, yeniden üretim ve kaynaklar

**Saf C ortak sözleşme.** 13 assertion; boş/tek sınıf, tercih, sıfır bütçe, yaşlandırma, eşit yaş, pencere kesişimi ve geçersiz süre sınırlarını doğrular. Kaynak başlığı hem BPF programında hem testte aynıdır. Dokuz Hafta 9 test yöntemi; arşivi ve yürütüm sonuçlarını okuyup bozulan PID, checksum, sınıf, gerçek ext durumu, kimlik ve hash kayıtlarını reddeder. Çalışma anındaki birleşik pakette 70 test geçti. Bu sayılar önerinin “en az 25 çekirdek senaryosu” maddesine denk değildir.

**Arşiv.** [Girdi/envanter](../../experiments/hafta9/2026-12-06-guest/inputs.json), [ELF/derleme](../../experiments/hafta9/2026-12-06-guest/build.txt), [A konsolu](../../experiments/hafta9/2026-12-06-guest/guest-a.log), [B konsolu](../../experiments/hafta9/2026-12-06-guest/guest-b.log), [özet](../../experiments/hafta9/2026-12-06-guest/summary.json), [testler](../../experiments/hafta9/2026-12-06-guest/tests.txt). Derleme tarifleri ve yükleme ancak ayrı QEMU düzeni için geçerlidir; arşiv doğrulama hostta salt okunurdur.

```bash
make test
python3 scripts/verify_week9_guest.py experiments/hafta9/2026-12-06-guest
python3 scripts/build_week9_materials.py
```

Yeni gerçek misafir yürütümü için [izole yeniden üretim tarifini](../../experiments/hafta9/2026-12-06-guest/README.md) izleyin. QEMU ve kapalı ağ/disk düzeni koşucuda tanımlıdır; girdi/çıktı hash'leri saklanır.

**Kaynaklar.** [2209/A araştırma önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), §2 ve §3.1, İP 3; [Linux sched_ext dokümantasyonu](https://docs.kernel.org/scheduler/sched-ext.html), partial switch ve normal ayrılma; [Linux v7.0 sched_ext örnekleri](https://github.com/torvalds/linux/tree/v7.0/tools/sched_ext); [Hafta 7 model referansı](../hafta7/README.md).

## 8. Geçerlilik, eksikler ve bir sonraki karar

**İç geçerlilik.** İki ardışık soğuk açılış temiz durumu tekrarlar; rastgele A/B veya performans örneklemi değildir. Monoton duvar zamanı çalışan görevin süresine yakın bir kontrol girdisidir, gerçek süreç CPU saati veya platformlar arası kıyas ölçüsü değildir. Sınıf eşlemesi yalnız nice ve test işlerine dayanır. Aynı misafirin normal ayrılma testi, beklenmedik arıza ve kaybolan ilerleme hallerini kapsamaz.

**Dış geçerlilik.** Tek vCPU ile DSQ başı ve pencere hesabı sınanmıştır. Birden fazla CPU, CPU sıcak takma/çıkarma, göç, affinity çakışması, I/O ağırlıklı yük, cgroup önceliği veya diğer Ubuntu çekirdek sürümleri doğrulanmadı. Loader daha büyük CPU uzayını reddeder. Yaşlandırmanın yalnız kuyruk başında ve karar noktasında çalışması açlık üst sınırı değildir.

**İP 3 kararı.** İlk özel politika ve kontrollü normal dönüş gerçekten çalıştı. Sonraki iş, çekirdek olaylarıyla test matrisi genişletmek, özel katılımcı durumu ve sayaç tutarlılığını hata senaryolarında sınamak, aynı misafir içinde 25 senaryo hedefine doğru ilerlemektir. Modeldeki bütçe kesme noktasının çekirdeğe eşdeğer biçimde taşınması ayrı tasarım ve ölçüm konusudur. Performans çalışması ancak işlev ve güvenli dönüş kabulü genişletildikten sonra ele alınır.
