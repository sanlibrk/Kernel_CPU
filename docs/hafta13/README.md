# Hafta 13: Model–prototip sözleşmesi karşı örnekleri

[Teknik rapor PDF](Burak_Sanli_Hafta13_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_13_Guncel_Sunum.pdf) · [Sunum metni](sunum_metni.md) · [Çalıştırma rehberi](../hafta11-15-calistirma.md)

**Gecikme odaklı CPU zamanlama | Harran Üniversitesi, Bilgisayar Mühendisliği**
**Burak Şanlı | Danışman: Prof. Dr. Dursun Akaslan**

[Haftalık dizin](../README.md) · [25 satırlık G1–G8 kanıt matrisi](kabul-matrisi.csv) · [Ham deney](../../experiments/hafta13/2026-12-13-local/README.md)

## Araştırma sorusu ve yöntem

C referans modeli ile Linux prototipinin taşınabilir karar sözleşmesi hangi olaylarda eşdeğerdir? Etkileşimli tercihin aynı adı taşıması, aynı çalışma anını ve pencere muhasebesini garanti eder mi?

İki uygulanmış bileşen gerçekten çalıştırıldı: **C modeli** (scheduler_sim.c, sabit P0 ayarları) ve **P0 C başlığı** (seçim, kesişim, kalan bütçe). Hazır başlar ve duruş olayları açık girişlerdir. Hiçbir BPF kancası veya QEMU çalıştırılmadı. “Kanca verilmez” önkoşulu bir çekirdek gözlemi değil, tanığın tanımıdır.

Her senaryonun iş CSV'si, CLI'nin tam adım izi ve görev özeti arşivlendi. Denetleyici CPU talebinin korunmasını, geliş öncesi çalıştırma olmadığını ve kesintisiz iz saatini sınar. t=40 örneklerinde önceki işlerin kuyruk başı varsayımları C izinden kontrol edilir. Beklenen fark kümesi ve her uyum kontrolü yeniden koşuda doğrulanır.

| Aile | Senaryo | Fark |
|---|---:|---:|
| Yeniden seçim | 3 | 1, olaya koşullu |
| Yaş eşitliği | 3 | 1, bağ çözümü farkı |
| Pencere hesabı | 3 | 2, toplam harcama anlamı farkı |
| **Toplam** | **9** | **4 fark, 5 uyum kontrolü** |

Bunlar küçük, amaçlı tanıklardır; oranlar Linux'ta görülme sıklığı değildir.

## Üç ayrışma mekanizması

**G6, dilim ortasında arka plan gelişi.** Etkileşimli iş t=0'da başlar; t=8'de bütçe sıfırken rakip yoktur ve görev tekrar seçilir. Arka plan t=9'da hazır olduğunda model, dilim sürse de yeni seçim yapar. Taşınabilir karşı senaryoda t=9'a dispatch veya stop olayı **verilmediğinden** yardımcı çağrılmaz; çalışan sınıf soyutlamada değişmez. Gerçek Linux'un t=9'da kesmeyeceği sonucunu çıkarmak mümkün değildir. İki olumlu kontrol, t=8 dilim sınırında veya t=9 görev bitişinde karar çağrısı açıkça verildiğinde arka plan seçiminde birleşir.

**G2 ve G5, eşit beklemenin bağ çözümü.** t=9'da gelen 10 numaralı arka plan ve 11 numaralı etkileşimli görev t=40'a kadar çalışmamıştır. Her ikisi 31 model ms bekler. Model önceki biletli arka plan işini; C başlığı 31.000.000 ns eşit beklemede etkileşimli başı seçer. Kimlikler ters çevrilince ikisi de etkileşimli, arka plan gerçekten daha eski olduğunda ikisi de arka planı seçer. Bu tasarım farkıdır; canlı DSQ sırası kanıtı değildir.

**G3 ve G4, pencere sınırında toplam harcama.**

| Çalışma aralığı | Modelin harcaması (model ms) | Taşınabilir yardımcı (tek stop olayı) |
|---|---|---:|
| [16, 20) | Pencere 0: 4 | 0 ms; stop yeni pencerenin başında |
| [18, 22) | Pencere 0: 2, pencere 1: 2 | 2 ms; yalnız stop penceresi |
| [21, 24) | Pencere 1: 3 | 3 ms; aynı pencere kontrolü |

Model her 1 ms slotta bütçe düşürür; yardımcı bitişi içeren penceredeki kesişimi döndürür. Aktif pencerenin kalan bütçesi ile bütün geçmiş CPU harcaması aynı sözleşme değildir. Bu örnek, gerçek çekirdek politikasının otomatik olarak yanlış seçim yaptığı anlamına gelmez; karar karşılaştırmasında sayaç anlamı sabitlenmelidir.

## G1–G8 kabul matrisi

[Makinece okunur matris](kabul-matrisi.csv) 25 senaryonun beklentisini, seviyesini, sonucunu, kanıt yolunu ve sınırını ayırır. 25 satır, 25 canlı test anlamına gelmez.

| Seviye | Kanıt |
|---|---|
| historical_guest | Hafta 10 seri arşivi. Yeni konuk tekrarı yapılmadı; yalnız önceki koşul. |
| portable_contract | Hafta 12 gerçek başlık sınaması; BPF yükleme ve DSQ sırası kapsanmaz. |
| local_differential | Hafta 13 gerçek C izleri ve açık baş/pencere girdileri; canlı kanca ölçümü yok. |
| not_run | Bu deneyde ilgili canlı kanıt yok. Yeni uygun konuk arşivi olmadan satır kapanmış sayılmaz. |

Canlı kanıtta öncelik; dispatch, running/stop ve wakeup olaylarının aynı zaman çizgisi, gerçek CPU süresi ile duvar saati ayrımı, DSQ üyeliği ve sonlanan işin tekrar seçilmemesi, son olarak donma veya watchdog koşulunun ayrı doğrulanmasıdır. Karşılaştırmalı Linux performansı bu çalışmada ölçülmedi.

## Yeniden üretim

```sh
python3 scripts/run_week13_crosswalk.py --output results/hafta13/replay
python3 -m unittest discover -s tests -p test_week13_crosswalk.py -v
(cd experiments/hafta13/2026-12-13-local && sha256sum -c sha256sums.txt)
```

[Ham kayıtlar](../../experiments/hafta13/2026-12-13-local/) dokuz ayrı girdi/iz/görev çıktısı ve [tanık JSON'u](../../experiments/hafta13/2026-12-13-local/witnesses.json) içerir. [Koşucu](../../scripts/run_week13_crosswalk.py) beklenen tanık kümesini ve olumlu kontrolleri doğrular. Kod katmanı değiştiğinde yeni kayıtlar eski arşivin üzerine yazılmaz.
