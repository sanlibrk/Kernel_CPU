# Hafta 13: Sunum metni

**Model ile prototip arasındaki karşı örnekler**

Referans modelin zamanı ve P0 yardımcılarının karar anı nerede ayrışıyor?

[Sunum](Kernel_CPU_Hafta_13_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_13_Akademik_Rapor.pdf)

## Slayt 02: Aynı politika adı eşdeğerlik garantisi vermez

C modeli ve derlenmiş P0 C başlığı aynı araştırma sorusuna farklı soyutlamalarla yaklaşır.

- **Model:** Her 1 ms adımda görev ve bütçe kararları gözlenir.
- **Yardımcı:** Hazır kuyruk başları ve duruş olayları dışarıdan verilen girdi olarak değerlendirilir.

Hafta 13 iki yerel bileşeni karşılaştırır, çekirdek kancası yürütmez.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 03: Her tanık ham izlerle eşleşiyor

İş CSV’si, adım izi ve görev özeti birlikte saklanır.

- **Tutarlılık:** Modelin toplam CPU talebini koruduğu ve varıştan önce göreve hizmet vermediği kontrol edilir.
- **Karşılaştırma:** Beklenen fark kümesi ve beş uyum örneği yeniden koşuda aynı sonuçla doğrulanır.

İzlerin varlığı, modelden çekirdeğe doğrudan çıkarım yapma izni vermez.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 04: Dokuz koşulda dört ayrışma saptandı

Üç ailenin her birinde üç amaçlı senaryo vardır.

- **Uyum:** Beş koşulda modelden beklenen seçim ile yardımcı çıktı uyuştu.
- **Ayrışma:** Biri yeniden seçim, biri eşit yaş, ikisi pencere hesabıyla ilgili.

4/9, gerçek Linux olaylarının görülme sıklığı değildir.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 05: Dilim ortasında geliş karar noktası yaratabilir

Modelde P0 bütçesi sıfırken arka plan t=9’da hazır olur.

- **Model izi:** Model, sürmekte olan dilimi yeniden değerlendirip arka plana geçer.
- **Yardımcı tanığı:** Aynı anda dispatch/stop verilmezse yordam çağrılmaz. Bu, senaryonun varsayımıdır.

Canlı Linux’un o anda kesip kesmeyeceği henüz gösterilmedi.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 06: Eşit yaşta farklı bağ kuralları var

İki iş 31 model ms beklediğinde seçim sırası eşitliğe kalır.

- **Referans model:** Önceki biletli arka plan işini seçer.
- **P0 başlığı:** Eşit yaşta etkileşimli başı seçer; gerçekten daha yaşlı arka plan varsa öncelik ona geçer.

Bağ kuralı farkını canlı DSQ sırasındaki farkla karıştırma.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 07: Geçmiş harcama ile aktif pencere ayrıdır

Pencere sınırını geçen bir dilimde iki ölçü aynı değeri taşımayabilir.

- **Örnek [18, 22):** Model ilk pencereye 2, ikinciye 2 model ms işler.
- **Aynı duruş girdisi:** P0 yardımcısı yalnız duruş anının ait olduğu penceredeki 2 ms kesişimi döndürür.

Bütün geçmiş tüketimle aktif tercih bütçesi ayrı adlandırılmalıdır.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 08: Fark testi iki ayrı olay sözlüğünü çevirir

Modelin zaman çizelgesi 1 ms’lik adımlar, P0 başlığının girdileri ise açık bekleme/süre değerleridir.

- **Model kanıtı:** Geliş, seçim, iş kimliği ve CPU tamamlama tam adım izinden okunur.
- **Yardımcı kanıtı:** Sınıf başları ve olay zamanı vaka dosyasında tanımlanır; bunlar çekirdekten ölçülmüş kanca zamanları değildir.

Girdi eşlemesi açıklanmadan iki sayı doğrudan kıyaslanamaz.

