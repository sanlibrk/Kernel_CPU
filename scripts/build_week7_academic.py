#!/usr/bin/env python3
"""Build the Week 7 Turkish report and slide PDF from verified archives."""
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
ARCHIVE = ROOT / "experiments/hafta7/2026-12-06-model"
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
            story.append(Paragraph(markup(line[3:]), H2))
        elif line.startswith("    "):
            code = ParagraphStyle("code", parent=BODY, fontName="DM", fontSize=7.1, leading=10,
                                  spaceAfter=2, backColor=colors.HexColor("#EDF4F7"))
            story.append(Paragraph(markup(line.strip()), code))
        else:
            story.append(Paragraph(markup(line.rstrip()), BODY))
    pdf = SimpleDocTemplate(str(out / "Burak_Sanli_Hafta7_Teknik_Rapor.pdf"), pagesize=A4,
        rightMargin=43,leftMargin=43,topMargin=63,bottomMargin=47,
        title="Hafta 7 | Görülmemiş yüklerde genelleme ve parametre ödünleşimi", author="Burak Şanlı")
    def frame(c, doc):
        width, height = A4
        c.setStrokeColor(colors.HexColor("#9FBDC2"))
        c.line(43,height-44,width-43,height-44)
        c.line(43,33,width-43,33)
        c.setFont("D",8)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(43,height-35,"HARRAN ÜNİVERSİTESİ  /  BİTİRME PROJESİ")
        c.drawString(43,20,"Burak Şanlı  /  Hafta 7  /  Teknik araştırma raporu")
        c.drawRightString(width-43,20,str(doc.page))
    pdf.build(story,onFirstPage=frame,onLaterPages=frame,canvasmaker=lambda *a, **k: Canvas(*a, **(k | {"invariant": 1})))


