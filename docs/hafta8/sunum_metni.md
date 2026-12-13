# Hafta 08: Sunum metni

**Faz duyarlılığı ve yük baskısı**

Üç model yük ailesinde pencere hizasının ve artan arka plan talebinin zamanlama kararlarına etkisi

[Sunum](Kernel_CPU_Hafta_08_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_08_Akademik_Rapor.pdf)

## Slayt 02: Faz ve arka plan baskısı sonucu değiştiriyor mu?

İP2’nin kapanışında Hafta 7’nin ayrılmış üç girdisi, kontrollü dönüşümlerin başlangıç noktası oldu.

- **Faz sorusu:** Kısa işin zaman penceresiyle çakışması değiştiğinde önceki kazanım korunuyor mu?
- **Yük sorusu:** Uzun işlerin CPU talebi arttığında üç kabul sınırı birlikte kalıyor mu?

Bu çalışma modelden çekirdeğe geçiş için sınırları belirler.

[Slaytın kaynağı](../../docs/hafta8/README.md)

## Slayt 03: Üç yük ailesi 30 stres hücresi oluşturdu

Her girdi için beş faz ve iki arka plan talep seviyesi kullanıldı.

- **Faz:** Kısa iş gelişlerine 0, 5, 10, 15 veya 19 model ms eklendi. Uzun iş gelişleri değişmedi.
- **Baskı:** B100 özgün arka plan talebi. B150, her uzun işin talebini 1,5 ile çarpıp yukarı yuvarlıyor.

Her hücrede RR4 ve dört P ayarı olmak üzere beş koşu var.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/manifest.json)

## Slayt 04: Eşikler önceki haftayla aynı kaldı

Özel politika, aynı dönüşümü geçiren RR4 ile kıyaslandı. Dilim 4, pencere 20 model ms.

- **Koruma:** Kısa iş P95 ve ortalama toplam bekleme farkı en fazla 0; en uzun arka plan hazır bekleme farkı en fazla +2 model ms.
- **Ayarlarda fark:** P0 bütçe/yaş 8/20, P4 12/20, P9 4/10, P10 12/40 model ms.

Eşikler veri görüldükten sonra gevşetilmedi; Linux yüzde hedeflerinden farklıdır.

[Slaytın kaynağı](../../docs/hafta8/teknik_rapor.md)

## Slayt 05: İki dönüşüm tanı kontrolü olarak kullanıldı

150 baskı koşusuna ek olarak 30 model kontrolü çalıştırıldı.

- **T20:** Tüm gelişlere +20 eklenince ilk 20 boş adım, sonra aynı göreli iz ve bir üst pencere indeksi beklendi.
- **TERS:** CSV ters çevrildi; kimlikler korununca görev sonuçları ve karar izi aynı olmalıydı.

30/30 kontrol başarılı; bu belirli dönüşümler için sonuçtur.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/kontroller.csv)

## Slayt 06: Hiçbir ayar 30 hücrenin tamamını geçmedi

Geçiş için üç eşik aynı hücrede birlikte sağlanmalıydı.

- **P4:** 20/30 ile en yüksek sayıya ulaştı; yine de en kötü toplam bekleme +1,300 ve arka plan farkı +5 model ms.
- **Diğerleri:** P0 10/30, P9 0/30, P10 15/30. Bu sayılar bağımsız rastgele örneklerden başarı olasılığı değildir.

En çok hücreyi geçen ayar, genellenebilir kazanan sayılmadı.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/dayaniklilik.json)

## Slayt 07: Talep sabitken faz arka plan sonucunu değiştirdi

Düzensiz periyot ailesinde B150 altında P4’ün faz 15 ve 19 koşulları karşılaştırıldı.

- **Faz 15:** RR4’e göre arka planın en uzun hazır bekleme farkı −1 model ms idi; +2 sınırı içinde kaldı.
- **Faz 19:** Fark +3 model ms’ye çıktı ve sınır aşıldı. Her iki koşulda toplam talep ve son bitiş 389 model ms.

Fark iş miktarından değil, geliş sırasının pencereyle çakışmasından kaynaklanıyor.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/ozet.csv)

## Slayt 08: Aynı fark, aynı mutlak gecikme değildir

Düzensiz periyot ve B150’de P10’un arka plan sonucu iki fazda +11 model ms idi.

- **Faz 15:** P10 34 model ms, karşılığı RR4 23 model ms.
- **Faz 19:** P10 31 model ms, karşılığı RR4 20 model ms.

