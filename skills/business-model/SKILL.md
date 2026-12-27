---
name: business-model
description: أداة نموذج عمل: تدفق نقدي شهري بتشغيل تدريجي، تعادل، استرداد رأس المال، NPV/IRR، شبكة تحسّس (سعر × كمية)، وتقييم بمضاعف إيراد.
---

# business-model

## بتحسب إيه
تدفق نقدي ١٢ شهر مع منحنى تشغيل، نقطة التعادل، مدة استرداد رأس المال، NPV بمعدل خصم، IRR، مصفوفة تحسّس للسعر × الكمية، وتقييم بمضاعف إيراد.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
٩١٫٦ متغيرة · ٣٥٬٢٥٠ ثابتة · سعر ٢٠٨٫٣ · ٥٬٠٠٠ عبوة/شهر · capex ٤٥٠ ألف:
→ تعادل **٣٠٢ عبوة** · استرداد بعد **شهرين** · **NPV @20% = 1,172,621** · **IRR 69.9%** · تحسّس: عند ٣٠٠ عبوة وسعر ١٨٧ الخسارة ٦٬٤٨٩/شهر.

## الحدود
- مش قوائم مالية كاملة (مفيش ميزانية ولا إهلاك ولا ضرائب).
- الـramp افتراض؛ والتقييم بمضاعف إيراد افتراض مش تقييم DCF كامل.
- IRR بيتضخم لما التدفقات تبقى كلها موجبة بعد الشهر الأول — اقراه مع NPV مش لوحده.

## الاستخدام
```bash
python3 business_model.py --file biz.json
```

## الكود الكامل (انسخه كملف `business_model.py`)

```python
#!/usr/bin/env python3
"""نموذج عمل: تدفق نقدي، تعادل، سيناريوهات، تحسّس، NPV/IRR، تقييم.
usage: python3 business_model.py --file biz.json
"""
import json, argparse
def npv(rate, flows): return sum(f/(1+rate)**i for i,f in enumerate(flows))
def irr(flows):
    lo,hi=-0.9,3.0
    for _ in range(200):
        mid=(lo+hi)/2
        if npv(mid,flows)>0: lo=mid
        else: hi=mid
    return (lo+hi)/2
ap=argparse.ArgumentParser(); ap.add_argument("--file",required=True); a=ap.parse_args()
d=json.load(open(a.file,encoding='utf-8'))
var,fixed,price=d["variable_cost"],d["fixed_cost_month"],d["price"]
cm=price-var; be=fixed/cm if cm>0 else float("inf")
print(f"هامش المساهمة: {cm:.1f} | التعادل: {be:.0f} عبوة/شهر")
flows=[-d["capex"]]
for m in range(1,d["months"]+1):
    vol=d["packs_month"]*min(1,d.get("ramp",0.5)+ (1-d.get("ramp",0.5))*m/12)
    flows.append(cm*vol-fixed)
cum=0
for i,f in enumerate(flows):
    cum+=f
    if i>0 and cum>0:
        print(f"استرداد رأس المال بعد {i} شهر"); break
print(f"تدفق ١٢ شهر: {[round(f) for f in flows[1:4]]}... | صافي تراكمي: {round(cum):,}")
print(f"NPV @ {d.get('discount',0.2)*100:.0f}%: {npv(d.get('discount',0.2),flows):,.0f}")
try: print(f"IRR: {irr(flows)*100:.1f}%")
except Exception: print("IRR: غير محسوب")
print("تحسّس (ربح شهري عند مستويات سعر × كمية):")
for p in d.get("price_grid",[price*0.9,price,price*1.1]):
    row=[]
    for q in d.get("qty_grid",[300,600,1000]):
        row.append(f"{q}×{p:.0f}={(p-var)*q-fixed:,.0f}")
    print("  ", " | ".join(row))
if d.get("valuation_multiple"):
    rev=d["packs_month"]*price*12
    print(f"تقييم بمضاعف إيراد {d['valuation_multiple']}×: {rev*d['valuation_multiple']:,.0f} (إيراد سنوي {rev:,.0f})")
```
