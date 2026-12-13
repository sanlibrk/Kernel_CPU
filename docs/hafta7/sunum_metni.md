# Hafta 07: Sunum metni

**Görülmemiş yüklerde parametre ödünleşimi**

Ayrılmış sınama ile ilk yanıt, toplam bekleme ve arka plan ilerlemesinin modeldeki karşılıklarını birlikte değerlendirme

[Sunum](Kernel_CPU_Hafta_07_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_07_Akademik_Rapor.pdf)

## Slayt 02: Bir ölçütte kazanmak yeterli mi?

İP2’nin bu adımı, özel politikanın üç yeni yük ailesinde aynı zaman dilimli RR’ye göre davranışını inceliyor.

- **Soru:** Kısa iş daha erken CPU alırken daha sonra daha fazla bekliyor mu?
- **Koruma ölçütü:** Arka planın en uzun kesintisiz hazır beklemesi de ayrı izleniyor.

Üç ölçüt birlikte değerlendirildi; model ms Linux gecikmesi değildir.

[Slaytın kaynağı](../../docs/hafta7/README.md)

## Slayt 03: Altı girdi neden ikiye ayrıldı?

Üç aile, bir kalibrasyon ve bir ayrılmış sınama girdisiyle temsil edildi.

- **Düzensiz periyot:** İki kümede de 24 kısa ve 4 uzun iş bulunuyor; gelişler ve talepler farklı.
- **Dalga ve değişen arka plan:** Dalga sınaması 30 kısa / 4 uzun; değişen arka plan sınaması 28 kısa / 7 uzun iş içeriyor.

Ayrılmış sınama seçim kuralına girmedi; bu, istatistiksel bağımsızlık kanıtı değildir.

[Slaytın kaynağı](../../docs/hafta7/teknik_rapor.md)

## Slayt 04: Her politika kendi RR karşılığıyla kıyaslandı

On bir özel ayar ve üç RR dilimi her girdide birer kez çalıştırıldı.

- **Eşleme:** q=2 ayarı RR2, q=4 ayarı RR4, q=8 ayarı RR8 ile karşılaştırıldı.
- **Seçim kapsamı:** Aday kararı yalnız q=4 ayarlarıyla sınırlı. Dört ek birleşim bütün parametre uzayını taramıyor.

84 koşu toplamı önceki haftaları içermez.

[Slaytın kaynağı](../../experiments/hafta7/2026-12-06-model/manifest.json)

## Slayt 05: İlk yanıt ve toplam bekleme farklıdır

Kısa görev ilk CPU erişiminden sonra yeniden kuyruğa girebilir.

- **İlk yanıt P95:** İlk CPU adımından geliş zamanı çıkarılır. Sıralı örneklerde tavan(0,95 × n) konumu alınır.
- **Toplam bekleme ve arka plan:** Toplam bekleme bitiş eksi geliş eksi CPU talebidir. Arka plan ölçütü bir hazır kuyruk aralığının en uzun süresidir.

Bu üçüncü ölçüt gerçek Linux işçisi işlem hacmi değildir.

[Slaytın kaynağı](../../docs/hafta7/README.md)

## Slayt 06: Üç eşik aynı anda uygulanır

Her fark, özel politika sonucu eksi aynı girdideki RR sonucudur.

- **Kalibrasyon:** Üç kalibrasyon girdisi üzerinde her ölçütün en kötü farkı ayrı alınır.
- **Kabul ve Pareto:** Eşikler sırayla 0, 0 ve +2 model ms. Pareto listesi bir ayarın eşikleri geçtiğini göstermez.

Aday çıkmazsa seçim kuralı kazanan ilan etmez.

[Slaytın kaynağı](../../experiments/hafta7/2026-12-06-model/karar.json)

## Slayt 07: Kalibrasyonda uygun aday çıkmadı

P4 toplam bekleme sınırını, P10 arka plan sınırını aştı.

- **P4:** En kötü ilk yanıt −1, toplam bekleme +3, arka plan hazır bekleme +2 model ms.
- **P10:** İki kısa iş ölçütü iyileşti: −7 ve −2,458 model ms. Arka plan +7 model ms ile +2 sınırını aştı.

Kısa iş kazanımı arka plan ihlalini telafi etmek için kullanılmadı.

[Slaytın kaynağı](../../experiments/hafta7/2026-12-06-model/karar.json)

## Slayt 08: Dalga yükünde erken yanıtın bedeli var

Ayrılmış dalga girdisinde P0, RR4’e göre kısa işlerin ilk CPU erişimini hızlandırdı.

- **İlk yanıt:** P95, 53’ten 44 model ms’ye düştü.
- **Toplam bekleme:** Ortalama 43,800’den 58,567 model ms’ye çıktı. İlk erişimden sonraki hazır bekleme bu ölçüte dahil.

