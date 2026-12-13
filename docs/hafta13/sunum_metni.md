# Hafta 13 · Sunum notları

**Model ile prototip arasındaki karşı örnekler**

Referans modelin zamanı ve P0 yardımcılarının karar anı nerede ayrışıyor?

[Teknik rapor](Burak_Sanli_Hafta13_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_13_Guncel_Sunum.pdf) · [Hafta sayfası](README.md)

## Slayt 02 · Aynı politika adı eşdeğerlik garantisi vermez

C modeli ve derlenmiş P0 C başlığı aynı araştırma sorusuna farklı soyutlamalarla yaklaşır.

- **Model:** Her 1 ms adımda görev ve bütçe kararları gözlenir.
- **Yardımcı:** Hazır kuyruk başları ve duruş olayları dışarıdan verilen girdi olarak değerlendirilir.

Hafta 13 iki yerel bileşeni karşılaştırır, çekirdek kancası yürütmez.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 03 · Her tanık ham izlerle eşleşiyor

İş CSV’si, adım izi ve görev özeti birlikte saklanır.

- **Tutarlılık:** Modelin toplam CPU talebini koruduğu ve varıştan önce göreve hizmet vermediği kontrol edilir.
- **Karşılaştırma:** Beklenen fark kümesi ve beş uyum örneği yeniden koşuda aynı sonuçla doğrulanır.

İzlerin varlığı, modelden çekirdeğe doğrudan çıkarım yapma izni vermez.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 04 · Dokuz koşulda dört ayrışma saptandı

Üç ailenin her birinde üç amaçlı senaryo vardır.

- **Uyum:** Beş koşulda modelden beklenen seçim ile yardımcı çıktı uyuştu.
- **Ayrışma:** Biri yeniden seçim, biri eşit yaş, ikisi pencere hesabıyla ilgili.

4/9, gerçek Linux olaylarının görülme sıklığı değildir.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 05 · Dilim ortasında geliş karar noktası yaratabilir

Modelde P0 bütçesi sıfırken arka plan t=9’da hazır olur.

- **Model izi:** Model, sürmekte olan dilimi yeniden değerlendirip arka plana geçer.
- **Yardımcı tanığı:** Aynı anda dispatch/stop verilmezse yordam çağrılmaz. Bu, senaryonun varsayımıdır.

Canlı Linux’un o anda kesip kesmeyeceği henüz gösterilmedi.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 06 · Eşit yaşta farklı bağ kuralları var

İki iş 31 model ms beklediğinde seçim sırası eşitliğe kalır.

- **Referans model:** Önceki biletli arka plan işini seçer.
- **P0 başlığı:** Eşit yaşta etkileşimli başı seçer; gerçekten daha yaşlı arka plan varsa öncelik ona geçer.

Bağ kuralı farkını canlı DSQ sırasındaki farkla karıştırma.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 07 · Geçmiş harcama ile aktif pencere ayrıdır

Pencere sınırını geçen bir dilimde iki ölçü aynı değeri taşımayabilir.

- **Örnek [18, 22):** Model ilk pencereye 2, ikinciye 2 model ms işler.
- **Aynı duruş girdisi:** P0 yardımcısı yalnız duruş anının ait olduğu penceredeki 2 ms kesişimi döndürür.

Bütün geçmiş tüketimle aktif tercih bütçesi ayrı adlandırılmalıdır.

[Slaytın dayanağı](../../docs/hafta13/README.md)

## Slayt 08 · G1–G8 tablosu kanıt seviyelerini ayırır

25 satırlık envanterin tamamı bu hafta canlı çalıştırılmış değildir.

- **Katmanlar:** Tarihsel konuk, taşınabilir sözleşme ve yerel karşılaştırma ayrı sınıflanır.
- **Eksik koşullar:** Henüz çalıştırılmamış satırlar açık bırakılır; varsayım veya arşiv kanıtı canlı sonuç yerine geçmez.

Hafta 14’ün 25 hücreli gerçek konuk deneyi bu envanterin bire bir tekrarı değildir.

[Slaytın dayanağı](../../docs/hafta13/kabul-matrisi.csv)

## Slayt 09 · Model ve prototip farkları ölçüm tasarımını belirler

Sonuçlar yeniden üretilebilir ve hangi davranışın nerede gözlenebildiğini gösterir.

- **Uygulama:** make week13-crosswalk gerçek C modelini ve yardımcı çağrılarını yeniden koşar.
- **Açık araştırma:** Canlı kanca sırası, duvar ve CPU saati ile süreç sonrasında kuyruk üyeliği ayrıca ölçülmeli.

Karar sözleşmesi açıklanır; eşdeğerlik iddiasında bulunulmaz.

[Slaytın dayanağı](../../docs/hafta13/README.md)