def build_deck(out):
    c = Canvas(str(out / "Burak_Sanli_Hafta7_CPU_Zamanlama.pdf"), pagesize=(W,H), invariant=1)
    c.setAuthor("Burak Şanlı")
    c.setTitle("Gecikme Odaklı CPU Zamanlama | Hafta 7")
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
        c.drawString(40,27,"Burak Şanlı · Hafta 7 · 6 Aralık 2026 UTC")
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
    start("Gecikme Odaklı CPU Zamanlama", "Hafta 7: Görülmemiş yüklerde genelleme ve parametre ödünleşimi", True)
    p("HARRAN ÜNİVERSİTESİ",40,363,880,24,TEXT,"DB")
    p("Bilgisayar Mühendisliği · Bitirme Projesi",40,320,880,18,MUTED)
    p("Burak Şanlı · Öğrenci No: 210504018",40,258,880,20)
    p("Danışman: Prof. Dr. Dursun Akaslan",40,205,880,18,TEAL)
    end("Kaynak: 2209/A araştırma önerisi ve Hafta 7 model arşivi.")
    start("İyi görünen bir parametre yeni yükte de çalışır mı?","İP2: politika/model genişletme ve sınır koşulları")
    blocks([("Araştırma sorusu","İlk yanıt kısaldığında toplam bekleme ve arka plan ilerlemesi birlikte korunabiliyor mu?"),
            ("Bu haftanın katkısı","Kalibrasyon ve ayrılmış sınama. Aynı dilimli RR karşılaştırmaları. Çok ölçütlü aday elemesi."),
            ("Kapsam","Tek CPU modeli. Linux çekirdeğine yeni politika yüklenmedi veya karşılaştırmalı performans ölçülmedi.")])
    end("Kaynak: Öneri §2 ve §3.1, s. 7 ve 10.")
    start("Altı girdi kullanım amaçlarına göre ayrıldı","Üç yeni aile, her ailede bir kalibrasyon ve bir ayrılmış sınama girdisi")
    blocks([("Düzensiz periyot","Her iki kümede 24 kısa ve 4 arka plan işi. Geliş aralıkları ve uzun iş talepleri değişiyor."),
            ("Dalga geçişi","24 kısa işten 30'a. Dalga fazları ve dalga genişliği değişiyor."),
            ("Değişen arka plan","24 kısa işten 28'e. Yedi arka plan işi, sonraki daha uzun CPU talepleri.")])
    end("Kaynak: workloads/hafta7 ve deney arşivindeki girdi anlık görüntüleri.")
    start("84 model koşusu aynı kuantumla eşleştirildi","6 girdi × (11 politika + 3 RR)")
    blocks([("P0–P6","20 ms pencere. P0: q=4, B=8, A=20. Diğer ayarlar tek faktör değiştiriyor."),
            ("P7–P10","Dört ek ayar, dilim–bütçe veya bütçe–yaşlandırma çiftlerini belirli noktalarda değiştiriyor."),
            ("Eşleşme ve seçim","RR2, RR4, RR8 yalnız kendi dilimleriyle kıyaslanıyor. Aday seçimi sadece q=4.")])
    end("Kaynak: scripts/run_week7_model.py ve ozet.csv.")
    start("Hız, yeniden kuyruklanma ve arka plan ayrı eksenler","Özel politika eksi aynı dilimli RR; negatif süre farkı daha kısa")
    blocks([("İlk yanıt P95","Gelişten ilk CPU adımına. Bu haftaki iş sayılarında yakın sıra P95 sondan ikinci değer."),
            ("Toplam bekleme ortalaması","Bitiş eksi geliş eksi toplam CPU talebi. Yeniden kuyruklanmalar dahil."),
            ("En uzun arka plan hazır beklemesi","Hazır kuyruktaki en uzun ardışık bekleme. Linux işçi çıktı aralığı veya işlem hacmi değil.")])
    end("Kaynak: görev CSV'leri, iz CSV'leri ve rapor §4.")
    start("Kalibrasyon kuralı sonuçlara bakılmadan sabitlendi","Sınama girdileri aday seçiminde kullanılmadı")
    blocks([("En kötü hücre","Üç kalibrasyon farkının her ölçüt için ayrı maksimumunu al."),
            ("Uygunluk sınırı","İlk yanıt P95 ≤ 0, toplam bekleme ≤ 0, arka plan hazır bekleme ≤ +2 model ms."),
            ("Pareto ve aday","Pareto listesi ödünleşimleri görünür kılar. Sınırları sağlayan ayar yoksa aday yok.")])
    end("Kaynak: karar.json ve test_week7_model.py. Sınırlar Linux başarı hedefi değildir.")
    start("Arşiv her kararı yeniden hesaplayabiliyor","168 ham CSV: 84 görev listesi ve 84 zaman çizelgesi")
    blocks([("CPU muhasebesi","Görev süresi, ilk ve son çalışma ve kuyruk zamanı izden doğrulandı."),
            ("Bağımsız seçim hesabı","Python hazır liste oynatımı her seçim gerekçesini ve bütçeyi denetliyor."),
            ("54 test başarılı","Beş yeni test; arşiv doğrulayıcısı 84 koşuyu ve karar kaydını ham veriden yeniden kuruyor.")])
    end("Kaynak: tests.txt, manifest.json ve ham-izler.zip.")
    start("Kalibrasyonda hiçbir ayar üç koşulu da sağlamadı","Isı haritasında her sütun farklı bir en kötü farkı gösterir")
    exhibit("kalibrasyon.png",101,307)
    end("Kaynak: karar.json. Hücreler model ms. Negatif daha kısa süreyi gösterir.")
    start("P10 kısa işleri hızlandırdı, arka plan sınırını aştı","Düzensiz periyot kalibrasyon girdisi")
    blocks([("Kısa işlerde kazanım","Üç kalibrasyon yükünün en kötü P95 farkı −7 ms, toplam bekleme farkı −2,458 ms."),
            ("Uzun işte kayıp","Düzensiz periyot girdisinde en uzun hazır bekleme RR4'te 24 ms, P10'da 31 ms."),
            ("Uygunluk kararı","+7 ms > +2 ms. İki eksende iyileşme üçüncü eksendeki ihlali ortadan kaldırmıyor.")])
    end("Kaynak: ozet.csv ve karar.json. P10: q=4, B=12, A=40 model ms.")
    start("31 ms bekleme tek bir model işinde izlenebiliyor","P10 · Düzensiz periyot · Arka plan görevi 4")
    blocks([("t=111","Görev 4 yeniden hazır. Başka kısa ve uzun işler sırayla CPU alıyor."),
            ("t=136 ve t=140","Bütçe sıfırda görev 1'i seçiyor. Yeni pencerede sayaç yenileniyor ve görev 117 başlıyor."),
            ("t=142","Görev 4 FIFO ile seçiliyor. Bekleme 31 ms, yaşlandırma eşiği 40 ms.")])
    end("Kaynak: ham-izler.zip / traces/kalibrasyon-duzensiz_periyot-P10.csv.")
    start("Ayrılmış sınamada P0 yalnız referans olarak kaldı","Kalibrasyon aday üretmedi. Sınama sonucu aday seçimine geri beslenmedi.")
    exhibit("sinama.png",112,284)
    p("Dalga P0: İlk yanıt P95 −9 ms, ortalama toplam bekleme +14,767 ms.",47,110,860,14)
    end("Kaynak: ozet.csv, sinama satırları, P0 ve RR4.")
    start("İlk yanıt kazancı toplam beklemeyi garanti etmiyor","Dalga geçişi, ayrılmış sınama")
    blocks([("İlk yanıt P95","RR4: 53 ms.  P0: 44 ms."),
            ("Ortalama toplam bekleme","RR4: 43,800 ms.  P0: 58,567 ms."),
            ("Yorum","İlk CPU erişiminden sonra kısa işler tekrar bekleyebilir. Ortalama ve uç ölçütleri ayrı okuyorum.")])
    end("Kaynak: ozet.csv ve ham görev CSV'leri. Bütün birimler model ms.")
    start("Bir sonraki adım girdileri genişletmek","İP2 henüz gerçek çekirdek karşılaştırması yapmıyor")
    blocks([("Yeni yükler","Daha fazla geliş fazı, daha seyrek geliş ve saf arka plan denetimi."),
            ("Karar kuralı","Ölçülere baktıktan sonra sınırı gevşetme. Yeni seri için protokolü önceden tekrar kaydet."),
            ("Çekirdek sınırı","Tek CPU ve sıfır bağlam maliyeti Linux performansına çevrilemez. İP3 uygulaması ve gerçek A/B ayrıdır.")])
    end("Kaynak: Öneri §2–§3 ve Hafta 7 teknik raporu.")
    start("Sonuç: yeni aday yok, nedenleri arşivde","Olumsuz sonuç yeniden üretilebilir")
    blocks([("Tamamlandı","84 model koşusu ve 54 test. Altı girdi, özet, karar ve ham izler ayrı saklandı."),
            ("Gözlendi","En iyi görünen kısa iş ayarı arka plan sınırını aştı. Başlangıç ayarı da bekleme yönünden her yükte genellemedi."),
            ("Yeniden üretim","Model arşivini scripts/run_week7_model.py --verify ile denetle.")])
    end("Kaynak: Hafta 7 araştırma raporu, arşiv ve konuşma metni.")
    assert page == SLIDES
    c.save()


