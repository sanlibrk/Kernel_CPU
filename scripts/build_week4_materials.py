#!/usr/bin/env python3
"""Generate Week 4's report, figures and 14-slide PDF from archived evidence."""
import argparse
import hashlib
from html import escape
import json
from math import ceil
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
NAVY = "#0B1728"
INK = "#11253B"
TEAL = "#2BD0C3"
MUTED = "#ACBDCF"
LIGHT = "#E5EDF7"
BLUE = "#2470AD"
GREEN = "#117E76"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive_data(archive):
    for line in (archive / "sha256sums.txt").read_text().splitlines():
        expected, name = line.split()
        assert Path(name).name == name and digest(archive / name) == expected, name
    raw = json.loads((archive / "mixed.json").read_text())
    preflight = json.loads((archive / "preflight.json").read_text())
    results = (archive / "tests.txt").read_text()
    assert re.search(r"Ran 36 tests", results) and re.search(r"^OK$", results, re.M)
    assert not raw["policy_load_verified"] and not preflight["load_verified"]
    assert not raw["rollback_verified"] and not preflight["rollback_verified"]
    rows, bg, summary, profile = (raw[k] for k in ("foreground", "background", "summary", "profile"))
    assert [r["due_offset_ns"] for r in rows] == list(range(0, profile["window_ms"] * 10**6,
                                                            profile["period_ms"] * 10**6))
    assert len(rows) == summary["offered"]
    for kind in ("complete", "missed", "unfinished"):
        assert sum(row["status"] == kind for row in rows) == summary[kind]
    for kind in ("wake", "response"):
        seq = sorted(row[kind + "_ns"] for row in rows if row[kind + "_ns"] is not None)
        assert seq[ceil(.95 * len(seq)) - 1] == summary[kind + "_p95_ns"]
    assert sum(row["completed"] for row in bg) == summary["background_units"]
    assert max(row["longest_no_progress_ns"] for row in bg) == summary["longest_no_progress_ns"]
    return rows, bg


def figures(out, rows, workers):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    folder = out / "grafikler"
    folder.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 3.45), layout="constrained")
    for name, label, shade, marker in [("response_ns", "Yanıt", BLUE, "o"),
                                        ("wake_ns", "Uyanma", GREEN, "x")]:
        usable = [r for r in rows if r[name] is not None]
        ax.scatter([r["due_offset_ns"] / 1e6 for r in usable],
                   [r[name] / 1e6 for r in usable], color=shade, marker=marker,
                   s=34, label=label, zorder=3)
    ax.axhline(1, linestyle=":", color="#8B9CAE", linewidth=1.2)
    ax.text(495, 1.12, "1 ms (görsel eşik)", color="#4D637A", ha="right", fontsize=9)
    peak = max((r for r in rows if r["response_ns"] is not None), key=lambda r: r["response_ns"])
    xp, yp = peak["due_offset_ns"] / 1e6, peak["response_ns"] / 1e6
    label = f"{yp:.3f}".replace(".", ",") + " ms"
    ax.annotate(label, (xp, yp), (xp + 27, yp - .56), color=INK,
                arrowprops={"arrowstyle": "-", "color": "#8B9CAE"})
    ax.set(xlabel="Pencere başlangıcına göre planlanan geliş (ms)",
           ylabel="Gecikme (ms)", xlim=(-12, 500), ylim=(0, 8.8))
    ax.grid(axis="y", color="#E1E9F2")
    ax.legend(loc="upper right", frameon=False, ncols=2)
    fig.savefig(folder / "on_plan_zaman.png", dpi=185)
    plt.close(fig)

    fig, (left, right) = plt.subplots(ncols=2, figsize=(10, 3.35), layout="constrained")
    names = [f"İşçi {r['worker']}" for r in workers]
    for ax, vals, axis, limit, digits in [
        (left, [r["completed"] for r in workers], "Tamamlanan döngü birimi", 1000, 0),
        (right, [r["longest_no_progress_ns"] / 1e6 for r in workers],
         "En uzun ilerlemesiz süre (ms)", 10, 3),
    ]:
        marks = ax.bar(names, vals, color=[BLUE, GREEN], width=.50)
        ax.bar_label(marks, labels=[f"{v:.{digits}f}".replace(".", ",") for v in vals],
                     color=INK, padding=4)
        ax.set(ylim=(0, limit), ylabel=axis)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#E1E9F2")
    fig.savefig(folder / "arka_plan.png", dpi=185)
    plt.close(fig)


