# Hafta 15: Eşlenmiş ölçüm pilotu ve A/B kabul sözleşmesi

[Akademik Rapor](Kernel_CPU_Hafta_15_Akademik_Rapor.pdf) · [Sunum](Kernel_CPU_Hafta_15_Guncel_Sunum.pdf) · [Sunum metni](sunum_metni.md) · [Çalıştırma rehberi](../hafta11-15-calistirma.md)

**Bireysel bitirme çalışması · CPU zamanlama · Burak Şanlı · Harran Üniversitesi**
**Aşama:** İP4, kontrollü karşılaştırma öncesi ölçüm pilotu.

[Haftalık belgeler](../README.md) · [Öneri](../basvuru/2209a/README.md) · [A/A protokolü](pilot_protokolu.json) · [Ham ölçüm ve özet](../../experiments/hafta15/2026-12-13-stock-aa/README.md)

## 1. Dönem Sonu Sunumu · 1–15. haftalar

**[PowerPoint](1-donem-sonu/210504018_BurakSanli_CPU.pptx) · [PDF](1-donem-sonu/210504018_BurakSanli_CPU.pdf)** · [Linux terminal kaydı](1-donem-sonu/terminal-ciktisi.txt) · [Konuk deneyi betiği](1-donem-sonu/guest-init.sh)

Tek sunum, 15 slayt. x86-64 işlemcinin algılanması ve sürücülerinden Linux zamanlama prototipine, ölçüm yöntemine ve A/B pilotuna uzanır. PowerPoint, yaklaşık 10,5 dakikalık konuşmacı notları içerir.

Terminal kaydı, 17 Aralık 2026'da QEMU q35/TCG üzerinde Linux `7.0.0-14-generic` ve iki x86-64 sanal CPU ile alındı. İlk `dmesg` satırındaki ters eğik çizgi, komutun değil günlük etiketinin parçasıdır. Deney, fiziksel CPU topolojisini veya geçiş gecikmesini ölçmez. [A/B zamanlama ham kanıtı](../../experiments/hafta15/2026-12-13-guest/) ayrı bir deneydir.

## Araştırma sorusu ve kanıt sınırı

Aynı varsayılan Linux zamanlayıcısı, aynı CPU ve aynı iş yüküyle tekrar çalıştırıldığında ön plan uyanma gecikmesi ve arka plan ilerlemesi çiftler arasında ne kadar oynuyor? Ölçüm aracı, gecikme yüzdeliğiyle birlikte tamamlanamayan işleri de kaydederek sonraki karşılaştırma için kullanılabilir mi?

Bu haftanın ilk ölçümü **A/A**: her iki kol aynı ayrıcalıksız `SCHED_OTHER` çalıştırması. Etiketler yalnızca koşu sırasını dengeler. Bu ölçümde P0 bağlanmadı ve ana sistemin politikası değiştirilmedi. Model çalıştırması değil; ama aynı konukta varsayılan Linux–P0 A/B deneyi de değil. Hafta 5’teki altı A/A çiftiyle ham veriler birleştirilmedi: profil ve ortam aynı sayılmadı.

## Sabitlenen yöntem

| Alan | Değer | Gerekçe |
|---|---|---|
| Kol / eşleme | Aynı CPU’ya sabitlenen iki ardışık stok koşu | Aynı çiftte ortam ve profil eşit; zaman içinde kalan değişim ölçülebilir. |
| Koşu sırası | 16 çift, tohum 1502209: 8 AB ve 8 BA | Etiketin birinci veya ikinci konumda olma sayısı eşitlenir. |
| Isınma | Başta iki koşu, arşivde ayrı | Protokol denetiminde görülür, karşılaştırma özetinde sayılmaz. |
| Ölçüm penceresi | 1.000 ms, her 10 ms’de bir istek | Kol başına 100 planlı istek; P95 az gözlemle maksimuma dönüşmesin. |
| İş talebi | Ön plan 2.000 yineleme, iki arka plan işçisi birim başına 4.000 yineleme | İki metrik aynı iş profili altında birlikte elde edilir. |
| Ölçüm | Tek çekirdek yakınlığı; sabit monoton pencere | Duvar saati ayarı gecikme hesabına girmez. İşçilerin bitişi pencereye göre kesilir. |