[Slaytın kaynağı](../../scripts/run_week13_crosswalk.py)

## Slayt 09: Olumlu kontroller ayrışmanın nedenini daraltır

Dokuz amaçlı vakanın beşi uyum, dördü ayrışmadır.

- **Olay yokluğu:** Dilim sınırı veya görev bitişi açıkça verildiğinde iki taraf arka planda birleşir.
- **Eşitlik ve aralık:** Sıra kimlikleri çevrilince veya yaş gerçekten farklıysa seçim birleşebilir; tek pencere aralığında muhasebe eşleşir.

Fark yalnız nicel bir tablo değil, önkoşulu denetlenmiş tanı vakasıdır.

[Slaytın kaynağı](../../experiments/hafta13/2026-12-13-local/witnesses.json)

## Slayt 10: Bir t=9 tanığı için canlı kanıt nasıl olur?

Mevcut tanıkta t=9, modelin geliş anı ve soyut yardımcıda çağrı verilmeyen noktadır.

- **Sonraki ölçüm:** Aynı görevi wakeup, dispatch, running ve stop kayıtlarında kimlik ve monoton saatle eşleştir.
- **Açık soru:** İlk dispatch gecikmesi ile kesilme nedeni ayrılmalı. Eksik olay için ölçüm kapsamı ve belirsizlik kaydedilmeli.

Bugünkü yerel tanık, Linux’un t=9’da nasıl davranacağını tahmin etmez.

[Slaytın kaynağı](../../docs/hafta8/gecis_sozlesmesi.md)

## Slayt 11: Üç farklı “25” sayımı birbirine çevrilmez

Hafta 13 envanteri, bir kabul planındaki farklı düzeydeki kanıtları tutar.

- **Satırın kimliği:** Beklenen özellik, test katmanı, ham kaynak ve “çalıştırılmadı” gibi sınırlamalar ayrı alanlardır.
- **Sonraki deney:** Hafta 14’ün 25 hücresi nice profili ile yaşam döngüsü aşamasının çaprazıdır; bu satırları bire bir yerine getirmez.

Sayım aynı olsa bile deney birimi ve kanıt kapsamı farklıdır.

[Slaytın kaynağı](../../docs/hafta13/kabul-matrisi.csv)

## Slayt 12: G1–G8 tablosu kanıt seviyelerini ayırır

25 satırlık envanterin tamamı bu hafta canlı çalıştırılmış değildir.

- **Katmanlar:** Tarihsel konuk, taşınabilir sözleşme ve yerel karşılaştırma ayrı sınıflanır.
- **Eksik koşullar:** Henüz çalıştırılmamış satırlar açık bırakılır; varsayım veya arşiv kanıtı canlı sonuç yerine geçmez.

Hafta 14’ün 25 hücreli gerçek konuk deneyi bu envanterin bire bir tekrarı değildir.

[Slaytın kaynağı](../../docs/hafta13/kabul-matrisi.csv)

## Slayt 13: Model ve prototip farkları ölçüm tasarımını belirler

Sonuçlar yeniden üretilebilir ve hangi davranışın nerede gözlenebildiğini gösterir.

- **Uygulama:** make week13-crosswalk gerçek C modelini ve yardımcı çağrılarını yeniden koşar.
- **Açık araştırma:** Canlı kanca sırası, duvar ve CPU saati ile süreç sonrasında kuyruk üyeliği ayrıca ölçülmeli.

Karar sözleşmesi açıklanır; eşdeğerlik iddiasında bulunulmaz.

[Slaytın kaynağı](../../docs/hafta13/README.md)

## Slayt 14: Kanıt, kapsam ve yeniden üretim

Yerel model–yardımcı karşı örnekleri

- **Doğrulanan:** Dokuz amaçlı tanık; beş uyum ve dört farklılaşma. G1–G8 envanteri ayrı.
- **Sınır:** Envanterin 25 satırı 25 canlı çekirdek testi anlamına gelmez.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta13/README.md)
