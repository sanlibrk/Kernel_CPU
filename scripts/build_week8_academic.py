#!/usr/bin/env python3
"""Build the Week 8 Turkish report and slide PDF from verified archives."""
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
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
BG, PANEL, TEXT, MUTED = "#0B1728", "#11253B", "#E5EDF7", "#ACBDCF"
TEAL, BLUE, ORANGE, INK = "#2BD0C3", "#69AFFF", "#F9B66B", "#17283C"
ARCHIVE = ROOT / "experiments/hafta8/2026-12-06-model"
FAMS = {"duzensiz_periyot": "Düzensiz periyot", "dalga_gecisi": "Dalga geçişi",
        "degisen_arka_plan": "Değişen arka plan"}
SLIDES, W, H = 14, 960, 540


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
                        spaceAfter=7, spaceBefore=10, keepWithNext=True, textColor=colors.HexColor("#096B69"))
    BODY = ParagraphStyle("body", fontName="D", fontSize=9.4, leading=13,
                          spaceAfter=7, textColor=colors.HexColor(INK))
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
            if line.startswith("## 7."):
                story.append(PageBreak())
            story.append(Paragraph(markup(line[3:]), H2))
        elif line.startswith("    "):
            code = ParagraphStyle("code", parent=BODY, fontName="DM", fontSize=7.1, leading=10,
                                  spaceAfter=2, backColor=colors.HexColor("#EDF4F7"))
            story.append(Paragraph(markup(line.strip()), code))
        else:
            story.append(Paragraph(markup(line.rstrip()), BODY))
    pdf = SimpleDocTemplate(str(out / "Burak_Sanli_Hafta8_Teknik_Rapor.pdf"), pagesize=A4,
        rightMargin=43,leftMargin=43,topMargin=63,bottomMargin=47,
        title="Hafta 8 | Faz duyarlılığı, yük baskısı ve İP2 kapanışı", author="Burak Şanlı")
    def frame(c, doc):
        width, height = A4
        c.setStrokeColor(colors.HexColor("#9FBDC2"))
        c.line(43,height-44,width-43,height-44)
        c.line(43,33,width-43,33)
        c.setFont("D",8)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(43,height-35,"HARRAN ÜNİVERSİTESİ  /  BİTİRME PROJESİ")
        c.drawString(43,20,"Burak Şanlı  /  Hafta 8  /  Teknik araştırma raporu")
        c.drawRightString(width-43,20,str(doc.page))
    pdf.build(story,onFirstPage=frame,onLaterPages=frame,canvasmaker=lambda *a, **k: Canvas(*a, **(k | {"invariant": 1})))


