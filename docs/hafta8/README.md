# Hafta 8 — Faz duyarlılığı, yük baskısı ve İP2 kapanışı

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Önceki hafta](../hafta7/README.md) · [Sonraki hafta](../hafta9/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_08_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · Harran Üniversitesi Bilgisayar Mühendisliği**

**Danışman: Prof. Dr. Dursun Akaslan · İP2 · Duyarlılık deneyleri ve çekirdeğe geçiş · 6 Aralık 2026 UTC**

## Bir bakışta

Arka plan yükü ve kısa işlerin geliş fazı değiştirilerek 150 baskı koşusu ve 30 değişmezlik kontrolü yürütüldü. **Hiçbir ayar üç sınırı 30 hücrenin tamamında karşılamadı.** P4, 20/30 ile en çok hücreyi geçti; P0 yalnızca çekirdek prototipini karşılaştırılabilir bir başlangıç noktasından geliştirmek için seçildi. Bu haftanın kanıtı tek CPU’lu modelden gelir.

## İçindekiler

- [1. İP2 kapanış sorusu ve önceki deliller](#bolum-1)
- [2. Sabitlenmiş araştırma düzeni](#bolum-2)
- [3. Ölçütler, doğrulama ve değişmezlik](#bolum-3)
- [4. Baskı sonuçları: tek bir ayar genellemedi](#bolum-4)
- [5. Karşı örnek: aynı iş ailesinde faz ve baskı](#bolum-5)
- [6. İP3'e aktarılacak karar ve test sözleşmesi](#bolum-6)
- [7. Sınırlamalar ve yeniden üretim](#bolum-7)

<a name="bolum-1"></a>

## 1. İP2 kapanış sorusu ve önceki deliller

Öneri §3.1, 5–8. haftalarda model kurallarının genişletilmesini, en az üç yük ailesini ve analitik karşı örnekleri şart koşar. Hafta 5'te yeni karma yükler ve 30 koşu, Hafta 6'da sonlu sözleşme denetimleri, Hafta 7'de ayrılmış kalibrasyon/sınama ve 84 koşu üretildi. Bu rapor aynı verileri yeni koşu olarak yeniden saymaz. Hafta 7'nin üç ayrılmış sınama girdisi, bu defa yürütülecek pertürbasyonların sabit başlangıç noktalarıdır.

**Araştırma sorusu:** Etkileşimli görevlerin gelişleri bütçenin 20 ms pencere sınırına göre kaydığında veya arka plan CPU talebi büyüyünce, hangi olumlu sonuçlar kaybolur? Bu davranış bir CSV sıra etkisi mi, modelin tercih ve bütçe olaylarının sonucu mu?

**Model ve kapsam:** Tek CPU ve sonlu tek patlamalı görevler. Model ms, bir duvar saati ölçümü değildir. 30 hücre bağımsız örnek veya istatistiksel güç kaynağı değildir. Linux program yükleme, geri dönüş veya uyanma P95'i bu raporda ölçülmemiştir.

<a name="bolum-2"></a>

## 2. Sabitlenmiş araştırma düzeni

| Boyut | Düzey | Yorum |
|---|---|---|
| Başlangıç girdisi | Düzensiz periyot, dalga geçişi, değişen arka plan | Hafta 7 sınama dosyalarının arşive sabitlenmiş kopyaları. |
| Etkileşimli faz | 0, 5, 10, 15, 19 ms | Yalnız kısa iş gelişlerine sabit kaydırma eklenir. Kimlikler, patlamalar ve arka plan gelişleri değişmez. |
| Arka plan yükü | B100 ve B150 | B100 özgün talep. B150, her arka plan CPU talebini tavan(3b/2) yapar. Yeni iş eklenmez. |
| Ayar | RR4, P0, P4, P9, P10 | Bütün dilimler 4, bütün pencereler 20 model ms. Her değişime aynı dönüşüm altındaki RR4 eşlik eder. |

| Ayar | Bütçe / yaş eşiği (model ms) | İnceleme rolü |
|---|---:|---|
| RR4 | Sayaç RR seçiminde kullanılmaz | Aynı dilimli FIFO-RR referansı. |
| P0 | 8 / 20 | Önerinin başlangıç referansı. |
| P4 | 12 / 20 | Yükseltilmiş bütçe. |
| P9 | 4 / 10 | Düşük bütçe ile erken yaşlandırma etkileşimi. |
| P10 | 12 / 40 | Yüksek bütçe ile geç yaşlandırma etkileşimi. |

3 aile × 5 faz × 2 baskı × 5 ayar = 150 koşu; 120 özel politika ve 30 RR. Faz 0 ve B100 hücreleri Hafta 7'nin birebir girdi ankrajlarıdır; burada doğrulama için tekrar üretildi, istatistiksel yeni örnek değildir. Faz dönüşümü yalnız modüler saat etiketini değiştirmez: kısa işlerin arka planla gerçek model çakışmasını da değiştirir. B150, arka plan yük yoğunlaşmasının kontrollü fakat sentetik bir örneğidir.

**Kapsam kararı:** Çalışma W7'nin model sınırlarını değiştirmedi. Her girdi için ilk yanıt P95 Δ ≤ 0, ortalama toplam bekleme Δ ≤ 0 ve arka plan en uzun hazır bekleme Δ ≤ +2 ms kullanıldı. Bu sınırlar Linux projesinin %20/%10 hedefleri değildir. Her satır aynı hücre RR4'üne göre farktır. Bu stres çalışması yeni ayar terfisi için değil, genelleme iddialarını sınamak için sabitlendi.

<a name="bolum-3"></a>

## 3. Ölçütler, doğrulama ve değişmezlik

| Ölçüt | Hesap |
|---|---|
| Kısa iş ilk yanıt P95 | s − a değerleri sıralanır; tavan(0,95n) numaralı gözlem. Yakın sıra, sürekli dağılım kestirimi değildir. |
| Kısa iş ortalama toplam bekleme | f − a − b değerlerinin tam kesirli ortalaması. İlk CPU adımı sonrası beklemeler dahildir. |
| Arka plan en uzun hazır bekleme | Yeni seçimlerde en büyük hazır kuyruk aralığı. Bir Linux işçisinin ilerlemesiz duvar saati aralığı değildir. |
| CPU muhasebesi | Tamamlanmış işlerin 1 ms adımları toplamı, girdi CPU talebi ile eşleşir; hazır iş varken boş adım olmaz. |

**T20 kontrolü:** Hem kısa hem uzun işlerin bütün gelişleri +20 ms kaydırıldı. Beklenti ilk 20 ms'nin boş olması, sonra bütün görev başlangıç ve bitişlerinin +20 ms, pencere indeksinin +1 kayması; göreli sürelerin ve normalize edilmiş neden/bütçe izinin aynı kalmasıdır. Bu bir tam pencere eşdeğerliği, kısmi kaydırma için garanti değildir.

**TERS kontrolü:** Aynı iş kimlikleri ve zamanları tutulup bütün CSV satırları ters çevrildi. Görev özetleri kimlik alanıyla karşılaştırıldı; izdeki her karar adımı birebir aynı olmalıydı. Bu kontrol deterministik geliş/kimlik bağlayıcısını denetler. Kimlikler değiştirilseydi eşit gelişte aynı sonuca dair sözleşme yoktu.

Üç aile × beş ayar × iki kontrol = 30 ek koşu. 30/30 kontrol geçti. 180 model koşusunun girdi, görev ve iz kayıtlarında 540 CSV arşivlendi. W3 süre/bütçe denetimi ve W5 bağımsız hazır-liste oynatımı yeni koşulara uygulandı. Beş ek birim testi dönüşüm, kimlik korunması, kapsam ve bozuk izlerin reddini doğruladı; toplam 66 test başarılı.

<a name="bolum-4"></a>

## 4. Baskı sonuçları: tek bir ayar genellemedi

| Ayar | Üç sınırı geçen hücre | En kötü ilk yanıt P95 Δ | En kötü ort. toplam bekleme Δ | En kötü arka plan hazır bekleme Δ |
|---|---:|---:|---:|---:|
| P0 | 10 / 30 | −1 | +16,267 | +4 |
| P4 | 20 / 30 | 0 | +1,300 | +5 |
| P9 | 0 / 30 | 0 | +35,733 | +1 |
| P10 | 15 / 30 | −4 | +0,633 | +11 |

En kötü değerler farklı hücrelerden gelebilir. Bunlar gözlenen deterministik uçlardır; bir güven aralığı, başarının olasılığı veya beklenen yaygınlığı değildir.

![Baskı hücrelerinin uygunluk matrisi](grafikler/uygunluk.png)

**P4 ve P0:** En çok koşulu geçen P4 bile +5 ms'lik arka plan farkına ve +1,300 ms toplam bekleme artışına ulaştı. P0 her hücrede RR4'e göre P95'i düşürdü (en kötü fark −1), ama toplam beklemesi bazı desenlerde +16,267 ms'ye çıktı. Daha erken ilk erişim, daha hızlı tamamlama ile aynı değildir.

**P9 ve P10:** P9'un arka plan en kötü farkı +1 ms ile sınır içindedir, fakat bu, kısa görevlerin tekrar kuyrukta beklemesini önlemedi. P10 ilk yanıt bakımından güçlüdür; en kötü ilk yanıt farkı yine −4 ms. Buna rağmen arka plan hazır beklemesindeki +11 ms, +2 ms model sınırının 9 ms üstündedir. P10'un iyi sonucun genel geçer ayarı olduğu iddiası desteklenmez.

<a name="bolum-5"></a>

## 5. Karşı örnek: aynı iş ailesinde faz ve baskı

| Düzensiz periyot | P10 ilk yanıt P95 Δ | P10 toplam bekleme Δ | P10 arka plan hazır bekleme Δ |
|---|---:|---:|---:|
| B100 / faz 0 | −14 | −14,417 | +7 |
| B100 / faz 15 | −13 | −13,458 | +5 |
| B150 / faz 0 | −19 | −16,875 | +10 |
| B150 / faz 15 | −18 | −17,5 | +11 |
| B150 / faz 19 | −17 | −17,333 | +11 |

![Düzensiz periyotta arka plan hazır bekleme farkının fazla değişimi](grafikler/faz.png)

B150/faz 15 koşulunda P10'un en uzun arka plan hazır beklemesi 34 ms, eşleşen RR4'te 23 ms'dir. B150/faz 19'da aynı +11 ms fark, 31 ms ile 20 ms'nin farkıdır. Aynı fark, mutlak gecikmenin de aynı olduğu anlamına gelmez. B150/faz 15'te P4 arka plan farkı −1 ms ile sınır içindeyken yalnız kısa işlerin fazını 19'a kaydırınca +3 ms ile sınır dışına çıkar. Bu iki koşulda CPU talebi ve model son bitişi 389 ms'de sabittir. Gözlenen değişim, toplam CPU işinin değil, sıralamanın ve pencereyle çakışmanın ürünüdür.

<a name="bolum-6"></a>

## 6. İP3'e aktarılacak karar ve test sözleşmesi

**Teknik karar: aday yok, P0 başlangıç referansı.** P0; 4 ms dilim, 20 ms pencere, 8 ms bütçe, 20 ms yaş eşiği. Parametre ve karar tarihi kayda alınır; elverişli birkaç koşuya dayanarak P4 veya P10'a geçilmez. Gerçek çekirdek olaylarının çözünürlüğü ve sınıf kapsamı modele birebir eşit varsayılmaz.

| Kabul alanı | Gerekli kanıt |
|---|---|
| Sınıf ve kapsam | Yalnız açıkça seçilmiş test görevlerinin kayıtları. Kapsam dışına yayılım yok. |
| Pencere, sayaç ve sıra | Monoton zaman, gerçek CPU süresi, kuyruk zamanı ve seçim gerekçesi ayrı kayıtta. Sıfır sayaçta taşma yok. |
| İstisnalar ve görev yaşamı | Yaşlandırma ve tek sınıf istisnası, bitişte temizleme, dilim ve olay sırası ayrı senaryolarda denetlenir. |
| İzole konuk ve geri dönüş | Tam ortam ve yetki kaydı; özel politika etkinliği, etkinlik kapsamı ve kaldırma sonrası varsayılan doğrulaması. |

Ayrıntılı G1–G8 kabul maddeleri geçiş sözleşmesindedir. Bunlar çalışma planıdır; bir girdi dosyasıyla yapılan model deneyi yükleme veya geri dönüş kanıtı sayılamaz. İP3 özel çekirdek prototipini, daha sonraki kontrollü çalışma ise Linux A/B'yi ele alır.

<a name="bolum-7"></a>

## 7. Sınırlamalar ve yeniden üretim

- Yalnız üç bilinen temel girdi, iki arka plan seviyesi ve beş sabit faz denendi. Rastgele yük davranışı veya bütün fazların üst sınırı belirlenmedi.
- B150 her uzun işi ölçekler; gerçek çok çekirdekli sistem, I/O, karma yürütme maliyeti veya Linux işçi throughput'u ile eşit değildir.
- Değişmezlik testleri belirli dönüşümler için çalıştırıldı; bütün zaman kaydırmaları veya bütün geliş dizileri için ispat değildir.
- [2209/A önerisi](../basvuru/2209a/2209A_Burak_Sanli_Arastirma_Onerisi.pdf), §2 ve §3.1; [Hafta 7 yöntemi](../hafta7/teknik_rapor.md); [Hafta 8 arşivi](../../experiments/hafta8/2026-12-06-model/README.md).

| Arşiv öğesi | Bağımsız inceleme |
|---|---|
| base ve ham-izler.zip | İlk girdiyle dönüşümü kıyasla. Geliş ve CPU talebi dışında iş kimliği ve sınıfın değişmediğini kontrol et. |
| ozet.csv | Her özel satırı aynı input kimliğindeki RR4 satırıyla eşleştir. Özet ilk yanıt, bekleme ve hazır kuyruk farkını saklar. |
| kontroller.csv | T20 ve TERS satırlarının her aile ve her politika için birer kez bulunduğunu ve geçtiğini doğrula. |
| dayaniklilik.json | Uygunluk yalnız üç eşiğin aynı hücrede sağlanmasıyla geçer. En kötü üç fark farklı hücrelerden gelebilir. |
| manifest.json ve tests.txt | Kapsamı, kaynak ve çıktı karmalarını; birim testlerinin toplamını ve sonucunu kayda al. |

**İki hata ayıklama örneği.** (1) T20 izinde ilk 20 boş adımı kaldırdıktan sonra sıralı satırlarda seçim nedeni değişiyorsa girdi fazı mı, pencere indeksi mi, yoksa bekleme zamanı mı yanlış taşındı diye ayır. Yalnız toplam bitişe bakmak bu hatayı gizleyebilir. (2) P4, faz 15 ve 19 için aynı iş miktarıyla farklı kuyruk riski gösterdiğinde önce iki hücrenin RR4 referansını ve girdi adını kontrol et. Ardından en uzun hazır beklemenin ölçüldüğü tek görevi, izde yeniden giriş ve seçim olaylarına kadar takip et.

**Yeniden yürütme disiplini.** Önce mevcut arşiv doğrulanır. Yeni koşu farklı, henüz var olmayan bir dizine yazılır. Üretim zaman damgası yeni koşuda farklı olabilir; karşılaştırılacak nesne özet, karar, girdi ve ham iz içeriğidir. Tekrar doğrulama, Linux kernel ölçümü yapmaz.

```sh
make test
python3 scripts/run_week8_model.py --verify experiments/hafta8/2026-12-06-model
python3 scripts/run_week8_model.py --output /tmp/kernel-hafta8-yeni
python3 scripts/build_week8_academic.py
```


## Ek belgeler ve sunum

Bu sayfa araştırma sorusunu, yöntemi, bulguları ve sınırlamaları doğrudan içerir. Aşağıdaki belgeler arşiv incelemesi ve sunum için ayrıca erişilebilir:

- [Teknik rapor PDF](Burak_Sanli_Hafta8_Teknik_Rapor.pdf) · [Rapor kaynağı](teknik_rapor.md)
- [14 slaytlık PDF sunum](Burak_Sanli_Hafta8_CPU_Zamanlama.pdf) · [Sunum metni](sunum_metni.md)
- [Deney arşivi ve doğrulama dosyaları](../../experiments/hafta8/2026-12-06-model/README.md)
- [Hafta 9’a geçiş sözleşmesi](gecis_sozlesmesi.md)
