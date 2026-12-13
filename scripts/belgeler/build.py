#!/usr/bin/env python3
"""Create one source-native presentation and one academic PDF per selected week."""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote, unquote, urljoin

from reportlab.pdfgen import canvas
from weasyprint import HTML
from deck_layout import W, H, cover, slide, clean
from report_evidence import render_evidence

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BASE = "https://github.com/sanlibrk/Kernel_CPU/blob/main/"
SCOPES = {
    1: ("Araştırma tasarımı", "Konu seçimi, problem, hipotez ve değerlendirme tasarımı belgelendi.", "Kod çalıştırma, ölçüm, çekirdeğe politika yükleme ve sonuç iddiası yok."),
    2: ("C modeli ve ayrı stok Linux ölçümü", "C prototipi, Round Robin referansı, kısa iş gözlemleri ve 13 tarihsel test.", "Stok Linux verisi özel zamanlayıcı performansı değildir."),
    3: ("C modeli ve parametre pilotu", "Karar izi, zaman dilimi eşlemesi, 30 model koşusu ve 31 tarihsel test.", "Canlı çekirdek yüklemesi ve gerçek P0–stok karşılaştırması yapılmadı."),
    4: ("Stok Linux ve yalıtılmış konuk", "Sabit pencere ölçümü ve Linux upstream örnek politikasının işlevsel kabulü ayrı yürütüldü.", "scx_simple, özel P0 politikası değildir; politika hız üstünlüğü ölçülmedi."),
    5: ("C modeli ve ayrı stok A/A", "Yeni iş yüklerinde model kararları ve aynı politikanın ölçüm oynaklığı farklı deneylerde gözlendi.", "A/A, özel politikanın etkisini göstermez."),
    6: ("Sonlu C model evreni", "9.216 çağrılık sınır araştırması ve dört varsayım için karşı örnek.", "Gerçek çekirdek gecikmesi, üretim yükü, SMP ve sınırsız garantiler dışarıda."),
    7: ("Model kalibrasyonu ve ayrı sınama", "84 koşuda RR eşlemesi; önceden ayrılan sınama girdisi aday seçimine katılmadı.", "Üç kalibrasyon eşiğini birlikte sağlayan aday ve gerçek Linux performans sonucu yok."),
    8: ("Model stres deneyi", "150 stres koşusu ve 30 değişmezlik kontrolü; referans P0 ile çekirdeğe geçiş sözleşmesi yazıldı.", "Hiçbir aday tüm stres hücrelerini geçmedi; sonuçlar canlı çekirdek deneyi değil."),
    9: ("İzole tek vCPU’lu Linux konuğu", "Özgün P0 bağlandı; altı normal ayrılma ve aynı PID ile ilerleme doğrulandı.", "Zorunlu kapanma, hız üstünlüğü ve çok çekirdek bu haftada ölçülmedi."),
    10: ("İzole tek vCPU’lu Linux konuğu", "Dört normal ve dört zorunlu kapanış, aynı PID geri dönüşü ve dört yeni bağlanma.", "Kapanma ve tekrar bağlama süreleri, watchdog ve gerçek politika hızı ölçülmedi."),
    11: ("Canlı tek vCPU konuk deneyi", "İki kontrol ve iki yükleyici duraklatma kolu; askıdaki yükleyiciyle altı katılımcı iş tamamlandı.", "Kısa duraklatma, watchdog, kilitlenme ya da gecikme deneyi değildir."),
    12: ("Derlenmiş taşınabilir C sözleşmesi", "1.632 satırda beklenen–gözlenen uyum ve sekiz derlenebilir hata için falsifikasyon.", "Canlı BPF callback’i veya DSQ olay sırası ölçülmedi."),
    13: ("Yerel model–yardımcı karşı örnekleri", "Dokuz amaçlı tanık; beş uyum ve dört farklılaşma. G1–G8 envanteri ayrı.", "Envanterin 25 satırı 25 canlı çekirdek testi anlamına gelmez."),
    14: ("Tarihsel doğrulama ve yeni canlı matris", "25 farklı nice/aşama hücresi, iki önyüklemede 50 gözlem; arşiv kapısı ayrı.", "Aynı PID devamı bu yeni matriste sınanmadı; genel çekirdek güvencesi yok."),
    15: ("Stok Linux A/A ve ayrı izole A/B pilotu", "Stok A/A oynaklığı ile ölçülmüş Linux–P0 farkı ayrı tutuldu. A/B’de uyanma P95 farkı P0 aleyhine.", "Tek profil ve kol başına 30 istek; ana İP4 deneyinin kapsamını karşılamaz."),
}
ARCHIVES = {
    1: ("docs/hafta1/README.md", "docs/basvuru/2209a/README.md"),
    2: ("docs/hafta2/uygulama.md", "docs/hafta2/deney_sonuclari.md", "experiments/hafta2/2026-11-05/README.md"),
    3: ("experiments/hafta3/2026-11-16/README.md", "experiments/hafta3/2026-11-16/summary.csv", "src/scheduler_sim.c"),
    4: ("docs/hafta4/rapor.md", "experiments/hafta4/2026-12-06-cloud/README.md", "experiments/hafta4/2026-12-06-vm/README.md"),
    5: ("docs/hafta5/model_sozlesmesi.md", "experiments/hafta5/2026-12-06-model/README.md", "experiments/hafta5/2026-12-06-cloud/README.md"),
    6: ("docs/hafta6/teknik_rapor.md", "experiments/hafta6/2026-12-06-model/README.md"),
    7: ("docs/hafta7/teknik_rapor.md", "experiments/hafta7/2026-12-06-model/README.md"),
    8: ("docs/hafta8/gecis_sozlesmesi.md", "experiments/hafta8/2026-12-06-model/README.md"),
    9: ("src/hafta9/kcpu_p0.bpf.c", "experiments/hafta9/2026-12-06-guest/README.md"),
    10: ("scripts/hafta10/run_recovery.sh", "experiments/hafta10/2026-12-06-recovery/README.md"),
    11: ("scripts/hafta11/run_pause.sh", "experiments/hafta11/2026-12-13-pause/README.md"),
    12: ("src/hafta9/p0_contract.h", "experiments/hafta12/2026-12-13-local/README.md"),
    13: ("docs/hafta13/kabul-matrisi.csv", "experiments/hafta13/2026-12-13-local/README.md"),
    14: ("experiments/hafta14/2026-12-13-governance/archived-functional.json", "experiments/hafta14/2026-12-13-guest-matrix/README.md"),
    15: ("experiments/hafta15/2026-12-13-stock-aa/README.md", "experiments/hafta15/2026-12-13-guest/README.md", "experiments/hafta15/2026-12-13-guest/summary.json"),
}
CSS = '''
@page {size:A4; margin:19mm 18mm 17mm;
 @top-left {content:"HARRAN ÜNİVERSİTESİ  /  BİLGİSAYAR MÜHENDİSLİĞİ"; color:#496473;font:700 8pt "DejaVu Sans";}
 @top-right {content:"AKADEMİK RAPOR  /  HAFTA NUM";color:#496473;font:700 8pt "DejaVu Sans";}
 @bottom-left {content:"BURAK ŞANLI  /  GECİKME ODAKLI CPU ZAMANLAMA";color:#496473;font:700 8pt "DejaVu Sans";}
 @bottom-right {content:counter(page) " / " counter(pages);color:#496473;font:400 8pt "DejaVu Sans";}}
:root {color:#13283a;font:10.7pt/1.55 "DejaVu Sans",sans-serif}
body{margin:0}
header{border-top:6pt solid #145466;padding-top:18pt;margin-bottom:14pt}
.kicker{color:#11677a;font-weight:700;font-size:9pt;letter-spacing:.09em}
h1{font-size:26pt;line-height:1.12;margin:8pt 0 11pt;color:#10283b;letter-spacing:-.03em}
h2,h3,h4{break-after:avoid;color:#144857;line-height:1.25}
h2{font-size:15pt;margin:15pt 0 8pt;padding-bottom:4pt;border-bottom:1px solid #b9cdd3}
h3{font-size:12pt;margin:12pt 0 6pt}
h4{font-size:10.5pt;margin:9pt 0 5pt}
p{margin:0 0 7.5pt;orphans:3;widows:3}
.meta{color:#4c6573;font-size:9pt;margin-bottom:2pt}
.abstract{background:#edf5f6;border-left:3pt solid #11857c;padding:10pt 12pt;margin:12pt 0}
.abstract p:last-child{margin:0}
a{color:#0a5a73;text-decoration:underline;overflow-wrap:anywhere}
ul,ol{padding-left:18pt;margin:4pt 0 8pt}
li{padding-bottom:2pt;break-inside:avoid}
blockquote{border-left:3pt solid #11857c;background:#edf6f6;margin:6pt 0 8pt;padding:8pt 10pt;break-inside:avoid}
blockquote p:last-child{margin:0}
table{width:100%;border-collapse:collapse;margin:6pt 0 11pt;font-size:9.35pt;line-height:1.38;overflow-wrap:anywhere}
thead{background:#194455;color:white;display:table-header-group}
tr{break-inside:avoid}
th,td{border-bottom:1px solid #bfcfd5;padding:4.8pt 5.5pt;vertical-align:top;text-align:left}
tbody tr:nth-child(2n){background:#f0f5f6}
pre{background:#f0f5f7;margin:6pt 0 9pt;padding:7pt 9pt;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}
pre,code{font:8.9pt/1.42 "DejaVu Sans Mono",monospace;overflow-wrap:anywhere}
figure{break-inside:avoid;margin:10pt auto 12pt;text-align:center}
figure img{max-width:100%;max-height:110mm;object-fit:contain}
figcaption{color:#4a6274;font-size:8.6pt;margin-top:4pt}
.exhibit{font-size:9pt;background:#fff;border:1px solid #cad7db;padding:9pt 13pt}
.exhibit svg{width:100%;height:auto;display:block}
hr{border:0;border-top:1px solid #b9cdd3;margin:10pt 0}
nav ol{columns:2}
nav li{padding-bottom:3pt}
section.evidence{margin-top:12pt}
'''

