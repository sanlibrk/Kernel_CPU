# Hafta 12 · Sunum notları

**P0 karar sözleşmesinin sınır denetimi**

Prototipin kullandığı C başlığının eşik ve pencere davranışları, bağımsız beklenen sonuçla karşılaştırıldı.

[Teknik rapor](Burak_Sanli_Hafta12_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_12_Guncel_Sunum.pdf) · [Hafta sayfası](README.md)

## Slayt 02 · P0 yardımcıları sınırda tutarlı mı?

Derlenen bileşen, çekirdek prototipinin kullandığı gerçek p0_contract.h dosyasıdır.

- **Uygulama:** İnce bir C uyarlayıcı, yardımcıları GCC ile kullanıcı alanı kitaplığına aktarır.
- **Beklenen değer:** Bağımsız denetleyici seçimi, neden kodunu, kesişimi ve bütçeyi ayrı hesaplar.

Taşınabilir başlık testi, canlı BPF kancası testi sayılmaz.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 03 · İki hazır baş için öncelik kararı

Yaş eşiği ve bütçe, kuyrukların boş ya da dolu olmasına göre farklı sonuçlar üretir.

- **Yaşlandırma:** İki baş varsa eşiğe ulaşmış en yaşlı görev; eşitlikte etkileşimli baş.
- **Tek baş veya boş sıra:** Tek hazır sınıf, kalan bütçe sıfır olsa da seçilebilir. Boş seçim neden alanını değiştirmemelidir.

Görev seçimi kadar seçimin gerekçesi de denetlenir.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 04 · Bütçe sıfırın altına inmez

P0’da tercih bütçesi 8 ms; nümerik sınır değerleri ns olarak sınandı.

- **Doyurma:** Harcanan bütçeyi aştığında kalan tercih sıfırdır.
- **Uç değerler:** B−1, B, B+1 ve UINT64_MAX çevresi girdi olarak denendi.

Yardımcıdaki doyurma, canlı callback birikiminde taşma olmadığını kanıtlamaz.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 05 · Tam sınırda duruş yeni pencereye yazılmaz

Başlama ve bitişten yalnız duruşun bulunduğu pencereyle kesişim döner.

- **Örnek:** [19.999.990, 20.000.000) ns eski pencerededir; yeni pencereye katkı 0 ns.
- **Geçersiz aralık:** Boş veya ters aralık da 0 döner. Bu, toplam geçmiş CPU zamanından farklı bir ölçüdür.

Tam sınır, bir nanosaniyelik hatayı görünür kılar.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 06 · 1.632 karşılaştırmanın tamamı eşleşti

Bir satır bir doğrulama vakasıdır; fonksiyon çağrısı veya çekirdek senaryosu değildir.

- **Karar denetimi:** 900 seçim/neden ve 9 kalan bütçe satırı karşılaştırıldı.
- **Kesişim denetimi:** 576 giriş/çıkış ve 147 pencereye hizalı öteleme kontrolü gerçekleştirildi.

Ayrı kontrol ailelerinin toplamı 1.632 karşılaştırmadır.

[Slaytın dayanağı](../../experiments/hafta12/2026-12-13-local/summary.json)

## Slayt 07 · Sekiz kasıtlı hata derlenip yakalandı

Geçici başlık kopyaları değiştirilir; gerçek politika koduna dokunulmaz.

- **Bozulmalar:** Tam eşik davranışı, eşit yaş, doyurma, boş/tek baş ve pencere kenarı gibi farklı kurallar bozuldu.
- **Kabul şartı:** Saptama sayılması için mutant derlenmeli ve denetleyici somut farklı çıktı göstermelidir.

8/8 saptama, bu seçilmiş hata ailesi için duyarlılık kanıtıdır.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 08 · Ham tablo gözleneni ve bekleneni birlikte saklar

Yeniden üretimde karşılaştırma satırları arşivle bayt düzeyinde doğrulanır.

- **Sonuç tablosu:** Girdi, beklenen, gerçek değer ve başarı ayrı sütunlar olarak korunur.
- **Mutasyon kaydı:** Her bozulma için ilk ayrışan girdi ve ayrışan satır sayısı saklanır.

Kullanıcı alanı testini yerel derleyiciyle yeniden çalıştırmak yeterlidir.

[Slaytın dayanağı](../../docs/hafta12/README.md)

## Slayt 09 · G3–G5’in taşınabilir sınırları doğrulandı

Pencere, bütçe ve sınıf seçiminin saf C tarafı daha güçlü biçimde sınandı.

- **Aidiyet:** Geçen kontroller, gerçek DSQ sırası veya callback zamanlamasına taşınamaz.
- **Sonraki adım:** Model ve yardımcıyı aynı gözlenebilir olaylarla karşılaştır, farklı davranışların tanıklarını çıkar.

make week12-contract yeni bir sonuç dizini üretir.

[Slaytın dayanağı](../../docs/hafta12/README.md)
