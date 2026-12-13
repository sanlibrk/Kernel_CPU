# Hafta 12: Sunum metni

**P0 karar sözleşmesinin sınır denetimi**

Prototipin kullandığı C başlığının eşik ve pencere davranışları, bağımsız beklenen sonuçla karşılaştırıldı.

[Sunum](Kernel_CPU_Hafta_12_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_12_Akademik_Rapor.pdf)

## Slayt 02: P0 yardımcıları sınırda tutarlı mı?

Derlenen bileşen, çekirdek prototipinin kullandığı gerçek p0_contract.h dosyasıdır.

- **Uygulama:** İnce bir C uyarlayıcı, yardımcıları GCC ile kullanıcı alanı kitaplığına aktarır.
- **Beklenen değer:** Bağımsız denetleyici seçimi, neden kodunu, kesişimi ve bütçeyi ayrı hesaplar.

Taşınabilir başlık testi, canlı BPF kancası testi sayılmaz.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 03: İki hazır baş için öncelik kararı

Yaş eşiği ve bütçe, kuyrukların boş ya da dolu olmasına göre farklı sonuçlar üretir.

- **Yaşlandırma:** İki baş varsa eşiğe ulaşmış en yaşlı görev; eşitlikte etkileşimli baş.
- **Tek baş veya boş sıra:** Tek hazır sınıf, kalan bütçe sıfır olsa da seçilebilir. Boş seçim neden alanını değiştirmemelidir.

Görev seçimi kadar seçimin gerekçesi de denetlenir.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 04: Bütçe sıfırın altına inmez

P0’da tercih bütçesi 8 ms; nümerik sınır değerleri ns olarak sınandı.

- **Doyurma:** Harcanan bütçeyi aştığında kalan tercih sıfırdır.
- **Uç değerler:** B−1, B, B+1 ve UINT64_MAX çevresi girdi olarak denendi.

Yardımcıdaki doyurma, canlı callback birikiminde taşma olmadığını kanıtlamaz.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 05: Tam sınırda duruş yeni pencereye yazılmaz

Başlama ve bitişten yalnız duruşun bulunduğu pencereyle kesişim döner.

- **Örnek:** [19.999.990, 20.000.000) ns eski pencerededir; yeni pencereye katkı 0 ns.
- **Geçersiz aralık:** Boş veya ters aralık da 0 döner. Bu, toplam geçmiş CPU zamanından farklı bir ölçüdür.

Tam sınır, bir nanosaniyelik hatayı görünür kılar.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 06: 1.632 karşılaştırmanın tamamı eşleşti

Bir satır bir doğrulama vakasıdır; fonksiyon çağrısı veya çekirdek senaryosu değildir.

- **Karar denetimi:** 900 seçim/neden ve 9 kalan bütçe satırı karşılaştırıldı.
- **Kesişim denetimi:** 576 giriş/çıkış ve 147 pencereye hizalı öteleme kontrolü gerçekleştirildi.

Ayrı kontrol ailelerinin toplamı 1.632 karşılaştırmadır.

[Slaytın kaynağı](../../experiments/hafta12/2026-12-13-local/summary.json)

## Slayt 07: Sekiz kasıtlı hata derlenip yakalandı

Geçici başlık kopyaları değiştirilir; gerçek politika koduna dokunulmaz.

- **Bozulmalar:** Tam eşik davranışı, eşit yaş, doyurma, boş/tek baş ve pencere kenarı gibi farklı kurallar bozuldu.
- **Kabul şartı:** Saptama sayılması için mutant derlenmeli ve denetleyici somut farklı çıktı göstermelidir.

8/8 saptama, bu seçilmiş hata ailesi için duyarlılık kanıtıdır.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 08: Beklenen değer derlenen başlıktan gelmez

Yerel C ikilisi gerçek politika başlığını kullanır; beklenen sonuç Python tarafında üretilir.

