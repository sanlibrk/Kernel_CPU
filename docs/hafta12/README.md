# Hafta 12: P0 karar sözleşmesinin sınır denetimi

[Teknik rapor PDF](Burak_Sanli_Hafta12_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_12_Guncel_Sunum.pdf) · [Sunum metni](sunum_metni.md) · [Çalıştırma rehberi](../hafta11-15-calistirma.md)

**Gecikme odaklı CPU zamanlama | Harran Üniversitesi, Bilgisayar Mühendisliği**
**Burak Şanlı | Danışman: Prof. Dr. Dursun Akaslan**

[Haftalık dizin](../README.md) · [G1–G8 geçiş sözleşmesi](../hafta8/gecis_sozlesmesi.md) · [Ham deney](../../experiments/hafta12/2026-12-13-local/README.md)

## Araştırma sorusu

Linux prototipinin taşınabilir P0 yardımcıları, pencere ve yaşlanma sınırlarında tanımlanan seçimi ve muhasebeyi koruyor mu? Denetleyici yalnız doğru uygulamayla uyumlu mu, yoksa aynı yordamda bilinçli kural bozukluklarını da ayırt edebiliyor mu?

Hafta 9'daki 13 sabit kontrolü tamamlamak için aynı [gerçek başlık](../../src/hafta9/p0_contract.h), ayrı bir [C uyarlayıcı](../../src/hafta12/contract_adapter.c) üzerinden değişmeden GCC kullanıcı alanı kitaplığı olarak derlendi. Sınanan ikili BPF değildir. QEMU veya gerçek çekirdek olayı çalıştırılmadı. Araştırma hedefi G3 (pencere), G4 (bütçe) ve G5 (sınıf seçimi) için **taşınabilir sözleşme kanıtı** üretmektir.

## Yöntem ve bağımsız beklenen sonuç

Süreler tamsayı nanosaniye; eşikler açık sözleşmeden bağımsız sabitlenmiştir: pencere 20 ms, tercih bütçesi 8 ms, yaş eşiği 20 ms. Kuyruk yokluğu 64 bit en büyük işaretsiz sayıdır; oracle bu değeri bekleme yaşı olarak kullanmaz.

1. **Seçim:** Var olan başlar adaydır. İki baş varsa yaş eşiğine ulaşanlar arasında önce en uzun bekleme, eşitlikte etkileşimli sınıf seçilir; yaşlanma uygulanmazsa bütçe tercihi belirler. Seçimle neden kodu birlikte kontrol edilir; boş seçim neden parametresini değiştirmemelidir.
2. **Doyurma:** Kalan bütçe max(0, B − harcanan). B−1, B, B+1 ve 64 bit uç değerler denetlenir. Bu, BPF harcama birikiminin taşmayacağı iddiası değildir.
3. **Pencere kesişimi:** [başlangıç, bitiş) aralığı, bitişin bulunduğu pencereyle kesiştirilir. [19.999.990, 20.000.000) ns eski pencereye aittir; yeni pencereye katkısı 0 ns'dir. Ters veya boş aralık 0 döndürür.
4. **İlişkisel denetim:** İki uç 1W, 3W veya 1.000W ötelenirse kesişim uzunluğu korunur. Bu, iki yerel C çağrısının ilişkisidir; bağımsız oracle'ın yerine geçmez.

## Yeni sonuçlar

| Grup | Deney kurulumu | Başarılı satır |
|---|---|---:|
| Seçim ve neden | 10 etkileşimli bekleme × 10 arka plan bekleme × 9 harcama | 900 |
| Pencere kesişimi | 24 başlangıç × 24 bitiş; sıfır, kenarlar, sıçrama ve UINT64_MAX komşuluğu | 576 |
| Kalan bütçe | 9 harcama değeri | 9 |
| Pencere hizalı öteleme | 7 × 7 aralık × 3 öteleme | 147 |
| **Toplam** | Karşılaştırma satırı; fonksiyon çağrısı veya bağımsız deney tekrarı değil | **1.632 / 1.632** |

Bütün satırlarda derlenmiş başlığın çıktısı beklenen değerle eşleşti. Sıfır bütçeli tek hazır sınıf, sıfır bütçeli iki taze baş, yaş eşiği ve eşitlik ayrı neden kodlarıyla görüldü. [Tam ham tablo](../../experiments/hafta12/2026-12-13-local/cases.csv) girdiyi, bekleneni ve gözleneni birlikte tutar.

### Hata denetimi: Sekiz derlenebilir bozulma

Her bozulma geçici başlık kopyasına tek değişiklik olarak uygulandı. Tümü aynı seçeneklerle derlendi; derleme hatası saptama sayılmadı. Kaynak başlık yerinde değişmedi. Şu bozulmaların tamamı ayırt edildi:

- Tam yaş eşiğini dışlama ve yaş eşitliğinde sınıfı değiştirme.
- Doyurmayı kaldırma ve tükenen bütçe koşulunu ters çevirme.
- Önceki pencereyi dahil etme ve kesişimi bir nanosaniye şişirme.
- Tek sınıfta hatalı neden ve boş seçimde gereksiz neden yazma.

**8/8 saptandı.** [Mutasyon kaydı](../../experiments/hafta12/2026-12-13-local/mutations.json) her sürümün ayrışan satır sayısını ve ilk somut tanığını içerir. Bu, seçilen hata ailesi için duyarlılık denetimidir; bütün olası kod kusurlarına genellenemez.

## Yeniden üretim ve karar

Depo kökünde GCC ve Python 3 ile:

```sh
python3 scripts/run_week12_contract.py --output results/hafta12/replay
python3 -m unittest discover -s tests -p test_week12_contract.py -v
(cd experiments/hafta12/2026-12-13-local && sha256sum -c sha256sums.txt)
```

Çıktı dizini yeni olmalı. Regresyon, yeniden üretilen satır tablosunu ve mutasyon tanıklarını arşivle bayt düzeyinde karşılaştırır. [Özet](../../experiments/hafta12/2026-12-13-local/summary.json) kaynak SHA-256, araç ve sayım kaydıdır.

Gerçek DSQ sırası, BPF kancalarının sırası, pencere durumunu sıfırlayan kancanın etkisi, gerçek süreç CPU süresi, canlı sayaç birikimi, çekirdek güvenlik denetleyicisi ve yük performansı burada sınanmadı. G3–G5'in taşınabilir sınır kontrolleri geçti; canlı çekirdek kabulü bu deneyin sonucu değildir.
