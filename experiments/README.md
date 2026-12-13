# Deney arşivi

[Proje ana sayfası](../README.md) · [Haftalık raporlar](../docs/README.md) · [Kod ve deney rehberi](../docs/kod_rehberi.md)

Bu dizin yayımlanan sonuçların ham verilerini, ortam bilgilerini ve doğrulama
kayıtlarını tarihli gruplar altında saklar. Model sonuçları ile gerçek Linux
gözlemleri ayrı veri gruplarıdır.

| Tarih / kayıt | Kapsam | Kanıt türü | Değerlendirme |
|---|---|---|---|
| [5 Kasım 2026 · Hafta 2](hafta2/2026-11-05/README.md) | Altı model ve altı gerçek Linux koşusu; 240 kısa iş gözlemi; 13 tarihsel test. | Ham CSV/JSON, özet, test günlüğü ve SHA-256 listesi. | [Deney raporu](../docs/hafta2/deney_sonuclari.md) |
| [9 Kasım 2026 · Yerel Ubuntu/WSL](hafta2/2026-11-09-wsl/README.md) | Yürütücünün terminal kaydı; ayrı 40'ar gözlemli iki başlangıç ölçümü ve tam deney grubunun başarı bildirimi. | Terminal çıktısı ve yapılandırılmış kayıt; bildirilen tam grubun ham CSV/JSON dosyaları bu arşivde yoktur. | [Yerel doğrulama açıklaması](hafta2/2026-11-09-wsl/README.md) |
| [16 Kasım 2026 · Hafta 3](hafta3/2026-11-16/README.md) | 21 politika ve zaman dilimi eşleşen 9 RR koşusu; 31 test; çekirdek ön kontrolü. | 30 görev CSV'si, 30 iz CSV'si, özet, manifest, test ve ortam kayıtları. | [Parametre pilotu raporu](../docs/hafta3/README.md) |
| [6 Aralık 2026 · Hafta 4](hafta4/2026-12-06-cloud/README.md) | Sabit pencereli Linux düzeneğinin tek koşuluk pilotu. | Ham JSON, ön kontrol, 36 test ve SHA-256. | [Yöntem](../docs/hafta4/README.md) |
| [6 Aralık 2026 · Hafta 4, izole konuk](hafta4/2026-12-06-vm/README.md) | Upstream örnek politika yükle–gözle–kaldır–dön: 3/3. | Konuk ve araç sürümleri, ham seri günlüğü ve kaynak doğrulaması. | [Hafta 4 akademik raporu](../docs/hafta4/rapor.md) |
| [6 Aralık 2026 · Hafta 5](hafta5/2026-12-06-cloud/README.md) | Aynı SCHED_OTHER ile 6 eşleşme ve 12 pencere. | Ham JSON, yeniden hesaplanabilir özet, 45 test ve SHA-256. | [A/A yöntemi](../docs/hafta5/README.md) |
| [6 Aralık 2026 · Hafta 5, İP2 modeli](hafta5/2026-12-06-model/README.md) | Üç yeni girdi ailesi, 21 politika koşusu + 9 eşleşen RR ve bağımsız karar yürütümü. | Ham CSV ZIP’i, özet, girdi ve kaynak karmaları, 49 test. | [Hafta 5 akademik raporu](../docs/hafta5/teknik_rapor.md) |
| [6 Aralık 2026 · Hafta 6, İP2 modeli](hafta6/2026-12-06-model/README.md) | İP2: sınırlı kapsamda kapsamlı tarama, karar izi değişmezleri ve dört yanlış varsayıma karşı örnek. | Vaka CSV’si, karşı örneklerin tam izleri, manifest ve tekrar doğrulaması. | [Hafta 6 yöntem ve bulguları](../docs/hafta6/README.md) |
| [6 Aralık 2026 · Hafta 7, İP2 modeli](hafta7/2026-12-06-model/README.md) | İP2: üç yük ailesinde ayrı kalibrasyon ve sınama, 84 koşu; hiçbir aday üç eşiği birden karşılamadı. | Görev ve iz ZIP’i, hücre özeti, karar dosyası ve manifest. | [Hafta 7 yöntem ve bulguları](../docs/hafta7/README.md) |
| [6 Aralık 2026 · Hafta 8, İP2 modeli](hafta8/2026-12-06-model/README.md) | 150 stres koşusu ve 30 değişmezlik kontrolü; P0 yalnız çekirdek başlangıç referansı olarak devredildi. | Ham CSV ZIP’i, özet, kontrol ve karar tabloları, geçiş sözleşmesi. | [Hafta 8 yöntem ve bulguları](../docs/hafta8/README.md) |
| [6 Aralık 2026 · Hafta 9, izole Linux konuğu](hafta9/2026-12-06-guest/README.md) | İP3 başlangıcı: ayrı QEMU konuğunda iki soğuk açılışta altı yükleme ve normal geri dönüş, 18 test işi tamamlandı. | BPF kaynakları, ham seri kayıtlar, yeniden hesaplanmış özet ve SHA-256. | [Hafta 9 yöntem ve bulguları](../docs/hafta9/README.md) |
| [6 Aralık 2026 · Hafta 10, yükleyici kaybı](hafta10/2026-12-06-recovery/README.md) | İki temiz açılışta dört normal ve dört zorunlu kapanış, 24 katılımcı iş. | Tam seri kayıtlar, derleme kimliği, özet ve 82 test. | [Yöntem ve bulgular](../docs/hafta10/README.md) |
| [13 Aralık 2026 · Hafta 11](hafta11/2026-12-13-pause/README.md) | İki soğuk açılışta iki kontrol ve iki duraklatma; yükleyici askıdayken iş ilerlemesi ve aynı PID ile devam. | Protokol, ham kayıtlar, doğrulayıcı ve türetilmiş özet. | [Teknik anlatım](../docs/hafta11/README.md) |
| [13 Aralık 2026 · Hafta 12](hafta12/2026-12-13-local/README.md) | 1.632 taşınabilir C karşılaştırması ve 8 kasıtlı bozulma; canlı çekirdek testi değil. | Protokol, ham kayıtlar, doğrulayıcı ve türetilmiş özet. | [Teknik anlatım](../docs/hafta12/README.md) |
| [13 Aralık 2026 · Hafta 13](hafta13/2026-12-13-local/README.md) | 9 tanık: 5 uyum, 4 ayrışma. G1–G8 kanıt envanteri ve açık canlı kontroller. | Protokol, ham kayıtlar, doğrulayıcı ve türetilmiş özet. | [Teknik anlatım](../docs/hafta13/README.md) |
| [13 Aralık 2026 · Hafta 14](hafta14/2026-12-13-guest-matrix/README.md) | Tek vCPU’lu Linux konuğunda 25 farklı hücre iki açılışta geçti; arşiv denetimi ayrı. | Protokol, ham kayıtlar, doğrulayıcı ve türetilmiş özet. | [Teknik anlatım](../docs/hafta14/README.md) |
| [13 Aralık 2026 · Hafta 15](hafta15/2026-12-13-guest/README.md) | 32 stok A/A çifti ayrı; aynı konukta 8 A/B çiftinde P0 uyanma P95’i daha yüksek. Ana deney açık. | Protokol, ham kayıtlar, doğrulayıcı ve türetilmiş özet. | [Teknik anlatım](../docs/hafta15/README.md) |
| [13 Aralık 2026 · Hafta 15 stok A/A](hafta15/2026-12-13-stock-aa/README.md) | İki stok seri, her biri 16 çift. | Ham JSON, özet, manifest ve [tekrar kayıtları](hafta15/2026-12-13-stock-aa-repeat/README.md). | P0 etkisi değildir. |