Profil ve sıralama koşudan önce yerel dosyada sabitlendi. Manifestte protokol, ölçüm aracı ve çözümleyici SHA-256 değerleri bulunur. Protokol, herkese açık bağımsız bir zaman damgasıyla önceden kayda geçirilmiş bir çalışma değildir.

## Her metriğin anlamı

- **Uyanma P95:** İstek başlangıcı ile planlanan geliş arasındaki gecikme; en yakın sıra yöntemi, `ceil(0,95 × n)`. Başlayıp yarım kalan işin uyanması dahil, kaçan isteğin uyanması yok.
- **Yanıt P95:** Tamamlanan işlerde planlanan geliş ile tamamlanma arası. Uyanma yüzdeliğiyle aynı değildir.
- **İstek muhasebesi:** Sunulan = tamamlanan + kaçan + yarım kalan. Bir sonraki periyot sınırına kadar başlamayan istek kaçmış; zamanında başlayıp pencere sonuna kadar bitmeyen istek yarım kalmış kabul edilir. Bu kayıtlar yüzdelikler dışında kalsa bile açıkça sayılır.
- **Arka plan ilerlemesi:** Pencere içinde biten sabit iş birimlerinin toplamı ve işçi başına dağılım; iş üretilmeyen en uzun aralık ayrıca kaydedilir. Birim, CPU milisaniyesi veya işlem zamanı değildir.

Her çiftte `B−A`, yüzde fark `100×(B−A)/A`. Çift farklarının medyanı, min/maks ve mutlak P90’ı ayrı verilir. Mutlak P90, 16 gözlemde 15. sıralı farktır; güven aralığı veya örneklem gücü tahmini değildir. Yüzde farklar uygun payda olmadığında boş kalır.

## Bulgular

Ana pilotta 32 ölçüm penceresi tamamlandı (16 çift, ısınmalar hariç). **3.200 isteğin 3.193’ü tamamlandı, 7’si kaçtı, yarım kalan yok.** Yedi kaçak dört çiftte görüldü; bu çiftler pilot özetinde tutuldu. Çalıştırma, x86_64 Linux 6.18.64 üzerinde CPU 0’a sabitlendi. Konteynerde `sched_ext` sysfs alanı ve görünür cgroup kökünde `cpu.max` kaydı bulunmadı; bu yokluk ana sistemin çekirdek özelliği veya kota yapılandırması için kanıt değildir.

| Ölçüt | 32 pencere medyanı [min, maks] | 16 çift `B−A` medyanı [min, maks] | Mutlak çift farkı P90 |
|---|---:|---:|---:|
| Uyanma P95 | 4,353 [3,499, 5,689] ms | +0,171 [−1,801, +1,690] ms | 1,690 ms |
| Yanıt P95 | 4,543 [3,734, 5,852] ms | +0,198 [−1,711, +1,681] ms | 1,681 ms |
| Arka plan tamamlanan birim | 2.857 [2.556, 3.279] | +38,5 [−392, +374] | 374 birim |
| En uzun ilerlemesiz aralık | 9,549 [8,304, 66,715] ms | −0,691 [−52,313, +3,201] ms | 12,912 ms |

**Yorum:** Uyanma P95’inin mutlak göreli çift farkı P90’da **%37,9**; arka plan birimlerinde **%12,0** oldu. Etiketler aynı politikayı göstermesine rağmen, uyanma çiftlerinin 7/16’sında mutlak fark en az %20, arka plan çiftlerinin 4/16’sında en az %10. AB sırasındaki uyanma farkı medyanı −%12,0, BA sırasındaki +%13,9. Bu, sıra ile birlikte hareket eden farkı görünür kılar; olası nedenlerin birbirinden ayrıldığı veya A/B gücünün ölçüldüğü anlamına gelmez.

