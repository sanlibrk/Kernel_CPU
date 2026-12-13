# Hafta 6 — Model sözleşmesinin sınır denetimi

[Proje ana sayfası](../../README.md) · [Haftalık dizin](../README.md) · [Hafta 5](../hafta5/README.md) · [Hafta 7](../hafta7/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_06_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · Harran Üniversitesi, Bilgisayar Mühendisliği Bitirme Projesi**
**Burak Şanlı · Danışman: Prof. Dr. Dursun Akaslan**

Hafta 5, üç yük ailesindeki seçimleri bağımsız bir kuyruk yürütümüyle karşılaştırdı. Bu hafta farklı bir yöntemle, iki görevden oluşan açıkça tanımlanmış bir girdi uzayındaki **bütün** olgular tarandı. Amaç, modelin iş muhasebesi ve karar ilişkilerini sınamak; bütçe, yaşlandırma, görev gelişi ve pencere yenilemesi hakkında yanlış genellemeleri kısa, yeniden oynatılabilir izlerle çürütmekti.

**Sonuç:** 2.592 temel olgu ve bunlardan türetilen kontroller toplam 9.216 C çağrısı üretti. Sınanan muhasebe ve eşitlik ilişkileri geçti. Dört güçlü önerme için karşı örnek bulundu. Bu, gerçek çekirdek performansı veya seçilen uzayın dışında evrensel doğruluk kanıtı değildir.

**Okuma sırası:** [Deney uzayı](#sonlu-girdi-uzayı-ve-protokol) · [Denetimler](#denetlenen-değişmezler-ve-dönüşümler) · [Sonuçlar](#sonuçlar-ve-payda) · [Tanıklar](#dört-karşı-örnek) · [Yeniden üretim](#doğrulama-ve-yeniden-üretim)

## Rapor, sunum ve deney dosyaları

[Teknik rapor PDF](Burak_Sanli_Hafta6_Teknik_Rapor.pdf) · [Rapor metni](teknik_rapor.md) · [Sunum PDF (14 slayt)](Burak_Sanli_Hafta6_CPU_Zamanlama.pdf) · [Konuşma metni](sunum_metni.md)

[Ham arşiv](../../experiments/hafta6/2026-12-06-model/README.md) · [C model kaynağı](../../src/scheduler_sim.c) · [Deney koşucusu](../../scripts/run_week6_model.py) · [Doğrulayıcı testleri](../../tests/test_week6_model.py)

## Sonlu girdi uzayı ve protokol

Her görev için geliş a ∈ {0, 1, 2}, işlem ihtiyacı b ∈ {1, 2, 3}, sınıf c ∈ {arka plan, etkileşimli}; dolayısıyla 3 × 3 × 2 = 18 olası kayıt vardır. Görev kimlikleri 1 ve 2'dir. Aynı kayıt içeriği iki farklı kimliğe atanabilir. Her sıralı çift bir olgudur; 18² = 324 çift × dört profil × iki politika = 2.592. Aynı anda geliş ve eş sınıf dahil edilmiştir. Tek görev evreni 18 × dört × iki = 144 ayrı çağrıdır.

| Profil | Quantum q | Pencere W | Bütçe B | Yaşlandırma A |
|---|---:|---:|---:|---:|
| P1 | 1 | 2 | 1 | 1 |
| P2 | 2 | 3 | 1 | 2 |
| P3 | 3 | 3 | 2 | 2 |
| P4 | 4 | 4 | 2 | 3 |

Her C çağrısı yeni görev CSV'si ve ayrı iz çıktısıyla yürütüldü. Zaman birimi model ms'dir. Linux 6.18.64 x86_64, GCC 14.2.0 ve Python 3.12.16, yalnız bu çalıştırmanın ev sahibidir. Sonuçlar host gecikmesi, çekirdek politikası veya gerçek zaman ölçümü değildir. Kaynak ve koşucu karmaları manifestte tutulur. Dört profil, bütün parametre uzayının çapraz çarpımı değildir; bu yüzden sonuçlar yalnız belirtilen aileye genellenebilir.

## Denetlenen değişmezler ve dönüşümler

**Kalan iş zarfı.** Adım t başında D(t), o zamana kadar gelen toplam CPU talebinden bitmiş model slotlarının çıkarılmasıdır. D(t)>0 ise slot dolu, D(t)=0 ise boş olmalıdır. Seçilen görev zamanında gelmiş ve kredisinde iş kalmış olmalıdır. Bir dolu slot hem bu krediyi hem toplamı bir azaltır. Her görev i için ilk dolu slot sᵢ, son slot +1 ise fᵢ; yanıt sᵢ−aᵢ, bitişe kadar süre fᵢ−aᵢ, toplam bekleme fᵢ−aᵢ−bᵢ. Son slot boş olamaz. Denetleyici bu değerleri izden tekrar hesaplar.

**Bütçe muhasebesi.** t mod W=0 olduğunda adımın başında B hücresi yenilenir. Etkileşimli slot sonunda sayaç en çok bir azalır ve sıfırın altına inmez. Arka plan veya boş slot sayacı tüketmez. Muhasebe kuralı, sıfır bütçede etkileşimli bir görevin hiçbir koşulda çalışamayacağı anlamına gelmez.

**Girdi sırası.** Aynı iki kayıt ters sıraya konduğunda, görev çıktıları kimliğe göre sıralanarak ve iz satırları alan alan karşılaştırılır. Eşitlik, tasarımın CSV konumunu öncelik olarak kullanmadığını bu uzayda doğrular. Aynı anda gelişte kimlik sırası bir bağ çözümü olmaya devam eder.

**Tam pencere ötelemesi.** Her geliş W adım ileri alınırsa başa W boş slot gelir. Eski çalışma dizisi t+W anında aynen başlar; pencere numarası bir artar, yanıt/bekleme değişmez. Rastgele bir kaydırma, global pencere fazını değiştirebileceği için kapsama alınmadı. İlişkisel yaklaşım için bkz. [Segura ve ark. (2016)](https://doi.org/10.1109/TSE.2016.2532875).

**RR ve tek görev.** RR karşılaştırmasında quantum sabit, pencere/bütçe/yaşlandırma grubu farklıdır. Seçilen iş, karar nedeni, seçim bayrağı, kalan miktar ve hazır bekleme ile görev özeti eşit olmalıdır. Gözlem sayaçları ise değişebilir. Tek görev için t<a boş, a≤t<a+b görev çalışır; başlangıç a, bitiş a+b, ilk yanıt ve bekleme 0'dır.

## Sonuçlar ve payda

| Sınama | Yürütüm | Sonuç |
|---|---:|---|
| İkili temel olgular: 324 × 4 × 2 | 2.592 | İş zarfı ve metrikler geçti |
| Ters sıra ve W ile öteleme | 5.184 | İzler beklenen ilişkiye uydu |
| RR parametre bağımsızlığı | 1.296 | Quantum sabitken seçim izi eşit |
| Tek görev analitik yasası | 144 | Kesintisiz çalışma ve sıfır bekleme |
| Toplam | 9.216 | Ayrı C programı çağrısı |

| Yanlış önerme | Karşı örnek olgu sayısı |
|---|---:|
| Bütçe pencere başına mutlak kota | 388 |
| Yaşlandırma ilk yanıtın sert üst sınırı | 30 |
| Her yeni geliş çalışan işi keser | 300 |
| Her pencere yenilemesi yeni seçim yapar | 440 |

![Şekil 1. Dört güçlü önermenin sonlu alandaki karşı örnek olguları](grafikler/karsi_ornekler.png)

**Şekil 1.** Payda her önerme için aynı 1.296 etkileşimli politika temel olgusudur. Bir olgu birden fazla önermeyi çürütebilir; sütunlar toplanıp “toplam başarısızlık” sayılmaz. Sayılar rassal örneklem oranı, iş yükü görülme olasılığı, hız veya istatistiksel güven aralığı değildir. Bir önerme için seçilen küçük örnekte minimum sıralama toplam talep, en geç geliş, görev tanımları ve profil sırasıdır. Sınır yalnız bu sonlu evrene göredir.

## Dört karşı örnek

| Yanlış genel önerme | Küçük gerçek tanık |
|---|---|
| Bütçe, pencere başına mutlak kotadır | P1; iki etkileşimli görev 0'da, her biri 1 model ms; t=1'de bütçe 0 ama görev 2 çalışır |
| Yaşlandırma A, ilk yanıtın mutlak sınırıdır | P3; iki arka plan görevi 0'da; görev 1 talep 3, görev 2 talep 1; görev 2 ancak t=3'te başlar, A=2 |
| Her geliş çalışan işi keser | P2; görev 1: (a=0,b=2), görev 2: (a=1,b=1), ikisi arka plan; t=1 continue |
| Her pencere başı yeni seçim yapar | P2; ikisi t=1'de gelir; görev 2 t=2'de seçilir; t=3 reset=1, dispatched=0 |

**Ayrıntı.** İlk tanıkta ikinci etkileşimli görev t=1'de yaşlandırma eşiğine gelir; bütçe sıfır olsa da seçim nedeni aging'dir. Bu yürütümde hazır arka plan da yoktur. İkinci tanıkta görev 1'in dilimi t=0,1,2'yi kaplar. Görev 2'nin hazır beklemesi t=2'de eşiğe eşit olsa da yeniden seçim ancak t=3'tedir. Böylece A eşik olduğu halde maksimum ilk yanıt olmadığı doğrudan gösterilir.

Üçüncü tanıkta yeni gelen iş sıraya kaydedilir; yürüyen işin daha bir model adımı vardır. Dördüncü tanıkta pencere hesabı yenilenir, ancak görev 2'nin mevcut dilimi sürer. Bu iki tanık ancak “her zaman” önermesini çürütür. Geliş veya yenilemenin başka bir dilim sınırı ya da rakip arka plan varlığında yeniden seçime denk gelebileceğini reddetmez.

![Şekil 2. Dört tam tanığın görev slotları; yıldız tanığın belirginleştiği adım](grafikler/tanik_izleri.png)

## Doğrulama ve yeniden üretim

Arşivdeki tam test takımında 56 test başarılıdır. İlave yedi Hafta 6 testi doğrudan C çıktısı kullanır; iş zarfının geçerli vakasını, hatalı boş CPU, yanlış bütçe, uydurulmuş gecikme ve yanlış pencere numarası mutasyonlarının reddini, yaşlandırma tanığını ve RR imzasının gözlem alanlarını dışarıda bırakışını sınar. Bunlar ayrı model karar dizilerinin yeniden tasarlanması değil, denetleyicinin yanlış veriyi kabul etmeyeceğini göstermek için kontrollü bozulmalardır.

- [Olgu tablosu](../../experiments/hafta6/2026-12-06-model/cases.csv): 2.592 temel olgunun girdileri, yanıtları, uzunluğu ve gözlenen karşı örnek türleri.
- [Tanıklar](../../experiments/hafta6/2026-12-06-model/witnesses.json): dört küçük tanığın girdisi, görev ölçüleri ve eksiksiz model izi.
- [Manifest](../../experiments/hafta6/2026-12-06-model/manifest.json), [test günlüğü](../../experiments/hafta6/2026-12-06-model/tests.txt) ve [karmalar](../../experiments/hafta6/2026-12-06-model/sha256sums.txt): ortam, kaynak ve doğrulama.

```bash
make all
make test
python3 scripts/run_week6_model.py --output results/hafta6/replay \
  --verify experiments/hafta6/2026-12-06-model
(cd experiments/hafta6/2026-12-06-model && sha256sum -c sha256sums.txt)
```

Bir yeniden çalıştırmada olgu tablosu ve tanıklar bayt düzeyinde eşleşti; zaman bilgisi içeren yeni manifestin birebir eşit olması beklenmez. Bütün 9.216 çağrının ayrı izlerini saklamak yerine temel olgu özeti ve dört tam tanık arşivlendi. Bütün çağrılar koşucu ile yeniden oluşturulabilir; bu, arşivde her tam izin mevcut olduğu iddiası değildir.

`results/hafta6/replay` yeni olmalıdır; ikinci çalıştırmada başka bir hedef seçin. Rapor ve sunum dosyalarını ayrıca üretmek için sunum bağımlılıklarının kurulu olduğu ortamda `python3 scripts/build_week6_materials.py` kullanılabilir.

## Geçerlilik sınırları ve İP2 kararı

**Kapsam.** İki kısa ve sonlu görev, tek işlemci, tam sayı adımlar, dört profil ve iki sınıf. CPU göçü, I/O uyanması, kesme, frekans, gerçek çalıştırıcı etkileşimi ve süresiz geliş modellenmez. Kısa ufukta hiçbir koşulda açlık olmadığı veya özel politikanın gecikmeyi azalttığı iddia edilmez. Yaşlandırma kontratı karar sınırını tarif eder; tüm sistem için kesin servis garantisi vermez.

**Yöntem sınırı.** Eşitlik ilişkileri, aynı yanlış davranış iki tarafta da ortaya çıkarsa onu yakalamayabilir. Bu nedenle doğrudan iş korunumuyla ve elle açıklanabilir küçük tanıklarla birlikte kullanıldı. Önceki bağımsız karar doğrulaması ve bu çalışma aynı şeyi kanıtlamaz, birbirini tamamlar.

**İP 2 kararı.** Çekirdeğe geçişte referans, “katı kota” veya “anında kesme” gibi yanlış genellemeler değil, gözlenen karar geçişi ve muhasebe kurallarıdır. Daha geniş model yüklerinde gecikme ve arka plan bedellerinin değişimi ayrı çalışmada incelenmelidir. Gerçek politika uygulaması ve karşılaştırmalı ölçüm sonraki iş paketine aittir.

**Kaynaklar.** [2209/A araştırma önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), §2 ve §3.1, İP 2; [C model kaynağı](../../src/scheduler_sim.c); [Hafta 3 iz sözleşmesi](../hafta3/README.md); [Hafta 5](../hafta5/README.md); [Hafta 6 arşivi](../../experiments/hafta6/2026-12-06-model/README.md).

[← Hafta 5](../hafta5/README.md) · [Haftalık dizin](../README.md) · [Hafta 7 →](../hafta7/README.md)