## Verilerin anlamı

**Model kayıtları**, tanımlı CSV görev kümelerinin 1 ms adımlı tek CPU
benzetimindeki davranışıdır. Aynı girdinin deterministik tekrarı bağımsız
istatistiksel örnek oluşturmaz.

**Stok Linux kayıtları**, SCHED_OTHER altında çalışan süreçlerin gözlemidir. **QEMU konuk kayıtları** işlevsel çalıştırmaları ve Hafta 15’in ayrı A/B pilotunu içerir. Model, konteyner ve QEMU sonuçları birbirine karıştırılmaz.

**Ön kontrol**, süreçten görülen arayüz, yapılandırma, araç ve yetki bilgisidir.
Politika yükleme veya varsayılan zamanlamaya geri dönüş deneyi değildir.

## Bütünlük ve yeniden üretim

İlk deney grubu için proje kökünde:

```bash
(cd experiments/hafta2/2026-11-05 && sha256sum -c sha256sums.txt)
```

Üçüncü hafta manifesti, görev/iz çıktılarının ve özetin SHA-256 değerlerini
kaydeder. PDF üreticisi bu ham çıktı karmalarını doğrulayarak arşivi okur.
Kaynak dosya karmaları da koşu sırasında kullanılan geliştirme ağacını tanımlar.
Dosya karması, deneyin bütün bilimsel varsayımlarının doğrulandığı anlamına gelmez.

Yeni koşular proje kökünde `make week3` veya `make experiment` ile `results/`
altına üretilir. Kayıtlı arşivler bu komutlarla güncellenmez. Komutlar ve yöntem
ayrıntıları [kod ve deney rehberinde](../docs/kod_rehberi.md) bulunur.
