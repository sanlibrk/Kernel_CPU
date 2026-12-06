# Hafta 7 — Görülmemiş yüklerde genelleme ve parametre ödünleşimi

**Gecikme Odaklı CPU Zamanlama · Teknik araştırma raporu**

**Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği**

**Öğrenci no: 210504018 · Danışman: Prof. Dr. Dursun Akaslan**

[Hafta 7 belgeleri](README.md) · [2209/A araştırma önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf) · [Ham arşiv](../../experiments/hafta7/2026-12-06-model/README.md)

## Öz

İş Paketi 2 kapsamında, önceki haftaların zamanlama kuralları üç yeni yük ailesinde iki ayrı giriş kümesiyle incelendi. Toplam 84 deterministik koşunun 66'sı etkileşimli tercih politikası, 18'i zaman dilimi eşleşen Round Robin (RR) referansıdır. Önceden kaydedilmiş seçim kuralı, üç kalibrasyon yükünün en kötü ilk yanıt P95, toplam bekleme ve arka plan hazır bekleme farklarını kullanır. Hiçbir ayar tüm sınırları sağlayamadı. P10 gecikme ölçütlerinde güçlüydü fakat en uzun arka plan hazır beklemesi sınırını aştı. İlk yanıt avantajı ile yeniden kuyruklanma cezası, ayrılmış sınamada yalnız başlangıç ayarı P0 üzerinden gösterildi. **Sonuç bir model kararıdır; Linux performans ölçümü değildir.**

## 1. Soru, teslim ve iş paketi sınırı

2209/A önerisinin §3.1 tablosunda İP2, 5–8. haftalarda modelin genişletilmesi ve sınır koşullarının incelenmesi olarak tanımlanır. §2'deki parametre pilotu, 20 ms sabit pencere çevresinde P0–P6 için tek faktörlü taramadır. Bu rapor o taramayı değiştirmez; yeni girdilerde dört ek etkileşim noktası ve ayrı sınama ekler. Önceki haftaların koşuları 84 sayısına katılmaz.

**Araştırma sorusu:** Önceden görmediğimiz geliş desenleri altında, aynı zaman dilimli RR'ye göre daha düşük ilk yanıt P95 elde eden bir model ayarı, her yükte toplam bekleme artışını engelleyip uzun işlerin hazır bekleme sınırını koruyabilir mi?

**Kapsam:** Tek CPU, sonlu girdi, tek CPU patlaması, tamsayı model adımları. Gerçek I/O uyanması, göç, donanım maliyeti, planlama gecikmesi ya da sınırsız geliş yok. İşçi işlem hacmi ile bu rapordaki hazır bekleme aynı ölçüt değildir. Önerideki gerçek Linux uyanma P95'i, %20 iyileşme ve %10 ilerleme kaybı şartı bu raporda sınanmaz. Özel çekirdek kodu İP3'e kalır.

## 2. Önceden ayrılmış altı girdi

| Yük ailesi | Kalibrasyon: kısa / arka plan | Ayrılmış sınama: kısa / arka plan | İncelenen fark |
|---|---:|---:|---|
| Düzensiz periyot | 24 / 4 | 24 / 4 | Geliş aralığı, sapma, ikinci uzun işlerin gelişleri ve talepleri değişir. |
| Dalga geçişi | 24 / 4 | 30 / 4 | Altı dalganın fazı ve dalga başına kısa iş sayısı değişir. |
| Değişen arka plan | 24 / 7 | 28 / 7 | Kısa gelişler yeniden dağılır; son uzun işlerin yükü artar. |

Dosyalar girişte belirtilen geliş ve CPU talebi farklılıklarını barındırır; C programı aynı girdiyi bütün ayarlarda kullanır. Altı dosya, 70019 tabanı ve ayrı aile/küme tohumlarıyla üretildi. Küçük iş talepleri yalnız 1–6 model ms arasından gelir. Girdiler, değerlendirme boyutları ve seçim kuralı herhangi bir çıktı incelenmeden önce sabitlendi. Ayrılmış sınama verisi deneyde aynı anda arşivlense de seçim fonksiyonu yalnız kalibrasyon değerlerini kullanır. Bu, bağımsız rastgele örnek veya dış geçerlilik garantisi değildir; dar bir tasarım ayrımıdır.

| Küme / aile | Toplam CPU talebi (ms) | Boş adım (ms) | Son bitiş (ms) |
|---|---:|---:|---:|
| Kalibrasyon / düzensiz periyot | 271 | 0 | 271 |
| Kalibrasyon / dalga geçişi | 252 | 0 | 252 |
| Kalibrasyon / değişen arka plan | 335 | 0 | 335 |
| Ayrılmış sınama / düzensiz periyot | 285 | 0 | 285 |
| Ayrılmış sınama / dalga geçişi | 292 | 0 | 292 |
| Ayrılmış sınama / değişen arka plan | 373 | 0 | 373 |

Her hücrede iş bitişi ve CPU toplamı tüm ayarlarda aynıdır; bunlar hazır kuyruktaki tekil işlerin bekleme süresinin değişmediği anlamına gelmez. Bütün hücreler ilk gelişten son bitişe doygun olduğundan, bu sonuçlar seyrek ve CPU'nun gerçekten boş kaldığı yükleri temsil etmez.