Mutlak değerler ve eşlenmiş fark birlikte okunmalıdır.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/ozet.csv)

## Slayt 09: Ham izler kararın nasıl çıktığını gösteriyor

180 koşu, girdi/görev/iz olarak 540 CSV üretti.

- **Denetim:** CPU talebi, boş adımlar ve sıra kararları ham izden doğrulandı; bağımsız hazır liste yürütmesi kullanıldı.
- **Kayıt:** Manifest girdi ve çıktı kimliklerini; denetim tablosu T20 ve TERS sonuçlarını saklıyor. Arşivde 66 otomatik test geçti.

Özet tablosu yanlışsa sonuç, etiket veya izden yeniden türetilebilir.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/README.md)

## Slayt 10: Faz deneyi ile T20 aynı dönüşüm değildir

İlkinde rekabetin hizası değişir, ikincisinde zaman ekseni tam pencere ötelenir.

- **Faz:** Yalnız kısa görevler +0, +5, +10, +15, +19 model ms kayar; arka plan gelişleri sabit kalır.
- **T20:** Her iki sınıf +20 kayar. Baştaki boş pencere çıkarıldığında göreli süreler ve normalize edilmiş karar izi korunmalıdır.

T20'nin geçmesi, kısa işleri tek başına kaydırınca aynı sonucun çıkmasını gerektirmez.

[Slaytın kaynağı](../../docs/hafta8/teknik_rapor.md)

## Slayt 11: P9 neden hiçbir hücreyi geçmedi?

Arka plan kriterinden geçmek, üçlü karar kuralını tek başına karşılamaz.

- **Arka plan:** P9'un en kötü en uzun hazır bekleme farkı +1 model ms ile +2 sınırının içinde kalır.
- **Ön plan:** Toplam beklemenin en kötü farkı +35,733 model ms'dir. Üç ölçüt birlikte değerlendirildiğinde P9 0/30 hücre geçer.

Düşük bütçe ve erken yaşlandırma, ön planın yeniden bekleme maliyetini kendiliğinden ortadan kaldırmaz.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/dayaniklilik.json)

## Slayt 12: Hücre kimliği RR eşleşmesinin şartıdır

Aynı dilim yeterli değildir; başlangıç ailesi, faz ve arka plan talebi de aynı olmalıdır.

- **Eşleştir:** Aynı dönüşüm kimliğindeki özel ayarla RR4 satırını eşleştir; her üç işaretli farkı aynı yönde hesapla.
- **İncele:** En kötü farklı ölçütleri farklı hücreler üretebilir. Bir ayarın özet satırını tek koşu sonucu gibi okuma.

Yanlış referans, politika farkına iş yükü farkını da katar.

[Slaytın kaynağı](../../experiments/hafta8/2026-12-06-model/ozet.csv)

## Slayt 13: P0, geliştirme referansı olarak sabitlendi

Özel çekirdek prototipi için 4/20/8/20 ms parametreleri kayda alındı.

- **Kapsam ve durum:** Yalnız seçili işler katılacak; kuyruk, pencere ve karar olayları ayrı doğrulanacak.
- **Geri dönüş:** Özel politikanın yüklenmesi, fiilî etkinliği ve kaldırma sonrası varsayılan davranış izole konukta doğrulanacak.

G1–G8 bir kabul planı; tamamlanmış çekirdek sonuçları listesi değildir.

[Slaytın kaynağı](../../docs/hafta8/gecis_sozlesmesi.md)

## Slayt 14: İP2, sınırları göstererek kapandı

Olumlu tekil koşular genel bir parametre kazananı üretmedi.

- **Geçerlilik:** Üç sabit girdi, iki yük baskısı ve beş faz sınandı. Gerçek I/O, çok çekirdek ve duvar zamanı yok.
- **Sıradaki kanıt:** İP3, güvenli konukta P0 işlevselliğini sınar. Kontrollü Linux performans karşılaştırması ayrı aşamadır.

Bu haftadan çekirdeğe sonuç değil, referans ve test sözleşmesi aktarıldı.

[Slaytın kaynağı](../../docs/hafta8/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

Model stres deneyi

- **Doğrulanan:** 150 stres koşusu ve 30 değişmezlik kontrolü; referans P0 ile çekirdeğe geçiş sözleşmesi yazıldı.
- **Sınır:** Hiçbir aday tüm stres hücrelerini geçmedi; sonuçlar canlı çekirdek deneyi değil.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta8/README.md)