P0 bir referans ayarı; sınama sonucu geriye dönük aday seçmez.

[Slaytın kaynağı](../../experiments/hafta7/2026-12-06-model/ozet.csv)

## Slayt 09: İz, arka plan ihlalinin nerede oluştuğunu gösteriyor

Kalibrasyonun düzensiz periyot girdisinde P10 altında görev 4’ü takip ettik.

- **Gözlem:** Görev 4, t=111 ile t=142 arasında 31 model ms hazır bekledi. RR4’te gözlenen en uzun aralık 24 model ms idi.
- **Karar nedeni:** Görev 4 seçildiğinde yaş 31 ve eşik 40’tı. Seçim yaşlandırma değil FIFO gerekçesiyle kaydedildi.

Karşılaştırma görev başına en uzun aralığı kullanır; eş zamanlı iki kesit değildir.

[Slaytın kaynağı](../../docs/hafta7/teknik_rapor.md)

## Slayt 10: 24, 28 ve 30 gözlemde P95'in sırası

Yakın sıra hesabı, kısa işlerin sıralanmış ilk yanıtlarına uygulanır.

- **Hesap:** Tavan(0,95×n), n=24, 28 ve 30 için sırasıyla 23, 27 ve 29 olur. Üç durumda da sondan ikinci gözlem seçilir.
- **Yorum:** Bu denetim deterministik girdi içindeki uçlara yakındır; genel kullanıcı yüzdeliği veya dağılım kestirimi değildir.

Ortalama toplam bekleme ve ilk yanıt P95'i aynı bilgiye indirgenmez.

[Slaytın kaynağı](../../docs/hafta7/teknik_rapor.md)

## Slayt 11: Kısmi birleşimler tam faktöriyel değildir

Temel P0–P6 etrafına yalnız seçilmiş dört etkileşim ayarı eklendi.

- **Eşleştirme:** P7, 2 ms dilim + 4 ms bütçe ile RR2'ye; P8, 8 ms dilim + 12 ms bütçe ile RR8'e bağlanır.
- **Kural çifti:** P9, 4 ms bütçe + 10 ms yaş; P10, 12 ms bütçe + 40 ms yaş kombinasyonudur. İkisi de RR4'e göre değerlendirilir.

Bu dört kombinasyon bütün yüzeyi kapsamaz; genel parametre optimumu bulunmuş değildir.

[Slaytın kaynağı](../../docs/hafta7/teknik_rapor.md)

## Slayt 12: Dolu CPU, daha iyi hizmet anlamına gelmez

Altı girdi doygundu; bütün CPU talebi boş model adımı olmadan işlendi.

- **Talep:** Kalibrasyonda 271, 252 ve 335; ayrılmış sınamada 285, 292 ve 373 model ms CPU işi vardır.
- **Ayrım:** Son bitiş talebe eşit olsa bile, sıralama yüzünden ilk hizmet ve sonraki hazır beklemeler görev bazında değişebilir.

Doygun tek CPU deneyi seyrek erken uyanma davranışını temsil etmez.

[Slaytın kaynağı](../../docs/hafta7/teknik_rapor.md)

## Slayt 13: Bağımsız oynatım kararları denetliyor

84 özet satırı ile 168 ham görev ve iz CSV’si doğrulandı.

- **Süre muhasebesi:** C izindeki CPU adımları ve bütçe, girdi ve görev sonuçlarıyla eşlendi.
- **Bağımsız yürütme:** Python hazır liste modeli karar nedenlerini tekrar çıkardı. Arşivde 54 otomatik test geçti.

Arşiv doğrulaması çekirdek üzerinde test değildir.

[Slaytın kaynağı](../../experiments/hafta7/2026-12-06-model/tests.txt)

## Slayt 14: P0 referans, P10 karşı örnek olarak kalır

Doygun altı sentetik girdi, seyrek veya gerçek Linux yüklerini temsil etmiyor.

- **Bilimsel karar:** Aday yok. Aile başına tek kalibrasyon ve sınama girdisinden genelleme oranı hesaplanamaz.
- **Sonraki soru:** Faz veya arka plan talebi değiştiğinde aynı avantajlar kalıyor mu?

Sonraki hafta parametre terfisi yerine duyarlılık sınaması yapılır.

[Slaytın kaynağı](../../docs/hafta7/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

Model kalibrasyonu ve ayrı sınama

- **Doğrulanan:** 84 koşuda RR eşlemesi; önceden ayrılan sınama girdisi aday seçimine katılmadı.
- **Sınır:** Üç kalibrasyon eşiğini birlikte sağlayan aday ve gerçek Linux performans sonucu yok.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta7/README.md)