**Yeni çıktı dizininde ikinci canlı tekrar:** Aynı protokol 16 yeni çiftte yeniden çalıştı. [Tekrar arşivinde](../../experiments/hafta15/2026-12-13-stock-aa-repeat/README.md) 3.200 sunulan, 3.193 tamamlanan, 7 kaçan ve 0 yarım iş var. Aynı kayıp sayısına rağmen uyanma P95’i mutlak göreli fark P90’ı **%32,4**, arka plan birimlerinde **%15,4** oldu. Uyanma medyanı AB sırasında −%2,9, BA sırasında −%10,5; ilk serideki sıra desenini tekrar etmedi. İki seri ayrı tutuldu; nedensel sıra etkisi çıkarılmadı.

**Tasarım kararı:** Tek bir çiftle performans hükmü verilmemeli. Ana deneyden önce ayrılmış hedef konukta aynı stok A/A protokolünü tekrarla, ölçüm sırasına ve pencere başlangıcına duyarlılığı kaydet; burada görülen kaçakların nedenlerini ayrıca incele. A/B örnek büyüklüğünü bu konteynerdeki oynaklıktan doğrudan türetme. Hedef konuğun stok pilotundan sonra tekrarı ve kayıp koşullarını önceden sabitle.

## Ana A/B karşılaştırması için kabul sözleşmesi

1. **Ortamı eşle:** Aynı CPU sayısı, yakınlık, makine/konuk, çekirdek, initramfs ve iş yükü ikilisi; aynı tamamlanma ve ölçüm penceresi. İki kolda aynı nice sınıfı ve aynı iş girdileri kullanılmalı. Ölçümden önce senaryo ve sıra sabitlenmeli; koşular arası bekleme ve başlangıç durumu kayda alınmalı.
2. **Politika kapsamını kanıtla:** Stok kolda varsayılan zamanlayıcı, BPF politika etkin değil ve test işi fiilen özel sınıfta değil. P0 kolunda `kernel_cpu_p0` kimliği, sysfs etkinliği, özel katılım ve ilgili işçilerin etkin sınıfı doğrulanmalı. Kontrol için kapsam dışı işin özel sınıfa girmediğini göster. Aynı konukta kaldırma ve varsayılana dönüş ayrı gösterilmeli. Ham olay ve iş ölçümleri çift kimliğiyle eşlenmeli.
3. **Adil okuma:** Birincil P95, başlangıçları olan isteklerden türetilir. Kaçan ya da yarım kalan işleri iki kolda da ayrı göster. Ön kayıt önerisi, iki koldan herhangi birinde kayıp, yarım iş veya farklı sunulan sayısı varsa çifti olumlu karar için uygun saymamaktır. Tamamlanmamış çifti çıkartıp kalan iyi yüzdelikleri başarı diye sunma. Arka plan sıfır paydası veya belirsiz P95 varsa oranı tanımsız bırak.
4. **İki eşik birlikte:** Eşlenmiş `P95(P0)/P95(stok) ≤ 0,80` ve `iş birimi(P0)/iş birimi(stok) ≥ 0,90`. Bunlar önerideki %20 iyileşme / en çok %10 ilerleme kaybının aritmetik karşılıklarıdır; tek başına istatistiksel başarı kararı değildir. İşçi başına sonuçları ve en uzun ilerlemesiz aralığı da kontrol et. Gelecek A/B'nin birincil yükü, çift sayısı ve belirsizlik değerlendirmesi sonuçlar görülmeden sabitlenmeli.
5. **Araç sınırı:** `compare_ready_pairs`, bağımsız olarak eşleştirilmiş ve doğrulanmış `stock` ve `p0` özetlerinde yalnız oranları hesaplar; canlı deney çalıştırmaz, ortam/üyelik kanıtı denetlemez ve birleşik performans iddiası döndürmez. Bu haftanın A/A doğrulayıcısı A/B veri etiketini reddeder.

## Yeniden üretim

Depo kökünden, Linux ve Python ile. Mevcut arşiv üzerine yazılmaz; özel politika yüklenmez.

```sh
python3 scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa
python3 scripts/run_week15_pilot.py --verify experiments/hafta15/2026-12-13-stock-aa-repeat
python3 scripts/run_week15_pilot.py --output /tmp/kernel-cpu-hafta15-aa-yeni
python3 -m unittest discover -s tests -p 'test_week15_pilot.py' -v
```