def figures(out,data,decision):
    import numpy as np
    from fractions import Fraction
    from matplotlib.colors import TwoSlopeNorm
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"text.color":INK,
                        "axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK})
    options=list(decision["calibration_scores"])
    a=np.array([[float(Fraction(v)) for v in decision["calibration_scores"][k]] for k in options])
    fig,ax=plt.subplots(figsize=(8.2,3.5),layout="constrained")
    cm=ax.imshow(a,aspect="auto",cmap="RdBu_r",norm=TwoSlopeNorm(0,vmin=-45,vmax=45))
    ax.set_xticks(range(3),["İlk yanıt P95","Ort. toplam bekleme","Arka plan hazır bekleme"])
    ax.set_yticks(range(len(options)),options)
    ax.tick_params(length=0)
    for iy in range(len(options)):
        for ix in range(3):
            val=a[iy,ix]
            text=f"{val:+.2f}".replace(".",",")
            ax.text(ix,iy,text,ha="center",va="center",color="white" if abs(val)>28 else INK,
                    fontweight="bold" if abs(val)>=7 else "normal",fontsize=10)
    fig.colorbar(cm,ax=ax,label="En kötü fark, özel − RR4 (model ms)")
    fig.savefig(out/"kalibrasyon.png",dpi=180,facecolor="white")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.2,3.1),layout="constrained")
    keys=decision["axis"]
    rows=[next(r for r in data if r["split"]=="sinama" and r["configuration"]=="P0" and r["family"]==fam) for fam in FAMS]
    xs=np.arange(3)
    for idx,(key,label,col) in enumerate(zip(keys,["İlk yanıt P95","Ort. toplam bekleme","En uzun AP hazır bekleme"],
                 ["#137C75","#AB5523","#2C5D9C"],strict=True)):
        ax.bar(xs+(idx-1)*.22,[float(Fraction(r[key])) for r in rows],
               width=.19,label=label,color=col)
    ax.set_xticks(xs,list(FAMS.values()))
    ax.set_ylabel("P0 − RR4 (model ms)")
    ax.axhline(0,color="#5B6978",lw=.8)
    ax.set_ylim(-19,22)
    ax.legend(loc="upper left",ncols=3,fontsize=8,frameon=False)
    ax.grid(axis="y",alpha=.2)
    fig.savefig(out/"sinama.png",dpi=180,facecolor="white")
    plt.close(fig)


def main():
    from run_week7_model import verify
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=ARCHIVE)
    parser.add_argument("--output",type=Path,default=ROOT/"docs/hafta7")
    a=parser.parse_args()
    if verify(a.archive)!=84:
        raise ValueError("Unexpected run count")
    with (a.archive/"ozet.csv").open() as f:
        data=list(csv.DictReader(f))
    decision=json.loads((a.archive/"karar.json").read_text())
    if decision["frozen_candidate"] is not None:
        raise ValueError("Deck prose expects the archived no-candidate decision")
    setup_fonts()
    (a.output/"grafikler").mkdir(parents=True,exist_ok=True)
    figures(a.output/"grafikler",data,decision)
    build_report(a.output)
    build_deck(a.output)


if __name__=="__main__":
    main()
