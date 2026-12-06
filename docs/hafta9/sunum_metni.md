# Hafta 9 | Sunum ve konuşma metni

**Harran Üniversitesi, Bilgisayar Mühendisliği • Burak Şanlı, 210504018 • Danışman: Prof. Dr. Dursun Akaslan**

## 01. İlk özel sched_ext prototipi
> İP 3: çekirdek zamanlayıcısı
> kernel_cpu_p0 | 6 Aralık 2026 UTC
> Burak Şanlı (210504018)
> Harran Üniversitesi • Bilgisayar Mühendisliği
> Danışman: Prof. Dr. Dursun Akaslan

**Anlatım:** Hafta 9'da P0 referansını özel bir çekirdek prototipine dönüştürdüm. QEMU içinde derlenmiş BPF politikasının gerçek bağlanma, ilerleme ve geri dönüş kanıtını göstereceğim.

## 02. P0 bir geliştirme referansı
> Özgün plan ve önceki haftayla bağlantı
> Hafta 4'te bağlanan politika Linux'un hazır scx_simple örneğiydi.
> Bu hafta yüklenen politika projenin kernel_cpu_p0 prototipi.
> Önceki model taraması uygun bir kazanan seçmedi.
> İP 3 daha kapsamlı işlev ve güvenli dönüş denetimi gerektirir.

**Anlatım:** Hafta 7'nin performans kararı “aday yok” idi. Bu nedenle yeni prototipin P0 ayarını seçip kazanan ilan etmedim. İlk hedef uygun çekirdek üzerinde işlevi göstermekti.

## 03. QEMU misafiri hosttan ayrı çalıştı
> Deney ortamı
> QEMU 10.0.13 TCG, Q35, 1 vCPU ve 4096 MiB
> Ubuntu 7.0.0-14-generic; geçici BusyBox initramfs
> Sanal ağ kartı, disk ve host dizini paylaşımı yok.
> Hostta yükleyici BPF açmadan exit=78 ile reddetti.

**Anlatım:** Ayrı emüle çekirdek açtım. Misafir için tek CPU, DMI ve bu deneye özgü komut satırı işaretçisi gerekliydi. Yükleme yetkisi misafirin içindeydi. Ana sistemde yalnız derledim ve ret dalını doğruladım.

## 04. Özel BPF programı gerçek BTF ile derlendi
> Yeniden üretim ve yapıt kimliği
> Linux v7.0 başlıkları ile gerçek misafir BTF kaydı
> Clang 19.1.7, BPF v3, bpftool 7.5.0 ve GCC 14.2.0
> struct_ops, haritalar ve BTF bölümleri ELF kaydında
> Derleme ve ortam girdilerinin SHA-256 değerleri arşivde

**Anlatım:** Derlenmiş ELF'te struct_ops ve BTF bölümlerini kaydettim. bpftool skeleton üretirken, yükleyici v7.0 ağacından derlenen statik libbpf kullanıyor. İki açılış aynı kernel ve initramfs hash'leriyle başladı.

## 05. Yalnız açıkça katılan işler etkilenir
> SCX_OPS_SWITCH_PARTIAL
> SCHED_EXT isteyen test işleri özel politikaya girer.
> SCHED_OTHER işlem yüklüyken de policy=0 ve ext.enabled=0.
> İki sınıf: testte nice≤0 etkileşimli, nice>0 arka plan.
> Bu eşleme ürün düzeyinde bir sınıflandırıcı değildir.

**Anlatım:** Prototip tam geçiş yapmaz. Ana guest init ve sıradan süreçler kendi sınıflarında kalır. Opt-in işler için aynı çekirdekte ext.enabled=1 gözlendi. Politika numarası, tek başına hangi zamanlayıcının fiilen çalıştığını göstermez.

## 06. Karar iki FIFO sıra başı arasında
> q=4 ms, W=20 ms, B=8 ms, A=20 ms
> Tek sınıf varsa o sınıf ilerler.
> İki sınıfta eşik dolduğunda daha eski sıra başı önce gelir.
> Yaşlandırma yoksa bütçe varlığında etkileşimli iş seçilir.
> Tercih bütçesi kalmadığında arka plan seçilir.

**Anlatım:** Görev verisinde kuyruk ve çalışmaya başlama damgaları tutuluyor. FIFO sıra başlarına bakıyorum. Yaş eşitse bağ çözümü etkileşimli sıradır. Bu çekirdek prototipinde bütçe tüketildiği anda çalışan işi kesen C model kuralını taşımadım.

## 07. Bütçeye yalnız aktif pencere payı girer
> Monoton saat muhasebesi
> Monoton pencere numarası değişince hesap sıfırlanır.
> Etkileşimli çalışma aralığının mevcut pencereyle kesişimi eklenir.
> Kalan tercih = max(0, bütçe − hesap).
> Çalışan dilimi ortadan kesmez; sayaç saf süreç CPU süresi değildir.

