# Hafta 13 yerel model/sözleşme tanıkları

Her alt dizin yeni derlenerek çalıştırılan gerçek C modelinin girdi, tam iz ve görev çıktısını içerir. Tanık dosyası gerçek model satırını açıkça verilmiş taşınabilir P0 C yordamı gözlemiyle bağlar. BPF kancası veya QEMU çalıştırılmadı.

- witnesses.json: senaryoların kapsamı, varsayımı ve girdi/sonuç ilişkisi.
- summary.json: 9 senaryo, 5 uyum ve 4 fark; araç ve kaynak kimliği.
- sha256sums.txt: 29 deney dosyasının bütünlük listesi.

Yeni koşu: depo kökünden **python3 scripts/run_week13_crosswalk.py --output results/hafta13/replay**. Çıktı dizini yeni olmalıdır.
