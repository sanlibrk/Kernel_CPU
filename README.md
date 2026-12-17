# Gecikme Odaklı CPU Zamanlama

**CPU zamanlama politikası geliştirme ve deneysel değerlendirme üzerine bireysel bitirme projesi**

**Yürütücü:** Burak Şanlı · 210504018

**Kurum:** Harran Üniversitesi · Bilgisayar Mühendisliği

**Danışman:** Prof. Dr. Dursun Akaslan

[Haftalık belgeler](docs/README.md) · [Belge dizini](docs/belge-dizini.md) · [Kod ve deney rehberi](docs/kod_rehberi.md) · [Deney arşivi](experiments/README.md) · [Danışman için çalıştırma](docs/hafta11-15-calistirma.md) · [TÜBİTAK 2209-A](docs/basvuru/2209a/README.md)

## Proje özeti

**Araştırma sorusu:** CPU yoğun arka plan işleriyle birlikte çalışan kısa ve
etkileşimli görevlerin ilk yanıtı, uzun işlerin ilerlemesini kayda değer
ölçüde kötüleştirmeden iyileştirilebilir mi? Kazanç hangi iş yüklerinde
ortadan kalkıyor veya bekleme maliyetine dönüşüyor?

**Önerilen yaklaşım:** Kısa işlere sınırlı bir tercih bütçesi verilir;
arka planda uzun süre hazır bekleyen görevlerin seçilebilmesi için
yaşlandırma kullanılır. P0, 4 ms zaman dilimi, 20 ms pencere, 8 ms tercih
bütçesi ve 20 ms yaşlandırma eşiğiyle tanımlanan başlangıç ayarıdır.
Bütçe katı CPU kotası, yaşlandırma da gecikme üst sınırı değildir.
P0, deneylerde seçilmiş bir kazanan değil, karşılaştırma ve uygulama
için kullanılan referanstır.

**Güncel aşama: Hafta 15 · İP4 başlangıcı.** C modeli ve `kernel_cpu_p0` çekirdek prototipi tek vCPU kapsamındadır. Hafta 14’te 25 farklı işlevsel hücre, iki temiz QEMU açılışında toplam 50 gözlemle doğrulandı. Hafta 15’in aynı konukta gerçekleştirilen 8 eşlenmiş A/B pilot çiftinde P0’ın uyanma P95’i daha yüksekti (çift farkı medyanı +3,714 ms). Bu pilot ana performans deneyi değildir.

### Şimdiye kadar hangi sonuçlara ulaşıldı?

| Kanıt düzeyi | Doğrulanan sonuç | Ayrıntı |
|---|---|---|
| Model sözleşmesi | 6. haftada 2.592 temel olgu ve 9.216 C çalıştırması. Dört güçlü varsayım için karşı örnek üretildi; örneğin yaşlandırma eşiği sert ilk yanıt garantisi değil. | [Sınır denetimi](docs/hafta6/README.md) |
| Parametre sınaması | 7. haftada 84 model koşusunda hiçbir aday üç kalibrasyon sınırını birden geçmedi. 8. haftada 180 koşu ve kontrol içinde, en çok stres hücresini geçen P4 bile yalnız 20/30 hücrede bütün sınırları karşıladı. | [Yeni yükler](docs/hafta7/README.md) · [İP2 kapanışı](docs/hafta8/README.md) |
| Çekirdek işlevselliği | 9. haftada özel prototip iki temiz açılışta altı kez yüklenip kaldırıldı. 10. haftada dört normal ve dört zorunlu kapanışta aynı PID varsayılan zamanlamada ilerledi; dört zorunlu çıkışın ardından yeniden bağlanma başarılı oldu. | [İlk prototip](docs/hafta9/README.md) · [Geri dönüş kanıtı](experiments/hafta10/2026-12-06-recovery/README.md) |
| Tekrar üretilebilirlik | Güncel birleşik takımda 124 test geçti. Haftalık kaynaklar, protokoller, ham kayıtlar ve SHA-256 değerleri ayrı arşivlenir. | [Test günlüğü](experiments/hafta15/2026-12-13-release-check/tests.txt) · [Deney dizini](experiments/README.md) |

## Haftalık gelişim ve sunumlar

Hafta başlıkları ayrıntılı açıklamayı açar. PDF bağlantıları aynı çalışmanın
sunumuna, veri bağlantıları sonuçların dayandığı kayıtlara götürür.

