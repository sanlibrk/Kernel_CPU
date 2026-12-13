# Hafta 05: Sunum metni

**Model genişletme ve Linux A/A kontrolü**

Üç yeni iş yükünde karar doğrulaması, aynı Linux politikasıyla altı eşlenmiş ölçüm

[Sunum](Kernel_CPU_Hafta_05_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_05_Akademik_Rapor.pdf)

## Slayt 02: Model etkisi ve ölçüm oynaklığı ayrı ele alındı

İP2 başlangıcında aynı hafta iki farklı araştırma sorusu sınandı.

- **C referans modeli:** Aynı iş yükü ve zaman dilimine sahip Round Robin (RR), politika için denetim noktasıdır.
- **Linux A/A pilotu:** A ve B aynı SCHED_OTHER politikasının etiketleridir. Amaç politika farkı değil, düzeneğin değişkenliğini görmekti.

30 model koşusu ile 6 Linux A/A çifti aynı örnekleme veya kanıt düzeyine ait değildir.

[Slaytın kaynağı](../../docs/hafta5/README.md)

## Slayt 03: Üç yeni sentetik yük ailesi

Geliş biçimi değiştirilerek farklı karar ve sıra koşulları oluşturuldu.

- **Eşzamanlı ve seyrek:** İlk ailede 8 kısa ve 4 uzun iş birlikte gelir. İkincide 8 kısa ve 3 uzun iş aralıklı gelir; 25 model ms CPU boşluğu vardır.
- **Kümeli:** 12 kısa iş 0–1, 17–18 ve 39–40 ms çevresinde üç dalgaya ayrılır. Üç uzun işle pencere sınırı çevresinde yarışır.

Yükler sentetiktir; gerçek uygulama profillerini doğrudan temsil etmez.

[Slaytın kaynağı](../../experiments/hafta5/2026-12-06-model/README.md)

## Slayt 04: Ayarlar aynı dilimli RR ile eşleştirildi

Her aile için yedi politika ayarı ve üç RR referansı kullanıldı; pencere 20 model ms'de sabit kaldı.

- **P0 ve kontrollü değişimler:** P0 için q=4, B=8, A=20 model ms. P1–P2 dilimi; P3–P4 bütçeyi; P5–P6 yaş eşiğini ayrı değiştirir.
- **Adil kıyas:** P1 RR2 ile, P2 RR8 ile, diğerleri RR4 ile karşılaştırılır. Böylece dilim farkı politika farkı gibi okunmaz.

Üç aile toplam 21 politika ve 9 referans koşusu üretir.

[Slaytın kaynağı](../../docs/hafta5/teknik_rapor.md)

## Slayt 05: Yeniden seçim her olayda yapılmaz

Bütçe yenilemesi, geliş, kuyruk yönetimi ve seçim ayrı adımlardır.

- **Kuyruk ve tetik:** Gelen iş bilet alır. Bitiş veya dolan dilim yeniden seçim doğurur; hazır arka plan varken bütçenin tükenmesi de tetik olabilir.
- **Seçim sırası:** Önce eşiğe ulaşan en eski hazır iş, sonra bütçeye göre sınıf tercihi, sonra hazır bilet. Tek sınıf varsa bütçe sıfırda da iş ilerleyebilir.

Yaş eşiği, karar noktasında devreye giren bir öncelik kuralıdır.

[Slaytın kaynağı](../../docs/hafta5/model_sozlesmesi.md)

## Slayt 06: İlk hizmet, toplam bekleme ve uç gecikme

Aynı görev izi birden fazla ölçüye dönüştürülür; ölçüler birbirinin yerine geçmez.

- **Görev ölçüleri:** İlk yanıt = ilk çalışma − geliş; toplam bekleme = bitiş − geliş − CPU talebi. İlki yalnız ilk hizmeti, diğeri yeniden beklemeyi de sayar.
- **Uçlar:** 8 ve 12 kısa işte yakın sıra p95 maksimuma eşittir. Modelin en uzun arka plan hazır beklemesi gerçek Linux işçi boşluğunu ölçmez.

Bir ayarın ortalama ilk yanıtı düşürmesi uç gecikmeyi düşürdüğünü göstermez.

[Slaytın kaynağı](../../docs/hafta5/teknik_rapor.md)

## Slayt 07: Kümeli yükte ortalama ve p95 ayrıştı

P0 üç yükte de ortalama ilk yanıtı aynı dilimli RR'ye göre azalttı.

- **Kümeli P0:** Ortalama ilk yanıt 15,833 → 13,750 model ms; toplam bekleme 15,833 → 15,917 model ms.
- **Uç değer:** Aynı kıyasta ilk yanıt p95 23 → 27 model ms. P4 bu girdide daha iyi görünse de eşzamanlı yükte p95'i RR4 ile aynı, 35 model ms.

Tek yük veya tek ölçütle genel bir kazanan seçilmedi.

[Slaytın kaynağı](../../experiments/hafta5/2026-12-06-model/summary.csv)

## Slayt 08: Bütçe tükenmesi ve yaşlanma farklı seçimler doğurdu

Eşzamanlı P0 izinde erken etkileşimli çalışmalar ve sonraki yaşlanma ayrıştırılabiliyor.

- **t=8:** Etkileşimli görev 7'nin işi henüz bitmemişken tercih bütçesi sıfıra iner ve hazır arka plan görevi 1 seçilir.
- **t=20 ve t=32:** Yenilenen bütçeye rağmen t=20'de yaşlı görev 4 seçilir. Görev 12 ilk kez t=32'de çalışır; 20 ms eşiği ilk yanıt üst sınırı değildir.

