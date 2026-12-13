# Hafta 11 · Yükleyici duraklatıldığında çekirdek ilerlemesi

[Teknik rapor PDF](Burak_Sanli_Hafta11_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_11_Guncel_Sunum.pdf) · [Sunum metni](sunum_metni.md) · [Çalıştırma rehberi](../hafta11-15-calistirma.md)

[Hafta 10](../hafta10/README.md) · [Ham deney kayıtları](../../experiments/hafta11/2026-12-13-pause/README.md) · [Konuk betiği](../../scripts/hafta11/guest-init.sh)

## Araştırma sorusu

Hafta 10, yükleyici sonlandığında politikanın ayrıldığını göstermişti. Hafta 11,
**bağlantıyı tutan kullanıcı alanı süreci sonlandırılmadan duraklatıldığında**
çekirdekteki zamanlayıcının çalışmayı sürdürüp sürdürmediğini sınar. Bu,
yükleyicinin sağlığı ile çekirdekte çalışan politikanın yaşam döngüsünü ayıran
bireysel CPU doğrulamasıdır.

## Ortam ve yöntem

Aynı P0 kaynak kodu; Linux 7.0.0-14-generic, QEMU/TCG, Q35, bir vCPU,
4096 MiB ve disk/ağ/host dizini bağlantısı olmayan ayrı BusyBox konuğu.
Hosta zamanlayıcı yüklenmedi. Her açılışta önce sinyalsiz **CONTROL**,
ardından **PAUSE** çalıştırılır. Bunlar performans için rastgeleleştirilmiş
A/B koşuları değildir. Temiz açılışta `enable_seq=0`, döngülerde sırasıyla 1
ve 2 beklenir.

| Kontrol noktası | Kabul ölçütü |
|---|---|
| Başlangıç | Özel politika kimliği `kernel_cpu_p0`, kısmi geçiş etkin; bir gözlemci `SCHED_EXT` üyesi. |
| İlerleme penceresi | PAUSE’da yükleyicinin Linux durumunun `T` olduğu işlerden önce ve sonra görülür. Varsayılan iş kapsam dışında, üç seçilmiş iş kapsam içinde tamamlanır; kontrol toplamları doğrulanır. |
| Devam | `SIGCONT` sonrası yükleyici aynı PID’de ve artık `T` durumunda değildir; politika adı ve `enable_seq` değişmemiştir. |
| Temiz kapanış | Yükleyici ancak sonradan `SIGTERM` ile kapatılır. Çekirdek ayrılma kaydı ve `state=disabled` görülür. Aynı gözlemci PID’si özel üyeliği olmadan bir sonraki işi doğru bitirir. |

Toplam gözlemci ve iş sonuçları bağımsız denetleyicide yeniden hesaplanır.
Bozuk veya eksik iz, yanlış PID, sıra değişimi ve kapsam dışı sınıfı rapor
geçerli saymaz. İşlevsel gözlem süresi kısa, tamamlanma temellidir;
kronometreye dayalı sabit bir duraklatma süresi veya toparlanma gecikmesi
ölçülmedi. Bir yandan durdurulan süreç PID’si canlı tutulurken diğer yandan
çekirdeğin ayrı BPF yollarındaki ilerleme sınandı.

## Yeni deneyin sonucu

İki temiz açılışta iki CONTROL ve iki PAUSE geçti. Duraklatılmış koldaki altı katılımcı dâhil toplam 12 özel iş tamamlandı. PAUSE kollarının ikisinde de yükleyici aynı PID ve `enable_seq` ile sürdü; dört döngünün tamamında temiz kapanmadan sonra aynı gözlemci PID’si varsayılan sınıfta işi bitirdi. Bu sonuç kısa ve sonlu iş yükü için geçerlidir. [Sonuç JSON’u](../../experiments/hafta11/2026-12-13-pause/summary.json).

## Sınırlar

Bu kapsam; çekirdek callback’inin kilitlenmesini, zamanlayıcı watchdog’unu,
kalıcı/pinlenmiş BPF bağlantısını, host çökmesini, SMP’yi veya gerçek
kullanıcı gecikmesi farkını sınamaz. İki açılışta aynı sıra uygulanmıştır;
işlevsel yeniden üretim performans örneklemi değildir. Testte gözlemci
geçiş sinyalini bekler; kesintisiz çalıştığı sırada ayrılma gecikmesini ölçmez.

## Yeniden üretim

[Hafta 4 laboratuvarı](../../experiments/hafta4/2026-12-06-vm/README.md)
daha önce hazırlanmış olmalıdır. Derleme ve çalıştırma ayrı hedef dizine
yapılır; tarihi arşiv değişmez.

```sh
bash scripts/hafta11/run_pause.sh "$LAB" "$NEW_BUILD"
python3 scripts/verify_week11_pause.py "$NEW_BUILD"
python3 -m unittest discover -s tests -p 'test_week11_pause.py' -v
```

Testlerdeki yapay seri kayıtlar yalnız doğrulayıcının hata yakalama
davranışına kanıttır. Gerçek konuk kanıtı ham seri günlükleridir.