def convert(md, virtual_file):
    raw = subprocess.run(
        ["pandoc", "-f", "gfm+implicit_figures", "-t", "html5", "--wrap=none"],
        input=md, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout

    def rewrite(m):
        k, v = m[1], html.unescape(m[2])
        if re.match(r"^([a-z]+:|#)", v):
            return m[0]
        if k == "src":
            target = (virtual_file.parent / unquote(v)).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise ValueError(f"No local figure: {v} at {virtual_file.name}")
            link = target.as_uri()
        elif v.startswith(("docs/", "experiments/", "src/", "scripts/", "tests/", "workloads/")):
            link = BASE + v
        else:
            link = urljoin(BASE + virtual_file.relative_to(ROOT).as_posix(), v)
        return f'{k}="{html.escape(link, quote=True)}"'

    return re.sub(r'(href|src)="([^"]+)"', rewrite, raw)

def evidence_chart(s):
    v=s.get("visual") or {}
    if v.get("type")!="bars" or not v.get("values"):
        return ""
    labels, values = v["labels"], v["values"]
    if len(labels)!=len(values):
        return ""
    lo,hi=min(0,*values),max(0,*values)
    if lo==hi:hi=lo+1
    width=535; height=22+27*len(labels)
    z=190+(0-lo)*230/(hi-lo)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="DejaVu Sans" font-size="10">',
         f'<line x1="{z}" x2="{z}" y1="6" y2="{height-9}" stroke="#b4c8d0" />']
    for i,(lab,value) in enumerate(zip(labels,values)):
        y=15+i*27;x=190+(value-lo)*230/(hi-lo)
        label=str(lab)
        if len(label)>30:
            label=label[:28]+"…"
        out.extend((f'<text x="8" y="{y+7}" fill="#13283a">{html.escape(label)}</text>',
                    f'<rect x="{min(x,z)}" y="{y-3}" rx="2" width="{max(abs(x-z),.6)}" height="14" fill="{("#19697b" if value>=0 else "#9e4e52")}" />',
                    f'<text x="525" y="{y+7}" text-anchor="end" fill="#13283a">{html.escape(format(value,"g").replace(".",","))}</text>'))
    out.append('</svg>')
    unit=html.escape(v.get("unit") or "Kaynakta tanımlı birim")
    return f'<figure class="exhibit"><b>{html.escape(v["title"])}</b>{"".join(out)}<figcaption>Birim: {unit}. <a href="{BASE+quote(s["source"],safe="/")}">Grafiğin dayanağı</a>.</figcaption></figure>'

