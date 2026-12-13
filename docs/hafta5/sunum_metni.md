# Hafta 5 — Sunum metni

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · 6 Aralık 2026 UTC**  
[14 slaytlık PDF](Kernel_CPU_Hafta_05_Guncel_Sunum.pdf#page=14) · [Teknik rapor](teknik_rapor.md)

## Slayt 1 — Gecikme Odaklı CPU Zamanlama

Hocam, bu hafta araştırma önerisindeki ikinci iş paketinin açılışını yaptım. Üç yeni iş yükünde C referans modelini sınadım. Bir ayarın ortalama ilk yanıtı iyileştirmesi, aynı işlerin toplam beklemesini azalttığı anlamına gelmiyor. Bunu iki sayıyla değil, seçimin gerçekleştiği model adımına kadar geri izleyerek göstereceğim. Model sonuçlarıyla Linux ölçüm düzeneğinin kontrolünü ayrı sunacağım.

## Slayt 2 — İP2, model kurallarını ve sınırlarını inceler

Başvuruda 5–8. haftalar modelin ve sınır koşullarının genişletilmesine ayrılmış. Önceki pilotun parametre tasarımını korudum, fakat girişleri değiştirdim. Hafta 3'ün 30 koşusu ayrı arşivde duruyor ve bugünkü sayıya katılmıyor. Bu hafta üç yeni yük için üretilen 30 koşunun izlerini denetledim. İP2'nin tamamı bitmiş demiyorum; bu hafta deney setini ve doğrulama temelini genişlettim.

## Slayt 3 — Bir model adımında hangi karar verilir?

Model zamanı t'ye geldiğinde önce pencere sınırını, sonra yeni gelişleri inceliyorum. Bir görev bitmişse çıkar; dilimi biten iş kuyruğa yeniden girer. Bütçe sıfırsa ve arka plan hazırsa çalışan bir etkileşimli görev yeniden seçime girer. Yeni seçimde yaşlandırma önceliklidir. Yaşı yeterli bir iş yoksa bütçeye bağlı sınıf tercihi devreye girer. Son sırada FIFO var. Önemli ayrıntı: yaş eşik kontrolü seçim anında yapılır. Bir işin bekleme süresi eşiği aştı diye mevcut dilimi otomatik kesmiyorum.

## Slayt 4 — İlk yanıt ile toplam bekleme farklıdır

Bir görevin saatini üç yerde okuyorum: geliş, ilk adım ve bitiş. İlk yanıt ilk adıma kadar geçen süre. Toplam beklemeyi bitişten geliş ve CPU talebini çıkararak hesaplıyorum. İş bir kez başladıktan sonra yeniden bekleyebilir. Arka plan için en uzun hazır beklemeyi ayrı gösteriyorum. P95 yakın sıra yöntemiyle elde ediliyor; bu yüklerde 8 ya da 12 kısa iş olduğu için sayısal olarak maksimuma denk geliyor. Linux A/A grafiğindeki P95 ise gerçek duvar saati ve farklı bir işlem tanımı kullanıyor.

## Slayt 5 — Üç yeni aile farklı sıra baskıları oluşturur

Eşzamanlı ailede her iş t=0'da geliyor. Kimlik ve sıra eşitliklerinin nasıl çözüldüğünü görmek için uygun. Seyrek ailede kısa işler 11 model milisaniyesinde bir geliyor; bazı anlarda CPU'da hazır iş yok. Kümeli ailede kısa işler dörderli üç dalga oluşturuyor ve son dalga 40 ms bütçe sınırına denk geliyor. Bu hafta ailelerin hepsi karma. Başvurudaki saf arka plan Linux deneyi bu koşuların içinde değil.

## Slayt 6 — Yedi ayar, üç eşleşen RR dilimi

P0 dört milisaniye dilim, sekiz milisaniye tercih bütçesi ve yirmi milisaniye yaşlandırma eşiği kullanıyor. Diğer her ayarda yalnız bir parametre değişiyor; pencere daima yirmi. Örneğin P1, RR4 ile değil RR2 ile kıyaslanıyor, çünkü dilimi iki milisaniye. Üç yükte yedi politika ve üç RR dilimi, 21 artı 9 koşu üretir. Bunlar deterministik; aynı girdiyi çalıştırarak bağımsız örnek veya güven aralığı elde etmiyoruz.

## Slayt 7 — Her koşuda model kararları yeniden oynatıldı

C programı iz üretirken Python, hazır işleri açık bir sırada tutarak aynı yükü ayrı biçimde yeniden oynatıyor. Seçilen görev, neden ve sayaçla beraber karşılaştırılıyor. Bir görev gelişinden önce çalıştıysa veya toplam CPU adımı girdideki talebe eşit değilse veri geçersiz. Dört yeni test, yanlış seçim nedeni veya bekleme değerinin reddini de kapsıyor. Depoda toplam 49 test başarılı; kaynak ve veri karmaları manifestte.

## Slayt 8 — İlk yanıt ve bekleme her yükte birlikte değişmedi

Grafiğin sıfır çizgisi aynı zaman dilimine sahip RR. Sıfırın altı daha kısa model süreleri, üstü daha uzun süreleri gösterir. Eşzamanlı yükte P0 ilk yanıtı 25'ten 18,125 milisaniyeye düşürdü; seyrek yükte fark 1,75'ten 1,25'e. Kümeli P3 kırılma örneği: RR4'e göre ilk yanıt yaklaşık 4,167 ve toplam bekleme 20,417 milisaniye arttı. Buna rağmen en uzun arka plan hazır beklemesi iki milisaniye azaldı. Tek bir ölçüte bakarak ayar seçersem bu değiş tokuşu kaçırırım.

## Slayt 9 — Kümeli yükte ortalama iyileşirken uç yanıt arttı

RR4'te yaklaşık 15,833 olan ortalama ilk yanıt P0'da 13,750 milisaniye. Buna karşılık toplam bekleme hafifçe, 15,917'ye, uç yanıt ise 23'ten 27'ye çıkıyor. P5, P0'a göre ilk yanıtı 12,250'ye ve P95'i 19'a indiriyor, ama toplam bekleme 19,667'ye çıkıyor. P4 bu yükte iki ortalamayı da azaltıyor; başka bir yükte aynı sonucun veya çekirdekte kazancın garantisi yok.

## Slayt 10 — 20 ms yaş eşiği, 32 ms ilk yanıtı engellemedi

Önce 8. milisaniyeye bakalım. Görev 7'nin işi kalmışken bütçe bitti ve hazır bir arka plan görevine geçildi. 20'de sayaç yenileniyor, ama 20 milisaniyedir hazır görev 4 önce seçiliyor. 32'de bütçe yine sıfır. Buna rağmen görev 12 yaşlandırmayla ilk çalışmasını alıyor. Görev t=0'da geldiği için ilk yanıt 32 milisaniye. Eşiğin katı bir gecikme sınırı olmadığını ve bütçenin katı CPU kotası olmadığını aynı izde görebiliyoruz.

## Slayt 11 — İlk yanıtı sıfır olan iş sekiz milisaniye bekledi

Seyrek P3'te görev 12 t=31'de gelir ve hemen çalışır. İlk milisaniyede bütçe biter, görevin bir milisaniyelik işi kalır. Arka plan görevi seçildikten sonra 12 numara ancak t=40'ta döner ve t=41'de tamamlanır. İlk yanıt sıfır, toplam bekleme 41 eksi 31 eksi 2, yani 8 milisaniye. P0'daki aynı görev hemen başlıyor ve kesilmeden tamamlanıyor. Ayrıca t=53'te P3, hiç hazır arka plan yokken sıfır bütçeli etkileşimli görevi boş bırakmıyor.

## Slayt 12 — Model, gerçek Linux performansını ölçmez

Modelde bağlam değiştirmeye maliyet vermiyoruz, CPU tek ve I/O yok. Bu yüzden bir model ayarı için gördüğümüz farkı Linux'a taşıyamayız. Sonraki adım geliş fazını pencere sınırına göre kaydırıp aynı girdiyi farklı yoğunluklarda sınamak. Çekirdek ana deneyinden önce uygun konukta özel politikanın yüklenmesi, kapsamı ve geri dönüş işlemi ayrı doğrulanmalı. Gerçek Linux hedeflerini ancak uygun A/B deneyiyle test edebiliriz.

## Slayt 13 — Ek A · Aynı Linux politikasında farklar görüldü

Bu veri model pilotunun parçası değil. A ile B aynı SCHED_OTHER politikasının iki etiketidir. Altı çiftte üç AB ve üç BA var. On iki pencerenin her birinde 25 iş tamamlandı. 300 iş kaydı var, ama farkları altı çift üzerinde hesaplıyorum. Yanıt P95 farklarının her iki işareti aldığına dikkat edin. Buradaki medyan, özel bir politikanın etkisi değil; aynı Linux profiliyle ölçüm tekrarlarının ne kadar değişebildiğinin örneği.

## Slayt 14 — Model, sınırlarını izlerle birlikte belgeliyor

Özetle üç yeni yük, 21 politika, 9 eşleşen RR referansı ve adım düzeyinde doğrulama kaydını arşivledim. Modelin sunduğu asıl kanıt, bir ayarın nasıl davrandığını izde açıklayabilmek. Tek bir ortalama, toplam bekleme ve arka plan ilerlemesinin yerine geçmiyor. Raporda komutlar, veri yolları ve olumsuz sonuçlar var. Canlı gösterimde önce model doğrulayıcısını çalıştırıp sonra eşzamanlı P0'ın 8, 20 ve 32. milisaniyelerini gösterebilirim.
