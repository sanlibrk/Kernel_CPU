# Hafta 03: Sunum metni

**Karar izi ve parametre pilotu**

Zaman dilimi, tercih bütçesi ve yaşlandırma eşiği aynı iş yükleri üzerinde sınandı

[Sunum](Kernel_CPU_Hafta_03_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_03_Akademik_Rapor.pdf)

## Slayt 02: Her kararın gerekçesi artık izlenebiliyor

Üçüncü hafta, görev sonucu tablosunu her 1 ms adımın karar iziyle tamamladı.

- **Görev CSV’si:** İlk çalışma ve tamamlama sonucu kaydedilir.
- **İz CSV’si:** Seçilen görev, neden, hazır bekleme ve bütçe/pencere hareketi kayıtlıdır. İz açıldığında görev sonuçlarının değişmemesi sınandı.

Özet, ham sonuç ve karar izi birlikte okunarak açıklanabilir.

[Slaytın kaynağı](../../docs/hafta3/README.md)

## Slayt 03: Bir iz satırı bir model milisaniyesidir

time_ms=t satırı [t, t+1) model aralığını temsil eder. Gerçek saat ölçümü değildir.

- **Karar alanları:** task_id, class, reason ve dispatched yeni seçim ile devamı ayırır. Aynı görev yeniden seçilebildiği için seçim sayısı bağlam değiştirme sayısı değildir.
- **Muhasebe alanları:** budget_before_ms ve budget_after_ms tercih hareketini gösterir. remaining_ms ve window_reset CPU talebi ve yenilemeyi denetlemeyi sağlar.

RR izinde bütçe kaydedilebilir; RR seçiminde bütçe kullanılmaz.

[Slaytın kaynağı](../../docs/hafta3/README.md)

## Slayt 04: Bütçe yenilenmesi tek başına kesme yapmaz

Yaşlandırma ve tercih kararı yalnız yeni seçim anında değerlendirilir.

- **Yeniden seçim:** İş tamamlanınca, zaman dilimi dolunca veya arka plan hazırken çalışan etkileşimli işin bütçesi tükenince seçim yapılır.
- **Bütçe hesabı:** Yalnız etkileşimli görevin CPU çalışması bütçeyi düşürür. Arka plan çalışması ve bekleme bütçe tüketmez.

Yeni görevin gelişi veya pencere dönüşü, tek başına yürüyen dilimi kesmez.

[Slaytın kaynağı](../../docs/hafta3/README.md)

## Slayt 05: Her politika kendi RR zaman dilimiyle eşleşti

20 model ms pencere sabit tutuldu. P0 çevresinde her ayar yalnız bir değişkeni değiştirir.

- **Parametreler:** P0: q=4, B=8, A=20. P1/P2 zaman dilimini 2/8; P3/P4 bütçeyi 4/12; P5/P6 yaşlandırmayı 10/40 yapar.
- **Eşleşme:** Üç yükte 21 politika ve 9 RR koşusu, toplam 30. P1 RR2’ye, P2 RR8’e; kalanlar RR4’e karşılaştırılır.

Deterministik pilot tam faktöriyel tarama veya 30 bağımsız istatistiksel tekrar değildir.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/manifest.json)

## Slayt 06: Karma yükte eşik küçülünce kısa iş gecikti

P0, karışık yükün ilk yanıtını 11’den 3 model ms’ye indirdi. P5’te eşik 10 model ms’ye alınınca ortalama 9,5 oldu.

- **Mekanizma:** Daha erken yaşlanan arka plan işi kısa işe ayrılan seçim fırsatını kullanabilir.
- **Yorum:** Karışık örnekte bütün koşuların son bitişi 376 model ms’dir; kısa iş gecikmesi aynı kalmak zorunda değildir.

Daha küçük yaşlandırma eşiği, kısa işlere her zaman avantaj sağlamaz.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/summary.csv)

## Slayt 07: Yoğun yükte parametre takası belirginleşti

P0 ilk yanıtı 31,33’ten 19,33’e indirirken ortalama toplam beklemeyi 252,67’den 303,83’e çıkardı.

- **P4:** Daha geniş tercih bütçesi P0’a göre toplam beklemeyi düşürdü; ilk yanıtı P0’a göre uzadı.
- **P6:** İlk yanıt ve toplam bekleme RR4’ten kötü. Yedi ayarın tamamında toplam bekleme kendi RR eşleşmesini aştı.

Aynı yükte ayar sıralaması, seçilen başarı ölçütüne göre değişebilir.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/summary.csv)

## Slayt 08: Beşinci milisaniyede gelen iş sekizde seçildi

Karışık P0 izinde görev 4’ün gelişi ile ilk yürütümü arasında üç model ms vardır.

- **5–7 ms:** Arka plan görevi 2 sürer. Yeni kısa iş dilimi kesmez; bütçe 8 model ms düzeyinde kalır.
- **8–9 ve 20 ms:** Görev 4 iki adım çalışır; bütçe 8 → 7 → 6 olur. 20. ms’de pencere yenilenir; arka plan görevi bütçeyi harcamaz.

Zaman çizelgesi, beklemenin ve tercih muhasebesinin hangi olaydan doğduğunu gösterir.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/traces/mixed-P0.csv)

