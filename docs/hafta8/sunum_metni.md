# Hafta 8 — Sunum metni

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı**

[14 slaytlık sunum](Kernel_CPU_Hafta_08_Guncel_Sunum.pdf#page=13) · [Teknik rapor](teknik_rapor.md) · [Geçiş sözleşmesi](gecis_sozlesmesi.md)

## Slayt 1 — Gecikme Odaklı CPU Zamanlama

Hocam, bu hafta ikinci iş paketini faz değişimlerine ve daha ağır arka plan işine karşı bir dayanıklılık deneyiyle kapattım. Amaç yeni bir kazanan bulmaya çalışmak değildi. İyi görünen bir sonucun yük biraz değişince ne derece korunduğunu, sonra da modele ait hangi kuralların çekirdek prototipine taşınacağını göstereceğim.

## Slayt 2 — İP2'nin son sorusu: olumlu sonuç ne kadar dayanıklı?

Önceki hafta kalibrasyon ve sınama girdilerini ayırdım. Üç sınırın tamamını sağlayan ayar çıkmadı. Bu hafta aynı soruyu daha sistematik bozucu etkilerle sınadım. Bir yandan yalnız kısa işleri kaydırdım ve arka plan işini ağırlaştırdım. Diğer yandan bütün görevleri bir pencere kaydırarak ve CSV sırasını değiştirerek modelin değişmemesi gereken durumları denedim.

## Slayt 3 — Faz ve arka plan baskısı ayrı eksenler

Düzensiz periyot, dalga geçişi ve değişken arka plan olmak üzere üç başlangıç girdim var. Yalnız etkileşimli işe 0, 5, 10, 15 veya 19 model milisaniyesi ekliyorum. Böylece bütçe yenilemelerine ve uzun işlere göre çakışmaları değişiyor. İkinci eksende uzun işin CPU talebini 1,5 katına çıkarıp yukarı yuvarlıyorum. Kısa işin CPU ihtiyacı değişmiyor ve yeni iş eklenmiyor.

## Slayt 4 — 150 baskı koşusu ve 30 kontrol yürütüldü

Her dönüşümde RR4 ile dört özel politika var. Zaman dilimi her yerde dört, pencere yirmi model milisaniyesi. Üç aile, iki arka plan yükü ve beş kısa iş fazı; beş ayarla toplam 150 koşu. Ayrı kontrol deneyi, her ailede iki dönüşümü beş ayarla çalıştırdığı için 30 koşu daha üretir. Bunlar 180 deterministik koşu, bağımsız istatistiksel tekrar değil.

## Slayt 5 — Üç sınırın tamamı aynı hücrede aranıyor

Önce aynı girdi RR4 ile çalıştırılır ve her fark o hücreye göre hesaplanır. Kısa işlerin ilk yanıt P95'i ve ortalama toplam beklemesi kötüleşmemeli. Uzun işin en uzun hazır beklemesi en çok iki model milisaniyesi artabilir. Bu değerleri önceki haftadan aynen aldım. Gerçek Linux için başvuruda verdiğimiz mühendislik hedefleri farklıdır.

## Slayt 6 — Tam pencere kayması farklı bir deneydir

Burada kısa ve uzun işlerin hepsi birlikte yirmi milisaniye kayıyor. Baştaki yirmi milisaniye boş, sonrasında bütün zaman damgaları ve pencere indeksi aynı miktarda yer değiştiriyor. Bu farkı çıkarınca görev seçimi, bütçe ve nedenler aynı olmalı. On beş örneğin hepsinde aynı. Bu sonuç yalnız kısa işleri öteleyen baskı koşularında eşitlik beklememiz gerektiğini söylemiyor.

## Slayt 7 — CSV satır sırası kararları değiştirmedi

İkinci kontrolde iş kimliği, sınıfı, gelişi ve talebi değişmeden yalnız satırlar ters çevrildi. Görev raporlarını kimlik üzerinden eşleyip her iz adımını karşılaştırdım. On beş ters sıra testi ve on beş tam pencere testi geçti. Kayıt sayısı 540 CSV: her koşu bir girdi, bir görev özeti ve bir zaman çizelgesi. Ayrı hazır-liste yeniden oynatımı ile birlikte toplam 66 birim testi başarılı.

## Slayt 8 — Bütün hücreleri geçen ayar bulunmadı

Yeşil hücre üç sınırın birlikte sağlandığını gösteriyor. Turuncuda en az bir sınır aşıldı. En çok yeşili olan P4, otuz koşulun yirmisini geçti. P10 on beş, P0 on, P9 sıfır. Aynı iş ailesinin iki baskı seviyesindeki farklar grafikte de görülüyor. Bu sayıları başarı olasılığı olarak yorumlamıyorum.

## Slayt 9 — P4 en çok hücreyi geçti, ama aday olmadı

P4 modelin bazı hücrelerinde iyi, fakat en uzun hazır beklemeyi bazı girdilerde +5 milisaniye artırıyor. P10 ilk yanıt farkı açısından daha güçlü, ama arka plan farkı +11'e çıkıyor. P0 ilk yanıt P95'ini her hücrede düşürmüş olsa da en kötü toplam bekleme +16,267 ms. İlk yanıt, tamamlanmaya kadar geçen beklemeyi tek başına anlatmıyor.

## Slayt 10 — Yalnız faz kayması P4'ü sınırın dışına taşıdı

Düzensiz periyotta ağır arka plan seviyesi B150'ye bakıyorum. P4 için kısa iş fazı 15 olduğunda RR4 farkı eksi bir milisaniye. Fazı 19'a taşıyınca aynı fark artı üçe çıkıyor. Toplam CPU talebi ve son model bitişi iki koşulda da 389 milisaniye. İş miktarı aynı kaldığı halde pencere çevresindeki sıra değişti. P10'un iki ayrı fazda artı 11 göstermesi de mutlak beklemelerin eşit olduğu anlamına gelmiyor.

## Slayt 11 — P0 yalnız uygulama referansı olarak devrediliyor

Başvurudaki P0 dört milisaniye dilim, yirmi milisaniye pencere, sekiz milisaniye bütçe ve yirmi milisaniye yaş eşiği. Onu izlenebilir başlangıç noktası olarak taşıyorum. P4 veya P10'a geçmiyorum; ikisi de bazı girdilerde sınırı aştı. P0'ı da kazanan veya çekirdekte optimum diye sunmuyorum.

## Slayt 12 — Çekirdeğe geçişte model kararları gözlenebilir olmalı

Geçiş sözleşmesinde sekiz kabul maddesi var. Örneğin kapsam dışındaki süreçte politika işlemi gerçekleşmemeli; çalışmanın CPU süresi ile hazır sırada geçen zaman farklı sayaçlar olmalı. Sıfır bütçe ve yaşlandırma için ayrı örnekler gerekir. Yükleme, kapsam ve geri dönüş kanıtı model çıktısından ayrı tutulmalı. Bunların uygulandığını bu hafta iddia etmiyorum.

## Slayt 13 — Bu deneyin sonucunu Linux'a genellemiyorum

Üç sabit temel girdi ve beş faz bütün iş yüklerini temsil etmez. CPU tek, bağlam maliyeti yok ve arka plan sonucu işçi çıktı üretimi değil. Çekirdekte gerçek karşılaştırmadan önce güvenli konuk ve geri dönüş doğrulaması şart. Eksik izin veya uygun olmayan çekirdek saha sonucu değil, takip edilecek blokajdır.

## Slayt 14 — İP2 kapanışı: kanıt ve sınır aynı arşivde

180 koşu, ham veriler, karar dosyası ve 66 test kaydı depoda. İP2'yi yeni bir kazanan seçmeden kapatıyorum. Bir sonraki aşamaya P0 referansını ve hangi olay kayıtlarının doğrulanması gerektiğini gösteren sözleşmeyi taşıyorum. Canlı gösterimde arşivin tekrar doğrulanmasını ve P4'ün faz 15 ile 19 arasındaki geçişini açabilirim.
