# Hafta 10 | Ani yükleyici kaybı, varsayılan dönüş ve yeniden bağlama

## 1. Özet ve araştırma sorusu
**Gecikme Odaklı CPU Zamanlama · Harran Üniversitesi · Bilgisayar Mühendisliği**

**Burak Şanlı · 210504018 · Danışman: Prof. Dr. Dursun Akaslan**

**Deney tarihi: 6 Aralık 2026 UTC · İş Paketi 3: çekirdek uygulaması ve işlevsel doğrulama**

Hafta 9, kernel_cpu_p0 prototipinin normal kapanışta ayrılıp varsayılan zamanlamaya geri döndüğünü göstermişti. Bu hafta aynı prototip, yükleyici kullanıcı alanında beklenmedik biçimde sonlandığında, sıradan görevlerin ve özel zamanlamaya katılmış tek bir canlı sürecin ilerleyip ilerlemediğini inceler. İkinci soru, yeniden başlatmadan aynı konuğa tekrar bağlamanın mümkün olup olmadığıdır.

**Hipotez.** Sabitlenmemiş BPF bağlantısı kullanılan bu deney düzeninde süreç SIGKILL ile sona erse de Linux, zamanlayıcıyı ayırır; yaşayan katılımcı PID değiştirmeden çıktı üretir ve yeni bir yükleyici tekrar bağlanabilir. Kontrol koşulu SIGTERM üzerinden temiz kapanıştır. Testten önce iki temiz açılışta aynı dört adımlık sinyal sırası kullanıldı: TERM, KILL, KILL, TERM.

İki açılışta dört normal ve dört zorunlu kapanış doğrulandı. Toplam 24 katılımcı iş, her biri 16.000.000 adımı beklenen sonuçla bitirdi. Sekiz canlı gözlemci aynı PID ile varsayılana döndü; her KILL döngüsünün ardından yeniden bağlama başarılı oldu. Sonuç bu ortamda işlevselliği gösterir; performans, azami geri dönüş süresi veya genel hata toleransı garantisi değildir.

## 2. Deney ortamı ve değiştirilmeyen parçalar
QEMU 10.0.13, Q35, tek iş parçacıklı TCG, 1 vCPU ve 4096 MiB kullanıldı. Çekirdek Ubuntu 7.0.0-14-generic, önyükleme ortamı geçici BusyBox initramfs'tir. Misafire ağ kartı, kalıcı disk veya host dizin paylaşımı verilmedi. Çekirdekte derleme öncesi hazırlanmış BTF başlıkları kullanıldı. Hostta BPF politikası yüklenmedi; host derleme, initramfs üretimi ve seri günlükleri toplamakla sınırlı kaldı.

Süreç sonlandırma yalnız misafir /init betiğinin başlattığı yükleyicinin PID'sine uygulanır. Betik deney işaretçisini, Q35 bilgisini, tek vCPU'yu ve ilk kapalı durumu doğrulamadan çalışmayı başlatmaz. Yükleyicinin önceki konuk kapsam denetimi korunur. Bu denetimler QEMU izolasyonunun yerine geçmez; yanlış ortamda koşmayı engelleyen ek koşullardır.

Hafta 9'daki BPF karar kodu, yükleyici ve iş yükü C kaynakları değiştirilmedi. Hafta 10 yalnız yeni misafir senaryosunu, yeniden üretim koşucusunu ve arşiv denetleyicisini ekler. İki açılışta çekirdek, initramfs, BTF ve misafirdeki ikili dosya karmaları aynıydı. Debug yolları ve paket sürümleri nedeniyle farklı makinelerde yeniden derleme birebir aynı ikiliyi üretmek zorunda değildir; karşılaştırma için giriş ve ikili kimlikleri kaydedilir.

