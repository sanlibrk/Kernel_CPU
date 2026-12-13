#!/usr/bin/env python3
"""Build the week-three slides from the validated model-pilot archive."""
import argparse
import csv
from datetime import datetime
import hashlib
from html import escape
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "experiments/hafta3/2026-11-16"
OUT = ROOT / "results/legacy/hafta3"
FIGURES = OUT / "grafikler"
PDF = OUT / "Burak_Sanli_Hafta3_CPU_Zamanlama.pdf"
REPO = "https://github.com/sanlibrk/Kernel_CPU/tree/main/docs/hafta3"
BG, PANEL = "#0B1728", "#11253B"
TEXT, MUTED = "#E5EDF7", "#ACBDCF"
TEAL, BLUE, ORANGE = "#2BD0C3", "#69AFFF", "#F9B66B"
W, H, SLIDES = 960, 540, 14


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_archive(archive):
    manifest = json.loads((archive / "manifest.json").read_text())
    assert manifest["run_count"] == {"interactive": 21, "rr": 9, "total": 30}
    assert digest(archive / "summary.csv") == manifest["summary_sha256"]
    assert len(manifest["runs"]) == 30
    for run in manifest["runs"]:
        assert run["trace_accounting_validated"] is True
        for kind in ("tasks", "trace"):
            path = (archive / run[kind + "_csv"]).resolve()
            assert path.is_relative_to(archive.resolve())
            assert digest(path) == run[kind + "_sha256"]
    with (archive / "summary.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 30 and len({row["run_id"] for row in rows}) == 30
    tests = (archive / "tests.txt").read_text()
    count = re.search(r"Ran (\d+) tests?", tests)
    assert count and re.search(r"^OK\s*$", tests, re.MULTILINE)
    assert "FAILED" not in tests and "skipped=" not in tests
    probe = json.loads((archive / "kernel_support.json").read_text())
    assert not probe["load_verified"] and not probe["rollback_verified"]
    return manifest, rows, int(count[1]), probe


def number(row, key):
    value = row[key]
    return float(value) if value != "" else None


def fmt(value, digits=3):
    if value is None:
        return "—"
    return f"{value:.{digits}f}".rstrip("0").rstrip(".").replace(".", ",")


def selected(rows, workload, config):
    return next(row for row in rows if row["workload"] == workload and
                row["configuration"] == config)


def make_figures(archive, rows):
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": TEXT, "axes.labelcolor": MUTED,
                         "xtick.color": TEXT, "ytick.color": TEXT,
                         "axes.edgecolor": "#40536A", "axes.facecolor": BG,
                         "figure.facecolor": BG, "savefig.facecolor": BG})
    configs = [f"P{i}" for i in range(7)]
    for workload in ("mixed", "interactive_pressure"):
        fig, axes = plt.subplots(1, 2, figsize=(11, 3.15), layout="constrained")
        custom = [selected(rows, workload, name) for name in configs]
        for ax, metric, title in zip(
                axes, ("response", "waiting"),
                ("Ortalama ilk yanıt", "Ortalama toplam bekleme")):
            key = f"interactive_{metric}_mean_ms"
            references = [next(row for row in rows if row["run_id"] == item["matched_rr_run_id"])
                          for item in custom]
            for offset, values, color, label in (
                    (-.18, [number(row, key) for row in references], BLUE, "Aynı q ile RR"),
                    (.18, [number(row, key) for row in custom], TEAL, "Tercih politikası")):
                ax.bar([i + offset for i in range(7)], values, width=.34,
                       color=color, label=label)
                top = max(number(row, key) for row in [*custom, *references])
                for i, value in enumerate(values):
                    ax.text(i + offset, value + max(top * .025, .04), fmt(value, 1),
                            ha="center", va="bottom", fontsize=7.5, rotation=90)
            ax.set_title(title, color=TEXT, fontsize=12, pad=13)
            ax.set_xticks(range(7), configs)
            ax.set_ylabel("Model süresi (ms)")
            ax.set_ylim(0, top * 1.30 + .1)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(axis="y", alpha=.12)
            ax.set_axisbelow(True)
        axes[0].legend(frameon=False, loc="upper left", labelcolor=TEXT, fontsize=8)
        fig.savefig(FIGURES / f"{workload}.png", dpi=180)
        plt.close(fig)

    with (archive / "traces/mixed-P0.csv").open(newline="") as handle:
        trace = list(csv.DictReader(handle))[:40]
    ids = sorted({int(row["task_id"]) for row in trace if int(row["task_id"])})
    fig, (cpu, budget) = plt.subplots(2, 1, sharex=True, figsize=(11, 3.15),
                                    height_ratios=(2, 1), layout="constrained")
    for row in trace:
        task = int(row["task_id"])
        if task:
            cpu.broken_barh([(int(row["time_ms"]), 1)], (ids.index(task) - .35, .7),
                            facecolors=TEAL if row["class"] == "interactive" else BLUE)
    cpu.set_yticks(range(len(ids)), [f"Görev {task}" for task in ids])
    cpu.set_title("P0 / mixed — ilk 40 model milisaniyesi", color=TEXT, fontsize=12)
    cpu.legend(handles=[Patch(color=BLUE, label="Arka plan"),
                        Patch(color=TEAL, label="Etkileşimli")],
               frameon=False, loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2,
               labelcolor=TEXT, fontsize=7.5)
    cpu.grid(axis="x", alpha=.15)
    budget.step([int(row["time_ms"]) for row in trace],
                [int(row["budget_before_ms"]) for row in trace],
                where="post", color=ORANGE, linewidth=1.8)
    budget.set_ylabel("Çalışma öncesi\nbütçe (ms)")
    budget.set_xlabel("Model zamanı (ms)")
    budget.set_xlim(0, 40)
    budget.set_ylim(-.4, 9)
    budget.set_yticks((0, 4, 8))
    for boundary in (0, 20):
        budget.axvline(boundary, color=MUTED, alpha=.4, linestyle="--")
    for ax in (cpu, budget):
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(FIGURES / "trace.png", dpi=180)
    plt.close(fig)


