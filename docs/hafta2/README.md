# Hafta 2 — Politika prototipi ve başlangıç ölçümleri

**Gecikme Odaklı CPU Zamanlama**

**Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği**

**Danışman: Prof. Dr. Dursun Akaslan**

[Ana sayfa](../../README.md) · [Haftalık çalışmalar](../README.md) · [Hafta 1](../hafta1/README.md) · [Hafta 3](../hafta3/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_02_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Sayfa içi rehber:** [Deney katmanları](#5-model-ve-linux-iki-ayrı-deney-katmanı) ·
[Model kuralları](#6-modelin-kuralları-ve-iş-yükleri) ·
[Model sonuçları](#7-model-sonuçları-ve-yorum) ·
[Linux ölçümleri](#9-gerçek-linux-başlangıç-ölçümü) ·
[Yeniden çalıştırma](#11-yeniden-çalıştırma-ve-aşamanın-devamı)

## 1. Amaç ve aşamanın kapsamı

Bu aşama, CPU zamanlama kurallarının C tabanlı bir modelde prototiplenmesini ve
gerçek Linux süreçleri üzerinde başlangıç ölçümlerinin toplanmasını kapsamaktadır.
İncelenen soru, kısa görevlere erken çalışma fırsatı verirken uzun görevlerin
ilerlemesinin nasıl etkilendiğidir. İlk uygulama, olumlu örneklerin yanında
yoğun yükte ortaya çıkan bekleme gerilemesini de kaydetmiştir. Özel politikanın
Linux çekirdeğine entegrasyonu sonraki geliştirme aşamasıdır.

Bu sayfa ikinci haftanın tarihsel kapsamını açıklar. Haftanın arşivinde **13
başarılı test yöntemi, 6 model koşusu ve 240 gözlem içeren 6 gerçek Linux
koşusu** vardır. Sonraki haftada eklenen izleme ve testler kendi
[üçüncü hafta raporunda](../hafta3/README.md) değerlendirilir.

## 2. Tamamlanan bileşenler

| Tamamlanan bileşen | Kapsam |
|---|---|
| Zamanlama modeli | Round Robin referansı, sınırlı etkileşimli tercih bütçesi, yaşlandırma ve görev bazında ölçütler. |
| Gerçek Linux ölçüm programı | Aynı CPU'daki periyodik kısa iş ve arka plan süreçleri; uyanma, tamamlanma ve işçi süreleri. |
| Otomatik kontroller | 13 test yöntemi; analitik örnekler, girdi denetimi, süre muhasebesi ve gerçek süreç kontrolleri. |
| Deney çalıştırıcısı | Üç model senaryosu × iki politika; iki gerçek yük koşulu × üç tekrar. |
| İlk sonuç arşivi | Altı model CSV'si, altı Linux JSON'u, test günlüğü ve ortam/parametre özeti. |

## 3. Teknik belgeler

- [Çalıştırma komutları ve canlı gösterim](calistirma_ve_canli_gosterim.md)
- [18 slaytın konuşma metni ve soru-cevap notları](sunum_metni.md)
- [Uygulama mimarisi ve algoritma ayrıntıları](uygulama.md)
- [Deney yöntemi, tüm koşular ve sonuçların değerlendirilmesi](deney_sonuclari.md)
- [Aşama değerlendirmesi ve sonraki adımlar](degerlendirme_ve_sonraki_adimlar.md)
- [PDF sunumu — 18 slayt](Burak_Sanli_Hafta2_CPU_Zamanlama.pdf)
- [Arşivlenmiş ham veriler](../../experiments/hafta2/2026-11-05)

Uygulama belgesi, veri yapıları ve fonksiyonları, seçim kurallarını, komut satırı
seçeneklerini, giriş/çıkış biçimlerini, ölçütleri ve test kapsamını açıklar.
Deney belgesi, sayısal sonuçları kaynak kayıtlarıyla birlikte verir; model
karşılaştırmasını gerçek Linux başlangıç ölçümünden ayrı değerlendirir.

## 4. Kaynak dosyaları

| Dosya | İşlev |
|---|---|
| [`src/scheduler_sim.c`](../../src/scheduler_sim.c) | Tek CPU zamanlama modeli. |
| [`src/linux_baseline.c`](../../src/linux_baseline.c) | Gerçek Linux süreçleri üzerinde ölçüm. |
| [`tests/test_scheduling.py`](../../tests/test_scheduling.py) | Otomatik kontroller. |
| [`scripts/run_experiments.py`](../../scripts/run_experiments.py) | Deneylerin yürütülmesi ve arşivleme. |
| [`workloads/`](../../workloads) | Karışık, yalnız arka plan ve yoğun etkileşimli senaryolar. |
| [`Makefile`](../../Makefile) | Derleme, test, deney ve temizlik hedefleri. |

Zamanlama ve gerçek süreç programları C11 ile, otomatik testler ve deney
yürütücüsü Python ile yazılmıştır. PDF üretiminde Python, ReportLab ve Matplotlib
kullanılır; C programlarını derlemek için bu PDF bağımlılıkları gerekmez.

## 5. Model ve Linux: iki ayrı deney katmanı

| Katman | Karşılaştırma ve ölçüt | Sonucun kapsamı |
|---|---|---|
| C referans modeli | Aynı görev kümesinde RR ve prototip; ilk yanıt, toplam bekleme, dönüş ve son bitiş. | Tanımlı kuralların sonlu örneklerdeki etkisi. Model zamanı, gerçek çalışma süresi değildir. |
| Gerçek Linux başlangıç ölçümü | Mevcut `SCHED_OTHER` altında 0 ve 2 arka plan işçisi; periyodik kısa işin uyanma gecikmesi. | O ortamın başlangıç davranışı; özel politika bu koşularda kullanılmamıştır. |

Modelin RR seçeneği Linux'un varsayılan adil zamanlayıcısının taklidi değildir.
Modeldeki ilk yanıt ile Linux programındaki uyanma gecikmesi farklı tanımlara
sahiptir. İki veri grubundan doğrudan bir Linux performans artışı hesaplanmaz.

## 6. Modelin kuralları ve iş yükleri

Başlangıç parametreleri **4 ms zaman dilimi, 20 ms sabit pencere, 8 ms tercih
bütçesi ve 20 ms yaşlandırma eşiğidir**. Model tek CPU üzerinde 1 ms adımlarla
ilerler. Her görev bir kez gelir ve tek CPU ihtiyacını tamamlar; I/O, uyku/uyanma,
CPU göçü ve bağlam değiştirme maliyeti modellenmez.

Hazır görevler arasında önce yaşlandırma, sonra bütçeye bağlı sınıf tercihi ve
kuyruk sırası değerlendirilir. Yaşlandırma her iki sınıfa uygulanır. Tercih
bütçesi, yalnız bir sınıfın hazır olması veya yaşlandırma nedeniyle aşılabilen
bir tercih kuralıdır; katı CPU kotası veya kesin gecikme sınırı değildir.

| İş yükü | Görev kümesi | Toplam CPU ihtiyacı |
|---|---|---:|
| [`cpu_only.csv`](../../workloads/cpu_only.csv) | Başlangıçta gelen 3 × 120 ms arka plan görevi. | 360 ms |
| [`mixed.csv`](../../workloads/mixed.csv) | 3 × 120 ms arka plan ve 10 ms aralıklarla gelen 8 × 2 ms kısa görev. | 376 ms |
| [`interactive_pressure.csv`](../../workloads/interactive_pressure.csv) | 3 × 80 ms arka plan ve 2 ms aralıklarla gelen 12 × 20 ms etkileşimli görev. | 480 ms |

Görev sınıfları CSV'de açıkça belirtilmiştir; otomatik sınıflandırma yapılmaz.
Aynı girdi ve parametrelerle model deterministik sonuç verir.

Görev girdilerindeki varış ve CPU ihtiyacı tam sayı ms cinsindendir.
Model önce gelen görevleri kabul eder, hazır kuyruğundan seçim yapar ve CPU
ihtiyacından çalışılan süreyi düşer. Ölçümleri karşılaştırırken:

| Ölçüt | Tanım |
|---|---|
| İlk yanıt | İlk çalışma zamanı − varış zamanı. |
| Dönüş | Tamamlanma zamanı − varış zamanı. |
| Toplam hazır bekleme | Bu tek patlamalı, I/O'suz modelde dönüş − CPU ihtiyacı. İlk çalışmadan sonraki beklemeleri de içerir. |
| Son bitiş | Model başlangıcından son görevin tamamlanmasına kadar geçen süre. |

## 7. Model sonuçları ve yorum

Aşağıdaki değerler etkileşimli görevlerin ortalamalarıdır; birim model ms'dir.

| İş yükü | RR ilk yanıt | Prototip ilk yanıt | RR toplam bekleme | Prototip toplam bekleme |
|---|---:|---:|---:|---:|
| Karışık | 11 | 3 | 11 | 3 |
| Yoğun etkileşimli | 31,333 | 19,333 | 252,667 | 303,833 |

| İş yükü | Etkileşimli P95 ilk yanıt, RR → prototip (ms) | Ortalama arka plan dönüşü, her iki politika (ms) | Son bitiş, her iki politika (ms) |
|---|---:|---:|---:|
| Yalnız arka plan | Uygulanmaz | 356 | 360 |
| Karışık | 11 → 3 | 372 | 376 |
| Yoğun etkileşimli | 54 → 33 | 476 | 480 |

Karışık model iş yükünde etkileşimli görevlerin ortalama ilk yanıt süresi RR için
11 ms, prototip için 3 ms ölçülmüştür. Bununla birlikte yoğun etkileşimli model
senaryosunda ilk yanıt iyileşirken toplam bekleme süresi artmıştır. Bu nedenle
sonuçlar tek bir ölçüte dayanarak genel iyileşme olarak sunulmamaktadır.

Gerçek Linux koşularında yalnızca mevcut `SCHED_OTHER` davranışı ölçülmüştür.
Politika henüz çekirdekte çalışmadığından Linux'a karşı kazanç ölçümü yoktur.
Çekirdek/dağıtım seçimi, `sched_ext` ve BTF desteği, ayrı test sanal makinesi,
yükleme/geri dönüş deneyi ve gerçek politika karşılaştırması açık işlerdir.

## 8. PDF sunumu ve grafikler

18 slaytlık sunum; problem tanımını, kaynak bileşenlerini, algoritma kurallarını,
kontrollü zamanlama örneğini, model sonuçlarını, gerçek Linux başlangıç ölçümünü,
testleri, sınırlılıkları ve sonraki aşamanın ölçütlerini içerir. Sayısal veriler
ilk deney arşivinden alınmıştır; yerel Ubuntu/WSL kurulumu veya yerel performans
doğrulanmış bir deney sonucu olarak sunulmaz.

- [Sunumu aç](Burak_Sanli_Hafta2_CPU_Zamanlama.pdf)
- [Karışık model iş yükü grafiği](grafikler/mixed.png)
- [Yoğun etkileşimli model iş yükü grafiği](grafikler/interactive_pressure.png)
- [Gerçek Linux P95 grafiği](grafikler/linux_p95.png)

Sunum ve grafikler, `requirements-presentation.txt` bağımlılıklarıyla
`make presentation` komutu kullanılarak üretilir. Üretici:
[`scripts/build_week2_presentation.py`](../../scripts/build_week2_presentation.py).
Bu komut arşivi değiştirmez ve yeni performans deneyi çalıştırmaz.

## 9. Gerçek Linux başlangıç ölçümü

5 Kasım 2026 arşivinde Debian 13 / Linux 6.18.57 üzerinde, aynı CPU'ya sabitlenmiş
ana süreç ve işçiler kullanılmıştır. Her tekrarda önce 0, sonra 2 işçi koşulu
çalıştırılmıştır. Üç tekrarın her koşusunda 40 kısa iş gözlemi vardır; toplam
240 gözlem elde edilmiştir. Kısa iş periyodu 20 ms, CPU hedefi 500 µs, her
arka plan işçisinin CPU hedefi 800 ms'dir.

| Tekrar | Arka plan işçisi | Ortalama uyanma (ms) | P50 (ms) | P95 (ms) | En büyük (ms) |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 0,165194 | 0,147260 | 0,289082 | 0,414238 |
| 1 | 2 | 1,095446 | 0,891242 | 2,821243 | 3,340732 |
| 2 | 0 | 0,109157 | 0,106461 | 0,129169 | 0,158034 |
| 2 | 2 | 1,122841 | 0,855589 | 2,969053 | 3,215313 |
| 3 | 0 | 0,133546 | 0,114232 | 0,165647 | 0,664773 |
| 3 | 2 | 1,099902 | 0,920860 | 2,771535 | 3,203890 |

Gecikme, hedeflenen uyanma anından sürecin fiilen yeniden çalışıp zamanı
okumasına kadar ölçülür. İki işçili koşularda işçiler kendi 800 ms CPU hedefleri
için yaklaşık 1.621–1.625 saniye duvar saati harcadı. Bu duvar saati aralığı,
ana sürecin işçileri beklediği süreden değil, işçilerin kendi ölçümünden gelir.

Bu P95 değerleri her koşunun kendi 40 örneğinden hesaplanmıştır; tek bir birleşik
yüzdelik değildir. Ölçüm timer, uyandırma, zamanlama ve sanallaştırma etkilerini
birlikte içerir. Az sayıda tekrar, sabit koşul sırası ve kontrol edilmeyen ana
makine yükü nedeniyle genel nedensellik veya güven aralığı sonucu çıkarılmaz.
Tam yöntem ve bütün koşu değerleri [deney belgesinde](deney_sonuclari.md) bulunur.

## 10. Testler ve veri kaynağı

İkinci haftanın kayıtlı test çalıştırmasında **13 yöntem başarılı, 0 başarısız,
0 atlanan test** vardır. Paket; bilinen RR takvimini, görev kabul sırasını,
tercih/yaşlandırma kurallarını, hatalı girdileri ve gerçek Linux ölçümünün
temel özelliklerini sınamıştır. Sabit tohumlu 20 iş yükü iki politikayla
yürütülerek görev tamamlanması ve CPU muhasebesi kontrol edilmiştir.

| Arşiv | Kanıt ve kullanım |
|---|---|
| [5 Kasım 2026 — bulut deneyleri](../../experiments/hafta2/2026-11-05) | 6 model CSV'si, 6 Linux JSON'u, test günlüğü, ortam/parametre özeti ve bütünlük listesi. İkinci hafta PDF'inin sayısal kaynağıdır. |
| [9 Kasım 2026 — yerel Ubuntu/WSL doğrulaması](../../experiments/hafta2/2026-11-09-wsl) | Paylaşılan terminal çıktısı ve yapılandırılmış kaydı. Yerel doğrulama bulut verileriyle birleştirilmemiştir. |

Yerel WSL kaydı, 13 testin geçtiğini ve ayrı gerçek ölçümlerde 40'ar örnek
alındığını göstermektedir. Tam otomatik deney grubu için başarı mesajı vardır;
bu grubun ham dosyaları paylaşılmadığından burada yeniden hesaplanmış bir tam
özet olarak sunulmaz. İki arşivin kapsamı ve kaynak zinciri birbirinden ayrıdır.

## 11. Yeniden çalıştırma ve aşamanın devamı

Linux veya Ubuntu/WSL terminalinde, proje kökünde:

```bash
make
make test
./build/scheduler_sim --policy rr workloads/mixed.csv
./build/scheduler_sim --policy interactive workloads/mixed.csv
make experiment
```

`make experiment` yeni sonuçları `results/` altında yeni bir dizine yazar;
yayımlanmış arşivi değiştirmez. Güncel `main` daha sonraki haftaların
testlerini de içerir; tam 13 yöntemlik tarihsel çalıştırma için
[kaynak sürümü](https://github.com/sanlibrk/Kernel_CPU/commit/52ab344a5285801d61d806fcba96734222f4b4da)
ve [arşivlenmiş çıktı](../../experiments/hafta2/2026-11-05/tests.txt) esas alınır.

Arşivdeki verilerin saklanan karmalarla eşleştiğini denetlemek için:

```bash
(cd experiments/hafta2/2026-11-05 && sha256sum -c sha256sums.txt)
```

Aynı model girdisi aynı sonucu üretir; başka bir makinedeki Linux gecikmelerinin
sayısal olarak aynı olması beklenmez.

İkinci hafta, konu fikrinden çalışan ve test edilen bir prototipe geçişi
tamamlamıştır. Genel açlık önleme, en iyi parametreler, çok çekirdekli davranış
veya gerçek çekirdek üzerinde politika kazancı kanıtlanmış değildir.

Üçüncü haftada modelin karar/bütçe izi, sınır testleri, zaman dilimi eşleşen
parametre pilotu ve çekirdek ön kontrolü tamamlanmıştır. Ayrı test konuğunda
örnek politika yükleme, güvenli geri dönüş ve gerçek politika karşılaştırması
sonraki entegrasyon aşamasıdır.

[Önceki aşama: Hafta 1](../hafta1/README.md) · [Sonraki aşama: Hafta 3](../hafta3/README.md)