def build_deck(out):
    c = Canvas(str(out / "Burak_Sanli_Hafta8_CPU_Zamanlama.pdf"), pagesize=(W,H), invariant=1)
    c.setAuthor("Burak Şanlı")
    c.setTitle("Gecikme Odaklı CPU Zamanlama | Hafta 8")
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
        c.drawString(40,27,"Burak Şanlı · Hafta 8 · 6 Aralık 2026 UTC")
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
    start("Gecikme Odaklı CPU Zamanlama", "Hafta 8: Faz duyarlılığı, yük baskısı ve İP2 kapanışı", True)
    p("HARRAN ÜNİVERSİTESİ",40,363,880,24,TEXT,"DB")
    p("Bilgisayar Mühendisliği · Bitirme Projesi",40,320,880,18,MUTED)
    p("Burak Şanlı · Öğrenci No: 210504018",40,258,880,20)
    p("Danışman: Prof. Dr. Dursun Akaslan",40,205,880,18,TEAL)
    end("Kaynak: 2209/A araştırma önerisi ve Hafta 8 model arşivi.")
    start("İP2'nin son sorusu: Olumlu sonuç ne kadar dayanıklı?","Hafta 7'de bütün kalibrasyon sınırlarını geçen aday çıkmadı")
    blocks([("Hipotez","Kısa işlerin geliş fazı veya uzun işlerin talebi değişince adayın görünen avantajı kaybolabilir."),
            ("Karşı kontrol","Aynı görevlere yalnız bütün pencere kadar öteleme veya CSV sıra değişikliği uygulanır."),
            ("Hedef","Kuralları, sınırları ve çekirdek prototipine taşınacak varsayımları belgelemek.")])
    end("Kaynak: Öneri §3.1; Hafta 7 teknik raporu.")
    start("Faz ve arka plan baskısı ayrı eksenler","Üç temel girdi · iki uzun iş talebi · beş kısa iş fazı")
    blocks([("Temel girdiler","Düzensiz periyot, dalga geçişi ve değişen arka plan. Hafta 7 sınamasının üç girdi dosyası."),
            ("Kısa iş fazı","Yalnız kısa iş gelişlerine 0, 5, 10, 15 veya 19 ms eklenir."),
            ("Arka plan baskısı","B100: özgün CPU talebi. B150: her arka plan işinin talebi tavan(1,5 × b).")])
    end("Kaynak: sabitlenen protokol, sabit girdi kopyaları ve arşiv manifesti.")
    start("150 baskı koşusu ve 30 kontrol yürütüldü","Aynı kuantum ve pencere bütün koşullarda sabit")
    blocks([("Aynı dilimli referans","Her girdi RR4, P0, P4, P9 ve P10 ile koşuldu. Pencere 20 ms."),
            ("Baskı koşuları","3 aile × 2 baskı seviyesi × 5 faz × 5 ayar: 150 koşu."),
            ("Kontrol koşuları","3 aile × 2 değişmezlik dönüşümü × 5 ayar: 30 koşu.")])
    end("Kaynak: arşiv ozet.csv ve kontroller.csv.")
    start("Üç sınırın tamamı aynı hücrede aranıyor","Fark = özel politika − aynı girdide RR4")
    blocks([("İlk yanıt P95 ve ortalama bekleme","İkisinde de fark 0 veya daha düşük olmalı. İlk yanıt sonrası yeniden bekleme ayrıca sayılır."),
            ("En uzun arka plan hazır beklemesi","Fark en çok +2 model ms. Bu değer işçinin Linux çıktı üretim aralığı değildir."),
            ("Yorum sınırı","Model sınırları, önerideki gerçek Linux başarı hedefleriyle aynı değildir.")])
    end("Kaynak: Hafta 7 protokolündeki eşikler ve Hafta 8 dayaniklilik.json.")
    start("Tam pencere kayması farklı bir deneydir","T20: bütün görevlerin gelişine +20 ms")
    blocks([("Beklenti","İlk 20 ms boş; bundan sonra görev başlangıç ve bitişi +20 ms, pencere sırası +1."),
            ("Korunan değerler","Göreli ölçütler, karar nedeni ve bütçe satırları normalize edildiğinde aynı."),
            ("Sonuç","T20 için 15/15 koşu aynı. Yalnız kısa işleri kaydıran faz deneyine genellenmez.")])
    end("Kaynak: kontroller.csv ve ham normalize iz karşılaştırması.")
    start("CSV satır sırası kararları değiştirmedi","TERS: görev kimliği ve zamanı aynı, satırlar ters")
    blocks([("Uygulama","Görev sonuçları kimlik üzerinden eşlendi. Her model adımı, bütçe ve neden ayrı karşılaştırıldı."),
            ("Sonuç","15/15 TERS geçti. T20 ile toplam 30/30 kontrol."),
            ("Yeniden üretim","540 arşiv CSV'si doğrulandı. Toplam 66 test: beşi yeni dönüşüm ve iz kontrolü.")])
    end("Kaynak: kontroller.csv, tests.txt, manifest.json.")
    start("Bütün hücreleri geçen ayar bulunmadı","RR4'e göre üç model sınırını birlikte sağlayan hücreler")
    exhibit("uygunluk.png",111,300)
    end("Kaynak: arşiv dayaniklilik.json ve ozet.csv. 30 hücre istatistiksel örnek sayısı değildir.")
    start("P4 en çok hücreyi geçti, ama aday olmadı","Uygun hücreler: P0 10/30, P4 20/30, P9 0/30, P10 15/30")
    blocks([("P0","İlk yanıt P95'in en kötü farkı −1 ms, toplam beklemenin en kötü farkı +16,267 ms."),
            ("P4","En uzun arka plan hazır bekleme farkı bazı hücrelerde +5 ms."),
            ("P10","En kötü ilk yanıt farkı −4 ms. Arka plan farkı +11 ms'ye kadar çıktı.")])
    end("Kaynak: dayaniklilik.json; en kötü farklar farklı hücrelerden gelebilir.")
    start("Yalnız faz kayması P4'ü sınırın dışına taşıdı","Düzensiz periyot; aynı hücreye ait RR4 referansı")
    exhibit("faz.png",124,265)
    p("B150'de faz 15 → 19: P4 arka plan farkı −1 → +3 ms. CPU talebi iki fazda da 389 ms.",47,120,860,13)
    end("Kaynak: ozet.csv; B150 ve düzensiz periyot satırları.")
    start("P0 yalnız uygulama referansı olarak devrediliyor","q=4, pencere=20, bütçe=8, yaş eşiği=20 model ms")
    blocks([("Neden P0?","Önerideki başlangıç ayarı ve önceki izlerle karşılaştırılabilir. Üstünlük gösterdiği için seçilmiyor."),
            ("Neden P4 veya P10 değil?","Bazı yüklerde daha iyi sonuç verirler, ancak bütün model sınırlarını korumadılar."),
            ("Karar","İP2 kapanışında kazanan yok. Sonraki Linux pilotu ayrı koşullar ve kanıt ister.")])
    end("Kaynak: Hafta 8 teknik raporu ve 2209/A önerisi.")
    start("Çekirdeğe geçişte model kararları gözlenebilir olmalı","G1–G8 sözleşmesi; gelecekteki prototip kabul denetimi")
    blocks([("Kapsam ve zaman","Yalnız açıkça seçilmiş deney görevleri. Pencere, gerçek CPU süresi ve hazır yaşı ayrı olay alanları."),
            ("İstisna ve yaşam döngüsü","Bütçenin sıfıra doyması, yaşlandırma, yalnız hazır sınıf ve çıkışta temizleme ayrı sınanır."),
            ("Geri dönüş","İzole konukta yükleme, kapsam ve kaldırma sonrası varsayılan ayrı kanıtlanır.")])
    end("Kaynak: gecis_sozlesmesi.md. Ölçülmüş çekirdek çıktısı değildir.")
    start("Bu deneyin sonucunu Linux'a genellemiyorum","Tek CPU modeli ve kontrollü girdi değişiklikleri")
    blocks([("Dış geçerlilik","Üç sabit temel girdi, iki yük seviyesi, beş faz. Gerçek iş dağılımını örneklemiyor."),
            ("Ölçüm farkı","Hazır kuyruk beklemesi Linux işçi throughput'u veya uyanma P95'i değildir."),
            ("Yükleme kapısı","Yetki, araç, kapsam veya geri dönüş eksikse gerçek gecikme karşılaştırmasına geçilmeyecek.")])
    end("Kaynak: teknik rapor §7 ve geçiş sözleşmesi.")
    start("İP2 kapanışı: kanıt ve sınır aynı arşivde","180 model koşusu · 66 test · kazanan yok")
    blocks([("Deney kanıtı","150 baskı koşusu ve 30 değişmezlik denetimi. Ham CSV ve yeniden hesaplanabilir karar."),
            ("Devir","P0 başlangıç referansı ve gözlenebilir İP3 kabul maddeleri."),
            ("Yeniden üretim","scripts/run_week8_model.py --verify ile arşivi denetle.")])
    end("Kaynak: Hafta 8 teknik rapor, geçiş sözleşmesi ve deney arşivi.")
    assert page==SLIDES
    c.save()


