# Hafta 12 yerel başlık kanıtı

P0 C başlığı kullanıcı alanı kitaplığına derlendi; BPF/QEMU çalıştırılmadı.

- cases.csv: işlem, argümanlar, beklenen değer, gerçek sonuç ve eşleşme (1.632 satır).
- mutations.json: 8 bozuk ama derlenebilir başlığın ayrışma sayısı ve ilk tanığı.
- summary.json: kapsam, sayımlar, kaynak SHA-256 ve araç sürümü.
- sha256sums.txt: deney dosyalarının bütünlük listesi.

Yeni koşu: depo kökünden **python3 scripts/run_week12_contract.py --output results/hafta12/replay**. Çıktı dizini yeni olmalıdır.
