# Kod ve deney rehberi

[Proje ana sayfası](../README.md) · [Belge dizini](README.md) · [Deney arşivi](../experiments/README.md)

Bu rehber, kaynak dosyalarının görevlerini, güncel veri akışını, doğrulama
takımını ve deneylerin yeniden çalıştırılmasını açıklar. İlk uygulamanın ayrıntılı
algoritma açıklaması [ikinci hafta belgesinde](hafta2/uygulama.md), iz ve pilot
sözleşmesi [üçüncü hafta raporunda](hafta3/README.md) bulunur.

## 1. Kaynak haritası

| Kaynak | Dil / araç | Sorumluluk |
|---|---|---|
| [`src/scheduler_sim.c`](../src/scheduler_sim.c) | C11 | Tek CPU'da RR ve tercih/yaşlandırma politikasını yürütür; görev sonuçları ve isteğe bağlı karar izi üretir. |
| [`src/linux_baseline.c`](../src/linux_baseline.c) | C11 / Linux | Mevcut SCHED_OTHER altında periyodik kısa iş ve arka plan süreçleriyle gerçek başlangıç ölçümü yapar. |
| [`scripts/run_experiments.py`](../scripts/run_experiments.py) | Python | İkinci haftanın altı model ve altı Linux koşusu protokolünü yeni bir sonuç grubunda çalıştırır. |
| [`scripts/run_week3.py`](../scripts/run_week3.py) | Python | 21 politika ve 9 RR model koşusu üretir, ham izleri doğrular, ölçütleri ve SHA-256 kayıtlarını çıkarır. |
| [`scripts/check_kernel_support.py`](../scripts/check_kernel_support.py) | Python | Görünür çekirdek özellikleri, yapılandırma, araçlar ve süreç yetkilerini salt okunur olarak inceler. |
| [`scripts/build_week2_presentation.py`](../scripts/build_week2_presentation.py) | Python / ReportLab / Matplotlib | İkinci hafta arşivinden sunum ve grafik üretir. |
| [`scripts/build_week3_presentation.py`](../scripts/build_week3_presentation.py) | Python / ReportLab / Matplotlib | Üçüncü hafta arşivini doğrulayıp sunum ve grafik üretir. |
| [`workloads/`](../workloads) | CSV | cpu_only, mixed ve interactive_pressure görev kümelerini tanımlar. |
| [`Makefile`](../Makefile) | GNU Make | Derleme, test, deney, ön kontrol ve sunum hedeflerini bir araya getirir. |

## 2. Modelin veri akışı

```mermaid
flowchart LR
    I["CSV görev kümesi"] --> C["C referans modeli"]
    C --> T["Görev sonuçları"]
    C --> Z["1 ms karar izi"]
    T --> P["Python doğrulama ve özet"]
    Z --> P
    P --> R["results/ — yeni koşular"]
    R -->|İnceleme ve arşivleme| A["experiments/ — kayıtlı deneyler"]
    A --> S["Grafikler ve PDF"]
```

Üçüncü hafta çalıştırıcısı yeni kayıtları `results/hafta3/` altında oluşturur.
GitHub'da yayımlanan `experiments/` dizini incelenerek arşivlenmiş koşulardan
oluşur; yerel koşular bu dizine kendiliğinden taşınmaz.

Gerçek Linux ölçüm programı ayrı bir akıştır: süreçler CPU'ya sabitlenir,
periyodik uyanma ve çalışma süreleri JSON'a yazılır. Modelde geçen ms ile
gerçek süreçlerde ölçülen ms farklı anlam taşır.

### Girdi ve çıktı sözleşmeleri

