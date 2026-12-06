# Hafta 5 · Karar sözleşmesi ve analitik sınır örnekleri

[Hafta 5](README.md) · [İP2 model arşivi](../../experiments/hafta5/2026-12-06-model/README.md) · [Önceki model tanımı](../hafta3/README.md)

## 1. Kapsam ve değişkenler

Bir görev `(kimlik, sınıf, geliş, CPU ihtiyacı)` ile ifade edilir. Sınıflar
`interactive` ve `background`; zaman adımı 1 model ms, CPU sayısı birdir.
Başvuru formundaki varsayılan 4/20/8/20 ayarı sırasıyla dilim, pencere, etkileşimli
tercih bütçesi ve son hazır kuyruğa girişten beri yaşlandırma eşiğini tanımlar.
Linux'taki PID yaşam döngüsü, I/O, gönüllü CPU bırakma, göç ve bağlam maliyeti
bu sonlu referans modelinde temsil edilmez; bunlar çekirdek uygulamasının ayrı
kabul koşullarıdır. Kapasite testi modeldeki 256 kayıt girdisini sınar, kernel
map kapasitesi veya PID yeniden kullanımının güvenliğini kanıtlamaz.

## 2. Her adımda işlem sırası

| Sıra | Gözlenebilir model kuralı | Beklenen koşul |
|---|---|---|
| 1. Pencere ve kabul | Pencere sınırında bütçe ayara döner; devreden kredi yoktur. Yeni gelenler geliş ve sayısal kimliğe göre kuyruğa alınır. | Yeni geliş, devam eden dilimi kendi başına kesmez. |
| 2. Yeniden kuyruğa giriş | Dilim bittiğinde veya bütçe sıfırken arka plan bekliyorsa çalışan etkileşimli görev geri alınır. | Yeni sıra numarası ve yeni hazır-kuyruk başlangıcı atanır. Özel politika dışındaki RR bütçeye göre kesmez. |
| 3. Seçim | RR FIFO; özel modelde önce yeterince yaşlanan aday, eşit yaşta FIFO. Yoksa bütçe ve arka plan varlığına göre sınıf, sonra FIFO. | Yalnız bir sınıf çalışılabilir durumdaysa hazır iş varken CPU boş kalmaz. |
| 4. Muhasebe | Bir adım CPU işi tüketir; bütçe yalnız etkileşimli çalışma sırasında ve sıfıra kadar azalır. | Hazır kuyruğunda beklemek bütçe tüketmez. |
| 5. Tamamlama | Kalan işi sıfırlanan görev bitiş zamanı alır ve tekrar seçilmez. | Talep edilen CPU adımlarının toplamı korunur. |

Yaşlandırma eşiği çalışmak için bir **uygunluk koşuludur**, azami gecikme
garantisi değildir. Aynı anda birden çok yaşlı aday bekleyebilir. Benzer şekilde
tercih bütçesi bir işlemci kotası değildir; etkileşimli tek sınıf, bütçe
bitiminden sonra da ilerler.

## 3. Analitik örnekler ve karşı örnek

**Yeni geliş ile yeniden kuyruklama aynı anda.** Dilim 2, eşik 1 model
ms; görev 1 (arka plan, geliş 0, CPU 5), görev 2 (arka plan, geliş 2,
CPU 2). CPU sırası `1,1,2,2,1,1,1` olmalıdır. İlk görevin ikinci gelişten
sonra 4. adımda hazır beklemesi 2 ms, sonraki yeniden seçimde 0 ms'dir. Bu
örnek eski yaşın sonraki dilime taşınmaması gerektiğini gösterir.

**Aynı yaşta FIFO.** Eşik 2, dilim 2, üç girdi aynı anda gelir. Kısa iş
başlangıçta seçilir; iki arka plan işi eşiğe eşzamanlı ulaştığında küçük
kimlikle kabul edilen iş öne geçer. Kuyruktaki eşitlik rastgele çözülmez.

**Daha az tercih bütçesi her sonucu iyileştirmez.** Küme yükünde 4 ms dilimli
RR yerine P3 kullanıldığında etkileşimli ortalama ilk yanıt 15,833'ten 20,000
model ms'ye, toplam bekleme 15,833'ten 36,250 model ms'ye yükselir; arka
planın en uzun hazır beklemesi 19'dan 17 model ms'ye iner. Bu, hedeflerin
birbiriyle çatışabildiğini gösteren karşı örnektir. Linux performans çıkarımı
değildir. [Ham iz ve özet](../../experiments/hafta5/2026-12-06-model/README.md).

## 4. Doğrulamanın ayrıştırılması

1. Girdi/çıktı denetimi görev kimliği, sınıf, CPU ihtiyacı ve ölçüt eşitliklerini kontrol eder.
2. Karar denetimi ayrı bir sıralı Python hazır listesiyle her 1 ms satırındaki görev, gerekçe, seçim işareti, hazır bekleme ve bütçenin eşitliğini ister.
3. Arşiv doğrulaması ham CSV karmalarını ve bitiş ölçülerinden özetin yeniden hesaplanmasını denetler. Kasıtlı değiştirilmiş karar gerekçesi ve bekleme alanı testte reddedilir.
4. Ayrı Linux A/A kaydı ölçüm düzeneğinin oynaklığını gösterir; değişmez model tekrarları yerine istatistiksel gözlem olarak kullanılmaz.

Kaynak dayanağı: [Araştırma önerisi, yöntem ve İP2](../basvuru/2209a/README.md) ve
[OSTEP, CPU Scheduling: Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf).
