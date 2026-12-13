# Hafta 14 · Sunum notları

**Çekirdekte işlevsel kabul ve kanıt denetimi**

Tarihsel arşivler ayrı doğrulandı; gerçek konukta 25 profil–aşama hücresi tekrarlandı.

[Teknik rapor](Burak_Sanli_Hafta14_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_14_Guncel_Sunum.pdf) · [Hafta sayfası](README.md)

## Slayt 02 · Arşiv kanıtı ve yeni yürütüm ayrı tutuldu

Kapsamı büyütmeyen bir arşiv kapısı ve yeni bir QEMU işlev matrisi tasarlandı.

- **Arşiv:** Hafta 9 ve 10 seri kayıtları kendi doğrulayıcılarıyla yeniden hesaplanır.
- **Canlı matris:** Aynı politikayla beş nice profili, beş yaşam döngüsü aşamasında çalıştırılır.

Yeni bir politikaya değil, gözlenebilir kabul kanıtına odaklanıldı.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 03 · Karma eşleşmesi iddiayı büyütmez

Karma, kayıtların bütünlüğünü doğrular; çalıştırma veya imza yerine geçmez.

- **Kabul edilen:** Arşiv/işlevsel isteği ham iz, kaynak ve iş sonucu eşleşince kabul edilir.
- **Reddedilen:** Arşivden performans veya genel kabul iddiası 78; bozuk kanıt 65 ile reddedilir.

Kayıt bütünlüğü ile deneyin ispatladığı şey farklı katmanlar.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 04 · Beş profil ve beş aşama çaprazlandı

Nice sınırlarını kapsamak için −5, 0, +1, +5 ve +19 seçildi.

- **Sınıf sınırı:** 0 ve +1, P0’ın nice tabanlı ayırdığı iki tarafı doğrudan örnekler.
- **Tekrar:** İkinci soğuk açılış, aynı 25 hücreyi ve aynı girdi kimliklerini yeniden kullanır.

İki tekrar, hücre sayısını 50’ye çıkarmaz; 25 hücre, 50 gözlem vardır.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 05 · İstenen sınıf ile fiilî üyelik ayrıldı

SCHED_EXT isteği, özel BPF politikası yüklenmeden fiilî üyelik anlamına gelmez.

- **Yüklemeden önce:** SCHED_OTHER ve SCHED_EXT isteği ayrı sınandı; ikisi de özel üyelikte değildi.
- **Bağlı ve ayrılmış:** Politika bağlıyken yalnız açıkça katılan üyeydi. Ayrılma sonrası yeni SCHED_EXT isteği tekrar varsayılana düştü.

Sysfs durumu ve süreç üyeliği birlikte okunmadan sonuç çıkarılmaz.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 06 · Her hücre doğru iş çıktısı üretmeli

Durum ve sınıf kaydı tek başına yeterli değildir.

- **İş doğruluğu:** Her süreç 1.000.000 adım tamamlar; bağımsız hesap özet değeriyle karşılaştırır.
- **Güvenli kapsam:** Konuk işareti, Q35 ve tek vCPU yoksa sonda ana sistemde yükü başlatmadan reddeder.

Çıktı, süreç politikası, nice ve fiilî üyelik birlikte kontrol edildi.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 07 · 25 farklı hücrenin tamamı geçti

Birinci ve ikinci konuk açılışı aynı işlevsel sonucu verdi.

- **Sayım:** Her açılışta 25/25; iki açılış toplamı 50 gözlem.
- **Geçerlilik:** Bu, proje önerisindeki 25 kontrol hücresi hedefini tek vCPU kapsamıyla karşılar.

Genel çekirdek güvencesi veya tüm G1–G8 koşullarının kapanışı değildir.

[Slaytın dayanağı](../../experiments/hafta14/2026-12-13-guest-matrix/summary.json)

## Slayt 08 · Yeni süreçte varsayılana dönüş doğrulandı

Ayrılma kaydı ve enable_seq değişimi, P0 yaşam döngüsüyle karşılaştırıldı.

- **Bu deney:** Ayrılma sonrası açılan yeni SCHED_EXT istekli işler özel sınıf dışında tamamlandı.
- **İlgili farklı kanıt:** Mevcut gözlemci PID’sinin korunması Hafta 10 ve 11’de ayrı sınandı.

İki deney birbirini tamamlar ama aynı iddia için birbirinin yerine geçmez.

[Slaytın dayanağı](../../docs/hafta14/README.md)

## Slayt 09 · Performans artık ayrı bir pilot sorusu

İşlevsel matris geçti; gecikme ve arka plan üretimi için eşlenmiş pilot gerekir.

- **Tekrar:** make week14-live LAB=… OUT=… gerçek misafir matrisini yeniden üretir.
- **Sınırlar:** SMP, watchdog, üretim yükleri ve canlı pencere muhasebesi bu matrisin dışında.

İşlevselliğin geçmesi, hızın artacağını garanti etmez.

[Slaytın dayanağı](../../docs/hafta14/README.md)
