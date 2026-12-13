# Gecikme Odaklı CPU Zamanlama

**CPU zamanlama politikası geliştirme ve deneysel değerlendirme üzerine bireysel bitirme projesi**

**Yürütücü:** Burak Şanlı · 210504018

**Kurum:** Harran Üniversitesi · Bilgisayar Mühendisliği

**Danışman:** Prof. Dr. Dursun Akaslan

[Haftalık belgeler](docs/README.md) · [Kod ve deney rehberi](docs/kod_rehberi.md) · [Deney arşivi](experiments/README.md) · [TÜBİTAK 2209-A](docs/basvuru/2209a/README.md)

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

**Güncel aşama: Hafta 10 · İP3 işlevsel doğrulama.** C referans modeli
doğrulandı; projenin ilk özel Linux zamanlayıcısı,
`kernel_cpu_p0`, izole, tek vCPU'lu QEMU konuğunda çalışıyor.
Zorunlu yükleyici kapanması ve yeniden bağlanma sınandı. **Kontrollü
Linux performans karşılaştırması henüz yapılmadı.**

### Şimdiye kadar hangi sonuçlara ulaşıldı?

| Kanıt düzeyi | Doğrulanan sonuç | Ayrıntı |
|---|---|---|
| Model sözleşmesi | 6. haftada 2.592 temel olgu ve 9.216 C çalıştırması. Dört güçlü varsayım için karşı örnek üretildi; örneğin yaşlandırma eşiği sert ilk yanıt garantisi değil. | [Sınır denetimi](docs/hafta6/README.md) |
| Parametre sınaması | 7. haftada 84 model koşusunda hiçbir aday üç kalibrasyon sınırını birden geçmedi. 8. haftada 180 koşu ve kontrol içinde, en çok stres hücresini geçen P4 bile yalnız 20/30 hücrede bütün sınırları karşıladı. | [Yeni yükler](docs/hafta7/README.md) · [İP2 kapanışı](docs/hafta8/README.md) |
| Çekirdek işlevselliği | 9. haftada özel prototip iki temiz açılışta altı kez yüklenip kaldırıldı. 10. haftada dört normal ve dört zorunlu kapanışta aynı PID varsayılan zamanlamada ilerledi; dört zorunlu çıkışın ardından yeniden bağlanma başarılı oldu. | [İlk prototip](docs/hafta9/README.md) · [Geri dönüş kanıtı](experiments/hafta10/2026-12-06-recovery/README.md) |
| Tekrar üretilebilirlik | Güncel birleşik takımda 82 test geçti. Haftalık kaynaklar, protokoller, ham kayıtlar ve SHA-256 değerleri ayrı arşivlenir. | [Test günlüğü](experiments/hafta10/2026-12-06-recovery/tests.txt) · [Deney dizini](experiments/README.md) |

## Haftalık gelişim ve sunumlar

Hafta başlıkları ayrıntılı açıklamayı açar. PDF bağlantıları aynı çalışmanın
sunumuna, veri bağlantıları sonuçların dayandığı kayıtlara götürür.

