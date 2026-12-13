from pathlib import Path
import json, re, sys
from urllib.parse import quote
from xml.sax.saxutils import escape
from collections import Counter
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]

REV='main'
GIT='https://github.com/sanlibrk/Kernel_CPU'
W,H=960,540
import os
FONT=Path(os.environ.get('KCPU_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
family='Inter' if (FONT/'Inter_400Regular.ttf').is_file() else 'DejaVuSans'
for alias,file in [('R','Inter_400Regular.ttf' if family=='Inter' else 'DejaVuSans.ttf'),('B','Inter_700Bold.ttf' if family=='Inter' else 'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(alias,str(FONT/file)))
INK='#102335'; WHITE='#F6F8FA'; MUTED='#ABC0CC'; BODY='#DCE8EE'; BG='#08111D'; PANEL='#0D1D2C'; LINE='#2C4352'
ACC={11:'#62E2D1',12:'#6FD6F4',13:'#B9AEFF',14:'#F7C589',15:'#62E2D1',1:'#62E2D1',2:'#62E2D1',3:'#62E2D1',4:'#6FD6F4',5:'#6FD6F4',6:'#6FD6F4',7:'#B9AEFF',8:'#B9AEFF',9:'#F7C589',10:'#F7C589'}
STAGE={11:'YÜKLEYİCİ YAŞAM DÖNGÜSÜ',12:'KARAR SÖZLEŞMESİ',13:'MODEL VE PROTOTİP',14:'İŞLEVSEL KABUL',15:'EŞLENMİŞ PİLOT',1:'KONU SEÇİMİ',2:'REFERANS MODEL',3:'PARAMETRE PİLOTU',4:'DENEY ORTAMI',5:'KARAR DOĞRULAMASI',6:'MODEL SINIRLARI',7:'PARAMETRE SINAMASI',8:'MODELİN ÇEKİRDEĞE DEVRİ',9:'ÇEKİRDEK PROTOTİPİ',10:'İŞLEVSEL TOPARLANMA'}

def color(s): return HexColor(s)
def fill(c, s): c.setFillColor(color(s))
def stroke(c,s): c.setStrokeColor(color(s))
def rect(c,x,y,w,h,s,r=0):
    fill(c,s)
    if r: c.roundRect(x,y,w,h,r,stroke=0,fill=1)
    else: c.rect(x,y,w,h,stroke=0,fill=1)
def rule(c,x,y,x2,y2,s=LINE,width=1):
    stroke(c,s); c.setLineWidth(width);c.line(x,y,x2,y2)
def txt(c,x,y,t,size=12,font='R',col=BODY,align='left'):
    fill(c,col); c.setFont(font,size)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,y,str(t))
def clean(v):
    return str(v).strip().replace('**','').replace('`','').replace('—','-').replace('–','-').replace('‑','-')
def para(c,x,top,w,t,size=16,col=BODY,font='R',leading=None,limit=999):
    t=clean(t)
    st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.31,textColor=color(col),splitLongWords=True)
    p=Paragraph(escape(t).replace('\n','<br/>'),st)
    _,h=p.wrap(w,1000)
    if h>limit:
        ratio=limit/h
        if ratio<0.98:
            newsize=max(11,size*ratio*0.96)
            st.fontSize=newsize;st.leading=newsize*1.23
            p=Paragraph(escape(t).replace('\n','<br/>'),st); _,h=p.wrap(w,1000)
    if h>limit+0.2: raise ValueError(('overflow',limit,h,t))
    p.drawOn(c,x,top-h)
    return top-h
def foot(c,n,p,total,accent,source=None):
    rule(c,44,44,916,44)
    txt(c,44,24,'HARRAN ÜNİVERSİTESİ  /  BİLGİSAYAR MÜHENDİSLİĞİ',8.8,'B',MUTED)
    if source:
        source=clean(source).split('#')[0]
        if source.startswith(GIT+'/blob/'): source='/'.join(source.split('/')[6:])
        url=GIT+'/blob/'+REV+'/'+quote(source,safe='/') if (REPO/source).exists() else GIT+'/blob/'+REV+f'/docs/hafta{n}/README.md'
        shown=source if (REPO/source).exists() else f'docs/hafta{n}/README.md'
        if len(shown)>74: shown=shown[:34]+'…'+shown[-37:]
        txt(c,488,24,'Kaynak: '+shown,8.8,'R',MUTED,'center')
        c.linkURL(url,(320,17,658,36),relative=0)
    txt(c,916,24,f'{n:02} / {p:02}–{total:02}',10,'B',accent,'right')
def chip(c,accent,n):
    # Subject illustration: schematic CPU package and winding signal paths.
    for i in range(8):
        y=145+i*29
        rule(c,568,y,610,y,'#20364A',1)
        rule(c,826,y,884,y,'#20364A',1)
        fill(c,accent if i in (1,4,7) else '#385264')
        c.circle(568,y,2.5,fill=1,stroke=0);c.circle(884,y,2.5,fill=1,stroke=0)
    for i in range(7):
        x=640+i*25.5
        rule(c,x,100,x,143,'#20364A',1);rule(c,x,348,x,390,'#20364A',1)
    rect(c,612,137,215,215,'#122437',16)
    rect(c,628,153,183,183,'#152E40',12)
    stroke(c,accent);c.setLineWidth(1.3);c.roundRect(644,169,151,151,9,fill=0,stroke=1)
    for i in range(5):
        rule(c,655,186+i*28,785,186+i*28,'#274154',.55)
    for i in range(5):
        rule(c,663+i*28,180,663+i*28,310,'#274154',.55)
    rect(c,664,192,110,104,'#122638',8)
    txt(c,719,255,'CPU',34,'B',WHITE,'center')
    txt(c,719,226,'ZAMANLAMA',10,'B',accent,'center')
    txt(c,719,112,'KAVRAMSAL ÇEKİRDEK ŞEMASI',8,'B',MUTED,'center')
def cover(c,d,total):
    n=d['week'];a=ACC[n]
    rect(c,0,0,W,H,BG);rect(c,540,46,420,494,'#0B1A2B');chip(c,a,n)
    rect(c,44,453,38,3,a)
    txt(c,44,475,'SUNUM  /  BİREYSEL BİTİRME PROJESİ',11,'B',a)
    txt(c,44,415,f'HAFTA {n:02}    {STAGE[n]}',13,'B',MUTED)
    bottom=para(c,44,391,476,d['title'],35,WHITE,'B',40,129)
    para(c,44,bottom-20,460,d['lead'],16,BODY,'R',21,94)
    txt(c,44,106,'Burak Şanlı',16,'B',WHITE)
    txt(c,44,82,'Danışman: Prof. Dr. Dursun Akaslan',12,'R',MUTED)
    foot(c,n,1,total,a);c.showPage()

def visual(c,v,x,y,w,h,a):
    labels=v.get('labels',[]); typ=v.get('type','flow'); vs=v.get('values') or []
    if not labels: return
    rect(c,x,y,w,h,PANEL,9)
    top=para(c,x+22,y+h-19,w-44,v.get('title') or 'Şema',15,WHITE,'B',18,39)
    if typ=='bars' and len(vs)==len(labels) and all(isinstance(z,(int,float)) for z in vs):
        unit=clean(v.get('unit') or '')
        lpad=160; rpad=64
        lo=min(0,min(vs));hi=max(0,max(vs))
        if lo==hi: hi=lo+1
        avail=w-24-lpad-rpad;x0=x+lpad; y0=y+18
        start=top-15; gap=min(41,(start-y0-10)/max(1,len(labels)))
        z=x0+(0-lo)/(hi-lo)*avail
        rule(c,z,y0,z,start+3,'#456171',.8)
        for i,(lab,num) in enumerate(zip(labels,vs)):
            yy=start-i*gap-4
            para(c,x+15,yy+8,lpad-20,lab,10.4,MUTED,'B',12,25)
            val=x0+(num-lo)/(hi-lo)*avail
            rect(c,min(z,val),yy-5,max(1,abs(val-z)),10,a if num>=0 else '#E99A98',2)
            text=f'{num:g}'.replace('.',',')
            txt(c,x+w-16,yy-4,text,12,'B',WHITE,'right')
        if unit: txt(c,x+w-16,y+11,'Birim: '+unit,9,'R',MUTED,'right')
        return
    num=len(labels)
    if typ=='matrix':
        cols=2 if num>2 else max(1,num); rows=(num+cols-1)//cols
        usable=top-y-26; row=min(74,usable/rows); col=(w-42)/cols
        for i,lab in enumerate(labels):
            xx=x+21+(i%cols)*col;yy=top-12-(i//cols)*row
            rule(c,xx,yy,xx+col-12,yy,'#3B5666',.8)
            txt(c,xx,yy-19,f'{i+1:02}',9.5,'B',a)
            para(c,xx+24,yy-7,col-36,lab,12.2,WHITE,'B',15,row-11)
    elif num in (2,3):
        cw=(w-61-(num-1)*15)/num
        yy=y+h*.47
        for i,lab in enumerate(labels):
            xx=x+30+i*(cw+15)
            if i+1<num:
                rule(c,xx+cw,yy+16,xx+cw+15,yy+16,'#4F7285',1.5)
                rule(c,xx+cw+10,yy+19,xx+cw+15,yy+16,'#4F7285',1.5)
                rule(c,xx+cw+10,yy+13,xx+cw+15,yy+16,'#4F7285',1.5)
            rect(c,xx,yy-31,cw,84,'#162C3E',6)
            txt(c,xx+11,yy+31,f'{i+1:02}',10,'B',a)
            para(c,xx+11,yy+21,cw-22,lab,12.5,WHITE,'B',16,47)
    elif num <= 6:
        step=min(32,(top-y-18)/num)
        for i,lab in enumerate(labels):
            yy=top-19-i*step
            if i+1<num: rule(c,x+31,yy-2,x+31,yy-step+1,'#436574',1)
            fill(c,a); c.circle(x+31,yy,4,fill=1,stroke=0)
            para(c,x+49,yy+8,w-71,lab,13,WHITE,'B',15.2,max(17,step-1))
    else:
        for i,lab in enumerate(labels):
            yy=top-16-i*16
            txt(c,x+22,yy,f'{i+1:02}',9,'B',a)
            para(c,x+44,yy+8,w-63,lab,10.6,WHITE,'R',13,14)
def slide(c,d,s,p,total):
    n=d['week'];a=ACC[n]
    rect(c,0,0,W,H,BG)
    txt(c,44,502,f'HAFTA {n:02}  /  '+clean(s['section']).translate(str.maketrans({'i':'İ','ı':'I'})).upper(),11,'B',a)
    title=clean(s['title']).rstrip('.')
    title_size=31
    while pdfmetrics.stringWidth(title,'B',title_size)>870 and title_size>24: title_size-=.5
    y=para(c,44,482,873,title,title_size,WHITE,'B',title_size*1.1,57)
    y=para(c,44,y-10,867,s['intro'],14.6,MUTED,'R',19.0,57)
    top=min(372,y-15); bot=132
    items=s.get('items',[])
    vis=s.get('visual')
    if vis and vis.get('labels'):
        visual(c,vis,44,bot,487,top-bot,a)
        x=555; w=361; stride=(top-bot)/len(items)
        for i,(t,b) in enumerate(items):
            yy=top-i*stride
            if i: rule(c,x,yy,x+w,yy)
            z=para(c,x,yy-13,w,t,15.5,WHITE,'B',18,37)
            para(c,x,z-6,w,b,13.3,BODY,'R',17.2,max(23,z-(yy-stride)-11))
    else:
        count=len(items)
        gap=23; w=(872-(count-1)*gap)/count
        for i,(t,b) in enumerate(items):
            x=44+i*(w+gap)
            rule(c,x,top-22,x+w,top-22,'#456171',.8)
            txt(c,x,top-14,f'{i+1:02}',11,'B',a)
            z=para(c,x,top-42,w,t,18,WHITE,'B',22,46)
            para(c,x,z-10,w,b,15.8,BODY,'R',20.2,z-10-bot)
    rect(c,44,62,872,49,'#122638',5);rect(c,44,62,3,49,a)
    txt(c,57,82,'ÇIKARIM',9.3,'B',a)
    para(c,126,99,772,s['takeaway'],13.1,WHITE,'R',16.2,35)
    foot(c,n,p,total,a,s.get('source'));c.showPage()
