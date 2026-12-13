# Hafta 10: Sunum metni

**Yükleyici kaybı ve güvenli geri dönüş**

SIGTERM ve SIGKILL sonrası zamanlama durumunun, aynı PID ile ilerlemenin ve yeniden bağlanmanın doğrulanması

[Sunum](Kernel_CPU_Hafta_10_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_10_Akademik_Rapor.pdf)

## Slayt 02: Yükleyici kaybolduğunda işler ilerler mi?

Hafta 9 normal ayrılmayı göstermişti. Yeni soru, yükleyici temiz kapanma yoluna girmeden sonlanırsa ne olduğudur.

- **Hipotez:** Sabitlenmemiş son BPF bağlantı tanıtıcısı kapanırsa özel politika ayrılır ve yaşayan süreç varsayılan yürütmede devam eder.
- **İkinci soru:** Konuk yeniden başlatılmadan yeni bir yükleyici politikayı tekrar bağlayabilir mi?

Araştırılan arıza yükleyicinin sonlanmasıdır; çekirdek çökmesi değil.

[Slaytın kaynağı](../../docs/hafta10/README.md)

## Slayt 03: Politika sabit, kapanma senaryosu yeni

Hafta 9’daki P0 karar kodu, yükleyici ve C iş yükü değişmedi.

- **Konuk:** QEMU/TCG ve tek vCPU, 4096 MiB, Ubuntu 7.0.0-14-generic ve geçici BusyBox initramfs.
- **Deney kontrolü:** İki açılışta çekirdek, initramfs, BTF ve ikili kimlikleri eşleşti. Sinyal yalnız konuk koşucusunun yükleyici PID’sine verildi.

Gözlenen fark yeni protokolün sonucudur; yeni algoritma kazanımı iddiası yoktur.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/inputs.json)

## Slayt 04: Her açılışta aynı dört aşama uygulandı

İki temiz açılışta önceden belirtilen TERM, KILL, KILL, TERM sırası tekrarlandı.

- **SIGTERM:** Normal çıkışta durum 0 ve kapanış telemetrisi beklenir.
- **SIGKILL:** Zorunlu çıkışta bu kabukta durum 137 ve kontrollü kapanış telemetrisi yok. Sondaki TERM yeniden bağlanma sonrası temiz yolu tekrar sınar.

137 yükleyicinin kabuk çıkış durumudur; çekirdek hata kodu değildir.

[Slaytın kaynağı](../../docs/hafta10/teknik_rapor.md)

## Slayt 05: Ayrılma ve süreç ilerlemesi birlikte doğrulandı

Ayrılma için seri çekirdek kaydı, disabled durumu ve sabit enable_seq birlikte arandı.

- **İlk parça:** Gözlemci ext.enabled=1 iken işi tamamladı; PID ve kontrol toplamı kaydedildi.
- **İkinci parça:** Aynı PID, policy=7 isteğini korurken ext.enabled=0 ile doğru ikinci sonuç üretti. Sıradan süreç de tekrar tamamlandı.

Tek bir bayrak veya tek bir çıktı geri dönüşü tanımlamak için yeterli değildir.

[Slaytın kaynağı](../../docs/hafta10/teknik_rapor.md)

## Slayt 06: Sekiz döngünün tamamında aynı PID devam etti

A ve B açılışlarının her biri dört doğrulanmış geri dönüş üretti.

- **Kapanışlar:** Toplam 4 SIGTERM ve 4 SIGKILL yaşandı; 8/8 gözlemci ikinci parçayı tamamladı.
- **Kısa işler:** Her döngüdeki üç ayrı katılımcı toplam 24/24 iş üretti. Bunlar sekiz gözlemciye dahil değildir.

Yeniden bağlama ve kısa iş sayıları ayrı paydalara sahiptir.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/summary.json)

## Slayt 07: Dört zorunlu kapanışın ardından yeniden bağlandı

Her SIGKILL’den sonraki planlı denemede yeni yükleyici başarıyla bağlandı.

- **Nasıl oldu?:** Yeni yükleyiciyi koşucu başlattı; Linux’un eski süreci otomatik yeniden başlattığı gösterilmedi.
- **Sıra kanıtı:** Her açılışta enable_seq 0’dan 4’e ilerledi; her ayrılma anında değişmedi.

4/4 yeniden bağlanma, bu iki deney sırasının sayımıdır; olasılık tahmini değildir.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/summary.json)

## Slayt 08: Zorunlu yolda telemetri yokluğu beklenen sonuçtu

SIGKILL normal kapanış kodunu çalıştırmadı; çekirdek yine de bağlantıyı ayırdığını kaydetti.

- **Normal yol:** Yükleyici kapanış telemetrisi üretti, bağlantıyı açıkça bıraktı.
- **Zorunlu yol:** Eksik sayaçlar sıfır kabul edilmedi. Ayrılma ve ilerleme için çekirdek kaydı, fiilî üyelik, PID ve kontrol toplamı kullanıldı.

