# Proje belgeleri

[Proje ana sayfası](../README.md) · [Kod ve deney rehberi](kod_rehberi.md) · [Danışman için çalıştırma](hafta11-15-calistirma.md) · [Deney arşivi](../experiments/README.md)

**Gecikme Odaklı CPU Zamanlama**

Burak Şanlı · Harran Üniversitesi Bilgisayar Mühendisliği

Danışman: Prof. Dr. Dursun Akaslan

Bu dizin araştırma sorusunun tanımlanmasından uygulama, test ve deney
değerlendirmesine kadar gelişimi hafta sırasıyla sunar. Her haftanın raporu,
o aşamada tamamlanan çalışmaları ve kalan teknik hedefleri açıklar. PDF'ler
sunum kaydı; kaynak kod ve ham veriler uygulamanın ve sonuçların kanıtıdır.

## 1. Haftalık çalışma dizini

| Hafta | Amaç ve o aşamadaki çıktı | Rapor | Sunum |
|---|---|---|---|
| [Hafta 1](hafta1/README.md) | CPU zamanlama problemini, önerilen politika yönünü, kapsamı ve değerlendirme yaklaşımını tanımlamak. Bu aşamada kod veya deney sonucu yoktur. | [Teknik rapor PDF](hafta1/Burak_Sanli_Hafta1_Teknik_Rapor.pdf) · [Konu seçimi ve problem tanımı](hafta1/README.md) | [Sunum PDF](hafta1/Kernel_CPU_Hafta_01_Guncel_Sunum.pdf) |
| [Hafta 2](hafta2/README.md) | C referans modeli, gerçek Linux başlangıç ölçümü, 13 tarihsel test ve ilk karşılaştırmalı model sonuçları. | [Teknik rapor PDF](hafta2/Burak_Sanli_Hafta2_Teknik_Rapor.pdf) · [Prototip ve deneyler](hafta2/README.md) | [Sunum PDF](hafta2/Kernel_CPU_Hafta_02_Guncel_Sunum.pdf) · [Sunum metni](hafta2/sunum_metni.md) |
| [Hafta 3](hafta3/README.md) | 1 ms karar izi, 31 testlik doğrulama takımı, 30 koşuluk parametre pilotu ve çekirdek ortamı ön kontrolü. | [Teknik rapor PDF](hafta3/Burak_Sanli_Hafta3_Teknik_Rapor.pdf) · [İzleme ve parametre pilotu](hafta3/README.md) | [Sunum PDF](hafta3/Kernel_CPU_Hafta_03_Guncel_Sunum.pdf) · [Sunum metni](hafta3/sunum_metni.md) |
| [Hafta 4](hafta4/README.md) | İP1: izole Linux konuğu, örnek politika 3/3 ve varsayılan zamanlamaya dönüş; stok Linux pilotu ayrı. | [Akademik rapor PDF](hafta4/Burak_Sanli_Hafta4_Rapor.pdf) | [Sunum PDF](hafta4/Kernel_CPU_Hafta_04_Guncel_Sunum.pdf) · [Sunum metni](hafta4/sunum_metni.md) |
| [Hafta 5](hafta5/README.md) | İP2 başlangıcı: üç yeni model yükü, 21+9 koşu, analitik sınırlar ve 49 test; A/A düzenek kontrolü ayrı. | [Akademik rapor PDF](hafta5/Burak_Sanli_Hafta5_Teknik_Rapor.pdf) | [Sunum PDF](hafta5/Kernel_CPU_Hafta_05_Guncel_Sunum.pdf) · [Sunum metni](hafta5/sunum_metni.md) |
| [Hafta 6](hafta6/README.md) | İP2: sınırlı kapsamda kapsamlı tarama, karar izi değişmezleri ve dört yanlış varsayıma karşı örnek. | [Akademik rapor PDF](hafta6/Burak_Sanli_Hafta6_Teknik_Rapor.pdf) | [Sunum PDF](hafta6/Kernel_CPU_Hafta_06_Guncel_Sunum.pdf) · [Sunum metni](hafta6/sunum_metni.md) |
| [Hafta 7](hafta7/README.md) | İP2: üç yük ailesinde ayrı kalibrasyon ve sınama, 84 koşu; hiçbir aday üç eşiği birden karşılamadı. | [Akademik rapor PDF](hafta7/Burak_Sanli_Hafta7_Teknik_Rapor.pdf) | [Sunum PDF](hafta7/Kernel_CPU_Hafta_07_Guncel_Sunum.pdf) · [Sunum metni](hafta7/sunum_metni.md) |
| [Hafta 8](hafta8/README.md) | 150 stres koşusu ve 30 değişmezlik kontrolü; P0 yalnız çekirdek başlangıç referansı olarak devredildi. | [Akademik rapor PDF](hafta8/Burak_Sanli_Hafta8_Teknik_Rapor.pdf) | [Sunum PDF](hafta8/Kernel_CPU_Hafta_08_Guncel_Sunum.pdf) · [Sunum metni](hafta8/sunum_metni.md) |
| [Hafta 9](hafta9/README.md) | İP3 başlangıcı: ayrı QEMU konuğunda iki soğuk açılışta altı yükleme ve normal geri dönüş, 18 test işi tamamlandı. | [Akademik rapor PDF](hafta9/Burak_Sanli_Hafta9_Teknik_Rapor.pdf) | [Sunum PDF](hafta9/Kernel_CPU_Hafta_09_Guncel_Sunum.pdf) · [Sunum metni](hafta9/sunum_metni.md) |
| [Hafta 10](hafta10/README.md) | İP3: KILL kontrolü, aynı PID ile varsayılana dönüş ve tekrar bağlanma. | [Akademik rapor PDF](hafta10/Burak_Sanli_Hafta10_Teknik_Rapor.pdf) | [Sunum PDF](hafta10/Kernel_CPU_Hafta_10_Guncel_Sunum.pdf) · [Sunum metni](hafta10/sunum_metni.md) |
| [Hafta 11](hafta11/README.md) | İki soğuk açılışta iki kontrol ve iki duraklatma; yükleyici askıdayken iş ilerlemesi ve aynı PID ile devam. | [Teknik rapor PDF](hafta11/Burak_Sanli_Hafta11_Teknik_Rapor.pdf) | [Sunum PDF](hafta11/Kernel_CPU_Hafta_11_Guncel_Sunum.pdf) · [Sunum metni](hafta11/sunum_metni.md) |
| [Hafta 12](hafta12/README.md) | 1.632 taşınabilir C karşılaştırması ve 8 kasıtlı bozulma; canlı çekirdek testi değil. | [Teknik rapor PDF](hafta12/Burak_Sanli_Hafta12_Teknik_Rapor.pdf) | [Sunum PDF](hafta12/Kernel_CPU_Hafta_12_Guncel_Sunum.pdf) · [Sunum metni](hafta12/sunum_metni.md) |
| [Hafta 13](hafta13/README.md) | 9 tanık: 5 uyum, 4 ayrışma. G1–G8 kanıt envanteri ve açık canlı kontroller. | [Teknik rapor PDF](hafta13/Burak_Sanli_Hafta13_Teknik_Rapor.pdf) | [Sunum PDF](hafta13/Kernel_CPU_Hafta_13_Guncel_Sunum.pdf) · [Sunum metni](hafta13/sunum_metni.md) |
| [Hafta 14](hafta14/README.md) | Tek vCPU’lu Linux konuğunda 25 farklı hücre iki açılışta geçti; arşiv denetimi ayrı. | [Teknik rapor PDF](hafta14/Burak_Sanli_Hafta14_Teknik_Rapor.pdf) | [Sunum PDF](hafta14/Kernel_CPU_Hafta_14_Guncel_Sunum.pdf) · [Sunum metni](hafta14/sunum_metni.md) |
| [Hafta 15](hafta15/README.md) | 32 stok A/A çifti ayrı; aynı konukta 8 A/B çiftinde P0 uyanma P95’i daha yüksek. Ana deney açık. | [Teknik rapor PDF](hafta15/Burak_Sanli_Hafta15_Teknik_Rapor.pdf) | [Sunum PDF](hafta15/Kernel_CPU_Hafta_15_Guncel_Sunum.pdf) · [Sunum metni](hafta15/sunum_metni.md) |