**Anlatım:** Geçmiş pencere payını yeni pencereye yüklemiyorum. Muhasebenin sınır durumları ortak C başlığıyla test edildi. Monoton zaman ve işlevsel muhasebe, performans ölçümü veya sert CPU kotası değildir.

## 08. İki soğuk başlangıç, altı döngü
> Dışa açık seri kayıt ve bütünü doğrulanabilir arşiv
> A: 23:18:59–23:19:09 UTC, 3/3
> B: 23:19:09–23:19:19 UTC, 3/3
> Her ikisinde başlangıç disabled ve enable_seq=0.
> Yükleme sonrası sıra 1, 2, 3; ayırmada sabit.

**Anlatım:** Önce çekirdeğin partial olarak etkinleştirdiğini ve özel ops adını doğruladım. Sonra sınıfa özel yük çalıştı. SIGTERM sonrasında iki açılışta da aynı üç normal dönüş oldu; bu açılış süreleri hız karşılaştırması değil.

## 09. 18 açık katılımcı iş tamamlandı
> Üç iş, her döngüde
> Her iş 16.000.000 deterministik adım.
> İstenen policy=7 ve fiilî ext.enabled=1.
> Bağımsız kontrol toplamı: her işin sonucu beklenen değer.
> Ayrıca sıradan işler yüklüyken de SCHED_OTHER olarak ilerledi.

**Anlatım:** Başlangıç 1, 2 ve 3 olan işlerin son değerleri 1428341761, 1001018370 ve 573694979. Kontrol aracında bu sayıları afin üs almayla bağımsız hesapladım. Bitirme kontrolü, bir throughput kıyaslaması değildir.

## 10. Aynı süreç ayrılmadan sonra ilerledi
> Her döngüde aynı PID, policy=7 korunarak geçiş
> @geri_donus.png
> Etkinlik 1→0; ikinci iş parçası da doğru kontrol toplamıyla bitti.

**Anlatım:** Bu noktada yeni bir süreç başlatmadım. Aynı PID önce SCHED_EXT ile ilerledi, sinyal bekledi, sonra yükleyici ayrılınca ikinci parçayı aynı policy isteği ile fakat gerçek ext.enabled=0 durumunda bitirdi. Yalnız normal ayrılmayı doğruladım.

## 11. Başarı sayaçlarının kapsamı sınırlı
> Altı döngüde başarılı kuyruk aktarım nedenleri
> @kararlar.png
> Yaşlandırmanın etkileşimli dalı canlı kayıtta görünmedi.

**Anlatım:** 21 etkileşimli tercih, 4 bütçe nedeniyle arka plan ve 2 arka plan yaşlandırma sevki gözlendi. Bazı döngülerde rekabet olayları görülmedi. Olay sayısı ayrı görev sayısı, hız, CPU süresi veya adalet oranı değildir.

## 12. Üç ayrı doğrulama katmanı
> Ortak C sözleşmesi, arşiv denetimi, gerçek misafir
> 13 saf C sınır kontrolü.
> 9 Hafta 9 test yöntemi; tam pakette 70 test geçti.
> Hatalı kimlik, checksum, PID, ext veya sınıf sayacı reddedildi.
> Altı canlı döngü test metotlarından ayrı sayılır.

**Anlatım:** Saf C testleri karar fonksiyonunun duvar saati sınırlarını da denetliyor. Arşiv testi bozulmuş gözlemleri reddediyor. Gerçek misafir ise BPF verifier, yükleme, kapsam ve ayrılma işinin gerçekten işlemesine ilişkin bağımsız kanıt.

## 13. Gecikme ve çoklu CPU kapsam dışı
> Geçerlilik
> Tek vCPU ve iki sentetik görev sınıfı.
> C modelindeki tüm olay ve kesme kuralları taşınmadı.
> Hata dönüşü, CPU göçü ve yüksek yük kapsanmadı.
> Politikaları karşılaştıran gecikme ölçümü yapılmadı.

**Anlatım:** Bir tek çekirdekte yürüyen örnekten başka çekirdeklere veya gerçek donanıma kazanç aktarmıyorum. Örneğin bu prototip pencerede bütçe bitince çalışan işi anında kesmiyor. Ayrıca SIGKILL veya watchdog dönüşü test edilmedi.

## 14. İP 3 için çalışan başlangıç sürümü
> Sonuç ve sonraki kabul
> Özel çekirdek prototipi bağlandı ve normal biçimde ayrıldı.
> Her iki sınıf ilerledi; aynı katılımcıda altı gerçek dönüş gözlendi.
> Sonraki adım: başarısızlık sınıfları ve genişletilmiş senaryo matrisi.
> İP 3'ün bütün 25 senaryo eşiği henüz tamamlanmadı.

**Anlatım:** Bu teslim, projenin gerçek çekirdekte çalışan ilk özel prototipidir. İP 3'ü tamamlanmış göstermiyorum. Sonraki adım hata dönüşü ve işlevsel sınırları derinleştirip karşılaştırmalı deney öncesi kabul kapsamını büyütmek.
