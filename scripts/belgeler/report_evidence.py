"""Readable report annexes derived from each week's archived data."""
from html import escape
import json

def render_evidence(root,week):
    def load(dirname,filename="summary.json"):
        return json.loads((root/"experiments"/f"hafta{week}"/dirname/filename).read_text(encoding="utf-8"))
    def table(headers, rows):
        def row(cells,tag):
            return "<tr>"+"".join(f"<{tag}>{escape(str(x))}</{tag}>" for x in cells)+"</tr>"
        return '<table><thead>'+row(headers,"th")+'</thead><tbody>'+''.join(row(r,"td") for r in rows)+'</tbody></table>'
    def section(t,body):
        return '<section class="appendix"><h2>'+escape(t)+'</h2>'+body+'</section>'
    if week==11:
        v=load("2026-12-13-pause")
        rows=[("Soğuk açılış",len(v["boots"])),("Sinyalsiz kontrol",v["controls"]),
              ("Bağlantıyı kesmeden duraklatma ve devam",v["paused_without_detach"]),
              ("Katılımcı kısa iş tamamlaması",v["custom_worker_completions"]),
              ("Aynı gözlemci PID ile geri dönüş",v["same_pid_restores"])]
        return section("Kanıt dosyası: Deney sayımı ve kontrol zinciri",
            "<p>Aşağıdaki sayılar aynı seri kayıtların yeniden çözümünden türetildi. Bir deney döngüsü, katılımcı işlerinin veya gözlemcinin tek tek bitişiyle aynı sayım birimi değildir.</p>"+
            table(["Kanıt", "Gözlenen toplam"],rows)+
            "<h3>Bir PAUSE döngüsünü nasıl okuruz?</h3><ol><li>İzole konuğun ilk durumu ve özel politikanın kimliği doğrulanır.</li><li>Yükleyici SIGSTOP ile bekletilir; görev durumu T iken kısa işler başlatılır.</li><li>İşler fiilen özel üyelikte ürünü tamamlar. Yükleyicinin hâlâ T olduğu okunur.</li><li>SIGCONT eyleminden sonra aynı yükleyici PID’si ve değişmemiş sayaçla ilerleme kaydedilir.</li><li>Sonraki temiz kapanışta süreç kimliği ve ikinci iş çıktısı varsayılan sınıfta denetlenir.</li></ol><p>Bu protokol işlevsel ve bitiş temellidir. Gecikme ya da arıza sıklığı çıkarımı yapılmaz.</p>")
    if week==12:
        v=load("2026-12-13-local")
        labels={"available":"Kalan bütçe","overlap":"Pencere kesişimi","pick":"Seçim ve neden","window_translation":"Pencereye hizalı öteleme"}
        rows=[(labels.get(key,key),val) for key,val in v["cases"].items()]
        return section("Kanıt dosyası: Sınır doğrulaması ve testlerin okunuşu",
            table(["Denetim ailesi","Karşılaştırma satırı"],rows)+
            f'<p><strong>Derlenebilir mutasyon duyarlılığı:</strong> {v["faults_killed"]}/{v["faults_total"]} değişiklikte derlenmiş sonuç, beklenen sonuçtan farklı çıktı.</p>'+
            "<h3>Beklenen sonuç nasıl bağımsız kalır?</h3><p>Düzeneğin bir tarafı BPF kaynak ağacındaki C başlığını derler. Diğer taraf beklenen sonucu ayrı kurallarla üretir. Bu ayrım kodu kendi ifadesiyle sınamayı önler. Öteleme ilişkisi tek başına doğruluğu kanıtlamaz; diğer karşılaştırmalarla birlikte değerlendirilir.</p>"+
            "<h3>Çalıştırma ve kanıt</h3><pre>make week12-contract\npython3 -m unittest discover -s tests -p test_week12_contract.py -v</pre>"+
            "<p>Çıktıdaki satırları ham tabloyla ve muhtemel bozulan kuralı mutasyon arşivinin ilk ayrışan tanığıyla karşılaştırın. Bu deney tasarımının kapsamadığı çekirdek zamanlaması, farklı mekanizmaları gerektirir.</p>")
    if week==13:
        return section("Kanıt dosyası: Karşı örnekleri yeniden okuma",
            table(["Aile","Kontrol / karşı örnek","Bu çalışma neyi ayıramaz?"],
                  [("Yeniden seçim","Dilim ortasında geliş, dilim sınırı ve görev bitişi ayrı girdiler.","Gerçek çekirdeğin kancayı tam hangi anda çağırdığı."),
                   ("Bağ çözümü","Önceki bilet, tamsayı yaş eşitliği ve kesin daha yaşlı baş.","DSQ sırasının gerçek eşzamanlı olay dizisi."),
                   ("Pencere hesabı","Tam kenarda biten, kenarı aşan ve tek penceredeki aralıklar.","Canlı süreç CPU saati ile duvar zamanının farkı.")])+
            "<h3>Denetim sırası</h3><ol><li>İşlerin geliş ve CPU isteklerini girdi dosyasından okuyun.</li><li>C izinde ilgili olay anından önce interval sürelerini ve seçimin neden kodunu bulun.</li><li>P0 yordamı için verilen başları ve pencere değerlerini tanık dosyasındaki girdiyle karşılaştırın.</li><li>Karşı örneği canlı çekirdek sonucu yerine bir sonraki deneyin sınanabilir varsayımı olarak yazın.</li></ol>"+
            "<pre>make week13-crosswalk</pre><p>Her tanık için ham CSV, görev özeti ve bağımsız çözüm bulunur. G1–G8 tablosundaki çalıştırılmamış kayıtlar otomatik olarak geçerli sayılmamalıdır.</p>")
    if week==14:
        v=load("2026-12-13-guest-matrix")
        rows=[(r["phase"],r["nice"],r["policy"],r["ext_enabled"],r["checksum"]) for r in v["scenarios"]]
        return section("Kanıt dosyası: Canlı kabul matrisinin tam dökümü",
            f'<p>{v["unique_scenarios"]} farklı hücre ve {v["observations"]} gözlem. Her satır iki ayrı temiz açılışta aynı iş sonucu ve sınıf üyeliğiyle eşleşti. Bu tablo zaman ölçümü içermez.</p>'+
            table(["Aşama","Nice","İstenen sınıf","Fiilî üyelik","İş kontrol toplamı"], rows)+
            "<p>İstenen sınıf 7 iken fiilî üyelik 0 olması stok sınıfa geri dönüşle uyumludur. Varsayılan sınıfta çalışan bir süreç için fiilî özel üyelik beklenmez.</p>")
    v=load("2026-12-13-guest")
    rows=[]
    for p in v["pairs"]:
        a,b=p["arms"]["A"],p["arms"]["B"]
        fmt=lambda x:f"{x/1e6:.3f}".replace(".",",")
        rows.append((f'{p["boot"]}/{p["pair"]}',p["order"],fmt(a["wake_p95_ns"]),fmt(b["wake_p95_ns"]),fmt(p["wake_p95_delta_ns"]),a["background_total"],b["background_total"]))
    return section("Kanıt dosyası: QEMU pilotunun tüm eşlenmiş çiftleri",
        "<p>Her satır aynı soğuk açılıştaki ardışık A ve B kollarıdır. A varsayılan Linux, B P0. P95 yakın sıra yöntemidir; toplam üretim, CPU zamanı veya bir saniyeye ölçeklenmiş hız değildir.</p>"+
        table(["Boot / çift","Sıra","A P95 (ms)","B P95 (ms)","B−A (ms)","A iş birimi","B iş birimi"],rows)+
        "<h3>Olumsuz pilot sonucunun bağımsız okumaları</h3><p>Önce çıktıların eksiksizliğini kontrol edin: bu çiftlerde iki kolun da ön plan işleri bitmiştir. Sonra uyanma P95 farkının işaretini ve arka plan farkını ayrı okuyun. Her çiftte pozitif gecikme farkı bulundu, arka plan yönüyse değişti. Yedi veya sekiz benzer koşu görmek örneklem gücü veya üretim performansı kanıtı değildir.</p><p>Ana deneyde zaman sırası, hedef konukta stok A/A, çoklu yük hücreleri, koşu başına en az 1.000 örnek ve eksik isteklere uygulanacak kural pilot sonuçlarından bağımsız biçimde önceden sabitlenmelidir.</p>")