Bu düzenek, bağlantıyı başka bir süreç tutuyorsa aynı sonucu garanti etmez.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/boot-a.log)

## Slayt 09: Arşiv denetleyicisi bozuk kanıtı reddediyor

Manifestin SHA-256 değerleri, olay sırası ve deterministik iş çıktıları tekrar denetlendi.

- **Yedi yeni yöntem:** Bir arşiv doğrulama ve altı olumsuz kayıt testi eklendi; örnekler yanlış PID, yanlış çıkış kodu ve bozuk iş çıktısı.
- **82 test:** 82/82 birleşik otomatik test geçti. Olumsuz kontroller günlük kopyalarını değiştirir; canlı çekirdek hata enjeksiyonu değildir.

make week10-verify geçmiş deneyin kaydını denetler; yeni konuk başlatmaz.

[Slaytın kaynağı](../../tests/test_week10_recovery.py)

## Slayt 10: Ayrılma ile yeniden bağlanma iki olaydır

Sabitlenmemiş bağlantı sonlandığında politika ayrılır; deneyi işleten koşucu yeni yükleyiciyi başlatır.

- **İlk olay:** Kernel seri ayrılma kaydı ve disabled sysfs durumuyla özel etkinliğin bittiği gösterilir.
- **İkinci olay:** Takip eden yükleyici yeni enable_seq değeriyle ayrılmış bağlamın yeniden kurulabildiğini gösterir.

Zorunlu çıkıştan sonra görülen bağlantı, prototipte otomatik yeniden başlatma mekanizması değildir.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/README.md)

## Slayt 11: İki sinyal aynı kanıtı üretmez

Bir sinyalin doğru uygulandığı çıkış kodu ve temiz kapanış kaydıyla çapraz doğrulanır.

- **TERM:** Dört normal denemede temiz kapanış kaydı ve sıfır çıkış beklenir.
- **KILL:** Dört zorunlu denemede 137 ve temiz kapanış kaydının olmaması beklenir. Bu yokluk tek başına ayrılma kanıtı değildir.

Her yolda çalışır geri dönüş ayrıca sysfs, aynı PID ve hesap çıktısıyla gösterilir.

[Slaytın kaynağı](../../experiments/hafta10/2026-12-06-recovery/summary.json)

## Slayt 12: Hangi arıza bu deneyde yok?

Sinyal bekleyen gözlemci kullanıldı; amaç ani yükleyici kaybından sonra işin kalıp ilerlemesidir.

- **Eksik olaylar:** Sabitlenmiş BPF bağlantısı, donma, watchdog, konuk çökmesi veya SMP bu deneyde sınanmadı.
- **Eksik ölçüm:** En uzun duraklama, geri dönüş gecikmesi ve performans kaybı toplanmadı. Açılış UTC damgaları yalnız koşu kimliğidir.

Toparlanmanın işlevsel olarak mümkün olması, nicel servis sürekliliği garantisi değildir.

[Slaytın kaynağı](../../docs/hafta10/teknik_rapor.md)

## Slayt 13: Geri dönüş doğrulandı, kesinti süresi ölçülmedi

Gözlemci yükleyici sonlandığında sinyal bekliyordu; o anda CPU üzerinde çalışmıyordu.

- **Açık arıza senaryoları:** Donmuş yükleyici, watchdog, sabitlenmiş bağlantı, konuk çökmesi ve birden çok CPU bu deneyde yok.
- **Performans:** Açılış UTC damgaları kayıt sırasını gösterir; kesinti süresini veya yeniden bağlama gecikmesini ölçmez.

Sekiz döngüden genel bir hata toleransı veya hız kazanımı çıkarılmaz.

[Slaytın kaynağı](../../docs/hafta10/README.md)

## Slayt 14: Öncelik işlevsel matrisi tamamlamak

Bu hafta ayrı kapanış yollarında geri dönüş zincirinin nasıl doğrulanacağını gösterdi.

- **İP3’ün kalan işi:** Donma ve gözlemci yaşam döngüsü ayrı sınanmalı; 25 senaryoluk kabul hedefi henüz kapanmadı.
- **Sonraki deney:** İşlevsel kapsam yeterli olunca aynı konuk ve yükte Linux ile P0, uyanma P95 ve arka plan ilerlemesi birlikte ölçülerek karşılaştırılacak.

Sunulabilir sonuç: iki açılış, sekiz aynı-PID geri dönüşü, dört yeniden bağlanma.

[Slaytın kaynağı](../../docs/hafta10/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

İzole tek vCPU’lu Linux konuğu

- **Doğrulanan:** Dört normal ve dört zorunlu kapanış, aynı PID geri dönüşü ve dört yeni bağlanma.
- **Sınır:** Kapanma ve tekrar bağlama süreleri, watchdog ve gerçek politika hızı ölçülmedi.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta10/README.md)