| Veri | Temel alanlar | Açıklama |
|---|---|---|
| Görev girdisi | `id,class,arrival_ms,burst_ms` | Benzersiz görev kimliği, açık sınıf, varış ve CPU ihtiyacı. Sınıflar girdide tanımlanır. |
| Görev sonucu | `start_ms,finish_ms,response_ms,waiting_ms,turnaround_ms` | Her görevin bütün model koşusuna ait ölçütleri; girdi alanları da korunur. |
| Karar izi | `time_ms,task_id,reason,budget_before_ms,budget_after_ms,...` | Her 1 ms aralıkta çalışma, seçim gerekçesi, pencere ve kalan bütçe. |
| Pilot özeti | `configuration,matched_rr_run_id,...` | Sınıf bazında ortalamalar, son bitiş ve aynı zaman dilimli RR'ye göre farklar. |
| Manifest | Parametreler, komutlar, ortam, Git durumu, dosya karmaları | Sonucun hangi girdi ve kaynaklarla üretildiğini kaydeder. |

## 3. Zamanlama kuralları

Başlangıç ayarı 4 ms zaman dilimi, 20 ms sabit pencere, 8 ms tercih bütçesi
ve 20 ms yaşlandırma eşiğidir. Bir model adımı şu sırayı izler:

1. Pencere sınırında bütçe yenilenir ve yeni hazır görevler kabul edilir.
2. Çalışan görevin dilimi bitmişse veya bütçe kesmesi gerekiyorsa yeniden seçim hazırlanır.
3. RR en eski kuyruk sırasını seçer. Özel politika önce yaşlandırmayı, ardından bütçeye göre sınıf tercihini ve FIFO sırasını değerlendirir.
4. Seçilen görev 1 ms çalışır. Kalan iş ve zaman dilimi güncellenir; etkileşimli çalışma varsa bütçe tüketilir.
5. İz satırı ve tamamlanan görevin bitişi kaydedilir. Hazır iş yoksa boş CPU aralığı kaydedilerek zaman ilerletilir.

Yeni görev gelişi veya pencere yenilenmesi tek başına çalışan görevi kesmez.
Yaşlandırma son hazır kuyruğa girişten beri beklemeyi kullanır ve seçim anında
değerlendirilir. Sıfır bütçe, yaşlandırma veya yalnız etkileşimli sınıfın hazır
olması nedeniyle her koşulda çalışma yasağı anlamına gelmez.

Modelde I/O, çok CPU yerleşimi ve bağlam değiştirme maliyeti yoktur. RR,
kuralları açıklayan bir referanstır; Linux CFS/EEVDF uygulamasının benzetimi değildir.

## 4. Derleme ve test

Linux/Ubuntu/WSL terminalinde, proje kökünde:

```bash
make
make test
```

Derleme C11, optimizasyon ve uyarıları hata sayan seçeneklerle yapılır. Derleyici
ve seçenekler gerektiğinde açıkça değiştirilebilir; karşılaştırma koşularında
aynı araç zinciri korunmalıdır.

| Test dosyası | Yöntem sayısı | Doğrulama kapsamı |
|---|---:|---|
| [`tests/test_scheduling.py`](../tests/test_scheduling.py) | 13 | RR örnekleri, sınıf tercihi, yaşlandırma, girdi denetimi, süre muhasebesi ve gerçek süreç kontrolleri. |
| [`tests/test_trace.py`](../tests/test_trace.py) | 12 | CPU izi, bütçe ve pencere sınırları, yaşlandırma eşiği, deterministik sonuçlar ve dosya koruması. |
| [`tests/test_week3_analysis.py`](../tests/test_week3_analysis.py) | 6 | Elle hesaplanan özet ve bozuk/eksik kayıtların reddedilmesi. |
| **Toplam** | **31** | Son kayıtlı tam takımda başarısız veya atlanan test yok. |

Test yöntemi sayısı, yöntemlerin içinde yürütülen alt senaryo sayısı değildir.
Sonlu testler bütün girdiler için doğruluk, genel açlık önleme veya kesin
gecikme üst sınırı kanıtı olarak sunulmaz.

## 5. Deneylerin yeniden çalıştırılması

### Tek model ve karar izi

