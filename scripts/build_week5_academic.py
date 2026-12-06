#!/usr/bin/env python3
"""Build the Week 5 Turkish report and slide PDF from verified archives."""
import argparse
import csv
import hashlib
import io
import json
from html import escape
from pathlib import Path
import re
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
BG, PANEL, TEXT, MUTED = "#0B1728", "#11253B", "#E5EDF7", "#ACBDCF"
TEAL, BLUE, ORANGE, INK = "#2BD0C3", "#69AFFF", "#F9B66B", "#17283C"
MODEL = "experiments/hafta5/2026-12-06-model"
AA = "experiments/hafta5/2026-12-06-cloud"
FAMS = {"eszamanli": "Eşzamanlı", "seyrek": "Seyrek", "kume": "Kümeli"}
SLIDES = 14
W, H = 960, 540


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archives(repo):
    path = repo / MODEL
    manifest = json.loads((path / "manifest.json").read_text())
    with (path / "summary.csv").open() as handle:
        rows = {(r["family"], r["configuration"]): r for r in csv.DictReader(handle)}
    assert len(rows) == 30 and set(f for f, _ in rows) == set(FAMS)
    assert digest(path / "summary.csv") == manifest["artifacts_sha256"]["summary.csv"]
    with zipfile.ZipFile(path / "ham-izler.zip") as bundle:
        raw = bundle.read("traces/eszamanli-P0.csv")
        assert hashlib.sha256(raw).hexdigest() == manifest["artifacts_sha256"]["traces/eszamanli-P0.csv"]
    trace = list(csv.DictReader(io.StringIO(raw.decode())))
    aa = json.loads((repo / AA / "summary.json").read_text())
    sums = dict(line.strip().split(maxsplit=1)[::-1]
                for line in (repo / AA / "sha256sums.txt").read_text().splitlines() if line.strip())
    assert sums["summary.json"] == digest(repo / AA / "summary.json")
    assert aa["pairs"] == 6 and aa["order_counts"] == {"AB": 3, "BA": 3}
    return rows, trace, aa


def fmt(x):
    return f"{float(x):.3f}".rstrip("0").rstrip(".").replace(".", ",")


def save_figures(out, data, trace, aa):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
        "axes.edgecolor": "#B0BCCC", "text.color": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.titlecolor": INK})
    colorset = ("#087E78", "#2B5F9B", "#A75824")
    f, ax = plt.subplots(1, 3, figsize=(13, 3.5), layout="constrained", sharey=False)
    labels = [f"P{i}" for i in range(7)]
    for a, (family, name) in zip(ax, FAMS.items()):
        a.axhline(0, color="#5B6978", linewidth=.9)
        for key, color, legend in zip((
            "interactive_response_mean_delta_vs_rr_ms",
            "interactive_waiting_mean_delta_vs_rr_ms",
            "background_max_ready_gap_delta_vs_rr_ms"), colorset,
            ("Ort. ilk yanıt", "Ort. toplam bekleme", "En uzun AP hazır bekleme")):
            a.plot(labels, [float(data[family, l][key]) for l in labels],
                   marker="o", linewidth=1.6, ms=4, label=legend, color=color)
        a.set_title(name, loc="left", fontweight="bold")
        a.set_ylabel("Özel − eşleşen RR (model ms)")
        a.grid(axis="y", alpha=.21)
        a.set_ylim(-15, 23)
    ax[0].legend(loc="upper left", frameon=False, fontsize=8)
    f.savefig(out / "model_farklari.png", dpi=175, facecolor="white")
    plt.close(f)

    f, (a, b) = plt.subplots(2, 1, figsize=(12, 3.8), sharex=True,
                              gridspec_kw={"height_ratios": [2, 1]},
                              layout="constrained")
    trace = trace[:37]
    for r in trace:
        t, tid = int(r["time_ms"]), int(r["task_id"])
        a.barh(tid, 1, left=t, height=.63, color=colorset[r["class"] != "interactive"],
               edgecolor="white", linewidth=.35)
    a.set_yticks(range(1, 13))
    a.set_ylabel("Görev kimliği")
    b.step(range(len(trace)), [int(r["budget_before_ms"]) for r in trace],
           color=colorset[0], linewidth=1.7, where="post")
    b.set_ylabel("Bütçe (ms)")
    b.set_xlabel("Model zamanı (ms)")
    b.set_xlim(0, 36)
    for t in (8, 20, 32):
        for plot in (a, b):
            plot.axvline(t, linewidth=1, color=colorset[2], linestyle=":")
    a.set_title("Eşzamanlı P0: t = 8 bütçe kesmesi, t = 20 yenileme, t = 32 sıfır bütçede yaşlandırma",
                loc="left", fontweight="bold")
    f.savefig(out / "karar_izi.png", dpi=175, facecolor="white")
    plt.close(f)

    f, a = plt.subplots(figsize=(9, 2.8), layout="constrained")
    for p in aa["per_pair"]:
        d = p["delta_B_minus_A"]["response_p95_ns"] / 1e6
        color = colorset[0 if p["order"] == "AB" else 1]
        a.scatter(d, p["pair"], color=color, s=40, zorder=3)
        a.annotate(p["order"], (d, p["pair"]), xytext=(7, -3),
                   textcoords="offset points", fontsize=8, color=color)
    med = aa["metrics"]["response_p95_ns"]["median_delta"] / 1e6
    a.axvline(0, color="#6E7F90", lw=1)
    a.axvline(med, color=colorset[2], lw=1, linestyle="--", label=f"Medyan {fmt(med)} ms")
    a.set_xlabel("Yanıt P95 farkı, B − A (gerçek ms)")
    a.set_ylabel("Eşleşme")
    a.yaxis.set_major_locator(MaxNLocator(integer=True))
    a.grid(axis="x", alpha=.21)
    a.legend(frameon=False, loc="upper left")
    a.set_xlim(-4, 4.5)
    f.savefig(out / "aa_yanit.png", dpi=175, facecolor="white")
    plt.close(f)


