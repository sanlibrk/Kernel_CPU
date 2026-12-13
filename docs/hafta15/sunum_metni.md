# Hafta 15 · Sunum notları

**Eşlenmiş ölçüm ve ilk Linux A/B pilotu**

Önce stok Linux oynaklığı ölçüldü; sonra aynı QEMU konuğunda varsayılan zamanlama ile P0 karşılaştırıldı.

[Teknik rapor](Burak_Sanli_Hafta15_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_15_Guncel_Sunum.pdf) · [Hafta sayfası](README.md)

## Slayt 02 · İki farklı pilot iki ayrı soruyu yanıtlıyor

A/A düzeneğin oynaklığını, A/B bu tek konuk profilindeki yönü gösterir.

- **Stok A/A:** Konteynerde iki kol da varsayılan Linux; etiketler yalnız sırayı dengeler.
- **Konuk A/B:** Tek vCPU’lu QEMU’da A varsayılan, B doğrulanmış özel P0 üyeliğidir.

Toplamlar ve etkiler ayrı raporlanır; ham veriler birleştirilmedi.

[Slaytın dayanağı](../../docs/hafta15/README.md)

## Slayt 03 · Aynı zamanlayıcıda bile gecikme oynuyor

İki ayrı stok serinin her birinde 16 düzen dengeli çift çalıştırıldı.

- **İstek muhasebesi:** Toplam 6.400 istek sunuldu; 6.386 tamamlandı, 14 kaçtı ve yarım kalan olmadı.
- **Oynaklık:** Mutlak göreli uyanma P95 farkı P90’da serilere göre %37,9 ve %32,4.

Konteyner oynaklığını QEMU’daki politika etkisinden çıkaramayız.

[Slaytın dayanağı](../../docs/hafta15/README.md)

## Slayt 04 · Her çiftte aynı çekirdek ve aynı iş yükü

İki temiz açılışta aynı AB–BA–BA–AB sırası; toplam sekiz eşlenmiş çift.

- **İstek düzeni:** 600 ms pencere, 20 ms periyot ve kol başına 30 kısa iş; iki sürekli arka plan işçisi.
- **Kapsam kanıtı:** Nice 0 ve +5; A’da özel üyelik yok, B’de katılımcılar pencere başı ve sonunda fiilen üye.

P0 her B kolunun sonunda temiz biçimde ayrıldı.

[Slaytın dayanağı](../../docs/hafta15/README.md)

## Slayt 05 · Gecikme ile iş ilerlemesi birlikte okunur

Birincil ölçüt planlanan geliş ile işin başlatılması arasındaki süre.

- **Uyanma P95:** Başlayan işlerin sıralı dağılımında en yakın sıra seçilir; kayıp ve yarım iş ayrıca sayılır.
- **Arka plan:** Yalnız pencere içinde biten iş birimleri ve işçi başına sonuç kaydedilir; CPU zamanı diye sunulmaz.

Karşılaştırma medyanının hangi paydadan geldiği açık tutulur.

[Slaytın dayanağı](../../docs/hafta15/README.md)

## Slayt 06 · Bu pilotta P0 daha yüksek uyanma P95 verdi

Kol başına koşu P95’lerinin medyanı, varsayılanda 0,939 ms ve P0’da 4,743 ms.

- **Eşlenmiş fark:** B−A medyanı +3,714 ms; sekiz çiftin tamamında yön P0 aleyhine.
- **Kayıp denetimi:** Her iki kolda 240/240 tamamlandı; kayıp veya yarım iş gözlenmedi.

Bu tek profilin olumsuz pilot sonucu, bütün iş yüklerine genellenmez.

[Slaytın dayanağı](../../experiments/hafta15/2026-12-13-guest/summary.json)

## Slayt 07 · Arka plan toplamı yakın kaldı

Toplam tamamlanan iş birimleri A’da 140.687, B’de 140.308.

- **Çift farkı:** Eşlenmiş yüzde fark medyanı −%0,072. Tekil çiftler iki yöne de değişti.
- **Yorum:** Yakın arka plan toplamı, ön planın uyanma gecikmesindeki kötüleşmeyi ortadan kaldırmaz.

İki ölçüt birlikte raporlanır; tek eşik başarı değildir.

[Slaytın dayanağı](../../experiments/hafta15/2026-12-13-guest/summary.json)

## Slayt 08 · Ham kayıtlar sayı ve sınıf hatalarına karşı denetlenir

Canlı seri dosyaları çift sırasını, üyeliği, iş sayısını ve zaman sınırlarını taşır.

- **Bağımsız doğrulama:** Yanlış politika, eksik iş, yeniden kullanılan aynı günlük veya bozuk checksum reddedilir.
- **Çalıştırma:** make week15-live izole misafiri; make week15-stock-pilot yalnız stok ölçümünü çalıştırır.

Arşiv doğrulayıcısı yeni misafir başlatmadan da sonuçları yeniden hesaplar.

[Slaytın dayanağı](../../docs/hafta15/README.md)

## Slayt 09 · Ana karşılaştırma daha geniş örneklem gerektiriyor

Bu çalışma İP4’e ilk veri sağlar ama ana deneyin yerine geçmez.

- **Açık iş:** Ana gecikme kolu için 1.000 örnek ve önerideki yük hücreleri; önce hedef konukta stok A/A.
- **Bilimsel karar:** P0’ı kazanan ilan etmek ya da pilotun sonucuna göre fark ettirmeden ayar seçmek doğru olmaz.

Bu pilotta P0 daha yavaştı; sonraki deney bunun hangi yükte ve neden değiştiğini sınar.

[Slaytın dayanağı](../../docs/hafta15/README.md)