| Hafta / çalışma | İçerik ve tamamlanan çıktı | Sunum / kayıt |
|---|---|---|
| [Hafta 1 — Konu seçimi ve problem tanımı](docs/hafta1/README.md) | Araştırma sorusu, Linux altyapısının rolü, politika fikri, kapsam ve değerlendirme planı. | [Akademik Rapor](docs/hafta1/Kernel_CPU_Hafta_01_Akademik_Rapor.pdf) · [Sunum](docs/hafta1/Kernel_CPU_Hafta_01_Guncel_Sunum.pdf) |
| [Hafta 2 — Prototip ve başlangıç ölçümleri](docs/hafta2/README.md) | C modeli, gerçek Linux ölçüm programı, 13 tarihsel test ve ilk karşılaştırmalı model sonuçları. | [Akademik Rapor](docs/hafta2/Kernel_CPU_Hafta_02_Akademik_Rapor.pdf) · [Sunum](docs/hafta2/Kernel_CPU_Hafta_02_Guncel_Sunum.pdf) · [Veriler](experiments/hafta2/2026-11-05/README.md) |
| [Hafta 3 — Zaman çizelgesi ve parametre pilotu](docs/hafta3/README.md) | Karar/bütçe izi, 31 test, 21 politika koşusu ve aynı zaman dilimleriyle 9 RR referansı. | [Akademik Rapor](docs/hafta3/Kernel_CPU_Hafta_03_Akademik_Rapor.pdf) · [Sunum](docs/hafta3/Kernel_CPU_Hafta_03_Guncel_Sunum.pdf) · [Veriler](experiments/hafta3/2026-11-16/README.md) |
| [Hafta 4 — İzole Linux konuğu ve örnek politika](docs/hafta4/README.md) | İP1: QEMU/TCG konuğunda upstream örnek politikanın üç yükleme, kaldırma ve geri dönüş denemesi; stok Linux pilotu ayrı. | [Akademik Rapor](docs/hafta4/Kernel_CPU_Hafta_04_Akademik_Rapor.pdf) · [Sunum](docs/hafta4/Kernel_CPU_Hafta_04_Guncel_Sunum.pdf) · [Veriler](experiments/hafta4/2026-12-06-vm/README.md) |
| [Hafta 5 — Model genişletme ve karar doğrulaması](docs/hafta5/README.md) | İP2 başlangıcı: üç yeni yük ailesinde 21+9 model koşusu, bağımsız karar yürütümü ve 49 test; stok Linux A/A ayrı. | [Akademik Rapor](docs/hafta5/Kernel_CPU_Hafta_05_Akademik_Rapor.pdf) · [Sunum](docs/hafta5/Kernel_CPU_Hafta_05_Guncel_Sunum.pdf) · [Veriler](experiments/hafta5/2026-12-06-model/README.md) |
| [Hafta 6 — Sınır koşulları ve model sözleşmesi](docs/hafta6/README.md) | İP2: sınırlı kapsamda kapsamlı tarama, karar izi değişmezleri ve dört yanlış varsayıma karşı örnek. | [Akademik Rapor](docs/hafta6/Kernel_CPU_Hafta_06_Akademik_Rapor.pdf) · [Sunum](docs/hafta6/Kernel_CPU_Hafta_06_Guncel_Sunum.pdf) · [Veriler](experiments/hafta6/2026-12-06-model/README.md) |
| [Hafta 7 — Yeni yüklerde parametre ödünleşimleri](docs/hafta7/README.md) | İP2: üç yük ailesinde ayrı kalibrasyon ve sınama, 84 koşu; hiçbir aday üç eşiği birden karşılamadı. | [Akademik Rapor](docs/hafta7/Kernel_CPU_Hafta_07_Akademik_Rapor.pdf) · [Sunum](docs/hafta7/Kernel_CPU_Hafta_07_Guncel_Sunum.pdf) · [Veriler](experiments/hafta7/2026-12-06-model/README.md) |
| [Hafta 8 — Faz duyarlılığı, yük baskısı ve İP2 kapanışı](docs/hafta8/README.md) | 150 stres koşusu ve 30 değişmezlik kontrolü; P0 yalnız çekirdek başlangıç referansı olarak devredildi. | [Akademik Rapor](docs/hafta8/Kernel_CPU_Hafta_08_Akademik_Rapor.pdf) · [Sunum](docs/hafta8/Kernel_CPU_Hafta_08_Guncel_Sunum.pdf) · [Veriler](experiments/hafta8/2026-12-06-model/README.md) |
| [Hafta 9 — İlk işlevsel sched_ext prototipi](docs/hafta9/README.md) | İP3 başlangıcı: ayrı QEMU konuğunda iki soğuk açılışta altı yükleme ve normal geri dönüş, 18 test işi tamamlandı. | [Akademik Rapor](docs/hafta9/Kernel_CPU_Hafta_09_Akademik_Rapor.pdf) · [Sunum](docs/hafta9/Kernel_CPU_Hafta_09_Guncel_Sunum.pdf) · [Veriler](experiments/hafta9/2026-12-06-guest/README.md) |
| [Hafta 10 — Yükleyici kaybı ve geri dönüş](docs/hafta10/README.md) | İP3: dört normal, dört zorunlu kapanış; aynı PID ile ilerleme ve zorunlu kapanışlardan sonra tekrar bağlanma. | [Akademik Rapor](docs/hafta10/Kernel_CPU_Hafta_10_Akademik_Rapor.pdf) · [Sunum](docs/hafta10/Kernel_CPU_Hafta_10_Guncel_Sunum.pdf) · [Veriler](experiments/hafta10/2026-12-06-recovery/README.md) |
| [Hafta 11: Yükleyicinin duraklatılması](docs/hafta11/README.md) | İki soğuk açılışta iki kontrol ve iki duraklatma; yükleyici askıdayken iş ilerlemesi ve aynı PID ile devam. | [Akademik Rapor](docs/hafta11/Kernel_CPU_Hafta_11_Akademik_Rapor.pdf) · [Sunum](docs/hafta11/Kernel_CPU_Hafta_11_Guncel_Sunum.pdf) · [Veriler](experiments/hafta11/2026-12-13-pause/README.md) |
| [Hafta 12: P0 sınır sözleşmesi](docs/hafta12/README.md) | 1.632 taşınabilir C karşılaştırması ve 8 kasıtlı bozulma; canlı çekirdek testi değil. | [Akademik Rapor](docs/hafta12/Kernel_CPU_Hafta_12_Akademik_Rapor.pdf) · [Sunum](docs/hafta12/Kernel_CPU_Hafta_12_Guncel_Sunum.pdf) · [Veriler](experiments/hafta12/2026-12-13-local/README.md) |
| [Hafta 13: Model–prototip karşı örnekleri](docs/hafta13/README.md) | 9 tanık: 5 uyum, 4 ayrışma. G1–G8 kanıt envanteri ve açık canlı kontroller. | [Akademik Rapor](docs/hafta13/Kernel_CPU_Hafta_13_Akademik_Rapor.pdf) · [Sunum](docs/hafta13/Kernel_CPU_Hafta_13_Guncel_Sunum.pdf) · [Veriler](experiments/hafta13/2026-12-13-local/README.md) |
| [Hafta 14: İşlevsel kabul matrisi](docs/hafta14/README.md) | Tek vCPU’lu Linux konuğunda 25 farklı hücre iki açılışta geçti; arşiv denetimi ayrı. | [Akademik Rapor](docs/hafta14/Kernel_CPU_Hafta_14_Akademik_Rapor.pdf) · [Sunum](docs/hafta14/Kernel_CPU_Hafta_14_Guncel_Sunum.pdf) · [Veriler](experiments/hafta14/2026-12-13-guest-matrix/README.md) |
| [Hafta 15: İlk eşlenmiş A/B pilotu](docs/hafta15/README.md) | 32 stok A/A çifti ayrı; aynı konukta 8 A/B çiftinde P0 uyanma P95’i daha yüksek. Ana deney açık. | [Akademik Rapor](docs/hafta15/Kernel_CPU_Hafta_15_Akademik_Rapor.pdf) · [Sunum](docs/hafta15/Kernel_CPU_Hafta_15_Guncel_Sunum.pdf) · [Veriler](experiments/hafta15/2026-12-13-guest/README.md) |

