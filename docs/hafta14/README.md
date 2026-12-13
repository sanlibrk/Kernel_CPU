# 14. Hafta · Tekrarlanabilirlik ve kanıt kabulü

[Teknik rapor PDF](Burak_Sanli_Hafta14_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_14_Guncel_Sunum.pdf) · [Sunum metni](sunum_metni.md) · [Çalıştırma rehberi](../hafta11-15-calistirma.md)

**Soru:** Zamanlayıcının belirli bir QEMU deneyinde işlevsel çalıştığını gösteren kayıt, hangi iddialara yeter? Bu hafta iki ayrı iş tamamlandı: tarihsel kayıtları kapsamı değişmeden kabul eden bir denetim kapısı ve gerçek Linux konuğunda yeni bir 25 senaryolu işlevsel matris. Zamanlayıcının karar kodu değiştirilmedi.

## Yöntem

`scripts/verify_week14_evidence.py` hiçbir zaman BPF yüklemez, konuk başlatmaz ve ağ kullanmaz. 9. ve 10. haftaların özgün denetleyicilerini çağırır: konuğa ait seri izler, bağımlı dosya SHA-256 özetleri, deneyi üreten kaynak dosyalarının çalışma ağacındaki özeti, sayısal iş çıktısı ve ilgili olay dizisi kendi haftalarının kurallarına göre kontrol edilir. Ek olarak bu hafta her arşivin özet listesini depoda sabitlenmiş SHA-256 özetiyle karşılaştırır; sonradan yeniden yazılmış bir özet listesi kendiliğinden yeni güven kaynağı sayılmaz. Dosya veya özet bozuksa kısmi rapor yalnız daha önce geçmiş kayıtları gösterir, genel karar yine reddir.

Deney öznesi `kernel_cpu_p0`, kayıtlı ortam Ubuntu 7.0.0-14-generic çekirdekli, tek vCPU’lu QEMU/Q35 (TCG) konuğudur. JSON’daki kaynak etiketi saha üretim sürümü anlamına gelmez: denetlenen kaynak dosyalarının özetlerinin arşivdekilerle eşleştiğini ve arşivin belirtildiği depo referansında mevcut olduğunu söyler. Özetler bütünlük kanıtıdır; dijital imza, üretici doğrulaması, tedarik zinciri tasdiki veya bağımsız yeniden yürütme değildir.

| İstek | Çıkış | 14. hafta kararı |
| --- | ---: | --- |
| Arşiv / işlevsel | 0 | Yalnız iki arşivin dar kapsamlı işlevsel kanıtı doğrulandı. |
| Arşiv / kabul veya performans | 78 | Arşiv bütünlüğü onay kapsamını yükseltmez. |
| Host/model veya yeni canlı kayıt etiketi / işlevsel | 78 | Model konuk kanıtı değildir; bu komut yeni canlı koşu tasdik etmez. |
| Eksik, değişmiş veya tutarsız arşiv | 65 | Kayıt reddedilir, sessizce bir başka seviyeye geçilmez. |

## Gerçek sonuçlar ve sınır

- Hafta 9: 2 soğuk önyükleme, 6 bağlanma/ayrılma döngüsü, 18 özel sınıf işi, 6 aynı PID ile varsayılan sınıfta devam. Bu sayı gözlenen olayların tekrarlarını kapsar.
- Hafta 10: 2 soğuk önyükleme, 4 normal ve 4 zorunlu kapanma, 8 aynı PID ile varsayılan sınıfta devam, 24 kısa özel sınıf işi. Zorunlu kapanmadan sonraki 4 yeniden bağlanma, kontrollü deney dizisine aittir.
- Ayrı protokollerin gözlemleri tek bir “25 ayrı kabul senaryosu” toplamına çevrilmedi. Gecikme, throughput, kesinti süresi, SMP, watchdog ve üretim güvenliği kanıtlanmadı.
- Bu arşiv denetleyicisi yeni konuk başlatmaz; canlı matris ayrı çalıştırıldı. Pozitif ve ret komutları gerçekten çalıştırıldı; JSON, çıkış kodları ve 6 regresyon testi [deney dizininde](../../experiments/hafta14/2026-12-13-governance/) saklandı.

