---
name: lab-cert-check
description: أداة تطابق شهادة تحليل (CSV) بحدود القبول وتقول قرار الدفعة: مقبولة أو مرفوضة/معلّقة، مع كل بارامتر برّه المدى.
---

# lab-cert-check

## بتعمل إيه
تقرا شهادة التحليل (parameter,value,unit) وتقارنها بحدود `lab` في ملف الحدود، وتطلّع قرار الدفعة.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
شهادة تجريبية ٦ بارامترات: ٥ مطابقة، **الدهن 27.5% فوق الحد 26%** → القرار: **مرفوضة/معلّقة**.

## الحدود
- المدخل CSV؛ شهادة PDF محتاجة OCR الأول (`arabic-ocr`).
- البارامترات اللي مش في ملف الحدود بتتعلّم «بلا حد» ومش بتحكم على الدفعة.
- الحدود نفسها لازم تتنقل من المعيار/العقد.

## الاستخدام
```bash
python3 lab_cert_check.py --cert cert_demo.csv --limits limits_demo.json
```

## الكود الكامل (انسخه كملف `lab_cert_check.py`)

```python
#!/usr/bin/env python3
"""مطابقة شهادة تحليل بحدود."""
import csv, json, argparse
ap=argparse.ArgumentParser(); ap.add_argument("--cert",required=True); ap.add_argument("--limits",required=True)
a=ap.parse_args()
L=json.load(open(a.limits,encoding='utf-8'))
lab=L.get("lab",{})
res=[]
for row in csv.DictReader(open(a.cert,encoding='utf-8')):
    p=row["parameter"].strip(); v=float(row["value"]); rule=lab.get(p)
    if not rule: res.append((p,v,"بلا حد")); continue
    lo,hi=rule.get("min"),rule.get("max"); ok=True
    if lo is not None and v<lo: ok=False
    if hi is not None and v>hi: ok=False
    res.append((p,v,"مطابق" if ok else "برّه المدى"))
bad=[r for r in res if r[2]!="مطابق"]
for r in res: print(f"  {r[0]}: {r[1]} -> {r[2]}")
print(f"إجمالي: {len(res)} | غير مطابق: {len(bad)} | قرار: {'مقبولة' if not bad else 'مرفوضة/معلّقة'}")
```