## 3. Parametreler ve eşleşme

| Ayar | q: dilim (ms) | B: bütçe (ms) | A: yaşlandırma (ms) | Referans |
|---|---:|---:|---:|---|
| P0 | 4 | 8 | 20 | RR4 |
| P1 | 2 | 8 | 20 | RR2 |
| P2 | 8 | 8 | 20 | RR8 |
| P3 | 4 | 4 | 20 | RR4 |
| P4 | 4 | 12 | 20 | RR4 |
| P5 | 4 | 8 | 10 | RR4 |
| P6 | 4 | 8 | 40 | RR4 |
| P7 | 2 | 4 | 20 | RR2 |
| P8 | 8 | 12 | 20 | RR8 |
| P9 | 4 | 4 | 10 | RR4 |
| P10 | 4 | 12 | 40 | RR4 |

Pencere 20 ms. P7–P10, belirli ikili kombinasyonları araştırır; kesirli ya da tam faktöriyel tasarım olmadığı için bütün etkileşimleri genellemek mümkün değildir. On bir politika ve üç RR her girdi için birer kez çalıştı. RR eşleşmesi başlı başına bir kuantum seçimi değildir. Karar yalnız q=4 ayarları arasında alınır; q=2 ve q=8 koşuları hassasiyet verisi olarak arşivlenir.

## 4. Ölçütler, karar ve denetim

| Ölçüt | İşlemsel tanım |
|---|---|
| İlk yanıt P95 | Kısa işlerde ilk CPU adımı eksi geliş. Sıra tavan(0,95 × n); n=24, 28 veya 30 olduğundan bu örneklerde sondan ikinci gözlem. |
| Ortalama toplam bekleme | Kısa işlerde bitiş eksi geliş eksi CPU talebi. Sonraki bütün hazır beklemeler dahildir. Tam rasyonel sayı olarak özetlenir. |
| En uzun arka plan hazır beklemesi | Bir arka plan görevinin gelişinden ya da yeniden kuyruğa girişinden seçime kadar gözlenen en uzun kesintisiz bekleme. |
| CPU ve bitiş | İzdeki dolu/boş adımlar, görev talebiyle eşleşme ve son görev bitişi. Seçim sayısı gerçek bağlam değiştirme gecikmesi değildir. |

Her metriğin Δ değeri aynı girdi ve zaman dilimindeki özel politika eksi RR'dir. Üç kalibrasyon girdisinin Δ değerlerinde ayrı ayrı maksimum alındı. Bu nedenle aynı puan vektörünün üç bileşeni farklı girdilerden gelebilir. Bir ayar, bir başkasından her eksende daha iyi veya eşit ve en az bir eksende daha iyi ise onu Pareto anlamında baskılar. Eşit puanlar birbirini baskılamaz.

**Geçerlilik ve seçim ayrı basamaklardır.** Adayın üç en kötü farkı için sınırlar sırasıyla 0, 0 ve +2 model ms'dir. Eşiği sağlayan birden çok ayar olursa önce en düşük en kötü ilk yanıt, sonra en düşük bekleme, sonra en düşük arka plan farkı, sonra küçük P numarası kullanılır. Pareto listesinde bulunmak aday olmaya yetmez. Uygun ayar yoksa kural aday çıkarmaz. P0'ın ayrılmış sınamada gösterilmesi, P0'ın bir kazanan olduğu anlamına gelmez.

C izindeki çalışma, görev sonuçları ve bütçe muhasebesi adım başına karşılaştırıldı; ayrı Python hazır-liste yürütmesi seçim nedenini ve bekleme alanlarını yeniden hesapladı. Her girdi için aynı dilimli RR farkları tekrar çıkarıldı. Verici ve doğrulayıcı, 84 özet satırını, karar kaydını ve 168 ham CSV dosyasını doğrular. Beş yeni birim testi, sınama verisinin adayı değiştirmemesini, eşik ihlalinde aday seçilmemesini, q eşleşmesini, Pareto tanımını ve kesirli farkı denetler. Toplam 54 test geçti.

## 5. Kalibrasyon kararı: sıfır uygun aday

| Ayar, q=4 | En kötü ilk yanıt P95 Δ | En kötü toplam bekleme Δ | En kötü arka plan hazır bekleme Δ | Pareto |
|---|---:|---:|---:|---|
| P0 | −1 | +19,542 | −1 | Evet |
| P3 | +2 | +43,042 | −3 | Hayır |
| P4 | −1 | +3 | +2 | Evet |
| P5 | 0 | +13,708 | −2 | Evet |
| P6 | +10 | +34,5 | +4 | Hayır |
| P9 | −1 | +30,5 | −4 | Evet |
| P10 | −7 | −2,458 | +7 | Evet |