## Tekrar ve bir sonraki kapı

```sh
python3 scripts/verify_week14_evidence.py --evidence archived --claim functional
python3 scripts/verify_week14_evidence.py --evidence archived --claim benchmark  # beklenen: 78
python3 -m unittest discover -s tests -p 'test_week14_evidence.py' -v
(cd experiments/hafta14/2026-12-13-governance && sha256sum -c sha256sums.txt)
```

Canlı bir tekrar iddiası için yeni, ayrı bir izole konuk oturumundan ham seri iz, bağımsız koşu kimliği, kaynak sürümü ve kaynak özetleri, çalıştırılan ikili/initramfs özeti, donanım/VM matrisi ve olay zaman sınırları saklanmalıdır. Performans kabulü ek olarak uygun bir varsayılan zamanlayıcı karşılaştırması, önceden belirlenen metrikler, tekrarlı ölçümler, ham dağılımlar ve sapma açıklaması gerektirir. Bu koşullar fiilen sağlanmadan `acceptance_ready` ve `benchmark_ready` yanlış kalır.


## Yeni canlı doğrulama: 25 farklı hücre, iki açılış

Önceki arşivleri doğrulamakla yetinmedim. Ayrı bir QEMU/Q35 konuğunda, bir vCPU ve Linux 7.0.0-14-generic ile beş aşamayı, sınıf eşiğinin iki tarafındaki beş farklı nice değeriyle çaprazladım: **−5, 0, +1, +5 ve +19**. Aynı matris ikinci temiz önyüklemede yeniden koşuldu. Ağ, disk veya host dizini bağlanmadı. C sondası normal bilgisayarda çalıştırıldığında sınıfı değiştirmeden 78 koduyla çıkıyor.

| Aşama | Çekirdek durumu | İstenen sınıf | Fiilî özel üyelik |
|---|---|---|---:|
| Yükleme öncesi, olağan | disabled | SCHED_OTHER (0) | 0 |
| Yükleme öncesi, açık katılım isteği | disabled | SCHED_EXT (7) | 0 |
| Yükleme sırasında, kapsam dışı | enabled | SCHED_OTHER (0) | 0 |
| Yükleme sırasında, katılan | enabled | SCHED_EXT (7) | 1 |
| Temiz ayrılma sonrası, katılım isteği | disabled | SCHED_EXT (7) | 0 |

Her hücrede süreç 1.000.000 deterministik adımı tamamladı. Denetleyici fiilî üyeliğin işten önce ve sonra aynı olduğunu, nice değerini, sınıfı, işin kontrol toplamını ve çekirdek ayrılma kaydını doğruladı. **25/25 senaryo iki açılışta da geçti: 50 gözlem, 25 farklı hücre.** Bu tablo Hafta 13’teki G1–G8 kanıt envanteriyle aynı deney değildir. Örneğin canlı pencere muhasebesi, DSQ sırası, watchdog ve SMP bu matriste doğrulanmadı. Ayrılma sonrasındaki hücreler yeni süreçlerle çalışır; aynı PID’nin devamına ilişkin kanıt Hafta 10–11’in ayrı protokollerindedir.

[Canlı matris protokolü](../../experiments/hafta14/2026-12-13-guest-matrix/protocol.json) · [Ham seri kayıtları ve özet](../../experiments/hafta14/2026-12-13-guest-matrix/README.md) · [C sonda](../../src/hafta14/guest_matrix_probe.c)

```sh
make week14-live LAB=/hazir/qemu-lab OUT=/yeni/sonuc-yolu
python3 scripts/hafta14/verify_guest_matrix.py experiments/hafta14/2026-12-13-guest-matrix
```

Bu sonuç, önerideki 25 test/kontrol hücresi sayısını bu tanımlı tek vCPU matrisi içinde karşılar. İP3’teki her olası çekirdek davranışının kapsandığı anlamına gelmez. Kabul aracındaki arşiv etiketi de bu yeni deneyle geriye dönük olarak değiştirilmedi; iki kanıt ayrı tutulur.