```bash
trace_dir=$(mktemp -d)
./build/scheduler_sim --policy rr workloads/mixed.csv
./build/scheduler_sim --policy interactive --trace "$trace_dir/mixed.csv" workloads/mixed.csv
head -n 16 "$trace_dir/mixed.csv"
```

İz dosyası yalnız yeni bir yolda oluşturulur; mevcut dosyanın üzerine yazılmaz.
Çıktı görev tablosunu ve zaman çizelgesini ayrı tutar.

### Parametre pilotu ve ortam ön kontrolü

```bash
make week3
make kernel-check
```

Pilot üç iş yükü × yedi ayar için 21 politika koşusu ve üç zaman dilimi × üç
iş yükü için 9 RR referansı üretir. Aynı iş yükü ve aynı zaman dilimi eşleştirilir.
Sonuç klasörü terminalde yazdırılır. Zaman sürekliliği, görev CPU ihtiyacı,
varış/bitiş, bütçe ve gereksiz boşta kalmama denetlenmeden başarılı özet üretilmez.

`make kernel-check`, politika yüklemeyen bir ön kontroldür. Görünmeyen bir
arayüzü tek başına destek yokluğu olarak yorumlamaz. Yükleme ve geri dönüşün
doğrulanması ayrı, uygun bir test konuğu gerektirir.

### Gerçek Linux başlangıç protokolü

```bash
make experiment
```

Bu hedef güncel test takımını, altı model koşusunu ve altı gerçek Linux koşusunu
çalıştırır. Linux grubunda 240 kısa iş gözlemi alınır. Çıktılar yeni
`results/week2-.../` klasörüne yazılır; önceki arşiv değişmez. Bir canlı koşunun
sayısal sonucu, başka tarih/donanımdaki arşivle aynı olmak zorunda değildir.

## 6. Sunumların yeniden üretilmesi

PDF'leri okumak için ek paket kurulmaz. Kaynak veriden yeniden üretmek için:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-presentation.txt
make presentation
make presentation-week3
deactivate
```

İki üretici de sürümlendirilmiş deney arşivlerini okur; yeni performans deneyi
çalıştırmaz. Kullanılan ek paket sürümleri
[`requirements-presentation.txt`](../requirements-presentation.txt) içindedir.

## 7. Sonuçların yorumlanması ve kayıt düzeni

İlk yanıt, toplam bekleme ve dönüş farklı ölçütlerdir. Modelde ilk kez CPU'ya
daha erken ulaşan bir görev bütün işini daha geç tamamlayabilir. Üçüncü hafta
pilotundaki olumsuz örnekler bu nedenle olumlu sonuçlarla birlikte raporlanır.

`build/` derleme ürünlerini, `results/` yeni yerel koşuları içerir ve Git dışında
tutulur. `experiments/` kalıcı deney kayıtlarını; `docs/` bunların yöntem ve
değerlendirmesini içerir. Kaydedilen dosya karmaları çalıştırma anını tanımlar;
daha sonra düzenlenen açıklamaların tarihsel karmalarla aynı olması beklenmez.

Yeni çalışmaya başlarken `git status --short` ve `git pull --ff-only` kullanılır.
Yerel değişiklikler `git diff` ile incelenir; yalnız paylaşılacak dosyalar commit
edilip push ile gönderilir. Kaydetmek, test çalıştırmak veya Ubuntu'ya paket
kurmak GitHub içeriğini kendiliğinden güncellemez.

## Sabit pencereli Linux ölçümleri (Hafta 4–5)

`make week4` sabit CPU ilgisi altında tek bir kısa ölçüm penceresi, `make week5`
aynı yükte tohumla dengelenmiş A/A tekrarları üretir. Ham JSON ve analiz
için [Hafta 4](hafta4/README.md) ve [Hafta 5](hafta5/README.md) raporlarına
bakın. Bu ölçümler simulatorun ilk yanıt süreleri veya özel zamanlayıcı
performansı değildir. Yeni çıktılar `results/hafta4/` ve `results/hafta5/`
altında kalır.
