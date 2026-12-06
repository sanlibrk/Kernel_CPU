# Hafta 9 — İlk işlevsel sched_ext prototipi

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Hafta 8](../hafta8/README.md)

**Gecikme Odaklı CPU Zamanlama · 6 Aralık 2026 UTC**
**Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği**
**Danışman: Prof. Dr. Dursun Akaslan**

İş Paketi 3'e geçişte, projenin ilk özel çekirdek prototipi **kernel_cpu_p0**
olarak derlendi ve ağsız, kalıcı disksiz, tek vCPU'lu ayrı QEMU misafirinde
çalıştırıldı. P0, önceki model çalışmalarının **başlangıç referansıdır**;
seçilmiş bir performans kazananı değildir. Hafta 4'te yüklenen Linux örneği
scx_simple idi; bu haftanın yüklenen BPF politikası farklı kaynak ve kimlik
taşır.

**İki soğuk başlangıçta altı normal bağla–ayır–geri dön döngüsü geçti.**
Politikaya katılan 18 kısa işin her biri 16.000.000 deterministik adımı
bitirdi. Altı döngünün her birinde ayrıca **aynı katılımcı süreç**, yükleyici
ayrıldıktan sonra varsayılan yürütmede çalışmaya devam etti: istenen
policy=7 korunurken gerçek sched_ext üyeliği ext.enabled=1'den 0'a geçti.
Sıradan SCHED_OTHER süreçleri, prototip yüklüyken de sınıf değiştirmedi.

- [Teknik rapor (PDF)](Burak_Sanli_Hafta9_Teknik_Rapor.pdf) · [Markdown](teknik_rapor.md)
- [Sunum (14 slayt PDF)](Burak_Sanli_Hafta9_CPU_Zamanlama.pdf) · [Konuşma notları](sunum_metni.md)
- [Derleme, iki seri konsol, SHA-256 ve test arşivi](../../experiments/hafta9/2026-12-06-guest/README.md)
- [Prototip ve test yükü kaynakları](../../src/hafta9) · [Misafir koşucusu](../../scripts/hafta9)

| Kabul | Gözlem |
|---|---|
| Özel prototip kimliği | kernel_cpu_p0, partial mod, iki kuyruk |
| İşlevsel katılım | 18/18 SCHED_EXT iş tamamlandı, iki sınıfta telemetri var |
| Sıradan sürecin yalıtımı | SCHED_OTHER, ext.enabled=0 prototip etkin iken doğrulandı |
| Normal geri dönüş | 6/6 aynı PID, policy=7 ve ext.enabled=0 ile çıktı üretti |
| Test | 13 saf C sözleşme kontrolü; Hafta 9'a ait 9 test yöntemi; dönemsel 70 paket testi |

Bu pilot hız, gecikme kazancı, açlık garantisi veya C modelinin Linux
üzerinde tam eşdeğerliği göstermez. Zorla süreç öldürme, verifier reddi
sonrası çalışma, gerçek A/B ve çekirdek davranışının tümü bu paketin
ölçtüğü şey değildir. Ayrıntılı tekrar üretimi için arşiv README'sine bakın.

```sh
make test
python3 scripts/verify_week9_guest.py experiments/hafta9/2026-12-06-guest
python3 scripts/build_week9_materials.py
```
