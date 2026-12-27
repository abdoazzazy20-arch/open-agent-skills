---
name: nfsa-checklist
description: أداة قايمة جاهزية NFSA — تقارن ملف المنتج بمتطلبات (سجل تجاري · بطاقة ضريبية · عقد تصنيع · مواصفة · تحليل معمل · ملصق · ترخيص مصنع) وتطلّع الناقص والقرار.
---

# قايمة جاهزية NFSA

## بتعمل إيه
تاخد ملف المنتج (JSON) وملف المتطلبات (JSON بمصدر كل بند)، وتطلّع الجاهز والناقص وقرار «جاهز للتقديم» أو عدد البنود الناقصة.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
منتج تجريبي: ٥ بنود جاهزة، **٢ ناقصة** (تحليل معمل، ترخيص مصنع) → القرار: **مش جاهز — ٢ بند ناقص**.

## مهم
ملف المتطلبات في المستودع مكتوب عليه **DEMO**؛ لازم يتحدّث من قايمة NFSA الحالية قبل أي تقديم.

## الاستخدام
```bash
python3 nfsa_check.py --product product_demo.json --requirements nfsa_req.json
```

## الكود الكامل
```python
#!/usr/bin/env python3
"""قايمة جاهزية NFSA: يقارن ملف المنتج بمتطلبات (JSON) ويطلّع الناقص والجاهز.
usage: python3 nfsa_check.py --product product_demo.json --requirements nfsa_req.json
"""
import json, argparse
ap=argparse.ArgumentParser(); ap.add_argument("--product",required=True); ap.add_argument("--requirements",required=True)
a=ap.parse_args()
P=json.load(open(a.product,encoding='utf-8')); R=json.load(open(a.requirements,encoding='utf-8'))
ready=[]; missing=[]
for item in R["requirements"]:
    key=item["key"]; have=P.get(key)
    ok = bool(have) if item.get("type","bool")=="bool" else (have is not None)
    (ready if ok else missing).append((item["label"], item.get("source",""), have))
print(f"المتطلبات المصدر: {R.get('source')}")
print(f"جاهز: {len(ready)} | ناقص: {len(missing)}")
for l,s,v in missing: print(f"  ناقص: {l} (المصدر: {s})")
for l,s,v in ready: print(f"  جاهز: {l} = {v}")
print("القرار:", "جاهز للتقديم" if not missing else f"مش جاهز — {len(missing)} بند ناقص")
```