Birinci haftanın özgün PDF'si konu seçimini belgeler. Sonraki haftalarda alınan
sayısal sonuçlar ilk haftaya ait bulgular olarak sunulmaz. İkinci haftanın
13 testi ve üçüncü haftanın 31 testi tarihsel kayıtlardır; güncel `make test`
komutu 124 test yöntemi çalıştırır.

## 2. Teknik içeriğe erişim

| İncelenecek başlık | Belge |
|---|---|
| Programların görevleri, veri akışı ve güncel komutlar | [Kod ve deney rehberi](kod_rehberi.md) |
| İlk C uygulamasının mimarisi ve politika kuralları | [İkinci hafta uygulama belgesi](hafta2/uygulama.md) |
| Windows, Ubuntu/WSL, derleme ve canlı gösterim | [Çalıştırma rehberi](hafta2/calistirma_ve_canli_gosterim.md) |
| İlk model ve gerçek Linux ölçümlerinin yöntemi | [İkinci hafta deney sonuçları](hafta2/deney_sonuclari.md) |
| İlk aşamanın değerlendirmesi ve açık işler | [İkinci hafta değerlendirmesi](hafta2/degerlendirme_ve_sonraki_adimlar.md) |
| İz alanları, P0–P6 ayarları ve son pilot sonuçları | [Üçüncü hafta raporu](hafta3/README.md) |
| Ham veriler, ortam kaydı ve veri bütünlüğü | [Deney arşivi dizini](../experiments/README.md) |

## 3. Araştırma önerisi

[TÜBİTAK 2209-A araştırma önerisi](basvuru/2209a/README.md), bireysel CPU
zamanlama çalışmasının bilimsel çerçevesini, yöntemini ve planlanan geliştirme
aşamalarını içerir. Önerideki gelecek çalışma hedefleri ile haftalık raporlardaki
tamamlanmış deneyler farklı kayıtlardır.

- [Düzenlenebilir Word belgesi](https://raw.githubusercontent.com/sanlibrk/Kernel_CPU/main/docs/basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.docx)
- [PDF belgesi](basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf)

## 4. Sonuçları okuma çerçevesi

Modelin ilk yanıtı, görevin ilk kez çalışmaya başlamasıyla ilgilidir. Gerçek
Linux ölçümündeki uyanma gecikmesi ise planlanan uyanma anıyla gözlenen uyanma
arasındaki farktır. Bu ölçütler aynı veri grubu veya aynı performans göstergesi
olarak birleştirilmez.

Dokuzuncu haftada ilk özel politika prototipi izole Linux konuğunda
yüklendi; kapsam, iş ilerlemesi ve normal geri dönüş doğrulandı. Bu, modelin
birebir eşdeğerliği veya gerçek Linux üzerinde gecikme kazancı değildir.