def setup_fonts():
    base = Path("/usr/share/fonts/truetype/dejavu")
    for key, filename in (("D", "DejaVuSans.ttf"), ("DB", "DejaVuSans-Bold.ttf"),
                          ("DM", "DejaVuSansMono.ttf")):
        pdfmetrics.registerFont(TTFont(key, str(base / filename)))
    pdfmetrics.registerFontFamily("D", normal="D", bold="DB", italic="D", boldItalic="DB")


def markup(s):
    s = escape(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s


def build_report(out):
    H1 = ParagraphStyle("h1", fontName="DB", fontSize=24, leading=30,
                        textColor=colors.HexColor(INK), spaceAfter=14)
    H2 = ParagraphStyle("h2", fontName="DB", fontSize=13, leading=17,
                        spaceAfter=8, spaceBefore=12, keepWithNext=True, textColor=colors.HexColor("#096B69"))
    BODY = ParagraphStyle("body", fontName="D", fontSize=9.5, leading=14,
                          spaceAfter=8, textColor=colors.HexColor(INK))
    CELL = ParagraphStyle("cell", parent=BODY, fontSize=8, leading=10.6, spaceAfter=0)
    HEAD = ParagraphStyle("head", parent=CELL, fontName="DB", textColor=colors.white)
    CAP = ParagraphStyle("caption", parent=BODY, fontSize=8, alignment=TA_CENTER)
    WID = A4[0] - 86
    lines = (out / "teknik_rapor.md").read_text().splitlines()
    story, i = [], 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip():
            continue
        if line.startswith("|"):
            entries = [line]
            while i < len(lines) and lines[i].startswith("|"):
                entries.append(lines[i])
                i += 1
            n = len(line.strip("|").split("|"))
            entries = [e.strip("|").split("|") for k, e in enumerate(entries) if k != 1]
            weights = {2: [.32,.68], 3: [.24,.39,.37], 4:[.17,.45,.14,.24],
                       5:[.14,.21,.21,.24,.20], 6:[.12,.18,.15,.17,.16,.22]}[n]
            t = Table([[Paragraph(markup(v.strip()), HEAD if j==0 else CELL) for v in row]
                       for j,row in enumerate(entries)], colWidths=[w*WID for w in weights],
                       repeatRows=1, hAlign="LEFT")
            t.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#14354B")),
                ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#EFF5F8"),colors.white]),
                ("LINEBELOW",(0,-1),(-1,-1),.45,colors.HexColor("#AFC3CB")),
                ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),6),
                ("BOTTOMPADDING",(0,0),(-1,-1),6)]))
            story += [t, Spacer(1,9)]
            continue
        if line.startswith("!["):
            caption, path = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line).groups()
            probe = Image(out / path)
            img = Image(out / path, width=WID - 12,
                        height=(WID - 12) * probe.imageHeight / probe.imageWidth)
            story += [img, Paragraph(escape(caption), CAP)]
            continue
        if line.startswith("# "):
            story.append(Paragraph(markup(line[2:]), H1))
        elif line.startswith("## "):
            story.append(Paragraph(markup(line[3:]), H2))
        elif line.startswith("    "):
            code = ParagraphStyle("code", parent=BODY, fontName="DM", fontSize=7.1, leading=10,
                                  spaceAfter=2, backColor=colors.HexColor("#EDF4F7"))
            story.append(Paragraph(markup(line.strip()), code))
        else:
            story.append(Paragraph(markup(line.rstrip()), BODY))
    pdf = SimpleDocTemplate(str(out / "Burak_Sanli_Hafta5_Teknik_Rapor.pdf"), pagesize=A4,
        rightMargin=43,leftMargin=43,topMargin=63,bottomMargin=47,
        title="Hafta 5 | Zamanlama modelinin genişletilmesi ve sınır durumları", author="Burak Şanlı")
    def frame(c, doc):
        width, height = A4
        c.setStrokeColor(colors.HexColor("#9FBDC2"))
        c.line(43,height-44,width-43,height-44)
        c.line(43,33,width-43,33)
        c.setFont("D",8)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(43,height-35,"HARRAN ÜNİVERSİTESİ  /  BİTİRME PROJESİ")
        c.drawString(43,20,"Burak Şanlı  /  Hafta 5  /  Teknik araştırma raporu")
        c.drawRightString(width-43,20,str(doc.page))
    pdf.build(story,onFirstPage=frame,onLaterPages=frame,canvasmaker=lambda *a, **k: Canvas(*a, **(k | {"invariant": 1})))