def section_outline(source):
    # Keep existing detailed sections; eliminate navigation to outdated PDF layouts.
    md = source.read_text(encoding="utf-8")
    md = re.sub(r"(?m)^# [^\n]+\n", "", md, count=1)
    target = re.search(r"(?m)^## ", md)
    if target:
        md = md[target.start():]
    md = re.sub(r"(?m)^.*(?:\[Sunum PDF\]|\[Teknik rapor PDF\]|\[Akademik Rapor(?: PDF)?\]).*\n", "", md)
    # Week 1's archived slide-index was a visual navigation aid, not substantive evidence.
    if source.parent.name=="hafta1":
        md = re.sub(r"(?ms)^## 8\. Özgün PDF için okuma rehberi\n.*?(?=^## 9\.)","",md)
    return md

def study_report(d, extra, out):
    n=d["week"]; folder=ROOT/"docs"/f"hafta{n}"
    representative=next((folder/f for f in ("teknik_rapor.md","rapor.md") if (folder/f).exists()),folder/"README.md")
    md=section_outline(representative)
    kind,did,not_done=SCOPES[n]
    refs=tuple(dict.fromkeys([representative.relative_to(ROOT).as_posix(), *ARCHIVES[n],f"docs/hafta{n}/README.md"]))
    ref_list=" · ".join(f'<a href="{BASE+quote(x,safe="/")}">[{i+1}] {html.escape(Path(x).name if not x.endswith("/README.md") else Path(x).parent.name)}</a>' for i,x in enumerate(refs))
    proposal_link=BASE+"docs/basvuru/2209a/README.md"
    overview = f"""<div class="abstract"><p><b>Çalışmanın özeti.</b> {html.escape(d["lead"])}</p>
<p><b>Kanıt düzeyi:</b> {html.escape(kind)}.</p>
<p><b>Bu hafta yapılan:</b> {html.escape(did)}</p>
<p><b>Bu hafta yapılmayan:</b> {html.escape(not_done)}</p></div>"""
    supplement=[]
    for i,s in enumerate(extra.get("report",[]),1):
        body=convert(s["markdown"],folder/"README.md")
        supplement.append(f'<section class="evidence"><h2>Ek inceleme {i}. {html.escape(s["title"])}</h2>{body}</section>')
    if n==2:
        original = folder/"deney_sonuclari.md"
        history = original.read_text()
        environment = re.search(r"(?ms)^## Ortam ve kontroller\n(.*?)(?=^## )",history)[1]
        workers = re.search(r"(?ms)^Arka plan işçilerinin tamamlanma süreleri:\n(.*?)(?=^## )",history)[1]
        add = ("## Deney ortamının ayrıntılı kaydı\n\n" + environment
               + "\n## İşçi bazında ham sürelerin okunması\n\n" + workers
               + "\nİşçi bazındaki duvar süresi, süreç CPU hedefinden ayrıdır. Bu arşivde işçiler yaklaşık 1,62 saniye duvar süresinde 800 ms CPU hedefine ulaşır; gözlenen oran bu tek düzenekte görülür, yeni bir ölçüm ya da çekirdek etkisi değildir. Tabloyu ön plan uyanma yüzdeliği ile birleştirerek tek bir performans sayısı üretmeyin.\n"
              )
        supplement.append(convert(add,original))
    graphs=[s for s in d["slides"] if (s.get("visual") or {}).get("type")=="bars"]
    fig = evidence_chart(graphs[-1]) if graphs else ""
    doc=f'''<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><title>Hafta {n:02} Akademik Rapor: {html.escape(d["title"])}</title>
<style>{CSS.replace("NUM",f"{n:02}") + ("p{margin-bottom:6pt} section.evidence{margin-top:8pt} .appendix{break-before:page} h2{margin-top:12pt} :root{line-height:1.51}" if n==15 else "")}</style>
<header><div class="kicker">HAFTA {n:02} / AKADEMİK RAPOR / BİREYSEL BİTİRME PROJESİ</div>
<h1>{html.escape(d["title"])}</h1>
<p class="meta"><b>Burak Şanlı</b> · Harran Üniversitesi Bilgisayar Mühendisliği</p>
<p class="meta">Danışman: Prof. Dr. Dursun Akaslan</p>
{overview}<p class="meta"><b>Dayanaklar:</b> {ref_list} · <a href="{proposal_link}">Proje önerisi</a></p></header>
{convert(md,representative)}
{"".join(supplement)}
{fig}
{render_evidence(ROOT,n) if n>=11 else ""}
</html>'''
    target=out/f"Kernel_CPU_Hafta_{n:02}_Akademik_Rapor.pdf"
    HTML(string=doc,base_url=folder.as_uri()).write_pdf(str(target), optimize_images=True, dpi=180, jpeg_quality=88)
    return target