Doğrulama, ham kayıtlardan yüzdelikleri ve istek hesabını yeniden yapar; aynı tohumdan sırayı çıkarır; makine/profil/CPU kimliğini ve kronolojiyi arar; arşiv karmasını ve türetilen özeti karşılaştırır. Az sayıda çift, paylaşımlı çalıştırma ortamı, tek yük profili ve yalnız bir çekirdek sürümü nedeniyle bulgular **betimleyicidir**. Yeni koşular arasındaki fark hata değildir; aynı profildeki oynaklık bu pilotun incelediği olgudur.


## Aynı Linux konuğunda yeni A/B fizibilite pilotu

Yukarıdaki konteyner A/A verisiyle **birleştirilmeyen** ikinci bir deneyde iki temiz QEMU/Q35 açılışı kullandım. Her açılış tek vCPU, aynı Linux 7.0.0-14-generic, aynı BusyBox initramfs ve aynı C iş yüküyle dört çift çalıştırdı. Her açılıştaki sıra AB–BA–BA–AB olarak ölçümden önce yerel dosyada sabitlendi. A’da `SCHED_OTHER`, B’de `kernel_cpu_p0` ve açık `SCHED_EXT` katılımı vardı. Sonda fiilî sınıfı ön plan ve iki arka plan sürecinde pencerenin başında ve sonunda okudu; her B kolu sonunda politika kaldırıldı. Varsayılan ve özel politika dışında profil değiştirilmedi. Koşu düzeneği ana sisteme politika yüklemez.

600 ms’lik her kolda 20 ms periyotla 30 ön plan işi planlandı. Ön planda 12.000 deterministik adım, iki arka plan işçisinde birim başına 16.000 adım kullanıldı; nice değerleri sırasıyla 0 ve +5. Uyanma P95’i planlanan geliş ile başlama arasındaki farktır. Arka planda yalnız ölçüm penceresi içinde biten birimler sayıldı. Seri kayıtlar iş satırlarını, kayıp durumunu, işçi bazında birimleri, katılımı ve her B kolundan sonraki geri dönüşü içerir.

| Ölçüt | Varsayılan Linux (A) | P0 (B) |
|---|---:|---:|
| Uyanma P95, sekiz kolun medyanı | 0,939 ms | 4,743 ms |
| Tamamlanan ön plan işi | 240/240 | 240/240 |
| Kaçan / yarım kalan iş | 0 / 0 | 0 / 0 |
| Sekiz kolda toplam arka plan iş birimi | 140.687 | 140.308 |

Eşlenmiş **B−A uyanma P95 farkı medyanı +3,714 ms**; sekiz çiftin sekizinde fark P0 aleyhineydi. Eşlenmiş arka plan yüzde farkı medyanı **−%0,072**; çiftler arasında hem artış hem düşüş görüldü. Medyanların farkı, çift farklarının medyanıyla aynı hesap değildir. Burada P0’ın bu tek sentetik profilde daha hızlı olduğuna dair kanıt yok; gözlenen yön tersine. Sabit zaman dilimi ve zamanlama sınıfı önceliği olası açıklamalardır; pilot bunları ayrı ayrı sınamadı.

Bu, ana İP4 karşılaştırması değildir: kol başına 30 istek var, önerideki gecikme kolu başına 1.000 istek şartı sağlanmadı; tek sentetik profil, TCG ve iki konuk açılışı kullanıldı. Aynı konukta stok A/A, daha çok önceden belirlenmiş yük, bağlam/kota kontrolü ve farklı koşu düzeni ana çalışmada hâlâ gerekir. Bu pilotu bir anlamlılık testi veya kesin performans hükmü olarak kullanmayın.

[QEMU pilotu protokolü](../../experiments/hafta15/2026-12-13-guest/protocol.json) · [Ham kayıtlar ve eşlenmiş sonuç](../../experiments/hafta15/2026-12-13-guest/README.md) · [Ölçüm sondası](../../src/hafta15/guest_pair_probe.c) · [Linux v7.0 sched_ext](https://www.kernel.org/doc/html/v7.0/scheduler/sched-ext.html)

```sh
make week15-live LAB=/hazir/qemu-lab OUT=/yeni/sonuc-yolu
python3 scripts/hafta15/verify_guest_pairs.py experiments/hafta15/2026-12-13-guest
```