def figures(out,rows,score):
    from fractions import Fraction
    import numpy as np
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"text.color":INK,
                        "axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK})
    labels=list(score["stress"])
    cells=[r["input"] for r in rows if r["configuration"]=="RR4" and r["kind"] in ("B100","B150")]
    data=[[c in score["stress"][p]["pass_cells"] for c in cells] for p in labels]
    fig,ax=plt.subplots(figsize=(11,3.3),layout="constrained")
    ax.imshow(data,aspect="auto",cmap=ListedColormap(["#E7A18A","#1B766F"]),vmin=0,vmax=1)
    ax.set_yticks(range(4),[f"{p}  ({score['stress'][p]['passing']}/30)" for p in labels])
    for i, row in enumerate(data):
        for j, good in enumerate(row):
            ax.text(j,i,"+" if good else "−",color="white" if good else "#582B1C",
                    ha="center",va="center",fontsize=6,fontweight="bold")
    ax.set_xticks(range(30),[int(c.split("F")[-1]) for c in cells])
    ax.set_xlabel("Her beşli grup içinde kısa iş fazı (model ms); ilk B100, sonra B150")
    ax.xaxis.set_tick_params(labelsize=7,length=0)
    for edge in (4.5,9.5,14.5,19.5,24.5):
        ax.axvline(edge,color="white",lw=1.5)
    for start,fam in zip((4.5,14.5,24.5),FAMS.values(),strict=True):
        ax.text(start,-.73,fam,ha="center",va="bottom",fontweight="bold",clip_on=False)
    ax.set_title("Yeşil (+): üç sınır da sağlandı. Turuncu (−): en az bir sınır aşıldı.",pad=29,loc="left")
    fig.savefig(out/"uygunluk.png",dpi=180,facecolor="white")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.8,3.1),layout="constrained")
    for cfg, color in (("P4","#0A746C"),("P10","#AB5523")):
        for load,style in (("B100","--"),("B150","-")):
            group=[r for r in rows if r["family"]=="duzensiz_periyot" and r["configuration"]==cfg
                   and r["kind"]==load]
            ax.plot([int(r["phase_ms"]) for r in group],[float(Fraction(r["d_bg_gap"])) for r in group],
                    style,marker="o",color=color,label=f"{cfg} / {load}")
    ax.axhline(2,color="#2C5D9C",linewidth=1,linestyle=":",label="Model sınırı: +2")
    ax.axhline(0,color="#515C68",linewidth=.7)
    ax.set_xticks([0,5,10,15,19])
    ax.set_ylim(-3,14.5)
    ax.set_ylabel("Hazır bekleme Δ (model ms)")
    ax.set_xlabel("Kısa iş fazı (model ms)")
    ax.grid(axis="y",alpha=.17)
    ax.legend(loc="upper left",frameon=False,ncols=3,fontsize=8)
    fig.savefig(out/"faz.png",dpi=180,facecolor="white")
    plt.close(fig)


def main():
    from run_week8_model import verify
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=ARCHIVE)
    parser.add_argument("--output",type=Path,default=ROOT/"docs/hafta8")
    args=parser.parse_args()
    if verify(args.archive)!=(180,30):
        raise ValueError("Unexpected stress/control totals")
    with (args.archive/"ozet.csv").open() as f:
        rows=list(csv.DictReader(f))
    score=json.loads((args.archive/"dayaniklilik.json").read_text())
    if score["winner"] is not None:
        raise ValueError("Report expects the no-promotion archive")
    setup_fonts()
    (args.output/"grafikler").mkdir(parents=True,exist_ok=True)
    figures(args.output/"grafikler",rows,score)
    build_report(args.output)
    build_deck(args.output)


if __name__=="__main__":
    main()
