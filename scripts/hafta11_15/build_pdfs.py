#!/usr/bin/env python3
"""Render optional technical-report and presentation PDFs from the depot sources."""
from pathlib import Path
from urllib.parse import urljoin,unquote
import subprocess as sp
import re,html,argparse
from weasyprint import HTML
from reportlab.pdfgen import canvas
from deck_content import weeks
from report_evidence import render_evidence
from deck_layout import W,H,cover,slide

REPO=Path(__file__).resolve().parents[2]
BASE='https://github.com/sanlibrk/Kernel_CPU/blob/main/'
css=r'''
@page {size:A4; margin:17mm 18mm 16mm;
 @top-left {content:"HARRAN ÜNİVERSİTESİ  /  BİLGİSAYAR MÜHENDİSLİĞİ"; color:#476173; font:700 8pt "Inter";}
 @bottom-left {content:"BİREYSEL BİTİRME PROJESİ  /  HAFTA WEEKNO"; color:#476173;font:700 8pt "Inter";}
 @bottom-right {content:counter(page) " / " counter(pages);color:#476173;font:400 8pt "Inter";}}
:root{color:#122638;font:10pt/1.49 "Inter",sans-serif}
body{margin:0}
header{border-top:7px solid #0e5261;padding-top:22pt;margin-bottom:21pt}
.kicker{color:#086170; font-size:9pt; font-weight:700; letter-spacing:.13em}
h1{font-size:28pt;line-height:1.08;margin:11pt 0 12pt;color:#102a3b; letter-spacing:-.02em}
.by{color:#526d7a;margin:1pt 0;font-size:9.1pt}
.abstract{background:#eef5f6;border-left:4px solid #168578;padding:12pt 14pt;margin-top:14pt}
.abstract b{color:#0e5761}
p{margin:0 0 8pt;orphans:3;widows:3}
h2,h3{break-after:avoid;line-height:1.25;color:#0d4b59}
h2{font-size:16pt;margin:17pt 0 8pt;padding-bottom:4pt;border-bottom:1px solid #b4ccd1}
h3{font-size:12pt;margin:13pt 0 6pt}
h4{font-size:11pt;break-after:avoid;margin:10pt 0 5pt}
h2:first-child{margin-top:0}
a{color:#0a5b70;text-decoration:underline;text-underline-offset:2px}
ul,ol{padding-left:18pt;margin:4pt 0 9pt}
li{padding-bottom:2pt;break-inside:avoid}
blockquote{margin:8pt 0 10pt;background:#edf5f5;border-left:3px solid #188576;padding:8pt 11pt;break-inside:avoid}
blockquote p:last-child{margin:0}
table{width:100%;border-collapse:collapse;margin:7pt 0 13pt;font:8.65pt/1.36 "Inter",sans-serif;table-layout:auto;overflow-wrap:anywhere}
thead{background:#153c4d;color:white;display:table-header-group}
td,th{padding:4.8pt 5pt;text-align:left;vertical-align:top;border-bottom:1px solid #b8cbd3}
tbody tr:nth-child(2n){background:#f0f5f7}
tr{break-inside:avoid}
pre{font:8.2pt/1.43 "DejaVu Sans Mono",monospace;background:#eff5f7;padding:8pt 10pt;margin:4pt 0 10pt;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}
code{font-family:"DejaVu Sans Mono",monospace;font-size:.91em;overflow-wrap:anywhere}
figure{margin:13pt auto 11pt;text-align:center;break-inside:avoid}
figure img{max-width:100%;max-height:100mm;object-fit:contain}
figcaption{font-size:8.5pt;color:#456275;margin-top:4pt}
section.appendix{break-before:page}
@media print{*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
'''
def convert(path,txt):
    rendered=sp.run(['pandoc','-f','gfm+implicit_figures','-t','html5','--wrap=none'],input=txt,encoding='utf8',check=True,capture_output=True).stdout
    def fix(m):
        k,v=m[1],html.unescape(m[2])
        if re.match(r'^([a-z]+:|#)',v): return m[0]
        if k=='src':
            target=(path.parent/unquote(v)).resolve()
            if not target.exists(): raise RuntimeError((path,v))
            link=target.as_uri()
        else:
            link=urljoin(BASE+str(path.relative_to(REPO)),v)
        return k+'="'+html.escape(link,quote=True)+'"'
    return re.sub(r'(href|src)="([^"]+)"',fix,rendered)

def write_report(d, output):
    n=d['week']; src=REPO/'docs'/f'hafta{n}'/'README.md'
    raw=src.read_text(encoding='utf-8')
    raw=re.sub(r'^.*(?:Teknik rapor PDF|Sunum PDF).*(?:\n|$)','',raw,flags=re.M)
    start=re.search(r'^## ',raw,re.M).start()
    body=convert(src,raw[start:])
    source=f'<p class="by" style="margin-top:16pt">Kaynak ve ekler: <a href="{BASE}docs/hafta{n}/README.md">Hafta {n} GitHub kaydı</a></p>'
    doc=f'<!doctype html><html lang="tr"><meta charset="utf-8"><title>Hafta {n} Teknik Rapor - {html.escape(d["title"])}</title><style>{css.replace("WEEKNO",str(n))}</style><header><div class="kicker">GECİKME ODAKLI CPU ZAMANLAMA  /  HAFTA {n:02} TEKNİK RAPOR</div><h1>{html.escape(d["title"])}</h1><p class="by"><b>Burak Şanlı</b> · Harran Üniversitesi, Bilgisayar Mühendisliği</p><p class="by">Danışman: Prof. Dr. Dursun Akaslan</p><div class="abstract"><b>Özet.</b> {html.escape(d["lead"])}</div></header>{body}{source}{render_evidence(REPO,n)}</html>'
    HTML(string=doc,base_url=src.parent.as_uri()).write_pdf(output/f'Burak_Sanli_Hafta{n}_Teknik_Rapor.pdf',optimize_images=True,jpeg_quality=88,dpi=180)

def write_deck(d,output):
    n=d['week']; slides=d['slides'];total=len(slides)+1
    c=canvas.Canvas(str(output/f'Kernel_CPU_Hafta_{n:02}_Guncel_Sunum.pdf'),pagesize=(W,H),pageCompression=1)
    c.setTitle(f'Hafta {n}: {d["title"]}');c.setAuthor('Burak Şanlı')
    c.bookmarkPage("Cover");c.addOutlineEntry("Kapak","Cover",0)
    cover(c,d,total)
    for i,s in enumerate(slides,2):
        c.bookmarkPage(f's{i}');c.addOutlineEntry(s['title'],f's{i}',0)
        slide(c,d,s,i,total)
    c.save()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    for d in weeks:
        write_report(d,a.output)
        write_deck(d,a.output)
        print(f'Hafta {d["week"]}: rapor ve sunum yazıldı')
if __name__=="__main__":
    main()