## Ara Sunum · Özel hafta

[**Ara Sunum dosyaları ve teknik özet**](docs/ara-sunum/) · [PowerPoint](docs/ara-sunum/210504018_BurakSanli_CPU.pptx) · [PDF](docs/ara-sunum/210504018_BurakSanli_CPU.pdf)

1–15. haftaların tek sunumu: Linux’un x86-64 işlemciyi algılamasından CPU zamanlama prototipinin testlerine ve ilk A/B pilotuna. Bu özel bölüm, 15. haftanın kendi rapor ve sunumunun yerine geçmez.
| [TÜBİTAK 2209-A araştırma önerisi](docs/basvuru/2209a/README.md) | Bireysel CPU zamanlama araştırmasının bilimsel önerisi ve çalışma planı. | [Word](https://raw.githubusercontent.com/sanlibrk/Kernel_CPU/main/docs/basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.docx) · [PDF](docs/basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf) |

## Bilimsel yöntem ve kapsam

1. **Referans model.** Tek CPU'lu, 1 ms adımlı C modelinde aynı görev
   girdisi ve zaman dilimiyle RR referansına karşılaştırma yapılır.
   İlk yanıt, ilk CPU erişimine kadar geçen süredir. Toplam bekleme,
   yeniden kuyruğa girmeleri de kapsar. Arka planın en uzun hazır beklemesi
   üçüncü bir ölçüttür; bu üçü birbirinin yerine kullanılmaz.
2. **Karar doğrulaması.** Görev bazında CPU muhasebesi, her adımdaki karar
   izi ve bağımsız kuyruk yürütümü denetlenir. Analitik örnekler, girdi
   sırası ve pencereye hizalı kaydırma gibi değişmezlik testleri ile
   karşı örnekler birlikte kullanılır. Kalibrasyon ve ayrı sınama
   girdileri birbirine karıştırılmaz.
3. **Gerçek Linux kontrolü.** Stok Linux başlangıç ölçümleri ve A/A
   tekrarları, ölçüm düzeneğini ve doğal oynaklığı inceler; model çıktısı
   değildir. Hafta 4'teki upstream örnek politikayla ortam ve normal
   geri dönüş denendi. Hafta 9–10'da doğrulanan özel prototip ise yalnız
   açıkça katılan işlerde ve izole misafirde çalıştırıldı.
4. **Ana karşılaştırma.** İlk kısa Hafta 15 pilotu tamamlandı. Ana plan aynı deney ortamında
   varsayılan ve özel politikayı eşleştirilmiş koşularda karşılaştırır.
   Birincil karma yük için ilk yanıt değil, gerçek uyanma gecikmesinin
   P95'i ve arka plan işçilerinin ilerlemesi birlikte değerlendirilecek.
   Önerideki %20 P95 iyileşmesi ve en fazla %10 toplam arka plan ilerleme
   kaybı birer hedef, elde edilmiş bulgu değil.

Model milisaniyeleri gerçek Linux uyanma gecikmesine çevrilmez. Bir
sanal makinede geri dönüşü görmek, çok çekirdekte doğruluğu, performans
üstünlüğünü veya genel gecikme garantisini kanıtlamaz. Ayrıntılar
[araştırma önerisinde](docs/basvuru/2209a/README.md) ve
[yeniden üretim rehberinde](docs/kod_rehberi.md) yer alır.

### Çalışma takvimi

| Paket | Planlanan haftalar | Durum |
|---|---:|---|
| İP1 · Ortam ve örnek politika | 1–4 | İzole Linux konuğu ve upstream örneği doğrulandı. |
| İP2 · Model ve sınır koşulları | 5–8 | Model genişletildi, bağımsız karar denetimi ve olumsuz sonuçlar arşivlendi. |
| İP3 · Özel çekirdek politikası ve işlevsel doğrulama | 9–14 | 25 hücrelik tek vCPU matrisi doğrulandı. Watchdog, SMP ve canlı kanca zamanlaması bu kapsamın dışında. |
| İP4 · Pilot ve kontrollü karşılaştırma | 15–20 | Stok A/A ve aynı konukta ilk varsayılan–P0 pilotu tamamlandı; ana deney açık. |
| İP5 · Sağlamlık, maliyet ve yeniden üretim | 21–24 | Karşılaştırma sonrası doğrulama olarak planlandı. |

## Doğrulanmış geliştirme durumu

Son kayıtlı geliştirme aşaması **13 Aralık 2026 UTC, Hafta 15**’tir. Hafta etiketleri proje sırasını, arşiv tarihleri deneyin fiilî zamanını gösterir.

| Bileşen | Doğrulanan durum | Kanıt |
|---|---|---|
| Tek CPU referans modeli | RR ile bütçe/yaşlandırma politikasının görev bazında karşılaştırılması; isteğe bağlı 1 ms karar izi. | [C kaynak kodu](src/scheduler_sim.c) |
| Otomatik doğrulama | 124 test yöntemi başarılı; başarısız veya atlanan test yok. | [Birleşik test günlüğü](experiments/hafta15/2026-12-13-release-check/tests.txt) |
| Parametre pilotu | Üç iş yükünde 21 politika ve zaman dilimi eşleşen 9 RR koşusu; 30 iz için CPU/bütçe muhasebesi doğrulaması. | [Özet CSV](experiments/hafta3/2026-11-16/summary.csv) · [Manifest](experiments/hafta3/2026-11-16/manifest.json) |
| Gerçek Linux başlangıç ölçümü | İlk bulut deneyinde altı SCHED_OTHER koşusu ve toplam 240 kısa iş gözlemi. | [İlk deney grubu](experiments/hafta2/2026-11-05/README.md) |
| Yerel Ubuntu/WSL doğrulaması | 9 Kasım terminal kaydı; yerel gözlemler bulut ölçümlerinden ayrı tutulur. | [Yerel kayıt](experiments/hafta2/2026-11-09-wsl/README.md) |
| Sabit pencereli ölçüm | Aynı Linux politikasıyla A/A; ön plan gecikme/kayıpları ve arka plan ilerlemesi birlikte kaydedildi. | [A/A kontrol kaydı](experiments/hafta5/2026-12-06-cloud/README.md) |
| İzole konuk kabulü | Upstream örnek politika 3/3 başarıyla yüklendi, gözlendi ve kaldırıldı; varsayılan sınıfa dönüş doğrulandı. Projenin kendi politikası değildir. | [Konuk ve ham günlüğü](experiments/hafta4/2026-12-06-vm/README.md) |
| Çekirdek entegrasyonu | İlk özel sched_ext prototipi tek vCPU'lu ayrı QEMU konuğunda yüklenip kaldırıldı. İki açılışta 6/6 normal geri dönüş; hız ölçülmedi. | [9. hafta arşivi](experiments/hafta9/2026-12-06-guest/README.md) |

P0 başlangıç ayarında karışık model yükünün ortalama ilk yanıtı RR'de 11 ms,
politikada 3 ms'dir. Yoğun etkileşimli yükte ilk yanıt azalırken toplam bekleme
252,667 ms'den 303,833 ms'ye yükselir. Üçüncü haftadaki P6 ayarı aynı yoğun yükte
iki ölçütte de RR'den kötüdür. Bu sonuçlar, gecikme ve ilerlemenin birlikte
değerlendirilmesi gerektiğini gösterir; Linux'ta ölçülmüş politika kazancı değildir.

## Hızlı başlangıç

Tam derleme ve test akışı için **Linux veya Windows üzerinde Ubuntu/WSL**,
C11 destekli GCC, GNU Make ve **Python 3.11 veya üzeri** gerekir. Windows PowerShell'den
Ubuntu'ya `wsl -d Ubuntu` ile geçilir; dağıtım adı kurulu adla aynı olmalıdır.

Ubuntu/Debian üzerinde ilk araç kurulumu:

```bash
sudo apt update
sudo apt install -y build-essential python3 python3-venv git tzdata
```

Kurulumdan sonra `python3 --version` ile sürümü kontrol edin. Yeni WSL
kurulumunda Ubuntu 24.04 LTS uygundur. Ubuntu 22.04’ün varsayılan Python
3.10’u, arşivlerdeki `Z` son ekli UTC zaman damgalarını çözümleyen bazı
doğrulamalarda hata verir. Python 3.11 ayrı kuruluysa örneğin
`make PYTHON=python3.11 verify-weeks-11-15` kullanın.

İlk kez kopyalama ve çalıştırma:

```bash
git clone https://github.com/sanlibrk/Kernel_CPU.git
cd Kernel_CPU
make
make test
make verify-weeks-11-15
make week3
make week4
make week5
make week6-model
make week7-model
make week8-model
```

Depo zaten bilgisayardaysa mevcut proje klasöründe `git status --short` ve
`git pull --ff-only` ile güncellenir. Windows/WSL geçişi ve ayrıntılı gösterim
komutları [çalıştırma rehberinde](docs/hafta2/calistirma_ve_canli_gosterim.md),
güncel pilot ve izleme komutları [üçüncü hafta raporunda](docs/hafta3/README.md)
yer alır. VS Code'da `Kernel_CPU` klasörü veya
[`Kernel_CPU.code-workspace`](Kernel_CPU.code-workspace) açılabilir.

## Komutların ürettiği çıktılar

| Komut | İşlev | Çıktı |
|---|---|---|
| `make` | İki C programını derler. | `build/scheduler_sim`, `build/linux_baseline` |
| `make test` | Model, iz, analiz ve gerçek süreç kontrollerini yürütür. | Terminalde test sonuçları; güncel takım 124 test yöntemi içerir. |
| `make week3` | Yedi ayarın sınırlı model pilotunu çalıştırır. | `results/hafta3/<yeni-zaman-damgası>/` altında görev/iz CSV'leri, özet ve manifest. |
| `make week4` | Tek sabit pencereyi sıradan Linux politikasıyla ölçer. | `results/hafta4/` altında JSON. |
| `make week5` | Dengeli AB/BA sırasıyla aynı politikanın A/A tekrarlarını çalıştırır. | `results/hafta5/` altında ham JSON, özet ve SHA-256. |
| `make week5-model` | Üç yeni ailede İP2 model matrisi, CPU muhasebesi ve bağımsız karar yürütümü. | `results/hafta5/model-…/` altında girdiler, görev/iz CSV’leri ve özet. |
| `make week6-model` | Sonlu iki-görev uzayında sınır ve değişmezlik denetimi. | `results/hafta6/model-…/` altında vakalar, karşı örnek izleri ve manifest. |
| `make week7-model` | Yeni yüklerde eşlenmiş RR, ayrı kalibrasyon ve sınama. | `results/hafta7/model-…/` altında ham izler, özet ve aday kararı. |
| `make week8-model` | Yük fazı ve arka plan talebi duyarlılığı deneyi. | `results/hafta8/model-…/` altında ham model izleri ve özet. |
| `make week9-verify` | Özel prototipin arşivlenmiş misafir günlüklerini, karmaları ve geri dönüşleri doğrular. | Salt okunur JSON doğrulaması; çekirdeğe politika yüklemez. |
| `make week10-verify` | Normal ve zorunlu kapanış arşivlerini, iş çıktılarını ve yeniden bağlanmayı doğrular. | Salt okunur JSON doğrulaması. |
| `make kernel-check` | Çekirdek arayüzlerini, araçları ve süreç yetkilerini inceler. | Terminalde JSON ön kontrolü; politika yüklemez. |
| `make experiment` | İkinci haftanın deney protokolünü yeniden çalıştırır. | Yeni `results/week2-.../` klasöründe altı model, altı Linux koşusu ve test kaydı. |
| `make presentation` | İkinci hafta sunumunu tarihsel arşivden üretir. | `results/legacy/hafta2/` altında tarihsel üretim; güncel belgeye dokunmaz. |
| `make presentation-week3` | Üçüncü hafta sunumunu tarihsel arşivden üretir. | `results/legacy/hafta3/` altında tarihsel üretim; güncel belgeye dokunmaz. |

PDF üreticileri için ek Python paketleri gerekir; kurulum
[kod ve deney rehberinde](docs/kod_rehberi.md#6-sunumların-yeniden-üretilmesi) açıklanır.
Hazır PDF'leri okumak için bu paketler gerekli değildir.

## Depo düzeni ve sonuçların izlenebilirliği

```text
src/          C modeli ve gerçek Linux ölçüm programı
tests/        Model, iz ve analiz doğrulaması
workloads/    Sürümlendirilmiş CSV görev kümeleri
scripts/      Deney, ön kontrol ve PDF üretim araçları
docs/         Haftalık raporlar, sunumlar ve araştırma önerisi
experiments/  İncelenmiş, tarihli ham deney arşivleri
build/        Yerel derleme çıktıları; Git dışında
results/      Yeni yerel deney sonuçları; Git dışında
```

Deneyler; görev bazında sonuçlar, komutlar, parametreler, ortam bilgileri,
test günlükleri ve SHA-256 kayıtlarıyla belgelenir. Yeni sonuçlar `results/`
altında oluşur; GitHub'daki tarihsel arşivler kendiliğinden güncellenmez.
Dosyalar ve teknik kavramlar için [kod ve deney rehberi](docs/kod_rehberi.md),
haftaların amaç–yöntem–sonuç ilişkisi için [belge dizini](docs/README.md) kullanılır.
