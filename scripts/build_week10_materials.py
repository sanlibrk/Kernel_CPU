#!/usr/bin/env python3
"""Build archival Week 10 Turkish report, slide PDF and evidence figure."""
from pathlib import Path
import argparse
import matplotlib.pyplot as plt
from reportlab.pdfgen.canvas import Canvas
from build_week9_materials import register_fonts, put, color, parse_report, NAVY, INK, TEAL, LIGHT, MUTED
from verify_week10_recovery import verify

ROOT = Path(__file__).resolve().parents[1]
TITLE = "Ani yükleyici kaybı ve geri dönüş"


def footer(c, width, i, total, dark):
    c.setStrokeColor(color("#314759" if dark else "#A4B9C9"))
    c.line(45, 46, width-45, 46)
    c.setFillColor(color(MUTED if dark else INK))
    c.setFont("D", 8.5)
    c.drawString(45, 29, "Burak Şanlı  /  Harran Üniversitesi  /  Hafta 10  /  6 Aralık 2026 UTC")
    c.drawRightString(width-45, 29, f"{i:02d} / {total:02d}")


def figure(out, data):
    folder = out / "grafikler"
    folder.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4.25), layout="constrained")
    labels = []
    for i, boot in enumerate(data["boots"]):
        for t in boot["trials"]:
            y = len(labels)
            labels.append(f"{'AB'[i]}{t['trial']} / {t['mode']}")
            ax.barh(y, 1, color="#2470AD", height=.76)
            ax.barh(y, 1, left=1, color="#117E76" if t["mode"] == "TERM" else "#853B19", height=.76)
            ax.text(.5, y, "ext.enabled=1", ha="center", va="center", color="white", size=11)
            ax.text(1.5, y, f"ext.enabled=0 · PID {t['same_pid']}", ha="center", va="center", color="white", size=11)
    ax.set(yticks=range(len(labels)), yticklabels=labels, xticks=[.5, 1.5],
           xticklabels=["Prototip bağlı", "Ayrıldıktan sonra aynı PID"], xlim=(0, 2))
    ax.invert_yaxis()
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.savefig(folder / "donguler.png", dpi=180)
    plt.close(fig)


def report(out):
    _, sections = parse_report((out / "teknik_rapor.md").read_text())
    c = Canvas(str(out / "Burak_Sanli_Hafta10_Teknik_Rapor.pdf"), pagesize=(595.28, 841.89), invariant=1)
    c.setTitle(f"Hafta 10 · {TITLE} · Teknik rapor")
    c.setAuthor("Burak Şanlı")
    for i, (head, text) in enumerate(sections, 1):
        c.setFillColor(color(NAVY))
        c.rect(0, 758, 595.28, 84, fill=1, stroke=0)
        put(c, "KERNEL CPU / HAFTA 10 / TEKNİK RAPOR", 45, 811, 505, 10, 14, "DB", TEAL)
        put(c, TITLE, 45, 787, 505, 16, 21, "DB", LIGHT)
        y = put(c, head, 45, 729, 505, 19, 25, "DB") - 20
        for block in (b.strip() for b in text.split("\n\n") if b.strip()):
            if block.startswith("@"):
                c.drawImage(str(out/"grafikler"/block[1:]), 45, y-194, 505, 194,
                            preserveAspectRatio=True, anchor="c")
                y -= 206
            else:
                y = put(c, " ".join(block.splitlines()), 45, y, 505, 11.35, 17.8) - 15
        if y < 61:
            raise ValueError(f"Report overflow on page {i}: {y}")
        footer(c, 595.28, i, len(sections), False)
        c.showPage()
    c.save()


def slides(out):
    _, sections = parse_report((out / "sunum_metni.md").read_text())
    assert len(sections) == 14
    c = Canvas(str(out / "Burak_Sanli_Hafta10_CPU_Zamanlama.pdf"), pagesize=(960, 540), invariant=1)
    c.setTitle(f"Hafta 10 · {TITLE} · Sunum")
    c.setAuthor("Burak Şanlı")
    for i, (head, text) in enumerate(sections, 1):
        tag, *lines = [x[2:] for x in text.splitlines() if x.startswith("> ")]
        c.setFillColor(color(NAVY))
        c.rect(0, 0, 960, 540, fill=1, stroke=0)
        c.setFillColor(color(TEAL))
        c.rect(0, 532, 960, 8, fill=1, stroke=0)
        put(c, tag.upper(), 56, 484, 848, 12, 16, "DB", TEAL)
        y = put(c, head.partition(". ")[2], 56, 446, 848, 34 if i != 1 else 43, 46, "DB", LIGHT) - 32
        for block in lines:
            if block.startswith("@"):
                c.setFillColor(color("#FFFFFF"))
                c.roundRect(56, 102, 848, 282, 8, fill=1, stroke=0)
                c.drawImage(str(out/"grafikler"/block[1:]), 63, 108, 834, 270,
                            preserveAspectRatio=True, anchor="c")
                y = 87
            else:
                y = put(c, block, 56, y, 848, 19.8 if y>100 else 13, 27 if y>100 else 18,
                        "D", LIGHT) - (23 if y>100 else 5)
        if y < 55:
            raise ValueError(f"Slide overflow on page {i}: {y}")
        footer(c, 960, i, len(sections), True)
        c.showPage()
    c.save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=ROOT/"docs/hafta10")
    a = p.parse_args()
    d = verify(ROOT/"experiments/hafta10/2026-12-06-recovery")
    register_fonts()
    figure(a.output, d)
    report(a.output)
    slides(a.output)
