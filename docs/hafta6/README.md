# Hafta 6 — Model sözleşmesinin sınır denetimi

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Hafta 5](../hafta5/README.md)

**Gecikme Odaklı CPU Zamanlama · 6 Aralık 2026 UTC**
**Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği**
**Danışman: Prof. Dr. Dursun Akaslan**

Hafta 5 üç yük ailesi ve 30 model koşusunda kararları bağımsız kuyruk
yürütümüyle kontrol etti. Hafta 6 farklı bir soru sordu: küçük yük uzayı
tümden tarandığında hangi sözleşmeler korunuyor, hangi daha güçlü yorumlar
yürütülebilir karşı örneklerle çürütülebiliyor?

Dört profil ve iki politika için **2.592 temel ikili model olgusu** tarandı.
Girdi sırası, pencereye tam hizalı ötelenme, RR seçim bağımsızlığı ve tek
görev analitiğiyle **9.216 C yürütümü** yapıldı. Dört güçlü iddianın her biri
için en küçük tanımlı karşı örnek ve zaman çizelgesi saklandı. Bu sayılar
seçili sonlu model uzayını kapsar; Linux performansı veya evrensel garanti değildir.

- [Teknik rapor (PDF)](Burak_Sanli_Hafta6_Teknik_Rapor.pdf) · [Markdown kaynağı](teknik_rapor.md)
- [Sunum (14 slayt)](Burak_Sanli_Hafta6_CPU_Zamanlama.pdf) · [Konuşma notları](sunum_metni.md)
- [Ham olgu tablosu, tanık izleri, ortam ve test günlüğü](../../experiments/hafta6/2026-12-06-model/README.md)
- [Koşucu](../../scripts/run_week6_model.py) · [Denetleyici testleri](../../tests/test_week6_model.py)

| Denetim | Sonuç |
|---|---:|
| İki görev, dört profil, iki politika | 2.592 temel olgu |
| Girdi sırası ve tam pencere öteleme | 5.184 ek C yürütümü |
| Aynı quantum ile farklı parametrelerde RR | 1.296 ek C yürütümü |
| Tek görev analitiği | 144 ek C yürütümü |
| Katı bütçe kotası / sert yaşlandırma sınırı karşı örnekleri | 388 / 30 |
| Her geliş / pencere sıfırı keser iddiaları için karşı örnek | 300 / 440 |

### Yeniden üretim

```bash
make all
make test
python3 scripts/run_week6_model.py --output results/hafta6/replay \
  --verify experiments/hafta6/2026-12-06-model
(cd experiments/hafta6/2026-12-06-model && sha256sum -c sha256sums.txt)
python3 scripts/build_week6_materials.py
```

Çıkış dizini yeni olmalıdır. İkinci çalıştırmada başka hedef seçilir.
Doğrulama olgu tablosunu ve tanık izlerini yeniden üretip arşivle bayt
düzeyinde karşılaştırır. Tarihli arşiv hiçbir koşuda üzerine yazılmaz.