## 3. Deney matrisi ve önceden tanımlı kabul koşulları
Her açılışta yeniden bağlama ile artan enable_seq değeri 0'dan 4'e ilerlemelidir. Bağlanma sırasında çekirdeğin kısmi sınıf kaydı ve özel politika adı doğrulanır. Sıradan test işi SCHED_OTHER sınıfında ve ext.enabled=0 ile bitmelidir. Sonra açıkça katılan üç işin kontrol toplamları ve ext.enabled=1 sonuçları alınır.

Ayrı gözlemci ilk parçayı özel sınıfta tamamlar, PID'si ve kontrol toplamı kaydedilir, ardından sinyal bekler. Yükleyici TERM grubunda 0 ve kapanış telemetrisi; KILL grubunda 137 ve kapanış telemetrisi olmadan çıkmalıdır. 137, bu misafir kabuğunun sinyalle sonlanma durumudur; çekirdek hata kodu olarak okunmaz. Sondaki normal kapanış, iki KILL'den sonra yeniden bağlanmanın ve temiz kapanma yolunun yeniden çalıştığını gösterir.

Ayrılma için üç kanıt birlikte aranır: çekirdek seri kaydında bağlantının kaldırılması, sysfs durumunun disabled olması ve enable_seq değerinin ayrılma sırasında değişmemesi. Aynı gözlemci PID'ye devam sinyali verilir. İkinci parçada policy=7 isteği korunmalı, fiili ext.enabled=0 olmalı ve kontrol toplamı beklenen değere eşit çıkmalıdır. Son olarak ayrı bir SCHED_OTHER işi daha tamamlanmalıdır.

## 4. Bulgular: iki temiz açılış, sekiz başarılı döngü
İlk açılış 23:29:32–23:29:42 UTC, ikinci açılış 23:29:42–23:29:53 UTC aralığında kaydedildi. Her ikisinde de 4/4 döngü tamamlandı. Yükleyiciye dört kez SIGKILL verildi. Gözlemci dört olayın tamamında aynı PID ile varsayılan yürütmede ilerledi. Her olaydan sonraki deneme de bağlandı; 4/4 yeniden bağlama ayrı bir istatistiksel örneklem değil, bu sıradaki olayların sayımıdır.

@donguler.png

Şekil 1. Her satır bir döngüdür. Sol alan gerçek katılımı, sağ alan aynı PID'nin ayrılma sonrası ilerlemesini gösterir. Kutuların eni süre ifade etmez. Örneğin A2'de PID 278, ext.enabled=1 iken başladığı gözlemci işi ext.enabled=0 iken sürdürdü; B2'de aynı desen PID 277 için görüldü. İki ayrı açılışta aynı sayısal PID'nin görülmesi aynı süreç anlamına gelmez.

24 tamamlanan iş, her döngüdeki üç katılımcı test işidir. Önce/sonra iki parça üreten sekiz gözlemci bu toplama dahil edilmedi. Dört normal kapanıştaki W9_STATS sayacı, KILL yolunda bulunmayan kullanıcı alanı telemetrisidir; sıfır sayaç olarak doldurulmadı.

## 5. Kanıtın yorumlanması ve karşı açıklamalar
SIGTERM yolunda yükleyici kapanış işleyicisine girer, istatistikleri okur ve bağlantıyı açıkça bırakır. SIGKILL işlem düzeyinde yakalanamaz. Bu grupta kontrollü kapanış telemetrisi yoktur; yine de çekirdek kaydı ayırmayı ve sysfs kapalı durumu gösterir. Bulgular, bu düzenekte son bağlantı tanıtıcısı kapanınca politikanın kaldırılmasıyla tutarlıdır. Bir bağlantı başka bir süreççe tutulursa veya sabitlenirse aynı sonucu varsaymak doğru değildir. Bu düzenek o senaryoyu kapsamaz.

Sysfs'in disabled olması tek başına kullanıcı işinin ilerlediği anlamına gelmez. Tam tersi durumda, yalnız kontrol toplamı üretmek de politikanın gerçekten ayrıldığını göstermez. Bu nedenle çekirdek kaydı, durum, sıra numarası, süreç kimliği ve iş çıktısı birbirini tamamlar. policy=7, sürecin istediği politikadır; ext.enabled=0, etkin özel sınıfın ayrıldığını gösterir.

