# Hafta 4 — Sabit pencereli Linux ölçüm düzeneği

[Önceki aşama](../hafta3/README.md) · [Ham pilot ve bütünlük kaydı](../../experiments/hafta4/2026-12-06-cloud/README.md)

Üçüncü haftanın C modeli ilk yanıtı ve toplam hazır-kuyruk beklemesini
hesaplıyordu. Bu aşamada, sonraki çekirdek karşılaştırmasına hazırlık için
gerçek Linux üzerinde **eşzamanlı gecikme ve arka plan ilerlemesi** ölçen
bir düzenek eklendi. C modeli veya arşivlenmiş WSL deneyleri değiştirilmedi.
Aşama numarası proje sırasını belirtir; pilotun fiilî tarihi 6 Aralık 2026 UTC'dir.

## Protokol

- Ana süreç ve en çok üç arka plan işçisi, bu sürece izin verilen tek
  mantıksal CPU'ya sabitlenir. Zamanlayıcı önceliği değiştirilmez. Bir
  başlangıç el sıkışmasından sonra tüm süreçler aynı monoton ölçüm penceresini
  kullanır. İlk varsayılan profil 500 ms, 20 ms geliş aralığı, iki işçidir.
- Her gelişi kaydet: **sunulan** = tamamlanan + kaçan + pencere sonunda
  bitmemiş. İstek, bir sonraki gelişten veya pencere sonundan sonra ilk kez
  gözleniyorsa kaçmış sayılır; bir sonraki gelişi yakalamak için burst üretilmez.
  Tamamlanmış işlerde yanıt = planlanan gelişten iş sonuna kadar süre.
  Uyanma gecikmesi, başlamış işlemlerde planlanan geliş ile gerçek başlama
  farkıdır. Yanıt p95'i yalnız tamamlanan işlerden gelir; kayıp sayısı
  yanında okunur.
- Arka plan iş birimi aynı Python döngüsünün sabit sayıda adımıdır, CPU-ms
  veya gerçek uygulama throughput'u değildir. İşçi başına tamamlanan birim ve
  pencere kenarlarını da sayan en uzun ilerlemesiz süre raporlanır. Bir işçi
  hiç tamamlamazsa aralığı pencerenin tümü olur; toplam tek başına yeterli değildir.
- `SCHED_OTHER` doğrulanır; okunabilir sched_ext durumu açık ya da
  belirsiz bir değer gösteriyorsa ölçüm reddedilir. Arayüz görünmüyorsa
  bu sadece süreç görünürlüğüdür, sunucudaki çekirdek desteği ya da
  kapalı sched_ext için pozitif kanıt değildir. Yükleme, ayrılma ve geri
  dönüş yapılmaz. CPU kotası, süreç sanallaştırması ve diğer etkinlikler
  ölçümü etkileyebilir.

## Çalıştırma

```bash
make test
make kernel-check
make week4
python3 scripts/run_week4.py --window-ms 500 --period-ms 20 --workers 2
```

Pilot bir çalışırlık kontrolüdür, bir performans sonucu değildir. Rapor,
gerçek uyanma/yanıt ölçümlerini C modelinin ilk yanıt süreleriyle karşılaştırmaz.
Bir sonraki aşama, koşu sırası ve girdi eşitliğini kaydeden eşlenmiş tekrarlar
ile farkların hangi koşullarda yorumlanabileceğini belirler.
