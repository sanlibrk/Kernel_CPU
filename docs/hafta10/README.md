# Hafta 10 — Yükleyici kaybı ve güvenli geri dönüş

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Önceki hafta](../hafta9/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_10_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · Harran Üniversitesi Bilgisayar Mühendisliği**

**Danışman: Prof. Dr. Dursun Akaslan · İP3 · Sinyalle kapanma, görev ilerlemesi ve yeniden bağlama · 6 Aralık 2026 UTC**

## Bir bakışta

Değiştirilmemiş kernel_cpu_p0 üzerinde iki temiz QEMU açılışında **4 normal ve 4 zorunlu kapanma** doğrulandı. Sekiz gözlemci aynı PID ile varsayılan sınıfta ikinci iş parçasını tamamladı. Dört zorunlu kapanmanın her birinden sonra koşucunun başlattığı yeni yükleyici tekrar bağlandı. 24 kısa katılımcı iş tamamlandı; kesinti süresi veya gecikme kazancı ölçülmedi.

## İçindekiler

- [1. Araştırma sorusu ve hipotez](#bolum-1)
- [2. Deney ortamı ve değiştirilmeyen parçalar](#bolum-2)
- [3. Deney matrisi ve önceden tanımlı kabul koşulları](#bolum-3)
- [4. Bulgular: iki temiz açılış, sekiz başarılı döngü](#bolum-4)
- [5. Kanıtın yorumlanması ve karşı açıklamalar](#bolum-5)
- [6. Bağımsız arşiv denetimi ve hata enjeksiyonu](#bolum-6)
- [7. Sınırlamalar, yeniden üretim ve sonraki karar](#bolum-7)

<a name="bolum-1"></a>

## 1. Araştırma sorusu ve hipotez

Hafta 9, kernel_cpu_p0 prototipinin normal kapanışta ayrılıp varsayılan zamanlamaya geri döndüğünü göstermişti. Bu hafta aynı prototip, yükleyici kullanıcı alanında beklenmedik biçimde sonlandığında, sıradan görevlerin ve özel zamanlamaya katılmış tek bir canlı sürecin ilerleyip ilerlemediğini inceler. İkinci soru, yeniden başlatmadan aynı konuğa tekrar bağlamanın mümkün olup olmadığıdır.

**Hipotez.** Sabitlenmemiş BPF bağlantısı kullanılan bu deney düzeninde süreç SIGKILL ile sona erse de Linux, zamanlayıcıyı ayırır; yaşayan katılımcı PID değiştirmeden çıktı üretir ve yeni bir yükleyici tekrar bağlanabilir. Kontrol koşulu SIGTERM üzerinden temiz kapanıştır. Testten önce iki temiz açılışta aynı dört adımlık sinyal sırası kullanıldı: TERM, KILL, KILL, TERM.

Zorunlu sonlanmanın etkisi normal ayrılma ile karşılaştırıldı. Kabul ölçütü, tüm hizmetin yeniden başlatılması değil, **özel politikayı kullanan aynı sürecin varsayılan yürütmede iş üretmeye devam etmesi** ve konuk açıkken yeni bağlantı kurulabilmesidir.

<a name="bolum-2"></a>

## 2. Deney ortamı ve değiştirilmeyen parçalar
QEMU 10.0.13, Q35, tek iş parçacıklı TCG, 1 vCPU ve 4096 MiB kullanıldı. Çekirdek Ubuntu 7.0.0-14-generic, önyükleme ortamı geçici BusyBox initramfs'tir. Misafire ağ kartı, kalıcı disk veya host dizin paylaşımı verilmedi. Çekirdekte derleme öncesi hazırlanmış BTF başlıkları kullanıldı. Hostta BPF politikası yüklenmedi; host derleme, initramfs üretimi ve seri günlükleri toplamakla sınırlı kaldı.

Süreç sonlandırma yalnız misafir /init betiğinin başlattığı yükleyicinin PID'sine uygulanır. Betik deney işaretçisini, Q35 bilgisini, tek vCPU'yu ve ilk kapalı durumu doğrulamadan çalışmayı başlatmaz. Yükleyicinin önceki konuk kapsam denetimi korunur. Bu denetimler QEMU izolasyonunun yerine geçmez; yanlış ortamda koşmayı engelleyen ek koşullardır.

Hafta 9'daki BPF karar kodu, yükleyici ve iş yükü C kaynakları değiştirilmedi. Hafta 10 yalnız yeni misafir senaryosunu, yeniden üretim koşucusunu ve arşiv denetleyicisini ekler. İki açılışta çekirdek, initramfs, BTF ve misafirdeki ikili dosya karmaları aynıydı. Debug yolları ve paket sürümleri nedeniyle farklı makinelerde yeniden derleme birebir aynı ikiliyi üretmek zorunda değildir; karşılaştırma için giriş ve ikili kimlikleri kaydedilir.

<a name="bolum-3"></a>

## 3. Deney matrisi ve önceden tanımlı kabul koşulları
Her açılışta yeniden bağlama ile artan enable_seq değeri 0'dan 4'e ilerlemelidir. Bağlanma sırasında çekirdeğin kısmi sınıf kaydı ve özel politika adı doğrulanır. Sıradan test işi SCHED_OTHER sınıfında ve ext.enabled=0 ile bitmelidir. Sonra açıkça katılan üç işin kontrol toplamları ve ext.enabled=1 sonuçları alınır.

Ayrı gözlemci ilk parçayı özel sınıfta tamamlar, PID'si ve kontrol toplamı kaydedilir, ardından sinyal bekler. Yükleyici TERM grubunda 0 ve kapanış telemetrisi; KILL grubunda 137 ve kapanış telemetrisi olmadan çıkmalıdır. 137, bu misafir kabuğunun sinyalle sonlanma durumudur; çekirdek hata kodu olarak okunmaz. Sondaki normal kapanış, iki KILL'den sonra yeniden bağlanmanın ve temiz kapanma yolunun yeniden çalıştığını gösterir.

Ayrılma için üç kanıt birlikte aranır: çekirdek seri kaydında bağlantının kaldırılması, sysfs durumunun disabled olması ve enable_seq değerinin ayrılma sırasında değişmemesi. Aynı gözlemci PID'ye devam sinyali verilir. İkinci parçada policy=7 isteği korunmalı, fiili ext.enabled=0 olmalı ve kontrol toplamı beklenen değere eşit çıkmalıdır. Son olarak ayrı bir SCHED_OTHER işi daha tamamlanmalıdır.

| Kontrol noktası | Normal kapanış (SIGTERM) | Zorunlu kapanış (SIGKILL) |
|---|---|---|
| Yükleyici çıkışı | Durum 0; kullanıcı alanı kapanış telemetrisi var | Durum 137; kapanış telemetrisi yok |
| Çekirdek | Ayırma kaydı; durum `disabled`; ayrılırken `enable_seq` sabit | Aynı üç koşul aranır |
| Aynı katılımcı PID | `policy=7` kalır; `ext.enabled` 1 → 0; ikinci kontrol toplamı eşleşir | Aynı üç koşul aranır |
| Sıradan süreç | Sonraki `SCHED_OTHER` işi tamamlanır | Sonraki `SCHED_OTHER` işi tamamlanır |
| Yeniden bağlama | Sonraki planlı döngüde yeni yükleyici | Her KILL’den sonraki döngüde yeni yükleyici; otomatik başlatma değil |

<a name="bolum-4"></a>

## 4. Bulgular: iki temiz açılış, sekiz başarılı döngü
İlk açılış 23:29:32–23:29:42 UTC, ikinci açılış 23:29:42–23:29:53 UTC aralığında kaydedildi. Her ikisinde de 4/4 döngü tamamlandı. Yükleyiciye dört kez SIGKILL verildi. Gözlemci dört olayın tamamında aynı PID ile varsayılan yürütmede ilerledi. Her olaydan sonraki deneme de bağlandı; 4/4 yeniden bağlama ayrı bir istatistiksel örneklem değil, bu sıradaki olayların sayımıdır.

| Açılış | Sinyal sırası | Başarılı döngü | Aynı PID ile dönüş | KILL sonrası bağlanma | Katılımcı kısa iş |
|---|---|---:|---:|---:|---:|
| A | TERM → KILL → KILL → TERM | 4/4 | 4/4 | 2/2 | 12/12 |
| B | TERM → KILL → KILL → TERM | 4/4 | 4/4 | 2/2 | 12/12 |
| Toplam | İki temiz açılış | 8/8 | 8/8 | 4/4 | 24/24 |

Her kısa iş **16.000.000 deterministik adım** tamamladı; ham arşiv, kısa işlerin ve aynı-PID gözlemcilerin kontrol toplamlarını ayrı tutar.

![Sekiz döngüde kapanma türü ve aynı PID ile geri dönüş](grafikler/donguler.png)

Şekil 1. Her satır bir döngüdür. Sol alan gerçek katılımı, sağ alan aynı PID'nin ayrılma sonrası ilerlemesini gösterir. Kutuların eni süre ifade etmez. Örneğin A2'de PID 278, ext.enabled=1 iken başladığı gözlemci işi ext.enabled=0 iken sürdürdü; B2'de aynı desen PID 277 için görüldü. İki ayrı açılışta aynı sayısal PID'nin görülmesi aynı süreç anlamına gelmez.

24 tamamlanan iş, her döngüdeki üç katılımcı test işidir. Önce/sonra iki parça üreten sekiz gözlemci bu toplama dahil edilmedi. Dört normal kapanıştaki W9_STATS sayacı, KILL yolunda bulunmayan kullanıcı alanı telemetrisidir; sıfır sayaç olarak doldurulmadı.

<a name="bolum-5"></a>

## 5. Kanıtın yorumlanması ve karşı açıklamalar
SIGTERM yolunda yükleyici kapanış işleyicisine girer, istatistikleri okur ve bağlantıyı açıkça bırakır. SIGKILL işlem düzeyinde yakalanamaz. Bu grupta kontrollü kapanış telemetrisi yoktur; yine de çekirdek kaydı ayırmayı ve sysfs kapalı durumu gösterir. Bulgular, bu düzenekte son bağlantı tanıtıcısı kapanınca politikanın kaldırılmasıyla tutarlıdır. Bir bağlantı başka bir süreççe tutulursa veya sabitlenirse aynı sonucu varsaymak doğru değildir. Bu düzenek o senaryoyu kapsamaz.

Sysfs'in disabled olması tek başına kullanıcı işinin ilerlediği anlamına gelmez. Tam tersi durumda, yalnız kontrol toplamı üretmek de politikanın gerçekten ayrıldığını göstermez. Bu nedenle çekirdek kaydı, durum, sıra numarası, süreç kimliği ve iş çıktısı birbirini tamamlar. policy=7, sürecin istediği politikadır; ext.enabled=0, etkin özel sınıfın ayrıldığını gösterir.

Gözlemci sonlandırma sırasında sinyal bekliyordu. Deney, o anda CPU üzerinde koşturan bir katılımcının kesilme noktası veya en uzun kesintisiz duraklama hakkında sonuç vermez. Sayısal makine zamanları yalnız açılışların sırasını belgeliyor; tekrar bağlama gecikmesi bir performans ölçütü olarak kaydedilmedi.

<a name="bolum-6"></a>

## 6. Bağımsız arşiv denetimi ve hata enjeksiyonu
Arşiv denetleyicisi SHA-256'dan başlayarak iki ayrı açılışın girdi kimliğini, host UTC sınırlarını, sekiz döngünün olay sırasını ve çekirdek kayıtlarını denetler. İş çıktısını yalnız metin varlığıyla değil, 32 bit modüler doğrusal yinelemenin beklenen sonucunu yeniden hesaplayarak doğrular. Ardışık iki görev parçasının kontrol toplamı aynı başlangıçtan türetilir. Olay satırlarının eksikliği veya yer değiştirmesi doğrulamayı durdurur.

Yedi yeni otomatik yöntem eklendi: iki açılışın özetini doğrulama ve altı olumsuz kontrol (yanlış çıkış kodu, yanlış PID, eksik çekirdek kaydı, eksik geri dönüş olayı, bozuk iş çıktısı, zorunlu kapanışa eklenmiş sahte temiz kapanış telemetrisi). Bu yöntemler asıl misafir günlüklerinin değiştirilmiş kopyalarına uygulanır; Linux kernel hata enjeksiyonu değildir. Önceki 75 yöntemle birlikte 82/82 test geçti.

Seri kayıtları arşive alırken CRLF satır sonları LF'ye çevrildi, satır sonu boşlukları temizlendi ve yerel dizinler SOURCE/LAB/BUILD takma adlarıyla gösterildi. Kayıtlar yeniden türetilebilir; manifest karmaları yayımlanmış dosyaları tanımlar. Derlenmiş ikililer ve initramfs saklanmadı, kaynak ve derleme tarifleri saklandı.

<a name="bolum-7"></a>

## 7. Sınırlamalar, yeniden üretim ve sonraki karar
Sabitlenmiş BPF bağlantısı, yükleyicinin donması, watchdog ile çekirdeğin politika iptali, yanlış yapılandırma, çok CPU, konuk çökmesi ve canlı üretim yükleri bu paketin kapsamı dışındadır. Aynı çekirdek, iş ve sinyal sırası iki kez çalıştırıldı; genelleme veya güven aralığı çıkarılmadı. İP3'ün daha geniş 25 kontrol senaryosu hedefi bu çalışmayla kapanmaz. Bir sonraki işlevsel adım, gözlemcinin yaşam döngüsünü ve yükleyici askıda kalma durumunu ayrı ayrı sınamaktır.

Arşiv doğrulaması depo kökünde make week10-verify ile yapılır; ayrı bir çekirdek politikası yüklemez. Canlı tekrar için önce Hafta 4 laboratuvarı hazırlanır, sonra scripts/hafta10/run_recovery.sh ile yeni bir çıktı dizini oluşturulur ve sonuç --derive ile okunur. İki yeni açılışın aynı girdi karmalarını taşıdığı ve her döngünün yeniden üretildiği doğrulanır. Donanım veya güvenlik varsayımları değişirse önce yalıtım denetlenir.

**Kaynaklar:** [Linux v7.0 sched_ext belgesi](https://docs.kernel.org/7.0/scheduler/sched-ext.html), [Linux v7.0 BPF bağlantı kaynak kodu](https://github.com/torvalds/linux/blob/v7.0/kernel/bpf/syscall.c), [İP3 planı](../basvuru/2209a/README.md) ve [Hafta 9 işlevsel pilotu](../hafta9/README.md).

### Salt okunur arşiv kontrolü

Depo kökünden çalıştırın. Aşağıdaki komutlar ana sisteme BPF politikası yüklemez:

```sh
make test
make week10-verify
(cd experiments/hafta10/2026-12-06-recovery && sha256sum -c sha256sums.txt)
```

### Ayrı QEMU konuğunda canlı tekrar

Önce [Hafta 4’ün izole laboratuvarını](../../experiments/hafta4/2026-12-06-vm/README.md) hazırlayın. `LAB` bu laboratuvarı, `BUILD` yeni ve ayrı bir çıktı konumunu göstermelidir:

```sh
LAB=/path/to/prepared-week4-lab
BUILD=/path/to/new-week10-build
bash scripts/hafta10/run_recovery.sh "$LAB" "$BUILD"
python3 scripts/verify_week10_recovery.py --derive "$BUILD"
```

Yeni günlükler `BUILD` altında kalır; tarihsel arşivin üzerine yazılmaz. Yeniden derlenen ikililerin mutlak yol ve araç sürümleri nedeniyle tarihsel karmayı vermesi beklenmez; aynı deneydeki iki açılışın girdileri eşleşmelidir.

### Açık kanıt dizini

| Dosya | Hangi iddiayı denetlemek için? |
|---|---|
| [A açılışı](../../experiments/hafta10/2026-12-06-recovery/boot-a.log), [B açılışı](../../experiments/hafta10/2026-12-06-recovery/boot-b.log) | Sinyal sırası, özel üyelik, kernel ayrılma kaydı, aynı PID ile çıktı |
| [JSON özeti](../../experiments/hafta10/2026-12-06-recovery/summary.json) | İki açılış, sekiz döngü ve yeniden bağlanma sayımı |
| [Girdi kimlikleri](../../experiments/hafta10/2026-12-06-recovery/inputs.json), [derleme](../../experiments/hafta10/2026-12-06-recovery/build.txt) | Aynı yapılandırmanın iki açılışta kullanılması |
| [82 testin günlüğü](../../experiments/hafta10/2026-12-06-recovery/tests.txt), [SHA-256 listesi](../../experiments/hafta10/2026-12-06-recovery/sha256sums.txt) | Otomatik kontrollerin sonucu ve yayımlanan kayıtların bütünlüğü |
| [Konuk koşucusu](../../scripts/hafta10/run_recovery.sh), [arşiv denetleyicisi](../../scripts/verify_week10_recovery.py), [politika kaynakları](../../src/hafta9/) | Test düzeneği ve önceki haftadan korunan prototip |


## Ek belgeler ve sunum

Bu sayfa araştırma sorusunu, yöntemi, bulguları ve sınırlamaları doğrudan içerir. Aşağıdaki belgeler arşiv incelemesi ve sunum için ayrıca erişilebilir:

- [Teknik rapor PDF](Burak_Sanli_Hafta10_Teknik_Rapor.pdf) · [Rapor kaynağı](teknik_rapor.md)
- [14 slaytlık PDF sunum](Burak_Sanli_Hafta10_CPU_Zamanlama.pdf) · [Sunum metni](sunum_metni.md)
- [Deney arşivi ve doğrulama dosyaları](../../experiments/hafta10/2026-12-06-recovery/README.md)
