# Hafta 10 — Yükleyici kaybı ve güvenli geri dönüş

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Hafta 9](../hafta9/README.md)

**Burak Şanlı · Harran Üniversitesi Bilgisayar Mühendisliği · Danışman: Prof. Dr. Dursun Akaslan**

İP3'ün bu adımında, önceki haftanın kernel_cpu_p0 prototipi değiştirilmeden yalnız izole QEMU konuğunda sınandı. İki temiz açılışta **4 normal + 4 zorunlu yükleyici kapanması** geçti. Sekiz gözlemci aynı PID ile varsayılan sınıfta ilerledi; dört zorunlu kapanmanın ardından yeni yükleyici tekrar bağlandı. 24 katılımcı test işi tamamlandı. Gerçek gecikme/performans karşılaştırması yapılmadı.

- [Teknik rapor PDF](Burak_Sanli_Hafta10_Teknik_Rapor.pdf) · [Markdown](teknik_rapor.md)
- [14 slaytlık sunum PDF](Burak_Sanli_Hafta10_CPU_Zamanlama.pdf) · [Konuşma notları](sunum_metni.md)
- [Ham seri günlükler, testler ve tekrar tarifi](../../experiments/hafta10/2026-12-06-recovery/README.md)
- [İzole misafir koşucusu](../../scripts/hafta10/run_recovery.sh) · [Arşiv denetleyicisi](../../scripts/verify_week10_recovery.py)

```sh
make test
make week10-verify
python3 scripts/build_week10_materials.py
```
