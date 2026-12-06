import csv
from pathlib import Path
from random import Random

for sidx, split in enumerate(("kalibrasyon", "sinama")):
    for fidx, family in enumerate(("duzensiz_periyot","dalga_gecisi","degisen_arka_plan")):
        random=Random(70019+sidx*100+fidx)
        if family=="duzensiz_periyot":
            arrivals=[(8+sidx)*i+random.randrange(0,5+sidx) for i in range(24)]
            demands=[(0,34),(0,51),(37+sidx*6,73),(111,28+19*sidx)]
        elif family=="dalga_gecisi":
            anchors=(1,18,37,59,80,98) if not sidx else (4,15,40,63,76,101)
            arrivals=[t+random.randrange(0,3+sidx) for t in anchors for _ in range(4+sidx)]
            demands=[(0,52),(11,47),(43,24),(67,34+17*sidx)]
        else:
            arrivals=[5+(5+sidx)*i+random.randrange(0,4) for i in range(24+sidx*4)]
            demands=[(0,13),(0,17),(12,24),(41,38),(67,30+sidx*11),(96,59),(120,67+sidx*15)]
        rows=[(i,"background",a,b) for i,(a,b) in enumerate(demands,1)]
        rows += [(100+i,"interactive",a,random.choice((1,2,2,3,4,5,6))) for i,a in enumerate(arrivals)]
        p=Path("workloads/hafta7")/f"{split}-{family}.csv"
        with p.open("w",newline="") as out:
            w=csv.writer(out,lineterminator="\n")
            w.writerow(["id","class","arrival_ms","burst_ms"])
            w.writerows(sorted(rows,key=lambda v:(v[2],v[0])))
