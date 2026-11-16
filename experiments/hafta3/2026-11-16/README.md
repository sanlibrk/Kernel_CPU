# Hafta 3 — Parametre pilotu arşivi

**Deney tarihi: 16 Kasım 2026 · Gecikme Odaklı CPU Zamanlama**

Bu arşivdeki süreler tek CPU referans modelinin milisaniyeleridir. Özel Linux
politikası yüklenmemiştir. Çekirdek ön kontrolü ayrıca kayıtlıdır.

| Kayıt | İçerik |
|---|---|
| [summary.csv](summary.csv) | 30 koşunun ölçütleri, eşleşen RR kimliği ve politika − RR farkları. |
| [manifest.json](manifest.json) | Yedi ayar, 30 komut, UTC başlangıç/bitiş, ortam, Git durumu, kaynak/ikili ve çıktı SHA-256 değerleri. |
| [tasks/](tasks/) | 30 koşunun görev bazında giriş ve sonuç alanları. |
| [traces/](traces/) | Aynı 30 koşunun her 1 ms aralığı için CPU, seçim ve bütçe kayıtları. |
| [tests.txt](tests.txt) | 31 test yöntemi başarılı; başarısız veya atlanan test yok. |
| [kernel_support.json](kernel_support.json) | Salt okunur çekirdek/araç/yetki gözlemleri; yükleme ve geri dönüş doğrulanmadı. |

## Yöntem

Pencere 20 ms'dir. P0–P6 sırasıyla `(quantum, bütçe, yaşlandırma)` olarak
`(4,8,20)`, `(2,8,20)`, `(8,8,20)`, `(4,4,20)`, `(4,12,20)`, `(4,8,10)`,
`(4,8,40)` değerlerini kullanır. Üç iş yükünde toplam 21 politika koşusu vardır.
Her iş yükü için 2, 4 ve 8 ms RR referansları eklenerek toplam 30 koşuya ulaşılır.
Karşılaştırma aynı iş yükü ve aynı zaman dilimiyle yapılır. Model deterministik
olduğundan tekrarlar bağımsız deney örneği sayılmamıştır.

Çalıştırıcı, özet üretmeden önce her ham izi süreklilik, CPU ihtiyacı, görev
varış/bitişi, bütçe ve boşta kalma bakımından doğrulamıştır. Özetin ve her iki
ham çıktı dosyasının SHA-256 değerleri manifestte bulunur. Manifestteki komut
yolları çalıştırma ortamını yansıtır; taşınabilir yeniden çalıştırma proje
kökünden aşağıdaki komutlarla yapılır:

```bash
make
make test
make week3
make kernel-check
```

Yeni model çıktıları `results/hafta3/` altında oluşturulur. Çalıştırıcı mevcut
çıktı klasörünü veya dosyasını değiştirmez. Bu arşiv geliştirme ağacı üzerinde
alınmıştır; temel commit ve değişiklik durumu kaydedilmiştir. Kaynak SHA-256
değerleri çalıştırılan yeni C/Python/test dosyalarını ayrıca tanımlar.

Özet: [Hafta 3 teknik raporu ve değerlendirme](../../../docs/hafta3/README.md).