İz, özet ortalamaların açıklamadığı karar davranışını gösterir.

[Slaytın kaynağı](../../docs/hafta5/teknik_rapor.md)

## Slayt 09: A/A çiftlerinde iki kol da stok Linux

6 Aralık arşivinde aynı SCHED_OTHER profili 3 AB ve 3 BA sırasında çalıştırıldı.

- **Düzenek:** Her koşu 500 ms, geliş aralığı 20 ms, iki işçi. 12 pencerede 300 kısa iş tamamlandı; analiz birimi altı çifttir.
- **Yorum:** Fark B − A olarak hesaplandı. İşler aynı pencereyi paylaştığından 300 bağımsız tekrar olarak sayılamaz.

A ve B etiketleri farklı çekirdek politikalarını göstermez.

[Slaytın kaynağı](../../experiments/hafta5/2026-12-06-cloud/README.md)

## Slayt 10: Aynı politikayla fark iki yöne de gitti

Pencere bazlı eşleştirme, doğal oynaklığın büyüklüğünü ortaya çıkardı.

- **Ön plan:** Yanıt p95 farkı −3,043 ile +3,302 ms; medyan −0,465 ms. Uyanma p95 farkı −5,177 ile +3,291 ms.
- **Arka plan:** İş birimi farkı −212 ile +443 arasında. Aynı politika altında işaret değişmesi tek koşuya dayanan kıyası zayıflatır.

Gözlenen aralıklar güven aralığı değildir ve politika faydasını göstermez.

[Slaytın kaynağı](../../experiments/hafta5/2026-12-06-cloud/summary.json)

## Slayt 11: Görev 12 hemen başlayıp sekiz ms bekledi

Seyrek P3 örneğinde ilk yanıt sıfırdır, ancak toplam bekleme 8 model ms’dir.

- **İlk hizmet:** Görev 12 t=31’de gelir ve [31,32) çalışır. Ardından bütçe biter ve 1 ms CPU talebi kalır.
- **Yeniden hizmet:** Görev t=40’ta döner, t=41’de biter: 41−31−2=8 ms bekleme. P0’da aynı ilk yanıtla t=33’te biter.

Hızlı ilk yanıtın tamamlanma süresi adına neyi gizlediği tek iş düzeyinde görülebilir.

[Slaytın kaynağı](../../docs/hafta5/README.md)

## Slayt 12: Sonlu işlerin bitmesi sert yanıt sınırı vermez

Hazır iş varken boş kalmayan tek CPU, son gelişten sonra kalan talebi her adımda bir azaltır.

- **Sonlu tamamlama:** Kalan talep K ise en fazla K model adımı sonra tüm sonlu iş kümesi tamamlanır.
- **Karşı örnek:** Eşzamanlı P0’da görev 12 ilk CPU’yu t=32’de aldı; 20 ms yaş eşiğini aştı.

Sonlu tamamlanma argümanı, tek bir görevin ilk CPU erişimini sınırlamaz.

[Slaytın kaynağı](../../docs/hafta5/model_sozlesmesi.md)

## Slayt 13: A/A etiketleri ölçüm sırasına göre değiştirilmez

Altı eşlenmiş koşuda B−A farkı hesaplanır; üç AB ve üç BA akışı vardır.

- **Aynı fark yönü:** Bir BA koşusunda bile sonuç B eksi A’dır. İlk çalışanın sonucunu her zaman A saymak farklı bir analize dönüşür.
- **Eşleme bozuksa:** Aynı profil, CPU, ortam ve uygulama kaynak karması doğrulanmadan fark geçerli sayılmaz.

A/A sabit çevre etkisini bütünüyle yok etmez; kıyas düzeneğinin doğal oynaklığını gösterir.

[Slaytın kaynağı](../../experiments/hafta5/2026-12-06-cloud/README.md)

## Slayt 14: Her model kararı bağımsız yeniden oynatıldı

Python hazır liste denetimi yalnız özet değil, C izinin adım adım tutarlılığını sınadı.

- **İz:** Seçilen görev, neden kodu, bütçe ve bekleme her adımda kontrol edilir. CPU talebi ve zaman sınırları görev CSV'siyle uzlaştırılır.
- **Testler:** Yanlış neden ve bekleme alanı reddedilir; eşit yaşta FIFO ve yeni geliş sırası sınanır. Tarihsel birleşik takımda 49 test geçti.

Bir iz denetimi gerçek Linux performans deneyi sayılmaz.

[Slaytın kaynağı](../../scripts/verify_week5_model.py)

## Slayt 15: Model sınırları sonraki deneyin girdisi oldu

Bütçe ve yaşlandırma kararlarının işe göre değiştiği görüldü; çekirdek kazancı iddia edilmedi.

- **Yeniden üretim:** make week5-model yeni model izleri üretir. run_week5.py --verify mevcut A/A ham verisinden özeti denetler; ölçümü tekrarlamaz.
- **Sonraki adım:** Sonlu küçük olguları tarayarak kota, yaş sınırı ve anında kesme iddialarını karşı örneklerle sınamak.

Özel politika ve stok Linux arasındaki A/B, ayrı ve daha sonraki bir deneydir.

[Slaytın kaynağı](../../docs/hafta5/README.md)

## Slayt 16: Kanıt, kapsam ve yeniden üretim

C modeli ve ayrı stok A/A

- **Doğrulanan:** Yeni iş yüklerinde model kararları ve aynı politikanın ölçüm oynaklığı farklı deneylerde gözlendi.
- **Sınır:** A/A, özel politikanın etkisini göstermez.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta5/README.md)