def build_deck(out, data):
    c = Canvas(str(out / "Burak_Sanli_Hafta5_CPU_Zamanlama.pdf"), pagesize=(W,H), invariant=1)
    c.setAuthor("Burak Şanlı")
    c.setTitle("Gecikme Odaklı CPU Zamanlama | Hafta 5")
    page = 0
    def p(s, x, top, w, size=20, color=TEXT, font="D"):
        obj = Paragraph(escape(s), ParagraphStyle("s", fontName=font, fontSize=size,
            textColor=colors.HexColor(color), leading=size*1.28))
        _, h = obj.wrap(w, 540)
        assert top-h>55, (page, s, top-h)
        obj.drawOn(c,x,top-h)
        return top-h
    def start(title, subtitle="", cover=False):
        nonlocal page
        page += 1
        c.setFillColor(colors.HexColor(BG))
        c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(colors.HexColor(TEAL))
        c.rect(40,496,40,3,fill=1,stroke=0)
        p(title,40,479,880,30 if cover else 27,TEXT,"DB")
        p(subtitle,40,429 if cover else 438,880,14,TEAL)
    def end(source):
        c.setStrokeColor(colors.HexColor("#41576C"))
        c.line(40,58,920,58)
        p(source,47,81,862,9,MUTED)
        c.setFont("D",8)
        c.setFillColor(colors.HexColor(MUTED))
        c.drawString(40,27,"Burak Şanlı · Hafta 5 · 6 Aralık 2026 UTC")
        c.drawRightString(920,27,f"{page:02} / {SLIDES}")
        c.showPage()
    def blocks(entries, top=390):
        y = top
        for label, body in entries:
            y = p(label,44,y,864,20,TEAL,"DB")
            y = p(body,44,y-5,864,18,TEXT)-25
    def exhibit(path, y=113, height=288):
        c.drawImage(str(out / "grafikler" / path),40,y,width=880,height=height,
                    preserveAspectRatio=True,anchor="c")
    start("Gecikme Odaklı CPU Zamanlama", "Hafta 5: Üç yeni model yükü ve karşı örnekler", True)
    p("HARRAN ÜNİVERSİTESİ",40,363,880,24,TEXT,"DB")
    p("Bilgisayar Mühendisliği · Bitirme Projesi",40,320,880,18,MUTED)
    p("Burak Şanlı · Öğrenci No: 210504018",40,258,880,20)
    p("Danışman: Prof. Dr. Dursun Akaslan",40,205,880,18,TEAL)
    end("Kaynak: 2209/A Araştırma Önerisi ve Hafta 5 doğrulanmış model arşivi.")
    start("İP2, model kurallarını ve sınırlarını inceler","Araştırma önerisi, 5–8. haftalar")
    blocks([("Araştırma sorusu", "İlk yanıt kısalırken işin toplam beklemesi veya arka plan ilerlemesi nasıl değişiyor?"),
            ("Hafta 3 ile bağlantı", "21 politika ve 9 RR koşusu önceki üç girdiye aitti. Hafta 5 aynı yöntemi yeni girdilere uyguluyor."),
            ("Bu haftanın kanıtı", "Üç yeni aile, 30 model koşusu ve adım bazında denetlenmiş karar izleri.")])
    end("Kaynak: Öneri §1.2 ve §3.1, s. 4 ve 10; Hafta 3 ve Hafta 5 manifestleri.")
    start("Bir model adımında hangi karar verilir?","Tek CPU · 1 ms iz adımı")
    blocks([("Zaman sınırı", "Pencere sayacını yenile, gelen işleri sıraya ekle, bitmiş dilimi veya tükenmiş bütçeyi değerlendir."),
            ("Yeni seçim gerekirse", "Önce eşiğini aşan en eski hazır iş. Ardından bütçeye göre sınıf tercihi, son olarak FIFO."),
            ("İstisnalar", "Yenileme ve yaş eşiği tek başına dilimi kesmez. Arka plan yoksa etkileşimli iş sıfır bütçede ilerleyebilir.")])
    end("Kaynak: src/scheduler_sim.c; bağımsız hazır liste oynatımı.")
    start("İlk yanıt ile toplam bekleme farklıdır","Bitiş ve zamanlama izinden hesaplanır")
    blocks([("İlk yanıt = ilk çalışma − geliş", "Görevin ilk CPU adımına kadar geçen süre. İlk adımdan sonraki beklemeleri kapsamaz."),
            ("Toplam bekleme = bitiş − geliş − CPU talebi", "Yeniden kuyruklanmalar da hesaba katılır. En uzun arka plan hazır beklemesi ayrıca raporlanır."),
            ("P95 bu örneklerde maksimumdur", "8 veya 12 kısa görevde yakın sıra P95 en büyük ilk yanıtı verir. Linux uyanma P95'i ayrı bir ölçümdür.")])
    end("Kaynak: summary.csv; görev ve iz CSV'leri.")
    start("Üç yeni aile farklı sıra baskıları oluşturur","Girdiler geliş sırasını ve CPU talebini tanımlar")
    blocks([("Eşzamanlı · 8 kısa, 4 uzun", "Tüm işler t=0'da gelir. Hazır kuyruk sırası ve yaş eşitliği sınanır."),
            ("Seyrek · 8 kısa, 3 uzun", "Kısa işler 11 ms aralıkla gelir. 25 ms boş CPU ve kısa çekişme dönemleri vardır."),
            ("Kümeli · 12 kısa, 3 uzun", "Üç dalga bütçe penceresi sınırlarını yoklar: 0–1, 17–18 ve 39–40 ms.")])
    end("Kaynak: experiments/hafta5/2026-12-06-model/inputs/ ve summary.csv.")
    start("Yedi ayar, üç eşleşen RR dilimi","P0: q=4 ms, B=8 ms, A=20 ms. Pencere sabit 20 ms.")
    blocks([("P1 ve P2 · Dilim", "q=2 veya q=8 ms. RR2 ve RR8 ile eşleşir."),
            ("P3 ve P4 · Bütçe", "B=4 veya B=12 ms. Her iki ayar RR4 ile eşleşir."),
            ("P5 ve P6 · Yaşlandırma", "A=10 veya A=40 ms. Her iki ayar RR4 ile eşleşir.")])
    end("Kaynak: Öneri Çizelge 3. 21 politika + 9 referans koşusu. Deterministik pilot.")
    start("Her koşuda model kararları yeniden oynatıldı","C çıktısı ve ayrı Python hazır liste hesabı")
    blocks([("Adım muhasebesi", "Her satırda seçilen görev, seçim gerekçesi, bütçe ve hazır bekleme karşılaştırıldı."),
            ("Görev muhasebesi", "Gelişten önce çalışma yok. İşin CPU talebi, izdeki çalışma adımlarına ve görev CSV'sine uyuyor."),
            ("Doğrulama kaydı", "49 depo testi geçti. Dört yeni test sıra, eşit yaş ve bozulmuş iz kontrollerini ekledi.")])
    end("Kaynak: model manifesti, tests.txt ve scripts/verify_week5_model.py.")
    start("İlk yanıt ve bekleme her yükte birlikte değişmedi","Negatif değer eşleşen RR'ye göre daha kısa model süresini gösterir")
    exhibit("model_farklari.png",126,266)
    p("Kümeli P3: ilk yanıt +4,167 ms, toplam bekleme +20,417 ms; arka plan en uzun hazır beklemesi −2 ms.",47,123,860,13)
    end("Kaynak: model summary.csv. Grafik eksenleri aynı aralıkta. AP: arka plan.")
    start("Kümeli yükte ortalama iyileşirken uç yanıt arttı","P0 ve P5 farklı dengeler gösterdi")
    r, b, p5 = (data["kume", c] for c in ("RR4","P0","P5"))
    def values(key):
        return " / ".join(fmt(x[key]) for x in (r,b,p5)) + " model ms"
    blocks([("RR4 / P0 / P5 · Ortalama ilk yanıt",values("interactive_response_mean_ms")),
            ("RR4 / P0 / P5 · Ortalama toplam bekleme",values("interactive_waiting_mean_ms")),
            ("RR4 / P0 / P5 · İlk yanıt P95",values("interactive_response_p95_ms"))])
    end("Kaynak: kume koşuları. n=12 kısa görev; yakın sıra P95 maksimumu verir.")
    start("20 ms yaş eşiği, 32 ms ilk yanıtı engellemedi","Eşzamanlı P0 · görev 12, t=0'da hazır, ilk CPU adımı t=32")
    exhibit("karar_izi.png",118,264)
    p("t=8: bütçe kesmesi.  t=20: sayaç yenilenir, önce yaşlandırma.  t=32: görev 12 sıfır bütçede seçilir.",47,116,860,13)
    end("Kaynak: ham-izler.zip / traces/eszamanli-P0.csv ve tasks/eszamanli-P0.csv.")
    start("İlk yanıtı sıfır olan iş sekiz milisaniye bekledi","Seyrek P3 · görev 12")
    blocks([("t=31 · İlk çalışma", "Görev gelişinde hemen çalışır. Bütçe 1'den 0'a iner. İşin 1 ms CPU talebi kalır."),
            ("t=32 · Arka plan seçilir", "Görev 2 yürütülür. Kısa görev CPU'yu yeniden t=40'ta alır."),
            ("t=41 · Bitiş", "İlk yanıt 31 − 31 = 0 ms. Toplam bekleme 41 − 31 − 2 = 8 ms. P0'da toplam bekleme 0 ms.")])
    end("Kaynak: ham-izler.zip / traces/seyrek-P3.csv ve seyrek-P0 görev kaydı.")
    start("Model, gerçek Linux performansını ölçmez","Paketin sonraki adımında hangi sınırlar sınanacak?")
    blocks([("Yeni yükler ve ayrık fazlar", "Gelişleri pencere sınırının iki yanına kaydır. Yoğunluğu ve bütçeyi ayrı değerlendir."),
            ("Ayar seçimi", "Bir girdide iyi görünen ayarı genel optimum ilan etme. Olumsuz sonuçları ve arka plan ölçütlerini sakla."),
            ("Çekirdek deneyi", "Uygun ortamda güvenli yükleme, kapsam ve geri dönüş doğrulandıktan sonra ayrı A/B karşılaştırması gerekir.")])
    end("Kaynak: Öneri §2 ve §3.1. İP2, model genişletmesinin başlangıcı.")
    start("Ek A · Aynı Linux politikasında farklar görüldü","A ve B aynı SCHED_OTHER profilini kullanıyor")
    exhibit("aa_yanit.png",133,247)
    p("6 eşleşme, 12 pencere. Her pencerede 25/25 iş tamamlandı. Veri A/A kontrolüdür ve model pilotuna dahil değildir.",47,123,860,13)
    end("Kaynak: 2026-12-06-cloud/summary.json. Gözlenen uçlar güven aralığı değildir.")
    start("Model, sınırlarını izlerle birlikte belgeliyor","Yeni arşiv: veri, koşu özeti, kod, testler ve kaynak karmaları")
    blocks([("Tamamlanan", "Üç yeni karma yük, 21 özel politika koşusu, 9 eşleşen RR koşusu ve bağımsız iz doğrulaması."),
            ("Sonuç", "İlk yanıt kazancı toplam bekleme veya arka plan ilerlemesi için garanti vermez."),
            ("Yeniden üretim", "Model arşivi scripts/verify_week5_model.py ile, A/A özeti scripts/run_week5.py --verify ile denetlenebilir.")])
    end("Kaynak: Hafta 5 teknik raporu, sunum metni ve iki ayrı deney arşivi.")
    assert page == SLIDES
    c.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    out = args.output or args.repo / "docs/hafta5"
    figures = out / "grafikler"
    figures.mkdir(parents=True, exist_ok=True)
    data, trace, aa = archives(args.repo)
    setup_fonts()
    save_figures(figures, data, trace, aa)
    build_report(out)
    build_deck(out, data)


if __name__ == "__main__":
    main()
