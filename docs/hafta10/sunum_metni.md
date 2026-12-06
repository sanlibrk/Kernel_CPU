# Hafta 10 · Konuşma notları

## 1. Ani yükleyici kaybı ve geri dönüş
> Gecikme odaklı CPU zamanlama
> Hafta 10 · İP3 işlevsel doğrulaması
> Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği
> Danışman: Prof. Dr. Dursun Akaslan · 6 Aralık 2026 UTC

Önceki hafta ilk özel politikayı başlatıp temiz biçimde kaldırmıştım. Bu hafta, yükleyici temiz kapanış yoluna giremezse aynı süreçlerin ilerleyip ilerleyemediğine bakıyorum.

## 2. Bu hafta değişen şey politika değil, deney
> Araştırma sorusu
> Hafta 9 BPF politikası ve C iş yükü değiştirilmedi.
> Yeni parça: misafir içinde normal ve zorunlu kapanış koşucusu.
> Ölçtüğüm şey işlevsel dönüş ve tekrar bağlanma, hız değil.

Karar algoritmasını değiştirirsem eski bulgularla ayrıştırmak zorlaşır. Bu yüzden tek değişken, sonlandırma biçimi ve onu takip eden doğrulamadır.

## 3. Sinyaller yalnız yalıtılmış konuğa gitti
> Deney ortamı
> QEMU/TCG, Q35, tek vCPU, Linux 7.0.0-14.
> Ağ kartı, disk veya paylaşılan host dizini yok.
> Sinyal yalnız konuğun başlattığı yükleyiciye verildi.

Bu adım host zamanlayıcısını değiştirmez. ARM, SMP veya yerel WSL ortamı için sonuç çıkarmıyorum.

## 4. İki açılışta aynı dört adım
> Deney matrisi
> Her açılışta TERM → KILL → KILL → TERM.
> İlk sıra değeri sıfır; her yeni bağlamada bir artıyor.
> Aynı çekirdek, BTF ve initramfs karmaları doğrulandı.

Ardışık iki zorunlu kapanma, yeniden bağlanmanın yalnız tek bir olaydan sonra çalışmasına bağlı olmadığını sınar. Sondaki normal kapanış yolunun da tekrar çalışması gerekir.

## 5. Temiz ve zorunlu sonlanma ayrıldı
> Bağımsız kontrol
> TERM: yükleyici 0 ile kapanır, son sayaçlar yazılır.
> KILL: kabuk durumu 137, temiz kapanış sayaçları yoktur.
> Sayaç yokluğu, sayacın değeri sıfır demek değildir.

137'yi çekirdek hata sonucu gibi değil, test kabuğunun zorunlu sinyalle sonlanan süreç durumunu gösteren değer olarak okuyorum.

## 6. Önce katılım, sonra ilerleme
> İş yükü kontrolü
> Sıradan iş politika etkin iken bile SCHED_OTHER kalır.
> Döngü başına üç katılımcı iş doğru kontrol toplamıyla biter.
> Ayrı bir gözlemci, ilk parçadan sonra devam sinyalini bekler.

Gözlemciyi ayrı tutmak PID'nin değişmediğini sınamaya yarar. Bu düzenek, sonlandırma anında bizzat CPU üzerinde çalışan görevin hemen sonraki davranışını ölçmez.

## 7. Aynı PID ikinci parçayı da bitirdi
> Geri dönüş ölçütü
> Çekirdek unregister kaydı ve sysfs disabled birlikte görülür.
> Aynı PID: policy=7 kalırken fiilî ext.enabled 1’den 0’a döner.
> İkinci parça için kontrol toplamı yeniden hesaplanır.

Bir süreç istediği politika değerini kaybetmeden özel sınıfın fiilen dışına çıkabilir. O nedenle tek bir sysfs veya süreç alanına dayanmadım.

## 8. Sekiz döngünün sekizi geçti
> Seri konsoldan çıkarılan olaylar
> @donguler.png
> Kutular birer durumdur, süre değildir. TERM ve KILL ayrı etiketlenmiştir.

Solda özel zamanlama etkin, sağda aynı PID varsayılan zamanlama altında ilerliyor. Pencerelerin eni bağlanma veya geri dönüş gecikmesi değildir.

## 9. Yeniden yükleme dört kez doğrulandı
> KILL sonrasındaki kontrol
> Dört zorunlu çıkıştan sonra dört yeni bağlanma başarılı.
> Yeni yükleyiciyi deney koşucusu başlattı.
> Otomatik restart veya kalıcı servis iddiası yok.

Sıra numarasının yeni bağlamada artıp ayrılmada sabit kalması gözlenen olayların ayrımını sağlıyor. Her tekrar açıkça başlatılır.

## 10. İş tamamlama ile gözlemci ayrı sayıldı
> Sonuç sayımı
> 8 döngü × 3 katılımcı iş = 24 doğrulanmış iş.
> Her iş 16.000.000 deterministik adım tamamladı.
> Önce ve sonra çıktı veren 8 gözlemci bu sayıya dahil değil.

Görev sonucunu yalnız süreçten dönüşle değil beklenen çıktı ile denetledim. Sayı çalışırlık için anlamlıdır; iş hacmi karşılaştırması değildir.

## 11. Bozuk kanıt başarılı sayılamaz
> Otomatik arşiv doğrulaması
> Yanlış çıkış kodu, farklı PID ve bozuk iş çıktısı reddedildi.
> Eksik unregister veya geri dönüş olayı da reddedildi.
> Yedi yeni yöntemle toplam 82 test geçti.

Bu olumsuz testler ham kayıtların kopyalarını bozar; Linux üzerinde yeni bir hata enjekte etmez. Ama denetleyicinin sessizce başarı vermediğini gösterir.

## 12. Olumlu sonucun kapsamı dar
> İç ve dış geçerlilik
> Aynı çekirdek, aynı yük, aynı sıra ve tek vCPU.
> Sabitlenmiş bağlantı, donma ve konuk çökmesi denenmedi.
> Performans ve azami geri dönüş süresi ölçülmedi.

Hız veya evrensel tolerans iddiası için bu pilot yetmez. Özel sınıfa katılan görevin güvenli ilerlemesi, ancak burada gözlenen koşullarda doğrulanmıştır.

## 13. Ham kayıttan deneyi yeniden kur
> GitHub’daki kanıt
> İki seri günlük, derleme kaydı, kaynak karmaları ve özet.
> Arşiv denetimi: make week10-verify.
> Canlı tekrar yalnız hazırlanmış ve izole QEMU konuğuyla.

Salt okunur doğrulama gerçek çekirdeğe politika bağlamaz. Canlı deney tarifi ve yeniden derlenen ikililerin hash'ine ilişkin sınırlama arşiv sayfasındadır.

## 14. İP3 için karar
> Sonuç ve sonraki adım
> Normal ve zorunlu sonlanma yolları pilotta çalıştı.
> Dört zorunlu çıkış sonrası yeni bağlantı kuruldu.
> Sonraki iş: donma ve görev yaşam döngüsü koşullarını ayrı sınamak.

İP3'ün en az 25 senaryoluk tam kabulünü tamamlamış saymıyorum. Bu hafta onun somut bir hata koşulunu, kanıtı ve test koduyla tamamlıyor.