Gözlemci sonlandırma sırasında sinyal bekliyordu. Deney, o anda CPU üzerinde koşturan bir katılımcının kesilme noktası veya en uzun kesintisiz duraklama hakkında sonuç vermez. Sayısal makine zamanları yalnız açılışların sırasını belgeliyor; tekrar bağlama gecikmesi bir performans ölçütü olarak kaydedilmedi.

## 6. Bağımsız arşiv denetimi ve hata enjeksiyonu
Arşiv denetleyicisi SHA-256'dan başlayarak iki ayrı açılışın girdi kimliğini, host UTC sınırlarını, sekiz döngünün olay sırasını ve çekirdek kayıtlarını denetler. İş çıktısını yalnız metin varlığıyla değil, 32 bit modüler doğrusal yinelemenin beklenen sonucunu yeniden hesaplayarak doğrular. Ardışık iki görev parçasının kontrol toplamı aynı başlangıçtan türetilir. Olay satırlarının eksikliği veya yer değiştirmesi doğrulamayı durdurur.

Yedi yeni otomatik yöntem eklendi: iki açılışın özetini doğrulama ve altı olumsuz kontrol (yanlış çıkış kodu, yanlış PID, eksik çekirdek kaydı, eksik geri dönüş olayı, bozuk iş çıktısı, zorunlu kapanışa eklenmiş sahte temiz kapanış telemetrisi). Bu yöntemler asıl misafir günlüklerinin değiştirilmiş kopyalarına uygulanır; Linux kernel hata enjeksiyonu değildir. Önceki 75 yöntemle birlikte 82/82 test geçti.

Seri kayıtları arşive alırken CRLF satır sonları LF'ye çevrildi, satır sonu boşlukları temizlendi ve yerel dizinler SOURCE/LAB/BUILD takma adlarıyla gösterildi. Kayıtlar yeniden türetilebilir; manifest karmaları yayımlanmış dosyaları tanımlar. Derlenmiş ikililer ve initramfs saklanmadı, kaynak ve derleme tarifleri saklandı.

## 7. Sınırlamalar, yeniden üretim ve sonraki karar
Sabitlenmiş BPF bağlantısı, yükleyicinin donması, watchdog ile çekirdeğin politika iptali, yanlış yapılandırma, çok CPU, konuk çökmesi ve canlı üretim yükleri bu paketin kapsamı dışındadır. Aynı çekirdek, iş ve sinyal sırası iki kez çalıştırıldı; genelleme veya güven aralığı çıkarılmadı. İP3'ün daha geniş 25 kontrol senaryosu hedefi bu çalışmayla kapanmaz. Bir sonraki işlevsel adım, gözlemcinin yaşam döngüsünü ve yükleyici askıda kalma durumunu ayrı ayrı sınamaktır.

Arşiv doğrulaması depo kökünde make week10-verify ile yapılır; ayrı bir çekirdek politikası yüklemez. Canlı tekrar için önce Hafta 4 laboratuvarı hazırlanır, sonra scripts/hafta10/run_recovery.sh ile yeni bir çıktı dizini oluşturulur ve sonuç --derive ile okunur. İki yeni açılışın aynı girdi karmalarını taşıdığı ve her döngünün yeniden üretildiği doğrulanır. Donanım veya güvenlik varsayımları değişirse önce yalıtım denetlenir.

**Kaynaklar:** [Linux v7.0 sched_ext belgesi](https://docs.kernel.org/7.0/scheduler/sched-ext.html), [Linux v7.0 BPF bağlantı kaynak kodu](https://github.com/torvalds/linux/blob/v7.0/kernel/bpf/syscall.c), [İP3 planı](../basvuru/2209a/README.md) ve [Hafta 9 işlevsel pilotu](../hafta9/README.md).
