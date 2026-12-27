---
name: line-capacity
description: أداة سعة خط: عبوات/ساعة، زمن دورة، عبوات/وردية بعد الهالك، وعدد الورديات المطلوبة لطلب معيّن.
---

# line-capacity

## بتعمل إيه
من معدل الخط (كجم/س)، وزن العبوة، طول الوردية، OEE، نسبة الهالك، والطلب → سعة وزمن دورة وورديات وهالك متوقع.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
٥٠٠ كجم/س · عبوة ٤٠٠ جم · OEE 0.75 · هالك 3% · طلب ٦٠٬٠٠٠
→ ٩٣٨ عبوة/ساعة · زمن دورة ٣٫٨٤ ث · ٧٬٢٧٥ عبوة/وردية · **٩ ورديات** · هالك ١٨٥٦ عبوة.

## الحدود
- نموذج تخطيط، مش محاكاة خط (مفيش أوقات تغيير منتج ولا اختناقات متعددة).
- OEE افتراض؛ لازم يتقاس من الخط الحقيقي.

## الاستخدام
```bash
python3 line_capacity.py --rate 500 --pack 400 --shift-h 8 --oee 0.75 --waste 0.03 --demand 60000
```

## الكود الكامل (انسخه كملف `line_capacity.py`)

```python
#!/usr/bin/env python3
"""سعة خط: عبوات/وردية، زمن دورة، هالك، ورديات."""
import argparse, math
ap=argparse.ArgumentParser()
ap.add_argument("--rate",type=float,default=500); ap.add_argument("--pack",type=float,default=400)
ap.add_argument("--shift-h",type=float,default=8); ap.add_argument("--oee",type=float,default=0.75)
ap.add_argument("--waste",type=float,default=0.03); ap.add_argument("--demand",type=float,default=60000)
a=ap.parse_args()
net=a.rate*a.oee; packs_h=net*1000/a.pack
packs_shift=packs_h*a.shift_h*(1-a.waste); cycle=3600/packs_h
shifts=math.ceil(a.demand/packs_shift)
print(f"صافي: {net:.0f} كجم/س | عبوات/ساعة: {packs_h:.0f} | زمن دورة: {cycle:.2f} ث/عبوة")
print(f"عبوات/وردية بعد الهالك {a.waste*100:.0f}%: {packs_shift:.0f}")
print(f"طلب {a.demand:.0f} -> {shifts} وردية ({shifts/a.shift_h:.1f} يوم)")
print(f"هالك متوقع: {a.demand*a.waste/(1-a.waste):.0f} عبوة")
```