def ready_slides(d, extra):
    n=d["week"]
    old=d["slides"]
    more=extra.get("inserts",[])
    ev,done,no=SCOPES[n]
    pos=max(1,len(old)-2)
    last=dict(section="Kanıt düzeyi",title="Kanıt, kapsam ve yeniden üretim",intro=ev,
        items=[["Doğrulanan",done],["Sınır",no]],
        takeaway="Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.",
        source=f"docs/hafta{n}/README.md",
        visual={"type":"flow","title":"GitHub’da izlenecek kayıtlar","labels":["Haftalık araştırma sorusu","Yöntem ve kaynak","Ölçüm veya kabul kapsamı","Açık kalan doğrulamalar"]})
    result=[*old[:pos],*more,*old[pos:],last]
    for i,s in enumerate(result):
        if not (ROOT/s["source"]).is_file():
            raise ValueError((n,i,s["source"]))
    assert len({s["title"] for s in result})==len(result)
    return result

def write_deck(d,extra,out):
    n=d["week"]
    slides=ready_slides(d,extra)
    target=out/f"Kernel_CPU_Hafta_{n:02}_Guncel_Sunum.pdf"
    c=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1)
    c.setTitle(f'Hafta {n:02} Sunum: {clean(d["title"])}')
    c.setAuthor("Burak Şanlı")
    c.bookmarkPage("cover")
    c.addOutlineEntry("Kapak","cover",0)
    cover(c,d,1+len(slides))
    for p,s in enumerate(slides,2):
        c.bookmarkPage(f"s{p}")
        c.addOutlineEntry(clean(s["title"]),f"s{p}",0)
        try:slide(c,d,s,p,1+len(slides))
        except Exception as e:raise RuntimeError((n,p,s["title"])) from e
    c.save()
    return target