Farkların birimi model ms'dir; tablo üç ondalığa yuvarlandı. P4 arka plan sınırının tam ucunda fakat toplam bekleme sınırını aşıyor. P9 arka planı korurken toplam beklemeyi artırıyor. P10 iki kısa iş ölçütünde de iyi görünse bile **+7 > +2** nedeniyle eleniyor. Bir eksendeki kazancı diğer eksene parasal ya da keyfî ağırlıkla dönüştürüp aday çıkarmadık. Pareto sınırı, kabul kümesinin dolu olduğunu göstermez.

![Kalibrasyon: her ölçütte üç hücrenin en kötü farkı](grafikler/kalibrasyon.png)

## 6. Ayrılmış sınama ve görev izi

| Ayrılmış girdi | P0 − RR4 ilk yanıt P95 | P0 − RR4 toplam bekleme ort. | P0 − RR4 arka plan hazır bekleme |
|---|---:|---:|---:|
| Düzensiz periyot | −9 | −12,542 | +1 |
| Dalga geçişi | −9 | +14,767 | −16 |
| Değişen arka plan | −3 | +1,214 | −3 |
| En kötü hücre | −3 | +14,767 | +1 |

Dalga sınamasında P0, ilk yanıt P95'ini 53'ten 44 ms'ye düşürdü fakat ortalama toplam bekleme 43,800'den 58,567 ms'ye çıktı. Kısa işin ilk kez CPU alması ile sonraki hazır kuyruk süreleri aynı değildir. P0 referansının sınama sonuçları geriye dönüp aday seçmek için kullanılmaz.

![Ayrılmış sınama: yalnız başlangıç ayarı P0 ve zaman dilimi eşleşen RR4](grafikler/sinama.png)

**Analitik iz örneği, kalibrasyondaki düzensiz periyot.** P10'da arka plan görevi 4 t=111'den t=142'ye yeniden seçilmeyi bekler (31 ms). t=136'da sayaç sıfır ve görev 1 bütçe kuralıyla seçilir. t=140'ta sayaç yenilenir, etkileşimli görev 117 başlar. t=142'de görev 4, yaşı 31 ile A=40 eşiğinin altında olduğundan yaşlandırma değil FIFO gerekçesiyle seçilir. RR4'te aynı görevin en uzun kaydı 24 ms, t=131 ile t=155 arasındadır. Bunlar aynı mutlak zaman kesiti değildir; iki politikanın iş başına en uzun hazır bekleme gözlemleridir. Hücre düzeyinde arka planın en uzun beklemesi RR4'te 24 ve P10'da 31 ms'dir. Başlangıç ayarı P0'da en uzun bekleme başka görevde, görev 2'de, 22 ms'dir.

**Etkileşim teşhisi.** P10, P4 ile aynı 12 ms bütçe ve P6 ile aynı 40 ms eşiği birlikte kullanır. Birleşimde kalibrasyonun en kötü bekleme farkı negatifken P4 ve P6'da pozitiftir. Aynı karşılaştırmada arka plan farkı +2 ve +4'ten +7'ye çıkmıştır. Bu, bu girdiler ve bu ayar birleşimi için kural etkileşimine işaret eder; daha geniş dağılım veya çekirdek verisi hakkında çıkarım değildir.

## 7. Sınırlar ve sonraki adım

| Tehdit | Etki | Sonraki adım |
|---|---|---|
| Her ailede tek kalibrasyon ve tek sınama | Ortalama laboratuvar oynaklığı ya da genelleme olasılığı tahmin edilemez. | Daha çok bağımsız girdi çeşidi ve zaman fazı; eşikleri önceden kaydetmek. |
| Altı doygun yük | Boş CPU ve daha seyrek kullanıcı davranışı kapsanmadı. | Düşük yoğunluklu aileler ve saf arka plan kontrolü. |
| Parametre etkileşimleri kısmi | Dört ek koşul tüm yüzeyi kapsamaz. | Kurala bağlı dar yayılım veya duyarlılık çalışması; kazanım eşiğini veri sonrası gevşetmemek. |
| Sentetik CPU ve işçi yok | Arka plan hazır beklemesi gerçek işçi ilerlemesi değildir. | İP3'te güvenli çekirdek ortamında olay eşlemesi; daha sonra ayrı Linux A/B. |

**Ara karar:** Aday yok. P0 geliştirme referansı olarak ve P10 sınır ihlali örneği olarak kalır. Gerçek çekirdek deneyi için bir parametre, etkisi ölçülmüş olarak ilan edilmez.

## 8. Yeniden üretim ve kaynaklar

- [Öneri](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), §2 ve §3.1. [Hafta 5 yaklaşımı](../hafta5/teknik_rapor.md).
- [Girdiler](../../workloads/hafta7/), [çalıştırıcı](../../scripts/run_week7_model.py), [testler](../../tests/test_week7_model.py).
- [Arşiv](../../experiments/hafta7/2026-12-06-model/README.md): koşu özeti, karar, kaynak karmaları, görev/iz CSV'leri ve test günlüğü.

    make test
    python3 scripts/run_week7_model.py --verify experiments/hafta7/2026-12-06-model
    python3 scripts/run_week7_model.py --output /tmp/kernel-hafta7-yeni
    python3 scripts/build_week7_academic.py