| Hafta / çalışma | İçerik ve tamamlanan çıktı | Sunum / kayıt |
|---|---|---|
| [Hafta 1 — Konu seçimi ve problem tanımı](docs/hafta1/README.md) | Araştırma sorusu, Linux altyapısının rolü, politika fikri, kapsam ve değerlendirme planı. | [Teknik rapor PDF](docs/hafta1/Burak_Sanli_Hafta1_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta1/Kernel_CPU_Hafta_01_Guncel_Sunum.pdf) |
| [Hafta 2 — Prototip ve başlangıç ölçümleri](docs/hafta2/README.md) | C modeli, gerçek Linux ölçüm programı, 13 tarihsel test ve ilk karşılaştırmalı model sonuçları. | [Teknik rapor PDF](docs/hafta2/Burak_Sanli_Hafta2_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta2/Kernel_CPU_Hafta_02_Guncel_Sunum.pdf) · [Veriler](experiments/hafta2/2026-11-05/README.md) |
| [Hafta 3 — Zaman çizelgesi ve parametre pilotu](docs/hafta3/README.md) | Karar/bütçe izi, 31 test, 21 politika koşusu ve aynı zaman dilimleriyle 9 RR referansı. | [Teknik rapor PDF](docs/hafta3/Burak_Sanli_Hafta3_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta3/Kernel_CPU_Hafta_03_Guncel_Sunum.pdf) · [Veriler](experiments/hafta3/2026-11-16/README.md) |
| [Hafta 4 — İzole Linux konuğu ve örnek politika](docs/hafta4/README.md) | İP1: QEMU/TCG konuğunda upstream örnek politikanın üç yükleme, kaldırma ve geri dönüş denemesi; stok Linux pilotu ayrı. | [Akademik rapor PDF](docs/hafta4/Burak_Sanli_Hafta4_Rapor.pdf) · [Sunum PDF](docs/hafta4/Kernel_CPU_Hafta_04_Guncel_Sunum.pdf) · [Veriler](experiments/hafta4/2026-12-06-vm/README.md) |
| [Hafta 5 — Model genişletme ve karar doğrulaması](docs/hafta5/README.md) | İP2 başlangıcı: üç yeni yük ailesinde 21+9 model koşusu, bağımsız karar yürütümü ve 49 test; stok Linux A/A ayrı. | [Akademik rapor PDF](docs/hafta5/Burak_Sanli_Hafta5_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta5/Kernel_CPU_Hafta_05_Guncel_Sunum.pdf) · [Veriler](experiments/hafta5/2026-12-06-model/README.md) |
| [Hafta 6 — Sınır koşulları ve model sözleşmesi](docs/hafta6/README.md) | İP2: sınırlı kapsamda kapsamlı tarama, karar izi değişmezleri ve dört yanlış varsayıma karşı örnek. | [Akademik rapor PDF](docs/hafta6/Burak_Sanli_Hafta6_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta6/Kernel_CPU_Hafta_06_Guncel_Sunum.pdf) · [Veriler](experiments/hafta6/2026-12-06-model/README.md) |
| [Hafta 7 — Yeni yüklerde parametre ödünleşimleri](docs/hafta7/README.md) | İP2: üç yük ailesinde ayrı kalibrasyon ve sınama, 84 koşu; hiçbir aday üç eşiği birden karşılamadı. | [Akademik rapor PDF](docs/hafta7/Burak_Sanli_Hafta7_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta7/Kernel_CPU_Hafta_07_Guncel_Sunum.pdf) · [Veriler](experiments/hafta7/2026-12-06-model/README.md) |
| [Hafta 8 — Faz duyarlılığı, yük baskısı ve İP2 kapanışı](docs/hafta8/README.md) | 150 stres koşusu ve 30 değişmezlik kontrolü; P0 yalnız çekirdek başlangıç referansı olarak devredildi. | [Akademik rapor PDF](docs/hafta8/Burak_Sanli_Hafta8_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta8/Kernel_CPU_Hafta_08_Guncel_Sunum.pdf) · [Veriler](experiments/hafta8/2026-12-06-model/README.md) |
| [Hafta 9 — İlk işlevsel sched_ext prototipi](docs/hafta9/README.md) | İP3 başlangıcı: ayrı QEMU konuğunda iki soğuk açılışta altı yükleme ve normal geri dönüş, 18 test işi tamamlandı. | [Akademik rapor PDF](docs/hafta9/Burak_Sanli_Hafta9_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta9/Kernel_CPU_Hafta_09_Guncel_Sunum.pdf) · [Veriler](experiments/hafta9/2026-12-06-guest/README.md) |
| [Hafta 10 — Yükleyici kaybı ve geri dönüş](docs/hafta10/README.md) | İP3: dört normal, dört zorunlu kapanış; aynı PID ile ilerleme ve zorunlu kapanışlardan sonra tekrar bağlanma. | [Akademik rapor PDF](docs/hafta10/Burak_Sanli_Hafta10_Teknik_Rapor.pdf) · [Sunum PDF](docs/hafta10/Kernel_CPU_Hafta_10_Guncel_Sunum.pdf) · [Veriler](experiments/hafta10/2026-12-06-recovery/README.md) |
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
4. **Daha sonra yapılacak karşılaştırma.** Plan, aynı deney ortamında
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
| İP3 · Özel çekirdek politikası ve işlevsel doğrulama | 9–14 | Sürüyor: prototip ve normal/zorunlu geri dönüş doğrulandı; daha geniş senaryo matrisi açık. |
| İP4 · Pilot ve kontrollü karşılaştırma | 15–20 | Özel politika için ana performans karşılaştırması henüz yürütülmedi. |
| İP5 · Sağlamlık, maliyet ve yeniden üretim | 21–24 | Karşılaştırma sonrası doğrulama olarak planlandı. |

## Doğrulanmış geliştirme durumu

Son kayıtlı geliştirme aşaması **6 Aralık 2026 UTC, Hafta 10**'dir. Hafta etiketleri proje sırasını, arşiv tarihleri deneyin fiilî zamanını gösterir.

| Bileşen | Doğrulanan durum | Kanıt |
|---|---|---|
| Tek CPU referans modeli | RR ile bütçe/yaşlandırma politikasının görev bazında karşılaştırılması; isteğe bağlı 1 ms karar izi. | [C kaynak kodu](src/scheduler_sim.c) |
| Otomatik doğrulama | 82 test yöntemi başarılı; başarısız veya atlanan test yok. | [Birleşik test günlüğü](experiments/hafta10/2026-12-06-recovery/tests.txt) |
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
C11 destekli GCC, GNU Make ve Python 3.10+ gerekir. Windows PowerShell'den
Ubuntu'ya `wsl -d Ubuntu` ile geçilir; dağıtım adı kurulu adla aynı olmalıdır.

Ubuntu/Debian üzerinde ilk araç kurulumu:

```bash
sudo apt update
sudo apt install -y build-essential python3 python3-venv git tzdata
```

İlk kez kopyalama ve çalıştırma:

```bash
git clone https://github.com/sanlibrk/Kernel_CPU.git
cd Kernel_CPU
make
make test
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
| `make test` | Model, iz, analiz ve gerçek süreç kontrollerini yürütür. | Terminalde test sonuçları; güncel takım 82 test yöntemi içerir. |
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
| `make presentation` | İkinci hafta sunumunu tarihsel arşivden üretir. | İkinci hafta PDF'si ve grafikleri. |
| `make presentation-week3` | Üçüncü hafta sunumunu tarihsel arşivden üretir. | Üçüncü hafta PDF'si ve grafikleri. |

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