def register_fonts():
    folder = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for name, filename in [("D", "DejaVuSans.ttf"), ("DB", "DejaVuSans-Bold.ttf"),
                           ("DM", "DejaVuSansMono.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(folder / filename)))
    pdfmetrics.registerFontFamily("D", normal="D", bold="DB", italic="D", boldItalic="DB")


def color(hex_value):
    return colors.HexColor(hex_value)


def para(source, size=10.8, leading=16, font="D", shade=INK):
    string = escape(source)
    string = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", string)
    string = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                    lambda m: f'<link color="{BLUE}" href="{m[2]}">{m[1]}</link>'
                    if m[2].startswith("https://") else m[1], string)
    return Paragraph(string, ParagraphStyle("p", fontName=font, fontSize=size,
                                            leading=leading, textColor=color(shade),
                                            splitLongWords=True))


def put(c, source, x, y, width, size, leading, font="D", shade=INK):
    item = para(source, size, leading, font, shade)
    _, height = item.wrap(width, 1000)
    item.drawOn(c, x, y - height)
    return y - height


def parse_report(source):
    sections = re.split(r"(?m)^## ", source)
    return sections[0], [tuple(x.split("\n", 1)) for x in sections[1:]]


def report(out):
    cover, sections = parse_report((out / "rapor.md").read_text())
    c = Canvas(str(out / "Burak_Sanli_Hafta4_Rapor.pdf"), pagesize=(595.276, 841.89), invariant=1)
    c.setTitle("Hafta 4 | Sabit pencereli Linux ölçüm düzeneği — Teknik rapor")
    c.setAuthor("Burak Şanlı")
    total = len(sections)
    for page, (heading, body) in enumerate(sections, 1):
        c.setFillColor(color(NAVY))
        c.rect(0, 761, 596, 81, fill=1, stroke=0)
        put(c, "KERNEL CPU  /  HAFTA 4  /  TEKNİK RAPOR", 45, 808, 505, 9.5, 12, "DB", TEAL)
        put(c, "Sabit pencereli Linux ölçüm düzeneği", 45, 789, 505, 17, 20, "DB", LIGHT)
        y = put(c, heading, 45, 732, 505, 19, 23, "DB") - 19
        if page == 1:
            for line in cover.splitlines()[1:]:
                if line.strip():
                    y = put(c, line, 45, y, 505, 10.2, 15) - 5
            y -= 15
        lines = iter(body.splitlines())
        for line in lines:
            if not line.strip():
                continue
            if line.startswith("|"):
                cells = [line.strip("|").split("|")]
                for line in lines:
                    if not line.startswith("|"):
                        break
                    cells.append(line.strip("|").split("|"))
                rows = [[para(cell.strip(), 9, 12, "DB" if i == 0 else "D",
                              LIGHT if i == 0 else INK) for cell in row]
                        for i, row in enumerate(cells) if i != 1]
                n = len(rows[0])
                weights = {2: ([.39, .61] if page != 8 else [.53, .47]), 3: [.37, .27, .36],
                           4: [.16, .29, .16, .39], 6: [.15, .18, .16, .17, .17, .17]}[n]
                table = Table(rows, colWidths=[505 * wt for wt in weights])
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0), color(INK)),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1), [color("#EEF4FA"), colors.white]),
                    ("VALIGN", (0,0), (-1,-1), "TOP"),
                    ("LEFTPADDING", (0,0), (-1,-1), 7),
                    ("TOPPADDING", (0,0), (-1,-1), 6),
                    ("BOTTOMPADDING", (0,0), (-1,-1), 6),
                ]))
                _, h = table.wrap(505, 1000)
                table.drawOn(c, 45, y-h)
                y -= h + 14
            elif line.startswith("!["):
                matched = re.fullmatch(r"!\[.*\]\(([^)]+)\)", line)
                c.drawImage(str(out / matched[1]), 45, y-183, 505, 183,
                            preserveAspectRatio=True, anchor="c", mask="auto")
                y -= 190
            elif line.startswith(chr(96) * 3):
                code = []
                for line in lines:
                    if line.startswith(chr(96) * 3):
                        break
                    code.append(line)
                h = 16 + 12 * len(code)
                c.setFillColor(color("#EEF4FA"))
                c.rect(45, y-h, 505, h, fill=1, stroke=0)
                for i, row in enumerate(code):
                    put(c, row, 53, y-8-12*i, 489, 8.6, 12, "DM")
                y -= h + 13
            else:
                y = put(c, line, 45, y, 505, 10.5, 16) - 10
            if y < 54:
                raise ValueError(f"Report page {page} overflow: y={y}")
        c.setStrokeColor(color("#D8E3EE"))
        c.line(45, 45, 550, 45)
        c.setFillColor(color(INK))
        c.setFont("D", 8.3)
        c.drawString(45, 30, "Burak Şanlı  /  Harran Üniversitesi  /  6 Aralık 2026 UTC")
        c.drawRightString(550, 30, f"{page:02d} / {total:02d}")
        c.showPage()
    c.save()


