# Hafta 3 — Zaman çizelgesi ve parametre pilotu

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Önceki hafta](../hafta2/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_03_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · 16 Kasım 2026**  
**Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği**  
**Danışman: Prof. Dr. Dursun Akaslan**

Üçüncü haftanın araştırma sorusu, zaman dilimi, tercih bütçesi ve yaşlandırma
eşiğinin kısa görevlerin yanıtını ve uzun görevlerin ilerlemesini nasıl
etkilediğidir. İkinci haftadaki görev bazlı başlangıç/bitiş sonuçları, bu hafta
her kararın gerekçesini ve bütçe hareketini gösteren bir zaman çizelgesiyle
tamamlanmıştır. Başvuruda tanımlanan sınırlı parametre pilotu aynı girdiler ve
eşleşen Round Robin (RR) referanslarıyla uygulanmıştır.

**31 test yöntemi başarılı olmuş; 21 politika ve 9 zaman dilimi eşleşen RR
referansı olmak üzere 30 model koşusu tamamlanmıştır.** Her koşunun görev
sonuçları ve 1 ms zaman çizelgesi ayrı CSV dosyalarında saklanmıştır.

Başlangıç ayarı karışık yükte ortalama ilk yanıtı 11 ms'den 3 ms'ye indirmiştir.
Yoğun yükte ise ilk yanıt iyileşmesine toplam bekleme artışı eşlik etmiştir.
Pilotun temel bulgusu, bir ayarın başarısının iş yüküne ve değerlendirilen
ölçüte bağlı olduğudur. Gerçek çekirdeğe politika yükleme ve karşılaştırmalı
Linux gecikme deneyi bu haftanın tamamlanan çıktıları arasında değildir.

**Sayfa içi rehber:** [İz alanları](#2-model-ve-izleme-sözleşmesi) ·
[Pilot matrisi](#3-pilot-tasarımı) · [Karışık yük](#5-karışık-iş-yükü-sonuçları) ·
[Yoğun yük](#6-yoğun-etkileşimli-iş-yükü-sonuçları) ·
[Testler](#8-test-sonuçları) · [Çalıştırma](#10-çalıştırma-ve-canlı-gösterim)

- [PDF sunumu — 14 slayt](Burak_Sanli_Hafta3_CPU_Zamanlama.pdf)
- [Sunum metni](sunum_metni.md)
- [Ham sonuçlar, ortam ve test kayıtları](../../experiments/hafta3/2026-11-16/README.md)
- [30 koşunun sayısal özeti](../../experiments/hafta3/2026-11-16/summary.csv)

### Tamamlanan çıktılar ve kanıtları

| Çıktı | Doğrulanan kapsam | Kayıt |
|---|---|---|
| Gözlemlenebilir model | Her 1 ms aralıkta görev, seçim gerekçesi ve bütçe; iz açık/kapalıyken aynı görev sonuçları. | [C kodu](../../src/scheduler_sim.c), [iz testleri](../../tests/test_trace.py) |
| Parametre pilotu | Üç iş yükünde yedi politika ayarı; 2, 4 ve 8 ms RR referanslarıyla toplam 30 koşu. | [Koşu özeti](../../experiments/hafta3/2026-11-16/summary.csv), [manifest](../../experiments/hafta3/2026-11-16/manifest.json) |
| İşlevsel doğrulama | Önceki 13 teste eklenen 18 test yöntemiyle toplam 31 başarılı test. | [Test günlüğü](../../experiments/hafta3/2026-11-16/tests.txt) |
| Entegrasyon ön kontrolü | Çekirdek yapılandırması, görünür arayüzler, araçlar ve etkin süreç yetkileri. | [Ortam kaydı](../../experiments/hafta3/2026-11-16/kernel_support.json) |

## 1. Geliştirilen bileşenler

| Dosya | Üçüncü haftanın katkısı |
|---|---|
| [`src/scheduler_sim.c`](../../src/scheduler_sim.c) | İsteğe bağlı `--trace PATH`; görev seçimi, bütçe tüketimi, pencere yenilenmesi ve boş CPU aralıklarının kaydı. |
| [`scripts/run_week3.py`](../../scripts/run_week3.py) | Sabit pilot matrisi, eşleşen RR karşılaştırmaları, iz muhasebesi doğrulaması, özet ve kaynak karmaları. |
| [`scripts/check_kernel_support.py`](../../scripts/check_kernel_support.py) | Çekirdek yapılandırması, görünür arayüzler, araçlar ve süreç yetkileri için salt okunur ön kontrol. |
| [`tests/test_trace.py`](../../tests/test_trace.py) | 12 yeni izleme ve zamanlama sınır testi. |
| [`tests/test_week3_analysis.py`](../../tests/test_week3_analysis.py) | 6 yeni sonuç analizi ve bozulmuş veri denetimi. |
| [`scripts/build_week3_presentation.py`](../../scripts/build_week3_presentation.py) | Arşivden üretilen sunum ve üç grafik. |

C programı zamanlama modelini yürütür. Python, deney otomasyonu, bağımsız veri
kontrolleri, ortam incelemesi ve rapor üretiminde kullanılır. Mevcut
`linux_baseline.c` bu hafta değiştirilmemiştir. Test takımındaki gerçek süreç
kontrolleri çalıştırılmıştır; üçüncü haftanın parametre pilotu Linux performans
deneyi değildir.

Görev CSV'si her işin ilk çalışma ve tamamlanma sonucunu verir. İz CSV'si bu
sonuca hangi adımlarla ulaşıldığını gösterir. `summary.csv` ise bu iki kayıt
birbirleriyle doğrulandıktan sonra hesaplanan sınıf ortalamalarını ve RR
farklarını içerir. Bu ayrım, sonuç tablosundaki bir değişimin görev sırasına mı,
bütçeye mi yoksa bekleme eşiğine mi bağlı olduğunu incelemeyi sağlar.

## 2. Model ve izleme sözleşmesi

Model tek CPU, tek CPU patlamalı sonlu görev kümesi ve tam sayı milisaniyeler
kullanır. I/O, CPU göçü ve bağlam değiştirme maliyeti modellenmez. İzdeki
`time_ms=t` satırı **[t, t+1)** model aralığıdır; gerçek duvar saati ölçümü değildir.
İzleme açık ve kapalıyken mevcut görev sonuçları değişmez.

**Zaman çizelgesi CSV alanları**

| Alan | Anlamı |
|---|---|
| `time_ms`, `task_id`, `class` | Model zamanı, görev kimliği ve sınıfı. Boş CPU için kimlik 0, sınıf `idle`. |
| `reason` | Yeni seçimde `rr`, `aging`, `interactive`, `background_budget` veya `fifo`; süren dilimde `continue`, boş CPU'da `idle`. |
| `budget_before_ms`, `budget_after_ms` | O adımdaki çalışma öncesi ve sonrası tercih bütçesi. Pencere yenilemesi önce uygulanır. |
| `remaining_ms` | O görev için 1 ms çalışma sonrasında kalan CPU ihtiyacı. |
| `ready_wait_ms` | Yeni seçim anında son hazır kuyruğa girişten beri bekleme; devam/boş CPU satırlarında 0. |
| `window_index`, `window_reset` | Sabit pencerenin numarası ve o adımda yenilenip yenilenmediği; ilk adım da yenilemedir. |
| `dispatched` | Yeni görev seçildiyse 1; devam/boş CPU için 0. Aynı görev yeniden seçilebilir. |

Sınırlı tercih bütçesi yalnız etkileşimli görev CPU üzerinde çalışırken azalır;
arka plan çalışması ve bekleme bütçeyi tüketmez. Bütçe negatif olmaz. Yalnız
etkileşimli görevler hazırsa veya yaşlandırma kuralı devreye girerse sıfır bütçeyle
de çalışma mümkündür; bütçe katı bir CPU kotası değildir. Yaşlandırma iki sınıfa
da uygulanır ve yalnız seçim anında değerlendirilir. Eşiğin aşılması tek başına
çalışan görevi kesmez; genel bir açlık veya gecikme üst sınırı kanıtlanmamıştır.

Yeni görev gelişi veya pencere yenilenmesi kendi başına çalışan görevi kesmez.
Yeniden seçim; görev tamamlandığında, zaman dilimi bittiğinde veya hazır arka
plan işi varken etkileşimli görevin bütçesi tükendiğinde yapılır. Böylece
yaşlandırma eşiği ile görevin gerçekten seçildiği anın farklı olması izde
açıklanabilir.

RR izinde de eski modelin bütçe sayacı kaydedilir; **RR görev seçimi bu sayacı
kullanmaz**. `dispatch_count` seçim sayısıdır; aynı görevin yeniden seçilmesini
içerebilir ve gerçek bağlam değiştirme maliyeti olarak yorumlanmaz.

İz dosyası yalnız yeni bir yolda oluşturulur. Mevcut dosya, girdi dosyası veya
aynı dosyaya işaret eden bir bağlantı üzerine yazma isteği hata verir. Dosya
yazma/kapatma hataları başarısız çıkış koduyla bildirilir.

## 3. Pilot tasarımı

Başvurudaki yedi yapılandırma kullanılmıştır. Pencere bütün koşularda 20 ms'dir;
başlangıç ayarı P0 çevresinde her seferinde yalnız bir parametre değiştirilir.

**Pilot yapılandırmaları — sabit pencere: 20 model ms**

| Yapılandırma | Zaman dilimi (ms) | Tercih bütçesi (ms) | Yaşlandırma eşiği (ms) |
|---|---:|---:|---:|
| P0 — başlangıç | 4 | 8 | 20 |
| P1 | 2 | 8 | 20 |
| P2 | 8 | 8 | 20 |
| P3 | 4 | 4 | 20 |
| P4 | 4 | 12 | 20 |
| P5 | 4 | 8 | 10 |
| P6 | 4 | 8 | 40 |

Üç mevcut iş yükü × yedi yapılandırma **21 politika koşusu** üretir. Zaman dilimi
2, 4 ve 8 ms için her iş yükünde ayrı RR referansı vardır: **9 RR koşusu**.
P1, 2 ms RR ile; P2, 8 ms RR ile; diğerleri 4 ms RR ile karşılaştırılır. Böylece
zaman dilimi değişiminin etkisi yanlışlıkla politika tercihi etkisi sayılmaz.

Model deterministiktir. Her benzersiz girdi/yapılandırma bir kez çalıştırılmıştır;
aynı girdiyi yeniden çalıştırmak bağımsız istatistiksel tekrar oluşturmaz. Bu
pilot tam faktöriyel tarama veya en iyi parametrelerin kanıtı değildir.

## 4. Ölçütler ve veri kontrolü

- İlk yanıt = ilk çalışma − varış.
- Dönüş = bitiş − varış.
- Toplam bekleme = dönüş − CPU ihtiyacı.
- Arka plan son bitişi = arka plan görevlerinin en büyük bitiş zamanı.
- Son bitiş (`makespan_ms`) = bütün görevlerin en büyük bitiş zamanı; başlangıç 0'dır.

Koşu özeti çıkarılmadan önce her görevin izdeki çalışma sayısı CPU ihtiyacıyla
eşleştirilir. Zaman sürekliliği, varıştan önce çalışmama, görev bitişi, gereksiz
boşta kalmama ve bütçe yenileme/tüketimi kontrol edilir. Bozuk kayıtla başarılı
özet üretilmez. Olmayan görev sınıfına ait ölçütler CSV'de boş bırakılır;
örneğin yalnız arka plan yükünün etkileşimli yanıtı 0 olarak sunulmaz.

Özetteki P95, o koşunun sonlu görevleri arasındaki ilk yanıt dağılımının
en yakın sıra istatistiğidir. Linux uyanma gecikmesi veya bağımsız koşular
arasındaki belirsizlik ölçüsü değildir. Aşağıdaki tablolar ortalamaları verir;
birimlerin tamamı model ms'dir ve gösterim üç ondalığa yuvarlanmıştır.

## 5. Karışık iş yükü sonuçları

**Etkileşimli görevlerin ortalama ilk yanıtı — model ms**

| Ayar | Eşleşen RR (ms) | Politika (ms) | Politika − RR (ms) |
|---|---:|---:|---:|
| P0 | 11 | 3 | −8 |
| P1 | 5 | 1 | −4 |
| P2 | 25 | 15 | −10 |
| P3 | 11 | 3 | −8 |
| P4 | 11 | 3 | −8 |
| P5 | 11 | 9,500 | −1,500 |
| P6 | 11 | 3 | −8 |

Bu yükte kısa görevler tek 2 ms patlamayla tamamlandığından ortalama toplam
bekleme ilk yanıta eşittir. Bütün koşularda son bitiş 376 ms'dir. P5'te daha
düşük yaşlandırma eşiği, arka plan görevlerini daha erken öne alarak kısa
görevlerin ilk yanıtını 3 ms'den 9,5 ms'ye yükseltmiştir. Yaşlandırma eşiğini
küçültmek her koşulda kısa görev gecikmesini azaltmamaktadır.

![Karışık yükte eşleşen RR ve politika](grafikler/mixed.png)

*Şekil 1. Karışık iş yükünde her ayarın aynı zaman dilimli RR referansıyla
karşılaştırılması; ortalama ilk yanıt ve toplam bekleme.*

## 6. Yoğun etkileşimli iş yükü sonuçları

**Etkileşimli görevlerin ortalama ilk yanıtı ve toplam beklemesi — model ms**

| Ayar | RR yanıtı (ms) | Politika yanıtı (ms) | RR bekleme (ms) | Politika bekleme (ms) |
|---|---:|---:|---:|---:|
| P0 | 31,333 | 19,333 | 252,667 | 303,833 |
| P1 | 15,167 | 15,083 | 260,833 | 286,417 |
| P2 | 63,667 | 37,750 | 265,667 | 305 |
| P3 | 31,333 | 20,250 | 252,667 | 363,083 |
| P4 | 31,333 | 23,083 | 252,667 | 254,083 |
| P5 | 31,333 | 19,333 | 252,667 | 306,167 |
| P6 | 31,333 | 32,417 | 252,667 | 349,667 |

P0, ikinci haftadaki ilk yanıt iyileşmesi ve toplam bekleme gerilemesini yeniden
üretmiştir. P4, P0'a göre ilk yanıtı kötüleştirirken toplam beklemeyi azaltır;
eşleşen RR'ye göre toplam beklemesi yine biraz yüksektir. P6'da hem ilk yanıt
hem toplam bekleme RR'den kötüdür. İncelenen yedi ayarın tamamında bu yoğun
yükün toplam beklemesi kendi RR referansından yüksektir.

Bu sonuçlar tek bir ölçütle genel başarı ilan edilemeyeceğini göstermektedir.
Bütün görevlerin son bitişi 480 ms'dir. P2'de arka planın son bitişi 463 ms,
eşleşen RR'de 480 ms'dir; bu fark sonlu görev kümesindeki bitiş sırasına aittir,
genel işlem hacmi kazancı olarak yorumlanmaz.

![Yoğun yükte ilk yanıt ve toplam bekleme](grafikler/interactive_pressure.png)

*Şekil 2. Yoğun etkileşimli iş yükünde ilk yanıt ve toplam bekleme. Her ayar
kendi zaman dilimiyle eşleşen RR sonucuyla karşılaştırılır.*

## 7. Yalnız arka plan ve iz örneği

Yalnız arka plan yükünde yedi politika ayarının görev bazındaki sonuçları kendi
zaman dilimiyle eşleşen RR sonuçlarıyla aynıdır. Son bitiş 360 ms, boşta kalma
0 ms'dir. Bu kontrol, sınıf tercihi bulunmayan mevcut örnekte izleme eklenmesinin
ve pilot ayarlarının beklenmeyen bir fark oluşturmadığını gösterir.

Karışık P0 yükünün ilk 40 ms'sinde görev seçimi ve kalan bütçe birlikte
görselleştirilmiştir. Pencere başlangıçları 0 ve 20 ms'dir. Bütçe grafiği pencere
yenilemesinden sonraki, çalışma öncesi değeri gösterir; gerçek kayıt alanları
üstteki sözleşmeyle tanımlanmıştır.

![İlk 40 ms görev ve bütçe çizelgesi](grafikler/trace.png)

*Şekil 3. Karışık P0 koşusunun ilk 40 model ms'sinde görev çalışması ve tercih
bütçesi. Çalışma öncesi bütçe ile görev seçimi aynı zaman eksenindedir.*

[Karışık P0 ham izi](../../experiments/hafta3/2026-11-16/traces/mixed-P0.csv)
üzerinden üç somut kontrol:

| Model zamanı | Arşivde gözlenen | Nasıl okunur? |
|---|---|---|
| 5–7 ms | Arka plan görevi 2 çalışmayı sürdürür; bütçe 8 ms kalır. | 5. ms'deki kısa iş varışı, yürüyen dilimi tek başına kesmez. |
| 8–9 ms | Kısa görev 4 ilk kez 8. ms'de seçilir; iki çalışmada bütçe 8 → 7 → 6 ms olur. | Varışı 5. ms olduğundan ilk yanıt 3 ms'dir; iki CPU adımından sonra kalan ihtiyacı sıfırdır. |
| 20 ms | `window_reset=1`; arka plan görevi 2 seçilir ve bütçe 8 → 8 olarak kaydedilir. | İşlem öncesi değer yeni pencereye aittir; arka plan işi tercih bütçesini harcamaz. |

## 8. Test sonuçları

| Takım | Test yöntemi | Kapsam |
|---|---:|---|
| İkinci haftanın testleri | 13 | RR, tercih/yaşlandırma, girdi doğrulaması, süre muhasebesi ve gerçek Linux süreç kontrolleri. |
| Yeni iz testleri | 12 | İz açık/kapalı eşitliği, 24 sabit tohumlu rastgele koşu, boş CPU, pencere/dilim sınırı, yaşlandırma, bütçe ve dosya koruması. |
| Yeni analiz testleri | 6 | Elle hesaplanan özet, eksik/sırasız iz, bozuk CPU/bütçe, olanaksız görev ölçütleri ve bulunmayan sınıfın gösterimi. |
| **Toplam** | **31** | **31 başarılı; başarısız veya atlanan test yok.** |

Yaşlandırma testi 3, 4 ve 5 ms eşiklerini 2 ms seçim dilimleriyle sınar;
beklenen ilk çalışma sırasıyla 4, 4 ve 6 ms'dir. Bu örnek, eşik ile bir sonraki
seçim anının farklı kavramlar olduğunu somutlaştırır. Rastgele senaryolar
tekrarlanabilir sabit tohum kullanır; test yöntemi sayısı ile içerideki senaryo
sayısı aynı değildir.

Tam çıktı: [tests.txt](../../experiments/hafta3/2026-11-16/tests.txt).

## 9. Çekirdek entegrasyonuna hazırlık

16 Kasım 2026 tarihli salt okunur ön kontrol, deneyin alındığı bulut sürecinde
Linux 6.18.57, GCC 14.2.0 ve izinli CPU kümesi 0–4 kaydetmiştir.
`sched_ext/state` ve `btf/vmlinux` arayüzleri
görünmemektedir. Okunabilen `/proc/config.gz` içinde BPF ve BPF_SYSCALL `y`,
BPF_JIT ve DEBUG_INFO_BTF `n` olarak kayıtlıdır. SCHED_CLASS_EXT seçeneğinin
değeri kayıtta bulunmadığından bilinmiyor olarak bırakılmıştır.

Sürecin etkin CAP_SYS_ADMIN, CAP_BPF ve CAP_PERFMON yetkileri yoktur. Clang,
bpftool ve QEMU araçları PATH'te bulunmamıştır. `unprivileged_bpf_disabled=0`
değeri tek başına `sched_ext` yükleme yetkisi veya kullanılabilirliği kanıtlamaz.
Bir arayüzün kapsayıcıda görünmemesi de ana makinenin özelliği desteklemediğini
tek başına göstermez.

**Bu hafta özel politika derlenip çekirdeğe yüklenmemiş, yükleme/geri dönüş
doğrulanmamıştır.** Sonraki entegrasyon aşaması, ayrı test konuğunda destekli
çekirdek, BTF/BPF araç zinciri, örnek politika yükleme ve varsayılan zamanlamaya
güvenli dönüş kontrolüdür. Planlanan 2 sanal CPU / 4 GiB konuk bu hafta kurulmuş
bir kaynak olarak sunulmamaktadır.

Ham ön kontrol: [kernel_support.json](../../experiments/hafta3/2026-11-16/kernel_support.json).

## 10. Çalıştırma ve canlı gösterim

Windows PowerShell'den Ubuntu'ya geçiş:

```powershell
wsl -d Ubuntu
```

Ubuntu/WSL terminalinde proje kökü:

```bash
cd /path/to/Kernel_CPU  # Kendi depo yolunuzla değiştirin.
git pull --ff-only
make
make test
make week3
make kernel-check
```

`make week3` her çalıştırmada `results/hafta3/` altında yeni bir klasör oluşturur;
yayımlanmış arşivi değiştirmez. Çıktıda sonuç klasörünün yolu gösterilir.

Tek iş yükünün görev sonuçlarını ve izini göstermek için:

```bash
trace_dir=$(mktemp -d)
./build/scheduler_sim --policy rr workloads/mixed.csv
./build/scheduler_sim --policy interactive --trace "$trace_dir/mixed.csv" workloads/mixed.csv
head -n 16 "$trace_dir/mixed.csv"
```

PDF ve grafiklerin arşivden yeniden üretimi:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-presentation.txt
make presentation-week3
```

PDF üretimi yeni zamanlama deneyi çalıştırmaz. Kod veya belge yerelde
değiştirilirse GitHub kendiliğinden güncellenmez: değişiklikler `git status` ile
incelenir, ilgili dosyalar commit edilir ve push ile gönderilir. Oturum başında
GitHub'daki yenilikler `git pull --ff-only` ile alınır.

## 11. Değerlendirme ve sonraki aşama

Bu haftanın tamamlanan çıktıları; izlenebilir referans model, sınır ve analiz
testleri, başvuruyla eşleşen 21 koşuluk parametre pilotu, 9 RR referansı,
denetlenebilir veri arşivi ve çekirdek ön kontrolüdür. Ham görev/iz dosyaları,
komutlar ve SHA-256 değerleri sonuçların kaynağını gösterir. Çalışma sırasında
depo geliştirme durumundadır; arşivdeki temel commit tek başına yeni kodun
tamamını temsil etmez, dosya karmaları çalıştırılan kaynakları tanımlar.

İncelenen sonlu yüklerde yararlı ve zararlı parametre etkileri görülmüştür.
Parametreler henüz genel optimum olarak seçilmemiştir. Çekirdek uygulaması ve
gerçek karşılaştırmalı gecikme–ilerleme deneyleri sonraki aşamalardır;
TÜBİTAK başvurusunda planlanan ana deneylerin yapılmış olduğu ileri sürülmez.

[Önceki hafta: prototip ve başlangıç ölçümleri](../hafta2/README.md) · [Tüm haftalar](../README.md) · [Sonraki hafta: izole Linux konuğu](../hafta4/README.md) · [Kod rehberi](../kod_rehberi.md)
