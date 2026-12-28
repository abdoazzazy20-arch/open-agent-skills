---
name: haccp-builder
description: أداة بناء HACCP: تاخد خطوات العملية ومخاطرها وتطبّق شجرة قرار Codex (٤ أسئلة) عشان تحدد نقاط التحكم الحرجة CCP وتطلّع الجدول.
---

# haccp-builder

## بتعمل إيه
لكل خطر في كل خطوة: هل فيه إجراء وقائي؟ هل الخطوة بتزيله؟ هل ممكن يزيد؟ هل خطوة بعدها هتشيله؟ → CCP أو مش CCP مع السبب.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
خط تجريبي ٤ خطوات → **٢ CCP**: البسترة (بكتيريا ممرضة) والتجفيف (رطوبة). والأفلاتوكسين اتقال «مغطّى بخطوة بعدها»، والتعبئة «راجع الإجراء الوقائي» (مفيش إجراء).

## الحدود
- الشجرة مبنية على مبادئ Codex العامة للنظافة؛ القرار النهائي مسؤولية مسؤول سلامة الغذاء.
- المخاطر لازم تتحلل صح قبل الإدخال — الأداة بتطبّق المنطق مش بتكتشف المخاطر.

## الاستخدام
```bash
python3 haccp_builder.py --process process_demo.json
```

## الكود الكامل (انسخه كملف `haccp_builder.py`)

```python
#!/usr/bin/env python3
"""HACCP بشجرة قرار Codex."""
import json, argparse
def decide(h):
    if not h.get("preventive"): return "مش CCP — راجع الإجراء الوقائي"
    if h.get("eliminates"): return "CCP"
    if h.get("can_increase") and not h.get("later_step_removes"): return "CCP"
    return "مش CCP — مغطّى بخطوة بعدها"
ap=argparse.ArgumentParser(); ap.add_argument("--process",required=True); a=ap.parse_args()
d=json.load(open(a.process,encoding='utf-8')); ccps=[]
for step in d["steps"]:
    for h in step.get("hazards",[]):
        dec=decide(h); print(f"  {step['name']} | {h['hazard']} ({h.get('type','')}) -> {dec}")
        if dec=="CCP": ccps.append((step['name'],h['hazard'],h.get('limit','—'),h.get('monitor','—'),h.get('corrective','—')))
print(f"\nCCP: {len(ccps)}")
for c in ccps: print(f"  CCP: {c[0]} | {c[1]} | حد: {c[2]} | رصد: {c[3]} | تصحيح: {c[4]}")
```
