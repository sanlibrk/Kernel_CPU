# Hafta 7 — Görülmemiş yüklerde genelleme ve parametre ödünleşimi

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Önceki hafta](../hafta6/README.md)

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · Harran Üniversitesi**

**Bilgisayar Mühendisliği · Danışman: Prof. Dr. Dursun Akaslan**

İP2'nin bu adımında amaç daha hızlı görünen bir ayarı seçmek değil, ilk yanıtı iyileştirirken arka plan ilerlemesini hangi yüklerde ve ne kadar koruduğumuzu sınamaktır. Üç yeni yük ailesinin **kalibrasyon ve ayrı sınama girdilerinde 66 politika ve 18 RR referansı (84 model koşusu)** çalıştırıldı. Kaynak kodda özel çekirdek politikası eklenmedi. Sayılar simülatör milisaniyesidir.

**Karar: Kalibrasyonda tüm koşulları sağlayan ayar yok; yeni aday seçilmedi.** P10 en kötü hücrede bile ilk yanıt P95'ini 7 ms, ortalama toplam beklemeyi 2,458 ms azalttı. Buna karşılık arka planın en uzun hazır beklemesindeki en kötü fark +7 ms oldu ve önceden belirlenen +2 ms model sınırını aştı. P0 yalnız referans olarak, ayrılmış sınamada raporlandı. Sınamadaki dalga yükünde ilk yanıt P95'i 53'ten 44 ms'ye düşerken ortalama toplam bekleme 43,800'den 58,567 ms'ye yükseldi.

- [PDF teknik rapor](Burak_Sanli_Hafta7_Teknik_Rapor.pdf) · [Raporun metni](teknik_rapor.md)
- [14 slaytlık PDF sunum](Burak_Sanli_Hafta7_CPU_Zamanlama.pdf) · [Sunum metni](sunum_metni.md)
- [84 koşunun özeti](../../experiments/hafta7/2026-12-06-model/ozet.csv) · [Karar](../../experiments/hafta7/2026-12-06-model/karar.json) · [Doğrulama ve iz arşivi](../../experiments/hafta7/2026-12-06-model/README.md)
