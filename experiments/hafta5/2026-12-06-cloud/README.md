# Hafta 5 · Bulut Linux A/A kontrol kaydı

6 Aralık 2026 UTC'de, iki eşit `SCHED_OTHER` etiketiyle altı eşleşme
(12 ölçüm penceresi; 3 AB ve 3 BA) çalıştırıldı. Her pencerede sunulan 25 işin
25'i tamamlandı; kaçan ve bitmemiş yoktu. 12 penceredeki 300 iş, 300 bağımsız
tekrar değildir. Farklar eşleşme biriminde verilir.

| Ölçüt | B − A eşleşme medyanı | En küçük / en büyük fark |
|---|---:|---:|
| Tamamlanan ön plan yanıtı p95 | −0,465 ms | −3,043 / +3,302 ms |
| Başlamış ön plan uyanması p95 | −1,037 ms | −5,177 / +3,291 ms |
| Arka plan birimleri | +49,5 birim | −212 / +443 birim |
| İşçiler arasındaki en uzun ilerlemesiz aralık | −0,976 ms | −8,414 / +0,037 ms |

A ve B aynı kuralları kullanır. Her iki işaretin görülmesi veya negatif medyan,
özel zamanlayıcı yararı/zararı değildir. Yalnızca ölçüm düzeneğinin ve arşiv
doğrulamasının çalıştığı ve bu ortamda değişkenlik olduğu kayda geçmiştir.
Özel Linux politikası, VM, yükleme ve geri dönüş doğrulanmadı.

[Ham koşular](raw.json) · [Özet](summary.json) · [45 test](tests.txt) ·
[SHA-256](sha256sums.txt) · [Ölçüm kaynak kimliği](source-sha256.txt)
