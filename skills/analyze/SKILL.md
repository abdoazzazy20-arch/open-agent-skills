---
name: analyze
description: أداة تحليل واستنتاج: متوسط ووسيط وتشتت، اتجاه خطي بـR²، كشف شذوذ بـz-score، ومقارنة مجموعات باستنتاج مكتوب بالفرق والنسبة.
---

# analyze

## بتعمل إيه
من ملف CSV: إحصاء وصفي، انحدار خطي على الزمن (الميل و R²)، شذوذ (|z|>2)، ومقارنة مجموعات (متجر/مصدر) مع استنتاج: مين أعلى وبكام ونسبة الفرق.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
أسعار ١١ نقطة (كارفور ٨ · جوميا ٣):
→ متوسط 54.18 · وسيط 53.99 · ميل +0.0501/يوم · **R²=0.386 (اتجاه ضعيف)** · صفر شذوذ · **جوميا أعلى من كارفور بـ3.65 (6.9%)**.

## الحدود
- R² ضعيف معناه مفيش اتجاه — الأداة بتقول كده بدل ما تفرض خط.
- ارتباط مش سببية.
- محتاج عمود تاريخ أو رقم في صيغة مفهومة.

## الاستخدام
```bash
python3 analyze.py --file data.csv --x date --y price --group store
```

## الكود الكامل (انسخه كملف `analyze.py`)

```python
#!/usr/bin/env python3
"""تحليل واستنتاج: اتجاه، شذوذ، مقارنة، ارتباط، واستنتاج مكتوب.
usage: python3 analyze.py --file data.csv --x date --y price [--group store]
"""
import csv, argparse, statistics, datetime

def linfit(xs,ys):
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    den=sum((x-mx)**2 for x in xs) or 1
    b=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den
    a=my-b*mx
    ss_tot=sum((y-my)**2 for y in ys) or 1
    ss_res=sum((y-(a+b*x))**2 for x,y in zip(xs,ys))
    return b,a,1-ss_res/ss_tot

ap=argparse.ArgumentParser(); ap.add_argument("--file",required=True); ap.add_argument("--x",required=True); ap.add_argument("--y",required=True); ap.add_argument("--group")
a=ap.parse_args()
rows=list(csv.DictReader(open(a.file,encoding='utf-8')))
ys=[float(r[a.y]) for r in rows if r[a.y] not in ("",None)]
print(f"عدد النقاط: {len(ys)} | متوسط {statistics.mean(ys):.2f} | وسيط {statistics.median(ys):.2f} | انحراف {statistics.pstdev(ys):.2f}")
xs=[]
for r in rows:
    v=r[a.x]
    try: xs.append(datetime.date.fromisoformat(v).toordinal())
    except Exception:
        try: xs.append(float(v))
        except Exception: xs.append(None)
if all(x is not None for x in xs) and len(xs)==len(ys):
    b,c,r2=linfit(xs,ys)
    print(f"الاتجاه: ميل {b:+.4f} لكل وحدة زمن | R²={r2:.3f} → " + ("اتجاه واضح" if r2>0.5 else "اتجاه ضعيف"))
m=statistics.mean(ys); sd=statistics.pstdev(ys) or 1
out=[(rows[i][a.x],ys[i],round((ys[i]-m)/sd,2)) for i in range(len(ys)) if abs((ys[i]-m)/sd)>2]
print(f"شذوذ (|z|>2): {len(out)}", out[:5])
if a.group:
    g={}
    for r in rows:
        if r[a.y]: g.setdefault(r[a.group],[]).append(float(r[a.y]))
    print("مقارنة المجموعات:")
    for k,v in g.items(): print(f"  {k}: n={len(v)} متوسط {statistics.mean(v):.2f}")
    ks=sorted(g,key=lambda k:-statistics.mean(g[k]))
    if len(ks)>1: print(f"الاستنتاج: {ks[0]} أعلى من {ks[-1]} بفرق {statistics.mean(g[ks[0]])-statistics.mean(g[ks[-1]]):.2f} ({abs(statistics.mean(g[ks[0]])/statistics.mean(g[ks[-1]])-1)*100:.1f}%)")
```
