# Hafta 14: Sunum metni

**Çekirdekte işlevsel kabul ve kanıt denetimi**

Tarihsel arşivler ayrı doğrulandı; gerçek konukta 25 profil–aşama hücresi tekrarlandı.

[Sunum](Kernel_CPU_Hafta_14_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_14_Akademik_Rapor.pdf)

## Slayt 02: Arşiv kanıtı ve yeni yürütüm ayrı tutuldu

Kapsamı büyütmeyen bir arşiv kapısı ve yeni bir QEMU işlev matrisi tasarlandı.

- **Arşiv:** Hafta 9 ve 10 seri kayıtları kendi doğrulayıcılarıyla yeniden hesaplanır.
- **Canlı matris:** Aynı politikayla beş nice profili, beş yaşam döngüsü aşamasında çalıştırılır.

Yeni bir politikaya değil, gözlenebilir kabul kanıtına odaklanıldı.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 03: Karma eşleşmesi iddiayı büyütmez

Karma, kayıtların bütünlüğünü doğrular; çalıştırma veya imza yerine geçmez.

- **Kabul edilen:** Arşiv/işlevsel isteği ham iz, kaynak ve iş sonucu eşleşince kabul edilir.
- **Reddedilen:** Arşivden performans veya genel kabul iddiası 78; bozuk kanıt 65 ile reddedilir.

Kayıt bütünlüğü ile deneyin ispatladığı şey farklı katmanlar.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 04: Beş profil ve beş aşama çaprazlandı

Nice sınırlarını kapsamak için −5, 0, +1, +5 ve +19 seçildi.

- **Sınıf sınırı:** 0 ve +1, P0’ın nice tabanlı ayırdığı iki tarafı doğrudan örnekler.
- **Tekrar:** İkinci soğuk açılış, aynı 25 hücreyi ve aynı girdi kimliklerini yeniden kullanır.

İki tekrar, hücre sayısını 50’ye çıkarmaz; 25 hücre, 50 gözlem vardır.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 05: İstenen sınıf ile fiilî üyelik ayrıldı

SCHED_EXT isteği, özel BPF politikası yüklenmeden fiilî üyelik anlamına gelmez.

- **Yüklemeden önce:** SCHED_OTHER ve SCHED_EXT isteği ayrı sınandı; ikisi de özel üyelikte değildi.
- **Bağlı ve ayrılmış:** Politika bağlıyken yalnız açıkça katılan üyeydi. Ayrılma sonrası yeni SCHED_EXT isteği tekrar varsayılana düştü.

Sysfs durumu ve süreç üyeliği birlikte okunmadan sonuç çıkarılmaz.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 06: Her hücre doğru iş çıktısı üretmeli

Durum ve sınıf kaydı tek başına yeterli değildir.

- **İş doğruluğu:** Her süreç 1.000.000 adım tamamlar; bağımsız hesap özet değeriyle karşılaştırır.
- **Güvenli kapsam:** Konuk işareti, Q35 ve tek vCPU yoksa sonda ana sistemde yükü başlatmadan reddeder.

Çıktı, süreç politikası, nice ve fiilî üyelik birlikte kontrol edildi.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 07: 25 farklı hücrenin tamamı geçti

Birinci ve ikinci konuk açılışı aynı işlevsel sonucu verdi.

- **Sayım:** Her açılışta 25/25; iki açılış toplamı 50 gözlem.
- **Geçerlilik:** Bu, proje önerisindeki 25 kontrol hücresi hedefini tek vCPU kapsamıyla karşılar.

Genel çekirdek güvencesi veya tüm G1–G8 koşullarının kapanışı değildir.

[Slaytın kaynağı](../../experiments/hafta14/2026-12-13-guest-matrix/summary.json)

## Slayt 08: Arşivde iki ayrı reddetme katmanı var

Dosya doğru ve okuma başarılı olsa bile istenen iddia deney kapsamını aşabilir.

