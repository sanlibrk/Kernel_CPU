# Ara Sunum

**Linux Kernel Sunum Ara Sunum Çalışması · 1–15. haftalar**  
**Konu:** Linux çekirdeğinde x86-64 işlemci yönetimi ve gecikme odaklı CPU zamanlama  
**Öğrenci:** Burak Şanlı · 210504018 · Harran Üniversitesi Bilgisayar Mühendisliği  
**Danışman:** Prof. Dr. Dursun Akaslan

[**PowerPoint (.pptx)**](210504018_BurakSanli_CPU.pptx) · [**PDF**](210504018_BurakSanli_CPU.pdf) · [Haftalık belge dizini](../belge-dizini.md)

Bu özel bölüm, dönem boyunca yapılan bireysel çalışmayı 15 slaytta birleştirir. Önce işlemcinin Linux tarafından nasıl algılandığını ve yönetildiğini, ardından bu altyapıda geliştirilen zamanlama politikasının nasıl sınandığını gösterir. PowerPoint sürümünde yaklaşık 10,5 dakikalık konuşmacı notları vardır.

## Sunumun kapsamı

| Slayt | İçerik |
| --- | --- |
| 1–4 | Kapak, araştırma sorusu, x86-64 topolojisi ve komut yürütme |
| 5–8 | Firmware’den çekirdeğe CPU algılama, zamanlayıcı, CPUFreq/CPUIdle sürücüleri ve yazmaç üzerinden iletişim |
| 9–11 | Kesme, zaman kaynağı, bellek ve DMA; Linux ve prototip kaynak dosyaları; terminalden CPU yakınlığı incelemesi |
| 12–15 | Performans ve güvenlik, EEVDF ve sched_ext, 15 haftalık sonuç ve kaynakça |

## Dönem boyunca ne yapıldı?

- **1–4. haftalar:** Problem ve ölçüm tasarımı, C modeli, karar izi ve başlangıç Linux ölçümü.
- **5–8. haftalar:** Model ve iş yükü genişletme, parametre duyarlılığı ve görülmemiş yüklerdeki ödünleşimler.
- **9–14. haftalar:** P0 sched_ext prototipi, kontrollü QEMU deneyleri, varsayılan zamanlayıcıya dönüş, karar sözleşmesi ve tekrarlanabilirlik.
- **15. hafta:** Stok A/A serileri ile ölçüm oynaklığı incelendi; ayrı bir aynı-konuk A/B pilotunda P0’ın uyanma P95’i daha yüksekti. Bu kısa pilotta varsayılan Linux 0,939 ms, P0 4,743 ms ölçüldü. Performans üstünlüğü iddia edilmiyor.

## Uygulamalı kanıt ve teslim

- [Gerçek Linux terminal kaydı](terminal-ciktisi.txt) · [Konuk deneyi betiği](guest-init.sh). QEMU q35/TCG, x86-64 Linux `7.0.0-14-generic`, iki sanal CPU. Kayıt, işlemcilerin algılanmasını ve bir sürecin izinli CPU maskesinin değişmesini gösterir; fiziksel makinenin topolojisini veya geçiş gecikmesini ölçmez.
- [15. hafta A/B ham kanıtı](../../experiments/hafta15/2026-12-13-guest/) · [15. hafta araştırma notları](../hafta15/) · [Çalıştırma rehberi](../hafta11-15-calistirma.md).
- UZEM teslimi: aynı sunumun **PPTX ve PDF** dosyaları. Son tarih **25 Aralık 2026, 23.59** (Türkiye saati).
