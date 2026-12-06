# Hafta 5 — Eşlenmiş tekrarlar ve A/A ölçüm kontrolü

[Önceki aşama](../hafta4/README.md) · [Ham A/A kontrolü](../../experiments/hafta5/2026-12-06-cloud/README.md)

Bu aşama, dördüncü haftanın sabit penceresini **aynı koşullar altında
eşlenmiş tekrarlarla** çalıştırır. Buradaki A ve B etiketleri aynı
`SCHED_OTHER` yükünün iki yürütümüne verilir; politika seçmez. Böylece
gelecekteki çekirdek deneyinde karıştırılabilecek doğal koşudan koşuya
oynama görünür. Aşama numarası proje sırasını belirtir; pilotun fiilî tarihi
6 Aralık 2026 UTC'dir.

## Akademik rapor, sunum ve İP2 model kanıtı

- [Akademik rapor (PDF)](Burak_Sanli_Hafta5_Teknik_Rapor.pdf) · [Raporun Markdown kaynağı](teknik_rapor.md)
- [Sunum (PDF, 14 slayt)](Burak_Sanli_Hafta5_CPU_Zamanlama.pdf) · [Slayt slayt konuşma metni](sunum_metni.md)
- [İP2 model matrisi, ham izler ve testler](../../experiments/hafta5/2026-12-06-model/README.md) · [Karar sözleşmesi ve analitik örnekler](model_sozlesmesi.md)

İP2 başlangıcında üç yeni model yük ailesi için 21 politika koşusu ve 9
eşleşen RR referansı çalıştırıldı. Zaman çizelgesindeki her karar bağımsız
hazır-kuyruk yürütümüyle karşılaştırıldı; **49 test** geçti. Aşağıdaki A/A
ölçümü ayrı bir stok Linux düzenek kontrolüdür, model deneyi değildir.

## Deney düzeni ve doğrulama

1. Bir tohumla AB/BA sırası seçilip karıştırılır. Altı eşleşmede üç AB,
   üç BA vardır; **12 pencere**, **altı eşlenmiş gözlem** üretir.
2. CPU, makine/çekirdek bilgisi, görünür çekirdek ayarı, Python sürümü,
   uygulama kaynak karması ve yük profili eşleşmiyorsa sonuç reddedilir.
   Ana program tek izinli CPU'ya sabitlenir; bu işlem CPU'nun başka
   süreçlerden tamamen yalıtıldığı anlamına gelmez.
3. Analiz sunulan istek sayısını, her satırın gelişini/durumunu/zaman
   sınırlarını, işçi adlarını ve işçi ilerleme sınırlarını denetler;
   özet metrikleri ham satırlardan yeniden hesaplar. Politika yükleme
   veya geri dönüş iddiası taşıyan veri A/A çözümleyicisine alınmaz.
4. Her ölçüm için aynı eşleşmedeki **B eksi A** farkı, sonra bu farkların
   medyanı ve aralığı raporlanır. Kayıplar ve tamamlanmayan işler p95'in
   yanında gösterilir. Düşük örneklemlerde en yakın sıra p95'i
   maksimuma yaklaşır. Bu çalışırlık pilotundan güven aralığı, kazanç,
   adillik garantisi veya bilimsel politika sonucu çıkarılmaz.

## Yeniden üretim

```bash
make test
make week5
python3 scripts/run_week5.py --verify experiments/hafta5/2026-12-06-cloud/raw.json
(cd experiments/hafta5/2026-12-06-cloud && sha256sum -c sha256sums.txt)
```

Yeni koşu `results/hafta5/` altındadır; mevcut arşiv hedefi üzerine yazılmaz.
Doğrulama donanım ölçümünü tekrar etmez, arşivin özetini hesaplar. Küçük pilot
için tohum 2209, pencere 500 ms, geliş aralığı 20 ms ve iki arka plan işçisi
kullanıldı.

## Bir sonraki entegrasyonun kabul kapısı

- **Önce güvenli konuk:** ayrı, anlık görüntüsüne geri dönülebilen konuk,
  doğrulanmış çekirdek ayarı/BTF/araç zinciri, ayrıca ölçüm sırasında cgroup
  kotaları ve CPU ilgisinin kaydı. Bulut ön kontrolü bu konuk değildir.
- **Önce yükle ve geri dön:** yetkili konukta özel politikanın kimliği,
  etkinliği ve kapsamı ayrı kanıtlanır. Deneyden sonra varsayılanın geri
  döndüğünü doğrula; başarısızlık olursa veri toplamaya başlama.
- **Sonra ayrı A/B protokolü:** aynı konuk, yük, CPU ve pencere ile hem
  varsayılan hem özel zamanlayıcı ölçülür. Eşleşmeler, veri kaybı ve
  işçi başına ilerleme birlikte değerlendirilir. Bu A/A aracı özel politika
  yüklemez veya onun sonucu sayılmaz; A/B kullanılmadan önce ayrı doğrulama
  ve uygun ölçüm süresi/tekrar sayısı gerekir.