- **Kapsam reddi:** Arşivden performans ya da yeni konuk kabulü çıkarma isteğinde beklenen çıkış 78.
- **İçerik reddi:** Eksik veya değişmiş arşivde 65. Kısmi sonuç genel kabul kararı değildir.

Politika ve performans kapsamı, arşivin sağlamlığından bağımsız denetlenir.

[Slaytın kaynağı](../../experiments/hafta14/2026-12-13-governance/exit-status.txt)

## Slayt 09: Etkinlik, istek ve üyelik ayrı değişkenler

İstenen SCHED_EXT politikası 7, yüklenmemiş durumda fiilî üyeliği 0 bırakır.

- **Kapsam dışı:** Politika etkinken de SCHED_OTHER isteği 0, üyelik 0 olur.
- **Katılan:** Yalnız politika etkinken SCHED_EXT isteyen işte üyelik 1 beklenir; ayrılma sonrası tekrar 0.

İstek değeri veya sysfs durumu tek başına olumlu üyelik kanıtı değildir.

[Slaytın kaynağı](../../experiments/hafta14/2026-12-13-guest-matrix/protocol.json)

## Slayt 10: Son ayrılma gözlemi, önceki sayıma bağlı

İlk bağımsız durumda sıralama sayacı 0; P0 bağlandıktan sonra 1 olarak kalır.

- **Ayrılma anı:** Son fazda state disabled, istek 7 ve üyelik 0 olarak doğrulanır. Sıra yine 1’dir.
- **Yeni gözlemci:** Ayrılma sonrası süreçler yeni sondalardır. Önceki aynı-PID devamı farklı protokollerde gösterildi.

Ek bağlanma sayılmadan varsayılan sınıf davranışı doğrulanır.

[Slaytın kaynağı](../../scripts/hafta14/verify_guest_matrix.py)

## Slayt 11: Eşik çevresindeki nice örnekleri kapsamı tarif eder

Beş nice düzeyi politika eşiğinin iki tarafını örnekler; seçim nedeninin kapsandığı anlamına gelmez.

- **İki taraf:** −5 ve 0 etkileşimli taraf, +1, +5 ve +19 arka plan tarafıdır. Faz–nice çaprazı 25 hücre verir.
- **Açık ölçüm:** Yaşlandırma, pencere hesabı ve DSQ başlarının sırası bu işlevsel yükün kabul ölçütü değildir.

Aynı matrisi iki kez koşturmak 50 gözlem, 25 koşul üretir.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 12: Yeni süreçte varsayılana dönüş doğrulandı

Ayrılma kaydı ve enable_seq değişimi, P0 yaşam döngüsüyle karşılaştırıldı.

- **Bu deney:** Ayrılma sonrası açılan yeni SCHED_EXT istekli işler özel sınıf dışında tamamlandı.
- **İlgili farklı kanıt:** Mevcut gözlemci PID’sinin korunması Hafta 10 ve 11’de ayrı sınandı.

İki deney birbirini tamamlar ama aynı iddia için birbirinin yerine geçmez.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 13: Performans artık ayrı bir pilot sorusu

İşlevsel matris geçti; gecikme ve arka plan üretimi için eşlenmiş pilot gerekir.

- **Tekrar:** make week14-live LAB=… OUT=… gerçek misafir matrisini yeniden üretir.
- **Sınırlar:** SMP, watchdog, üretim yükleri ve canlı pencere muhasebesi bu matrisin dışında.

İşlevselliğin geçmesi, hızın artacağını garanti etmez.

[Slaytın kaynağı](../../docs/hafta14/README.md)

## Slayt 14: Kanıt, kapsam ve yeniden üretim

Tarihsel doğrulama ve yeni canlı matris

- **Doğrulanan:** 25 farklı nice/aşama hücresi, iki önyüklemede 50 gözlem; arşiv kapısı ayrı.
- **Sınır:** Aynı PID devamı bu yeni matriste sınanmadı; genel çekirdek güvencesi yok.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta14/README.md)
