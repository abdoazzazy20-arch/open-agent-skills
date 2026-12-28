---
name: funding-model
description: أداة نموذج تمويل: مصادر متعددة (منحة/قرض/حصة)، سعر فايدة، سنين، فترة سماح، قسط شهري، خدمة دين سنوية، DSCR، ومزيج التمويل ومتوسط تكلفته.
---

# funding-model

## بتحسب إيه
لكل مصدر: القسط الشهري (معادلة القسط الثابت مع فترة سماح)، خدمة الدين السنوية. وتجمع: إجمالي التمويل، خدمة الدين، DSCR (EBITDA ÷ خدمة الدين)، المزيج ٪، ومتوسط تكلفة التمويل.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
٦٠٠ ألف من جهاز تنمية المشروعات (5% · ٧ سنين · سماح سنة) + ٤٠٠ ألف بنك (21% · ٥ سنين) + ٢٥٠ ألف مستثمر:
→ إجمالي **١٬٢٥٠٬٠٠٠** · خدمة دين **٢٤٥٬٨١٢/سنة** · **DSCR = 1.71** (مقبول >1.25) · متوسط تكلفة **9.1%**.

## الحدود
- مش بتحسب ضرائب ولا رسوم تأسيس ولا ضمانات.
- الحصة (equity) مش بتدخل خدمة الدين — بتظهر في المزيج بس.
- أسعار الفايدة والمدد مدخلات يدوية؛ الأداة مش بتجيبها من بنك.

## الاستخدام
```bash
python3 funding_model.py --file funding.json
```

## الكود الكامل (انسخه كملف `funding_model.py`)

```python
#!/usr/bin/env python3
"""نموذج تمويل: مصادر متعددة، سماح، خدمة دين، DSCR، جدول زمني.
usage: python3 funding_model.py --file funding.json
"""
import json, argparse

def annuity(principal, rate, years):
    if principal<=0 or years<=0: return 0.0
    r=rate/12; n=years*12
    return principal*r/(1-(1+r)**-n) if r else principal/n

ap=argparse.ArgumentParser(); ap.add_argument("--file",required=True); a=ap.parse_args()
d=json.load(open(a.file,encoding='utf-8'))
rows=[]; total=0; annual_service=0
for s in d["sources"]:
    inst=annuity(s["amount"],s.get("rate",0),s.get("years",0)) if s.get("rate") else 0
    if s.get("grace_years"): inst=annuity(s["amount"],s.get("rate",0),max(1,s["years"]-s["grace_years"]))
    annual=inst*12
    rows.append((s["name"],s["amount"],s.get("rate",0),s.get("years",0),s.get("grace_years",0),round(inst,0),round(annual,0)))
    total+=s["amount"]; annual_service+=annual
print(f"{'المصدر':22} {'المبلغ':>12} {'فايدة':>6} {'سنين':>5} {'سماح':>5} {'قسط/شهر':>9} {'خدمة/سنة':>10}")
for r in rows: print(f"{r[0][:22]:22} {r[1]:12,.0f} {r[2]*100:6.1f} {r[3]:5} {r[4]:5} {r[5]:9,.0f} {r[6]:10,.0f}")
print(f"إجمالي التمويل: {total:,.0f} | خدمة الدين السنوية: {annual_service:,.0f}")
ebitda=d.get("ebitda_year1")
if ebitda: print(f"DSCR السنة الأولى: {ebitda/annual_service:.2f}" + (" (مقبول >1.25)" if ebitda/annual_service>=1.25 else " (أقل من 1.25 — خطر)"))
mix=[(s["name"],round(s["amount"]/total*100,1)) for s in d["sources"]]
print("المزيج:", mix)
wac=sum(s["amount"]*s.get("rate",0) for s in d["sources"])/total if total else 0
print(f"متوسط تكلفة التمويل: {wac*100:.1f}% سنويًا")
```