## Slayt 09: Arka plan kontrolü RR ile aynı kaldı

Yalnız arka plan yükünde tüm ayarların görev bazındaki sonuçları aynı zaman dilimli RR ile aynıdır.

- **Gözlem:** Son bitiş 360 model ms ve CPU boşluğu 0 model ms. Etkileşimli ölçüt, sınıf yokken boş bırakılır.
- **P95:** Sonlu görevlerin ilk yanıt dağılımına aittir. Linux uyanma gecikmesi ya da bağımsız koşular arası belirsizlik ölçüsü değildir.

Kontrol, sınıf tercihi uygulanmayan bu örnekte beklenmeyen bir fark bulunmadığını gösterir.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/summary.csv)

## Slayt 10: Ek 18 yöntem toplamı 31’e çıkardı

13 önceki test, 12 yeni iz testi ve 6 analiz testi geçti; başarısız ya da atlanan yöntem yok.

- **İz ve sınır:** Bütçe, pencere, rastgele yüklerde süre muhasebesi ve iz açma/kapama eşitliği kontrol edildi.
- **Bozuk veri:** Eksik/sırasız satır ve tutarsız CPU/bütçe kayıtlarının başarılı özet üretmesi engellendi.

Test yöntemi sayısı ile yöntemlerin içinde koşulan senaryo sayısı aynı değildir.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/tests.txt)

## Slayt 11: Eşleştirme mutlak sonuca göre farklı sıralama verir

Karma yükte P1 en düşük yanıtı verir, P2’nin kendi RR’sine göre azalması daha büyüktür.

- **P1 / RR2:** 1 ve 5 model ms: değişim −4. Son sayı küçük, referans da küçük.
- **P2 / RR8:** 15 ve 25 model ms: değişim −10. Mutlak sonuç P1’den yüksek, eşleştirilmiş fark daha büyük.

Mutlak hizmet süresi ve müdahalenin eşleştirilmiş model farkı aynı soruyu yanıtlamaz.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/summary.csv)

## Slayt 12: Yaş eşiği ile çalışmanın başlangıcı ayrışır

İki ms seçim dilimli sınır testinde üç yakın eşik, farklı ilk çalışma anları üretebilir.

- **3 ve 4 ms eşik:** Her ikisinde ilk çalışma 4 model ms. Seçim olanağı karar noktasına bağlıdır.
- **5 ms eşik:** İlk çalışma 6 model ms. Eşik aşılır, fakat yürüyen dilim yalnız bu olayla kesilmez.

Yaşlandırma bekleyeni değerlendirir; sert yanıt garantisi değildir.

[Slaytın kaynağı](../../tests/test_trace.py)

## Slayt 13: Denetçi hangi hatalı kayıtları reddeder?

Yalnız başarılı tabloyu göstermek, veri üretimindeki kusurları ayıklamaya yetmez.

- **Zaman ve iş:** Sırasız veya eksik adım, varıştan önce çalışma ve tamamlanan CPU adımlarının talebe uymaması kabul edilmez.
- **Anlam ve sınıf:** Bütçe değişimi mümkün olmalı; görev sınıfı yoksa ölçüt boş kalmalıdır. Sıfır gecikme başka bir anlam taşır.

Aykırı girdiye karşı başarısızlık da doğrulayıcının işlevsel kanıtıdır.

[Slaytın kaynağı](../../tests/test_week3_analysis.py)

## Slayt 14: Ön kontrol yükleme kanıtı değildir

Salt okunur ön kontrol Linux 6.18.57 ve GCC 14.2.0 ortamını kaydetti.

- **Gözlem:** sched_ext durumu ve vmlinux BTF süreçten görünmüyordu. SCHED_CLASS_EXT kayıtlı değildi; destek bilinmiyor olarak bırakıldı.
- **Açık adım:** Uygun BTF/araç zinciri, izole konukta örnek politikayı yükleme ve varsayılana dönme sonraki aşamadır.

Arayüz görünürlüğü, çekirdekte özelliğin kesin olarak bulunup bulunmadığını tek başına göstermez.

[Slaytın kaynağı](../../experiments/hafta3/2026-11-16/kernel_support.json)

## Slayt 15: Pilotun bulgusu iş yüküne bağımlılık

Sınırlı pilot hangi ölçütte hangi yönün değiştiğini ve nedenini denetlenebilir hale getirdi.

- **Tekrar üretim:** make week3 görev ve iz CSV’lerini yeni sonuç dizininde üretir; tarihi arşivi değiştirmez.
- **Açık bilimsel soru:** Sonlu modeldeki ödünleşimlerin gerçek çekirdek ve uyanma ölçümlerine etkisi ayrı deney gerektirir.

Üçüncü hafta genel optimum veya Linux performans kazancı ilan etmez.

[Slaytın kaynağı](../../docs/hafta3/README.md)

## Slayt 16: Kanıt, kapsam ve yeniden üretim

C modeli ve parametre pilotu

- **Doğrulanan:** Karar izi, zaman dilimi eşlemesi, 30 model koşusu ve 31 tarihsel test.
- **Sınır:** Canlı çekirdek yüklemesi ve gerçek P0–stok karşılaştırması yapılmadı.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta3/README.md)
