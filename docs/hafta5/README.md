# Hafta 5 — Model genişletme ve eşlenmiş A/A ölçüm kontrolü

[Proje ana sayfası](../../README.md) · [Haftalık dizin](../README.md) · [Hafta 4](../hafta4/README.md) · [Hafta 6](../hafta6/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_05_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · Harran Üniversitesi, Bilgisayar Mühendisliği Bitirme Projesi**
**Burak Şanlı · Danışman: Prof. Dr. Dursun Akaslan**

İP2'nin ilk adımında mevcut tek CPU'lu C modeli, üç yeni sentetik yük ailesinde denendi. **21 özel politika koşusu ve aynı dilimli 9 Round Robin (RR) referansı** ayrı bir karar yürütümüyle doğrulandı. Ayrı bir bulut Linux pilotunda ise uygulanan gerçek politika değiştirilmeden **altı A/A çifti** ölçüldü. Bu iki deney birbirinin yerine geçmez: biri modelin kararlarını, diğeri ölçüm düzeneğinin doğal değişkenliğini gösterir.

| Ana bulgu | Kanıt |
|---|---|
| P0, üç yükte de ortalama ilk yanıtı eşlenmiş RR'ye göre kısalttı. | Eşzamanlı: 25 → 18,125; seyrek: 1,75 → 1,25; kümeli: 15,833 → 13,750 model ms. |
| Erken ilk hizmet her zaman daha az toplam bekleme demek değil. | Kümeli P0'da toplam bekleme 15,833 → 15,917 ve ilk yanıt p95 23 → 27 model ms. |
| Aynı Linux politikasıyla dahi ölçüm oynayabiliyor. | A/A çiftlerinde yanıt p95 farkı −3,043 ile +3,302 ms arasında. |
| Karar muhasebesi doğrulandı. | 30 koşunun izleri bağımsız hazır-kuyruk yürütümüyle kontrol edildi; tarihsel test takımında 49 test geçti. |

**Okuma sırası:** [Model sözleşmesi](#model-ve-karar-sırası) · [Deney tasarımı](#deney-tasarımı-ve-ölçütler) · [Bulgular](#yük-aileleri-ve-model-sonuçları) · [A/A](#ayrı-linux-aa-düzenek-kontrolü) · [Yeniden üretim](#doğrulama-ve-yeniden-üretim)

## Rapor, sunum ve deney dosyaları

[Akademik rapor PDF](Burak_Sanli_Hafta5_Teknik_Rapor.pdf) · [Rapor metni](teknik_rapor.md) · [Sunum PDF (14 slayt)](Burak_Sanli_Hafta5_CPU_Zamanlama.pdf) · [Konuşma metni](sunum_metni.md)

[Karar sözleşmesi](model_sozlesmesi.md) · [Model arşivi](../../experiments/hafta5/2026-12-06-model/README.md) · [Linux A/A arşivi](../../experiments/hafta5/2026-12-06-cloud/README.md)

## Araştırma sorusu ve İP2 kapsamı

**Araştırma sorusu:** Etkileşimli görevlere zaman penceresi içinde sınırlı tercih vermek ilk çalışmaya erişimi hangi yüklerde iyileştirir? Hızlı ilk yanıt, sonraki kuyruk beklemeleriyle veya arka plan ilerleme kaybıyla birlikte görülebilir mi? Bütçe ve yaşlandırma hangi koşullarda beklenen sınırı vermez?

| Önerideki dayanak | Bu raporun kapsamı |
|---|---|
| §1.2 ve §3.1, s. 4 ve 10 | İP2: en az üç yük ailesi, kural ve istisnalar, analitik ve karşı örnek izleri. Plan paketin tamamı için 5–8. haftayı tanımlar. |
| §2, Çizelge 3, s. 7 | Sabit 20 ms pencere ve P0–P6 tek faktörlü tasarım. Hafta 3'ün önceki 21+9 koşusu bu haftanın sayısına katılmaz. |
| §1.2 ve §2, s. 4, 6–7 | %20 uyanma gecikmesi iyileşmesi ve en çok %10 arka plan ilerleme kaybı, gelecekteki birincil Linux karşılaştırmasının mühendislik hedefleridir. |
| §3.1, s. 10–11 | Geri yüklenebilir ortamda örnek politika İP1'e, özel çekirdek politikasının uygulanması İP3'e aittir. Bu deneylerde bunlar ölçülmedi. |

**Model beklentileri:** (B1) İlk yanıt ve toplam bekleme karşıt yönde değişebilir. (B2) Arka plan hazır değilse etkileşimli iş, sıfır bütçede yürüyebilir. (B3) Yaşlandırma eşiği ilk yanıt için üst sınır değildir. Bu beklentiler, önerideki gerçek Linux H1–H3 yerine geçmez.

## Model ve karar sırası

Model tek CPU, sonlu görev kümesi, bir CPU patlaması ve tam sayı milisaniyeler kullanır. Girdi alanları görev kimliği, sınıf, geliş ve CPU talebidir. I/O uyanması, CPU göçü, çok işlemci, kesme ve bağlam değiştirme maliyetleri modellenmez. Her satır [t, t+1) model aralığına karşılık gelir.

| Adım | Kural | Sınır veya istisna |
|---|---|---|
| 1. Pencere | t pencere süresinin katıysa sayaç B olur. | Bütçe taşınmaz. Yenileme tek başına kesme oluşturmaz. |
| 2. Kabul | Gelen işler geliş, eşitlikte kimlik sırasıyla bilet alır. | Satır sırası eşzamanlı gelişleri belirlemez. Yeni gelişler dilimi biten işin yeniden kuyruklanmasından önce alınır. |
| 3. Yeniden seçim | Biten iş çıkar, dilimi biten iş kuyruğun sonuna alınır. | Etkileşimli iş çalışırken sayaç sıfır ve arka plan hazırsa yeniden seçim olur. Her geliş kesme oluşturmaz. |
| 4. Yaşlandırma | Seçimde eşiğe ulaşan en eski hazır iş öne geçer; eşit yaşta bilet sırası. | İki sınıfa uygulanır ve bütçeyi aşabilir. Eşik tek başına kesme oluşturmaz. |
| 5. Sınıf tercihi | Yaşlandırma yoksa, bütçe pozitifken etkileşimli iş aranır; bütçe sıfır ve arka plan hazırsa arka plan aranır. | Aranan sınıf yoksa ilk hazır bilet kullanılır. Arka plan yokken etkileşimli iş sıfır bütçede yürüyebilir. |
| 6. Yürütme | Pozitif bütçe yalnız etkileşimli CPU çalışmasıyla bir azalır. | Sayaç negatife inmez; hazır iş yoksa CPU boş kaydedilir. |

RR aynı iş girdileri ve dilimlerle FIFO sıra bileti kullanır. Ortak iz biçiminde RR için bütçe alanı görünse de RR seçimi bu alana bağlı değildir.

**Sonlu tamamlama argümanı:** Son gelişten sonra hazır iş varken boş kalmayan CPU, her adımda kalan toplam CPU talebini bir azaltır. O anda kalan talep K ise en çok K model adımı içinde bütün işler tamamlanır. Bu, ilk yanıtın yaşlandırma eşiğinden düşük olacağını göstermez. Sonsuz geliş, I/O ile yeniden giriş ve gerçek Linux işçi garantileri kapsam dışındadır.

## Deney tasarımı ve ölçütler

| Ayar | q: dilim (ms) | B: bütçe (ms) | A: yaşlandırma (ms) | Eşleşme |
|---|---:|---:|---:|---:|
| P0 | 4 | 8 | 20 | RR4 |
| P1 | 2 | 8 | 20 | RR2 |
| P2 | 8 | 8 | 20 | RR8 |
| P3 | 4 | 4 | 20 | RR4 |
| P4 | 4 | 12 | 20 | RR4 |
| P5 | 4 | 8 | 10 | RR4 |
| P6 | 4 | 8 | 40 | RR4 |

Pencere 20 ms'de sabittir. Analiz birimi **girdi–ayar birleşimi**dir. Aynı deterministik koşunun tekrarı yeni istatistiksel örnek üretmez. Tek faktörlü tarama parametre etkileşimlerini ve çekirdekteki optimumu belirlemez.

| Ölçüt | İşlemsel tanım |
|---|---|
| İlk yanıt | İlk çalışma s eksi geliş a. Yalnız ilk hizmete kadar geçen süre. |
| Dönüş | Bitiş f eksi geliş a. Bitiş son CPU aralığının sağ sınırıdır. |
| Toplam bekleme | Dönüş eksi CPU talebi b. İlk ve sonraki hazır beklemeler dahildir. |
| İlk yanıt P95 | Yakın sıra: sıralı n gözlemde tavan(0,95 × n). n = 8 ve 12 olunca maksimuma eşittir. |
| En uzun arka plan hazır beklemesi | Arka plan görevleri içinde yeni seçim anında görülen en uzun kesintisiz hazır bekleme. Gerçek Linux işçi ilerlemesiz aralığını ölçmez. |
| Model bitişi ve boş süre | Son işin bitişi ve hiçbir işin hazır olmadığı adımların toplamı. |

**Doğrulama:** Ayrı Python hazır-liste oynatımı her adımın seçilen görevini, seçim nedenini, bütçesini ve beklemesini denetler. Görev CSV'si izden doğrulanır: görev gelişten önce çalışmaz, çalışma adımları CPU talebine eşit olmalı, ilk ve son zaman sınırları CSV ile tutarlı olmalıdır. Dört yeni test 256 deterministik model kaydını, yanlış neden ve bekleme alanının reddini, yeni geliş ile yeniden kuyruk sırasını ve eşit yaşta FIFO'yu kapsar. Bütün depo testlerinde **49 test geçti**. Girdi, kaynak, ikili ve çıktı karmaları model manifestindedir.

## Yük aileleri ve model sonuçları

| Aile | Girdi tasarımı | Etkileşimli / arka plan | CPU / boş / bitiş (ms) |
|---|---|---:|---:|
| Eşzamanlı | Bütün işler t=0'da gelir. Kısa işler 1–4, uzunlar 23–38 ms CPU ister. | 8 / 4 | 142 / 0 / 142 |
| Seyrek | Kısa işler 9 ms'den 86 ms'ye 11 ms arayla gelir. Uzun işler 0, 31 ve 80 ms'de gelir. | 8 / 3 | 72 / 25 / 97 |
| Kümeli | Kısa işler 0–1, 17–18 ve 39–40 ms'de dörder işlik dalgalar hâlinde gelir. | 12 / 3 | 146 / 0 / 146 |

İlk aile sıra ve yaş eşitliğini zorlar; ikincisi seyrek çekişme ve CPU boşluğunu içerir. Üçüncü dalgalar bütçe yenilemelerinin çevresinde toplanır. Üç yeni aile karma sınıflıdır; saf arka plan ana Linux hücresini temsil etmez. Bir ailede CPU, boş ve bitiş tüm ayarlarda sabittir; bireysel bitiş zamanları yine de farklı olabilir.

| Yük | Ayarlar | Ort. ilk yanıt (ms) | Ort. toplam bekleme (ms) | İlk yanıt P95 (ms) | Arka plan en uzun hazır bekleme (ms) |
|---|---|---:|---:|---:|---:|
| Eşzamanlı | RR4 / P0 / P4 | 25 / 18,125 / 15 | 25 / 23,5 / 15 | 35 / 32 / 35 | 32 / 22 / 24 |
| Seyrek | RR4 / P0 / P3 | 1,75 / 1,25 / 1,25 | 1,75 / 1,25 / 2,25 | 4 / 3 / 3 | 3 / 3 / 3 |
| Kümeli | RR4 / P0 / P4 | 15,833 / 13,750 / 5,167 | 15,833 / 15,917 / 5,167 | 23 / 27 / 11 | 19 / 16 / 19 |
| Kümeli | RR4 / P3 / P5 | 15,833 / 20 / 12,250 | 15,833 / 36,250 / 19,667 | 23 / 28 / 19 | 19 / 17 / 19 |

İlk üç ölçüt etkileşimli görevlere aittir. Farklar özel politika eksi zaman dilimi eşleşen RR'dir. Negatif süre farkı daha kısa, pozitif fark daha uzun süreyi gösterir.

![Üç yükte aynı zaman dilimli RR'ye göre model farkları](grafikler/model_farklari.png)

Eşzamanlı P0'ın ilk yanıt farkı −6,875 ms, toplam bekleme farkı −1,5 ms, en uzun arka plan hazır bekleme farkı −10 ms'dir. P4 ortalama yanıtı daha da kısaltmasına karşın P95'i tekrar RR4 ile aynı 35 ms'ye çıkardı. Seyrek P3, P0 ile aynı 1,25 ms ilk yanıtı üretirken toplam beklemeyi P0'a göre +1 ms artırdı.

Kümeli P0'ın −2,083 ms ortalama ilk yanıt farkına +0,083 ms ortalama bekleme ve +4 ms P95 eşlik etti. P5, P0'dan daha kısa ilk yanıta (−1,5 ms) rağmen daha uzun toplam bekleme (+3,75 ms) üretti. P3 daha güçlü bir karşı örnektir: RR4'e göre ilk yanıt +4,167 ms, toplam bekleme +20,417 ms, arka planın en uzun hazır beklemesi −2 ms değişti. P4 bu girdide hem ilk yanıtı hem toplam beklemeyi −10,667 ms değiştirdi, arka plan ölçütü 19 ms'de kaldı. Bu tablo tek bir ayarın genel geçer üstünlüğünü göstermez.

<details>
<summary>30 model koşusunun karşılaştırma tablosu</summary>

Süreler model ms olarak verilmiştir. İlk yanıt ve toplam bekleme etkileşimli görevler içindir; son sütun arka plan görevlerinden hesaplanmıştır.

| Yük | Ayar | RR karşılığı | Ort. ilk yanıt | Ort. bekleme | İlk yanıt p95 | En uzun arka plan hazır beklemesi |
|---|---|---|---:|---:|---:|---:|
| Eşzamanlı | RR2 | RR2 | 14,5 | 22,25 | 21 | 20 |
| Eşzamanlı | RR4 | RR4 | 25 | 25 | 35 | 32 |
| Eşzamanlı | RR8 | RR8 | 41 | 41 | 51 | 44 |
| Eşzamanlı | P0 | RR4 | 18,125 | 23,5 | 32 | 22 |
| Eşzamanlı | P1 | RR2 | 10,625 | 22,875 | 24 | 15 |
| Eşzamanlı | P2 | RR8 | 28,125 | 37,5 | 48 | 34 |
| Eşzamanlı | P3 | RR4 | 19 | 31,25 | 28 | 22 |
| Eşzamanlı | P4 | RR4 | 15 | 15 | 35 | 24 |
| Eşzamanlı | P5 | RR4 | 18,125 | 23,5 | 32 | 22 |
| Eşzamanlı | P6 | RR4 | 17,125 | 23 | 40 | 28 |
| Seyrek | RR2 | RR2 | 0,5 | 1,25 | 2 | 2 |
| Seyrek | RR4 | RR4 | 1,75 | 1,75 | 4 | 3 |
| Seyrek | RR8 | RR8 | 3,5 | 3,5 | 8 | 3 |
| Seyrek | P0 | RR4 | 1,25 | 1,25 | 3 | 3 |
| Seyrek | P1 | RR2 | 0,25 | 0,25 | 1 | 3 |
| Seyrek | P2 | RR8 | 2,5 | 2,5 | 7 | 3 |
| Seyrek | P3 | RR4 | 1,25 | 2,25 | 3 | 3 |
| Seyrek | P4 | RR4 | 1,25 | 1,25 | 3 | 3 |
| Seyrek | P5 | RR4 | 1,25 | 1,25 | 3 | 3 |
| Seyrek | P6 | RR4 | 1,25 | 1,25 | 3 | 3 |
| Kümeli | RR2 | RR2 | 9,166666666666666 | 13,583333333333334 | 14 | 12 |
| Kümeli | RR4 | RR4 | 15,833333333333334 | 15,833333333333334 | 23 | 19 |
| Kümeli | RR8 | RR8 | 30,5 | 30,5 | 42 | 38 |
| Kümeli | P0 | RR4 | 13,75 | 15,916666666666666 | 27 | 16 |
| Kümeli | P1 | RR2 | 9,083333333333334 | 18,333333333333332 | 23 | 13 |
| Kümeli | P2 | RR8 | 18,333333333333332 | 24 | 34 | 31 |
| Kümeli | P3 | RR4 | 20 | 36,25 | 28 | 17 |
| Kümeli | P4 | RR4 | 5,166666666666667 | 5,166666666666667 | 11 | 19 |
| Kümeli | P5 | RR4 | 12,25 | 19,666666666666668 | 19 | 19 |
| Kümeli | P6 | RR4 | 13,75 | 15,916666666666666 | 27 | 16 |

</details>

## Zaman çizelgesi: sıra, bütçe ve yaşlandırma

**İz 1: Bütçe düşümü ve yaşlandırma ayrı kararlardır (Eşzamanlı P0).** İlk iki iş 5 ve 6 numaralı etkileşimli görevlerdir. [0,2) ve [2,5) boyunca toplam 5 ms tüketilir. Görev 7 [5,8) boyunca çalışırken bütçe 3'ten 0'a iner. t=8'de görev 7'nin 1 ms işi kalmıştır, ancak bütçe tükendiği ve arka plan hazır olduğu için görev 1 seçilir (background_budget). t=20'de sayaç 8'e döner, buna rağmen 20 ms hazır beklemiş görev 4 yaşlandırmayla seçilir (aging).

**İz 2: Yaşlandırma eşiği üst sınır değildir (Eşzamanlı P0).** Görev 12, t=0'da gelir ve ilk kez t=32'de seçilir. İlk yanıt 32 ms > eşik 20 ms. [32,33) satırında neden aging, sayaç 0 → 0'dır. Arka plan işleri bitmemiştir. İz, hem eşik üstü ilk yanıtı hem sıfır bütçede yaşlandırma istisnasını gösterir. Aynı anda eşiği aşmış işlerin sırası ve devam eden dilimler sonucu belirler.

**İz 3: İlk yanıt 0, toplam bekleme 8 ms (Seyrek P3).** Görev 12 t=31'de gelir ve ilk adımını hemen alır. [31,32) sonunda bütçe 0 ve kalan iş 1 ms'dir. t=32'de görev 2, background_budget ile seçilir. Görev 12 t=40'ta döner ve t=41'de biter. Toplam bekleme 41 − 31 − 2 = 8 ms. P0 aynı ilk yanıtla görevi t=33'te bitirir ve toplam bekleme 0 ms'dir.

**İz 4: Tek hazır sınıf sıfır bütçede çalışır (Seyrek P3).** t=53'te görev 14 gelir. Sayaç 0'dır, ancak hazır arka plan işi olmadığından [53,55) görev 14'e verilir. Bu istisna iş varken kaynağın boş kalmasını önler. Bütçe katı CPU kotası değildir.

**İz 5: Yaşlandırma eşiğini düşürmek tek başına kazanç ölçütü değildir (Kümeli P0/P5).** t=12'de iki ayar görev 2'yi seçer. P0'ın nedeni background_budget, P5'in nedeni 12 ms beklemeye karşı 10 ms eşiği nedeniyle aging'dir. t=16'da P0 görev 1'i, P5 sıfır bütçede 15 ms beklemiş görev 13'ü çalıştırır. Yaşlandırma seçimleri 5'ten 26'ya çıkarken, etkileşimli işlerin ortalama toplam beklemesi de artar.

![Eşzamanlı P0: bütçe ve seçim izi](grafikler/karar_izi.png)

## Geçerlilik sınırları ve sonraki adım

| Sınır | Etki | Sonraki denetim |
|---|---|---|
| Sentetik geliş fazları | Pencere sınırına göre aynı talep farklı sıra üretebilir. | Fazı sınırın iki yanına kaydırmak, yoğunluğu ayrı değiştirmek. |
| Tek faktörlü tasarım | Parametre etkileşimlerini açıklamaz. | Ana deneyden ayrı küçük etkileşim taraması. |
| Ortalama ve küçük n | Uçlar ve tek görev davranışı gizlenebilir. | Görev CSV'si, iz ve ilerleme ile birlikte okumak. Modelde anlamlılık ve güven aralığı çıkarmamak. |
| Tek CPU, sıfır bağlam maliyeti | Seçim sayısı gerçek maliyet ya da Linux işlem hacmi değildir. | Çekirdekte olay, CPU süresi ve kapsam muhasebesini ayrı tutmak. |
| Küçük A/A örneklemi | Doğal oynaklığı gösterir, kararlı varyans ya da güç tahmini sağlamaz. | A/B öncesinde güvenli ortamda yükleme, kapsam ve dönüş kapılarıyla gerçek ölçüm sözleşmesini doğrulamak. |

İP2 başlangıcında kurallar, gözlenen sınırlar ve 30 koşuluk yeni pilot arşivlendi. İP2'nin geri kalanında yük fazı, yoğunluk ve kural–olay eşlemesi çalışılmalıdır. İP2'nin tamamlandığı, çekirdeğe özel politika yüklendiği veya başvurudaki gerçek performans hedeflerinin karşılandığı iddia edilmez.

## Ayrı Linux A/A düzenek kontrolü

6 Aralık 2026 UTC'de aynı SCHED_OTHER profili A ve B olarak etiketlendi. Tohum 2209, 3 AB ve 3 BA çift sırası, 500 ms pencere, 20 ms geliş, 2 arka plan işçisi kullanıldı. Ölçüm tek izinli CPU'ya sabitlendi; bu fiziksel yalıtım değildir. Her pencerede sunulan 25 iş tamamlandı. 300 iş kaydı bulunur, fakat analiz birimi **altı çifttir**.

| Ölçüt | B − A medyanı | Gözlenen en küçük / en büyük |
|---|---:|---:|
| Tamamlanan iş yanıtı P95 | −0,465 ms | −3,043 / +3,302 ms |
| Başlayan iş uyanması P95 | −1,037 ms | −5,177 / +3,291 ms |
| Arka plan iş birimi | +49,5 birim | −212 / +443 birim |
| İşçiler içinde en uzun ilerlemesiz aralık | −0,976 ms | −8,414 / +0,037 ms |

Yanıt, planlanan gelişten tamamlanmaya; uyanma gecikmesi, planlanan gelişten başlatmaya kadar geçen gerçek süredir. Kaçan isteklerde zaman yoktur. Başlamış ama bitmemiş işin uyanması olabilir, yanıtı yoktur. Bu nedenle P95, sunulan/tamamlanan/kaçan/bitmemiş sayılarıyla okunur. Bu arşivde iki kayıp türü sıfırdır.

Altı eşleştirmeden B eksi A hesaplandı. Uçlar güven aralığı değildir. Aynı politika altında farklı işaretler, bu düzeneğin koşudan koşuya oynaklığını gösterir. Bu kontrol özel politikanın faydasını, eşdeğerliği ya da izole bir ortamda yükleme/kaldırma sonucunu göstermez.

![Altı A/A çiftinde ön plan yanıt P95 farkı](grafikler/aa_yanit.png)

Eşlemeler tohumla karıştırılır. Çözümleyici CPU/affinity, ortam ve çekirdek bilgisi, uygulama kaynak karması ve yük profili uyuşmadığında çifti reddeder. Ham satırlardan geliş, durum, zaman ve işçi sınırlarını kontrol edip özeti yeniden hesaplar. Politika yükleme veya geri dönüş iddiası taşıyan veri bu A/A çözümleyicisine girmez.

## Doğrulama ve yeniden üretim

1. Burak Şanlı. [2209/A Araştırma Önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), 2026, §1.2, §2 ve §3.1.
2. [C referans modeli](../../src/scheduler_sim.c), [Hafta 3 yöntem ve arşivi](../hafta3/README.md).
3. [Yeni model koşu özeti](../../experiments/hafta5/2026-12-06-model/summary.csv), [manifest ve karmalar](../../experiments/hafta5/2026-12-06-model/manifest.json), [49 test kaydı](../../experiments/hafta5/2026-12-06-model/tests.txt), [girdi ve iz arşivi](../../experiments/hafta5/2026-12-06-model/ham-izler.zip).
4. [A/A ham veri](../../experiments/hafta5/2026-12-06-cloud/raw.json), [eşleşme özeti](../../experiments/hafta5/2026-12-06-cloud/summary.json), [ölçüm düzeneği](../../experiments/hafta5/2026-12-06-cloud/README.md).

Aşağıdaki komutlar depo kökünde çalıştırılır. Doğrulayıcı arşivi denetler; yeni model koşusu arşivin üstüne yazmaz. A/A özet doğrulaması Linux ölçümünü tekrarlamaz.

```bash
make test
make week5-model
make week5
python3 scripts/verify_week5_model.py experiments/hafta5/2026-12-06-model
python3 scripts/run_week5_model.py --output /tmp/kernel-week5-yeni-model
python3 scripts/run_week5.py --verify experiments/hafta5/2026-12-06-cloud/raw.json
(cd experiments/hafta5/2026-12-06-model && sha256sum -c sha256sums.txt)
(cd experiments/hafta5/2026-12-06-cloud && sha256sum -c sha256sums.txt)
```

İP3'e geçişte önce ayrı konuğun çekirdek/BTF desteği, yükleme ve varsayılana geri dönüş doğrulanır. Gerçek A/B ancak aynı konuk, yük, CPU ve ölçüm penceresiyle, kayıtlı cgroup kotaları ve yeterli tekrar sayısıyla yürütülebilir. Model ile bu A/A kontrolü o karşılaştırmanın sonucu değildir.

[← Hafta 4](../hafta4/README.md) · [Haftalık dizin](../README.md) · [Hafta 6 →](../hafta6/README.md)
