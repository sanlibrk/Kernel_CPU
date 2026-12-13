# Hafta 11: Tek vCPU konuğunda duraklatma ve devam doğrulaması

**13 Aralık 2026, UTC.** Yayımlanmış Linux ve QEMU girdileriyle hazırlanmış
Hafta 4 laboratuvarının tek vCPU’lu yalıtılmış konuğu kullanıldı. Özel P0
politikasında kaynak değişikliği yapılmadı. Etkin politikanın yükleyicisi
PAUSE kolunda duraklatıldı ve aynı PID’de devam ettirildi.

| Soğuk açılış | UTC aralığı | Kontrol | Duraklatma/devam | Aynı gözlemcinin geri dönüşü |
|---|---|---:|---:|---:|
| A | 18:09:14–18:09:23 | 1/1 | 1/1 | 2/2 |
| B | 18:09:23–18:09:31 | 1/1 | 1/1 | 2/2 |
| Toplam | | 2/2 | 2/2 | 4/4 |

Dört döngüde toplam **12 özel iş** tamamlandı; bunların **6’sı** yükleyici
`T` durumundayken çalıştı. İki PAUSE döngüsünde de yükleyicinin durması
ve devam etmesiyle `enable_seq` değişmedi; bu yüzden gözlem yeni bir bağlama
değil, aynı bağlantının sürdüğünü destekler. Her ölçüm kolunda kapsam dışı
varsayılan iş ve özel iş grubu ayrı gözlendi. Aynı gözlemci PID’siyle varsayılan
zamanlamaya dönüş ancak açık `SIGTERM` sonrasında doğrulandı.
Bu test beklenmedik çekirdek takılması veya bir performans kıyası değildir.

- [A seri kaydı](boot-a.log), [B seri kaydı](boot-b.log)
- [Girdi ve kaynak karmaları](inputs.json), [Derleme kaydı](build.txt), [Türetilmiş sonuç](summary.json)
- [90 testin ayrı çalıştırma kaydı](tests.txt), [Arşiv karmaları](sha256sums.txt)

Seri çıkışlar ve araç satırları korunmuştur; yalnız mutlak host klasör
önekleri arşivde tanımlayıcı olmayan yollarla değiştirilmiştir. Bunlar dışında
satırlar yeniden üretildi veya elle birleştirilmiş değildir. İlk hazırlık
koşusunda konuk `W11_COMPLETE` satırına ulaşmış, ancak hostun tam satır
eşlemesi seri CRLF nedeniyle başarısız olmuştur. Bu kayıt ölçüm setine
alınmadı. Host denetimi satır sonunu kabul edecek şekilde düzeltilip iki
bağımsız soğuk açılış baştan çalıştırıldı.

```sh
A=experiments/hafta11/2026-12-13-pause
(cd "$A" && sha256sum -c sha256sums.txt)
python3 scripts/verify_week11_pause.py "$A" | cmp - "$A/summary.json"
```