def slides(out):
    _, items = parse_report((out / "sunum_metni.md").read_text())
    assert len(items) == 14
    c = Canvas(str(out / "Burak_Sanli_Hafta4_CPU_Zamanlama.pdf"), pagesize=(960, 540), invariant=1)
    c.setTitle("Hafta 4 | Sabit pencereli Linux ölçümü — Sunum")
    c.setAuthor("Burak Şanlı")
    for page, (title, block) in enumerate(items, 1):
        content = [s[2:] for s in block.splitlines() if s.startswith("> ")]
        c.setFillColor(color(NAVY))
        c.rect(0, 0, 960, 540, fill=1, stroke=0)
        c.setFillColor(color(TEAL))
        c.rect(0, 531, 960, 9, fill=1, stroke=0)
        tag, *body = content
        put(c, tag.upper(), 56, 486, 848, 12, 15, "DB", TEAL)
        y = put(c, title.split(". ", 1)[1], 56, 456, 848, 33 if page > 1 else 43, 47, "DB", LIGHT)
        if body[0].startswith("@"):
            target = out / "grafikler" / body[0][1:]
            c.setFillColor(colors.white)
            c.roundRect(56, 112, 848, 274, 8, fill=1, stroke=0)
            c.drawImage(str(target), 65, 119, 830, 260, preserveAspectRatio=True, anchor="c")
            y = put(c, body[1], 56, 94, 848, 15.5, 20, "D", LIGHT)
        elif page == 1:
            y -= 27
            for i, line in enumerate(body):
                y = put(c, line, 56, y, 848, 22 if i == 0 else 16, 27 if i == 0 else 22,
                        "DB" if i == 0 else "D", LIGHT if i == 0 else MUTED) - (24 if i == 0 else 6)
        else:
            y -= 35
            for i, line in enumerate(body):
                c.setFillColor(color(TEAL))
                c.circle(60, y - 10, 3, fill=1, stroke=0)
                y = put(c, line, 79, y, 800, 21 if len(line) < 80 else 18.5, 26, "D", LIGHT) - 24
        if y < 61:
            raise ValueError(f"Slide {page} overflow: y={y}")
        c.setStrokeColor(color("#263C54"))
        c.line(56, 48, 904, 48)
        c.setFillColor(color(MUTED))
        c.setFont("D", 8.8)
        c.drawString(56, 31, "Burak Şanlı  /  Hafta 4  /  6 Aralık 2026 UTC")
        provenance = "2026-12-06-vm" if page == 14 else "2026-12-06-cloud"
        if page in (1, 3):
            provenance = "bulut + VM arşivleri"
        c.drawCentredString(486, 31, f"Kaynak: 2209/A önerisi ve Hafta 4 {provenance}")
        c.drawRightString(904, 31, f"{page:02d} / 14")
        c.showPage()
    c.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT / "experiments/hafta4/2026-12-06-cloud")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/hafta4",
                        help="Directory containing rapor.md and sunum_metni.md")
    args = parser.parse_args()
    rows, workers = archive_data(args.archive)
    register_fonts()
    figures(args.output, rows, workers)
    report(args.output)
    slides(args.output)


if __name__ == "__main__":
    main()