class Presentation:
    def __init__(self, date):
        fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
        for name, filename in (("W3Body", "DejaVuSans.ttf"),
                               ("W3Bold", "DejaVuSans-Bold.ttf"),
                               ("W3Mono", "DejaVuSansMono.ttf")):
            pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
        self.c = canvas.Canvas(str(PDF), pagesize=(W, H), invariant=1)
        self.c.setTitle("Gecikme Odaklı CPU Zamanlama — Hafta 3")
        self.c.setAuthor("Burak Şanlı")
        self.c.setSubject("İzlenebilir C referans modeli, parametre pilotu ve sınır testleri")
        self.page = 0
        self.date = date

    def text(self, text, x, y, *, width=880, size=16, color=TEXT, font="W3Body"):
        style = ParagraphStyle("w3", fontName=font, fontSize=size, leading=size * 1.35,
                               textColor=colors.HexColor(color))
        p = Paragraph(escape(str(text)).replace("\n", "<br/>"), style)
        _, height = p.wrap(width, 1000)
        assert y - height >= 0, (self.page, text)
        p.drawOn(self.c, x, y - height)
        return y - height

    def start(self, title, subtitle, note):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(colors.HexColor(BG))
        self.c.rect(0, 0, W, H, stroke=0, fill=1)
        self.c.setFillColor(colors.HexColor(TEAL))
        self.c.rect(40, 496, 40, 4, stroke=0, fill=1)
        bottom = self.text(title, 40, 474, size=25, font="W3Bold")
        assert bottom > 428, (self.page, "title too long")
        self.text(subtitle, 40, 425, size=13.5, color=TEAL)
        self.c.setStrokeColor(colors.HexColor("#31455D"))
        self.c.line(40, 126, 920, 126)
        bottom = self.text(note, 48, 113, width=864, size=10.2, color=MUTED)
        assert bottom >= 51, (self.page, "source note too long")
        self.text(f"Burak Şanlı • Hafta 3 • {self.date}", 40, 31, size=8.5, color=MUTED)
        self.text(f"{self.page:02d} / {SLIDES}", 863, 31, width=70, size=8.5, color=MUTED)
        self.c.linkURL(REPO, (40, 16, 500, 36), relative=0, thickness=0)

    def bullets(self, texts, *, y=380, size=16):
        for text in texts:
            self.c.setFillColor(colors.HexColor(TEAL))
            self.c.circle(45, y - 10, 2.6, stroke=0, fill=1)
            y = self.text(text, 61, y, width=850, size=size) - 17
        assert y >= 135, (self.page, "bullets overlap footer")

    def table(self, headers, rows, widths, *, y=383, height=36, size=12):
        assert sum(widths) == 880
        for index, row in enumerate([headers, *rows]):
            self.c.setFillColor(colors.HexColor(PANEL if index % 2 == 0 else BG))
            self.c.rect(40, y - height, 880, height, stroke=0, fill=1)
            x = 49
            for value, width in zip(row, widths):
                bottom = self.text(value, x, y - 7, width=width - 18, size=size,
                                   font="W3Bold" if index == 0 else "W3Body",
                                   color=TEAL if index == 0 else TEXT)
                assert bottom >= y - height + 2, (self.page, value, "table overflow")
                x += width
            y -= height
        assert y >= 136, (self.page, "table overlaps footer")

    def chart(self, filename):
        self.c.drawImage(ImageReader(str(FIGURES / filename)), 40, 150,
                         width=880, height=252, mask="auto")

    def code(self, lines):
        top, gap = 381, 37
        bottom = top - gap * len(lines) - 15
        assert bottom >= 140
        self.c.setFillColor(colors.HexColor(PANEL))
        self.c.roundRect(40, bottom, 880, top - bottom, 6, stroke=0, fill=1)
        for i, line in enumerate(lines):
            assert pdfmetrics.stringWidth(line, "W3Mono", 13) <= 846
            self.text(line, 57, top - 12 - i * gap, size=13, font="W3Mono", color=TEAL)

    def save(self):
        assert self.page == SLIDES
        self.c.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    args = parser.parse_args()
    archive = args.archive.resolve()
    manifest, rows, test_count, probe = load_archive(archive)
    OUT.mkdir(parents=True, exist_ok=True)
    make_figures(archive, rows)
    observed = datetime.fromisoformat(manifest["started_at_utc"]).astimezone(ZoneInfo("Europe/Istanbul"))
    months = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
              "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
    date = f"{observed.day} {months[observed.month - 1]} {observed.year}"
    p = Presentation(date)
    archive_label = str(archive.relative_to(ROOT)) if archive.is_relative_to(ROOT) else archive.name
    source = f"Kaynak: {archive_label} • manifest.json, summary.csv ve görev/iz CSV kayıtları."
    model_note = "Süreler 1 ms adımlı, tek CPU referans modeline aittir; Linux performans artışı değildir."

    p.start("Gecikme Odaklı CPU Zamanlama", "Hafta 3 — İzlenebilir model ve parametre pilotu", source)
    p.text("HARRAN ÜNİVERSİTESİ", 40, 365, size=20, font="W3Bold")
    p.text("Bilgisayar Mühendisliği • Bitirme Projesi", 40, 320, size=17, color=MUTED)
    p.text("Burak Şanlı\nÖğrenci Numarası: 210504018", 40, 265, size=18)
    p.text("Danışman: Prof. Dr. Dursun Akaslan", 40, 185, size=16, color=TEAL)

    p.start("İkinci haftadan üçüncü haftaya", "Sonuç üretmenin yanında kararın nedenini de açıklamak", model_note)
    p.bullets(["C modeline her 1 ms aralığı gösteren isteğe bağlı karar ve bütçe izi eklendi.",
               "Yedi ayar, üç iş yükünde aynı zaman dilimli RR referanslarıyla karşılaştırıldı.",
               f"Toplam {test_count} test yöntemi başarılı; iz muhasebesi 30 model koşusunda ayrıca denetlendi.",
               "Çekirdek özellikleri, araçlar ve süreç yetkileri salt okunur ön kontrolde kaydedildi."], size=15.5)

    p.start("Kodun sorumlulukları", "C zamanlama kurallarını; Python deneyleri, kontrolleri ve raporlamayı yürütür.",
            "Önceki Linux ölçüm aracı korunmuştur. Bu haftaki sayısal pilot gerçek süreç gecikme deneyi değildir.")
    p.table(["Dosya", "İşlev"], [
        ["src/scheduler_sim.c", "Görev seçimi ve --trace CSV çıkışı"],
        ["tests/test_trace.py", "Muhasebe, pencere, yaşlandırma ve dosya güvenliği"],
        ["scripts/run_week3.py", "30 koşu, iz doğrulaması ve özet/arşiv üretimi"],
        ["scripts/check_kernel_support.py", "Çekirdek, araç zinciri ve yetki ön kontrolü"],
        ["scripts/build_week3_presentation.py", "Arşivden grafik ve PDF üretimi"],
    ], [365, 515], height=40, size=12)

    p.start("Zaman çizelgesinde ne kaydediliyor?", "Her satır [time_ms, time_ms + 1) aralığını gösterir.",
            "RR izinde bütçe sayacı gözlemlenir; RR görev seçiminde bu sayacı kullanmaz. ready_wait_ms yalnız seçim anında anlamlıdır.")
    p.table(["Alan", "Anlam"], [
        ["time_ms / task_id / class", "Model anı, seçilen görev ve sınıf; boş CPU için id=0"],
        ["reason / dispatched", "Yeni seçimin nedeni veya continue; yeni seçim için 1"],
        ["budget_before_ms / budget_after_ms", "Pencere yenilemesinden sonra / 1 ms çalışmadan sonra"],
        ["window_index / window_reset", "Sabit pencere kimliği ve yenileme işareti"],
        ["remaining_ms / ready_wait_ms", "Çalışma sonrası kalan iş / seçimde son kuyruk beklemesi"],
    ], [390, 490], height=40, size=11.5)

    p.start("Kararı görünür kılan iz", "P0: q=4 ms, pencere=20 ms, bütçe=8 ms, yaşlandırma=20 ms", model_note)
    p.chart("trace.png")

    p.start("Doğrulama ve sınır durumları", f"{test_count} test yöntemi geçti; başarısız veya atlanan test yok.",
            "Kaynak: tests.txt ve ham iz muhasebesi. Seçilmiş sonlu testler genel açlık önleme veya gecikme üst sınırı kanıtı değildir.")
    p.bullets(["İz açık/kapalı iken aynı görev sonuçları; sabit girdide deterministik davranış.",
               "Her görevin CPU ihtiyacı korunuyor; görev varışından önce çalışmıyor.",
               "Bütçe yalnız etkileşimli CPU çalışmasıyla azalıyor; pencere sınırında yenileniyor.",
               "Quantum ortasında pencere yenilenmesi, yaşlandırma eşiği ve erken bütçe kesmesi.",
               "Yalnız etkileşimli görevde ilerleme; yoğun yükte bekleme gerilemesi; dosya koruması."], size=14)

    p.start("Sınırlı parametre pilotu", "Pencere 20 ms sabit; başlangıç ayarı çevresinde her seferinde tek parametre değişir.",
            "7 ayar × 3 iş yükü = 21 politika koşusu; 3 q × 3 iş yükü = 9 RR referansı. Toplam 30 benzersiz model koşusu.")
    p.table(["Ayar", "Quantum (ms)", "Bütçe (ms)", "Yaşlandırma (ms)"],
            [[r["id"], str(r["quantum_ms"]), str(r["budget_ms"]), str(r["aging_ms"])]
             for r in manifest["parameters"]], [180, 220, 220, 260], height=30, size=12)

    p.start("Karışık yük: gecikme ve bekleme", "Her P ayarı aynı quantum değerindeki RR koşusuyla eşleştirilir.",
            "Kaynak: mixed koşuları. Modelde her kısa görev tek CPU burst'üne sahiptir; bu ölçüt Linux uyanma gecikmesi değildir.")
    p.chart("mixed.png")

    p.start("Yoğun etkileşimli yükte ödünleşim", "İlk yanıtın azalması, toplam beklemenin de azalmasını gerektirmez.",
            "Kaynak: interactive_pressure koşuları. Yanıt ve bekleme birlikte değerlendirilir; tek ölçütten genel kazanç çıkarılmaz.")
    p.chart("interactive_pressure.png")

    p.start("Yalnız arka plan iş yükü", "Etkileşimli görev yoksa etkileşimli ilk yanıt ölçütü hesaplanmaz.", model_note)
    cpu_rows = [selected(rows, "cpu_only", f"P{i}") for i in range(7)]
    p.table(["Ayar", "q (ms)", "Son bitiş (ms)", "RR'ye göre fark (ms)", "Boş CPU (ms)"],
            [[r["configuration"], r["quantum_ms"], fmt(number(r, "makespan_ms")),
              fmt(number(r, "makespan_delta_vs_rr_ms")), fmt(number(r, "idle_ms"))]
             for r in cpu_rows], [120, 130, 205, 260, 165], height=30, size=12)

    p.start("Çekirdek ortamının ön kontrolü", "Görünürlük ve yetki kaydı, politika yükleme deneyiyle aynı şey değildir.",
            "Kaynak: kernel_support.json. Eksik sysfs dosyaları, ana çekirdeğin ilgili özelliği desteklemediğini tek başına kanıtlamaz.")
    caps = probe["effective_capabilities"]["effective"]
    def capability(name):
        return "Var" if caps[name] is True else "Yok" if caps[name] is False else "Bilinmiyor"
    def observation(data):
        return str(data.get("value", "Okunabilir")) if data["status"] == "readable" else "Görünür / okunur değil"
    p.table(["Kontrol", "Bu ortamda gözlenen durum"], [
        ["Çalışan çekirdek", probe["kernel"]["release"]],
        ["sched_ext durum arayüzü", observation(probe["sched_ext_state"])],
        ["Çekirdek BTF arayüzü", observation(probe["btf_vmlinux"])],
        ["CAP_BPF / CAP_SYS_ADMIN", capability("CAP_BPF") + " / " + capability("CAP_SYS_ADMIN")],
        ["Politika yükleme ve geri dönüş", "Henüz doğrulanmadı; ayrı test konuğu gerekiyor"],
    ], [350, 530], height=40, size=12)

    mixed = selected(rows, "mixed", "P0")
    mixed_rr = selected(rows, "mixed", "rr-q4")
    pressure = selected(rows, "interactive_pressure", "P0")
    pressure_rr = selected(rows, "interactive_pressure", "rr-q4")
    pressure_p6 = selected(rows, "interactive_pressure", "P6")
    p.start("Bulgular ve geçerlilik sınırları", "Pilot, ayarların davranışını açıklayan bir ön çalışmadır.",
            "Tek deterministik koşunun tekrarı bağımsız örnek sayılmaz. Model; I/O, çok CPU, gerçek kesme ve bağlam değiştirme maliyetini kapsamaz.")
    p.bullets([
        f"P0 / mixed: ortalama ilk yanıt {fmt(number(mixed_rr, 'interactive_response_mean_ms'))} → {fmt(number(mixed, 'interactive_response_mean_ms'))} ms.",
        f"P0 / yoğun yük: toplam bekleme {fmt(number(pressure_rr, 'interactive_waiting_mean_ms'))} → {fmt(number(pressure, 'interactive_waiting_mean_ms'))} ms.",
        f"P6 / yoğun yük: ilk yanıt {fmt(number(pressure_rr, 'interactive_response_mean_ms'))} → {fmt(number(pressure_p6, 'interactive_response_mean_ms'))} ms; bekleme {fmt(number(pressure_p6, 'interactive_waiting_mean_ms'))} ms'ye yükseliyor.",
        "Parametre pilotu genel olarak en iyi ayarı belirlemez; iki ölçüt ve arka plan ilerlemesi birlikte incelenir.",
        "Çekirdekte özel politika yüklenmedi. Gerçek P95 uyanma gecikmesi karşılaştırması sonraki deney aşamasıdır.",
    ], size=14)

    p.start("Terminalden yeniden üretim", "Linux veya Ubuntu/WSL terminali • Komutlar depo kökünde çalıştırılır.",
            "Trace dosyası mevcutsa korunur ve komut hata verir. mktemp -d her gösterimde yeni bir klasör oluşturur.")
    p.code(["make && make test", "demo=$(mktemp -d)",
            './build/scheduler_sim --policy interactive --trace "$demo/trace.csv" workloads/mixed.csv',
            'head -n 12 "$demo/trace.csv"', "make week3", "make kernel-check"])

    p.start("Sonraki geliştirme aşaması", "Referans modelden güvenli çekirdek deneyine geçiş", source)
    p.bullets(["Ayrı test konuğu ve geri yüklenebilir görüntü; çekirdek sürümü/yapılandırması ile araç zincirini sabitlemek.",
               "sched_ext örneğini derlemek, yüklemek, etkinliğini ve güvenli geri dönüşü doğrulamak.",
               "Bütçe ve yaşlandırma kurallarını çalışma süresi muhasebesiyle çekirdek olaylarına aktarmak.",
               "Ardından eşleştirilmiş gerçek deneylerde P95 uyanma, arka plan ilerlemesi ve maliyeti birlikte ölçmek."], size=15)
    p.save()
    print(f"Created {PDF.relative_to(ROOT)} ({SLIDES} slides) and 3 figures from {archive}")


if __name__ == "__main__":
    main()