def write_notes(d,extra,out):
    n=d["week"]
    lines=[f"# Hafta {n:02}: Sunum metni","",f"**{d['title']}**","",d["lead"],"",
            f"[Sunum](Kernel_CPU_Hafta_{n:02}_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_{n:02}_Akademik_Rapor.pdf)",""]
    for p,s in enumerate(ready_slides(d,extra),2):
        lines += [f"## Slayt {p:02}: {s['title']}","",s["intro"],"",
                  *[f"- **{h}:** {body}" for h,body in s["items"]],"",s["takeaway"],"",
                  f"[Slaytın kaynağı](../../{s['source']})",""]
    (out/f"Hafta_{n:02}_Sunum_Metni.md").write_text("\n".join(lines),encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--weeks",default="1-15",help="e.g. 1-5 or 14 or 1,3,10-15")
    p.add_argument("--additions",type=Path,default=HERE/"revision_content.json")
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    selected=set()
    for x in a.weeks.split(","):
        x=[int(t) for t in x.split("-")]
        selected.update(range(x[0],x[-1]+1))
    extras={x["week"]:x for x in json.loads(a.additions.read_text())}
    for d in json.loads((HERE/"deck_base.json").read_text()):
        n=d["week"]
        if n not in selected:continue
        extra=extras[n]
        assert len(extra["report"])>=3 and len(extra["inserts"])>=3,n
        print(study_report(d,extra,a.output).name, flush=True)
        print(write_deck(d,extra,a.output).name, flush=True)
        write_notes(d,extra,a.output)
if __name__=="__main__":
    main()