- **Ayrı kaynak:** Zaman sabitleri ve sınıf kuralları sözleşmeden alınır, C çıktısına bakılarak yuvarlanmaz.
- **Karşılaştırma:** Her satırda çağrı girdileri, beklenen ve gözlenen karar veya muhasebe sonucu eşleştirilir.

Bu ayrım sağlayıcı ile denetleyicinin aynı hatayı paylaşma riskini azaltır.

[Slaytın kaynağı](../../scripts/run_week12_contract.py)

## Slayt 09: Yokluk ve sıfır aynı yaş değildir

Sayısal sıfır hazır bir başın beklemediğini, UINT64_MAX ise baş bulunmadığını belirtir.

- **İki boş sıra:** Seçim yoktur ve neden değişkeni olduğu gibi kalır. Seçim fonksiyonu yeni bir gözlem üretmez.
- **Bir hazır sıra:** Hazır sınıf diğerinin yokluğu nedeniyle seçilir. Gözlenen neden, bütçeyle tercih edilmesinden farklıdır.

Yokluk değerini normal yaş gibi sıralamak yanlış politika sonucu üretir.

[Slaytın kaynağı](../../src/hafta9/p0_contract.h)

## Slayt 10: Doğru sınıf, yanlış nedenle seçilebilir

Mutasyonlardan biri tek sınıf varken aynı sınıfı seçip gerekçeyi değiştirdi.

- **Somut giriş:** Etkileşimli bekleme 0, arka plan başı yok, harcama 0 iken sınıf 0 korunuyor.
- **Gözlenen fark:** Neden 8 yerine 6 döndü; bu bozulma 81 satırda ayrıştı.

Sadece seçimi denetlemek, bu yanlış muhasebe/anlatım işaretini kaçırır.

[Slaytın kaynağı](../../experiments/hafta12/2026-12-13-local/mutations.json)

## Slayt 11: Öteleme kontrolü kapsam artırır, evrensel ispat değil

Belirli aralıklar tam pencere katlarıyla ötelenerek aynı kesişim beklendi.

- **Kontrol boyutları:** 7×7 aralık, üç öteleme; iki çağrının çıktı ilişkisi kaydedilir.
- **Eksik kapsam:** BPF kancası sırası, canlı sayaç taşması ve görev CPU saati bu yerel kontrolün girdisi değildir.

İlişkisel sınama ile bağımsız beklenen değer testi farklı hata türlerine bakar.

[Slaytın kaynağı](../../experiments/hafta12/2026-12-13-local/cases.csv)

## Slayt 12: Ham tablo gözleneni ve bekleneni birlikte saklar

Yeniden üretimde karşılaştırma satırları arşivle bayt düzeyinde doğrulanır.

- **Sonuç tablosu:** Girdi, beklenen, gerçek değer ve başarı ayrı sütunlar olarak korunur.
- **Mutasyon kaydı:** Her bozulma için ilk ayrışan girdi ve ayrışan satır sayısı saklanır.

Kullanıcı alanı testini yerel derleyiciyle yeniden çalıştırmak yeterlidir.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 13: G3–G5’in taşınabilir sınırları doğrulandı

Pencere, bütçe ve sınıf seçiminin saf C tarafı daha güçlü biçimde sınandı.

- **Aidiyet:** Geçen kontroller, gerçek DSQ sırası veya callback zamanlamasına taşınamaz.
- **Sonraki adım:** Model ve yardımcıyı aynı gözlenebilir olaylarla karşılaştır, farklı davranışların tanıklarını çıkar.

make week12-contract yeni bir sonuç dizini üretir.

[Slaytın kaynağı](../../docs/hafta12/README.md)

## Slayt 14: Kanıt, kapsam ve yeniden üretim

Derlenmiş taşınabilir C sözleşmesi

- **Doğrulanan:** 1.632 satırda beklenen–gözlenen uyum ve sekiz derlenebilir hata için falsifikasyon.
- **Sınır:** Canlı BPF callback’i veya DSQ olay sırası ölçülmedi.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta12/README.md)
