---
name: sanad-cost-model
description: نموذج تكلفة سند — تكلفة متغيرة وثابتة، هامش مساهمة، نقطة تعادل، سعر أرضي، تدفق نقدي ١٢ شهر، وسيناريوهات سعر. استخدمها لأي عرض سعر أو موازنة أو رد على مستثمر.
---

# نموذج تكلفة سند

## المشكلة اللي بتحلها
كل رقم تكلفة بيتكتب في ملف، ولما السعر أو الكمية تتغير، الأرقام القديمة بتفضل في الملفات. النموذج ده بيعيد حساب كل حاجة من ٤ مدخلات.

## المعادلات
- **هامش المساهمة** = السعر − التكلفة المتغيرة
- **نقطة التعادل (عبوة/شهر)** = التكلفة الثابتة ÷ هامش المساهمة
- **السعر الأرضي** = التكلفة المتغيرة + (الثابتة ÷ الكمية)
- **التدفق النقدي** = تراكمي (هامش × حجم شهري متدرج − ثابتة)

## الاستخدام (مُختبر)
```bash
python3 sanad_cost_model.py --var 91.6 --fixed 35250 --price 208.3 --packs 5000
```
نتيجة حقيقية: هامش ١١٦٫٧ ج · **تعادل ٣٠٢ عبوة/شهر** (مطابق لرقم المشروع) · ربح عند ٥٬٠٠٠ عبوة = ٥٤٨٬٢٥٠ ج.
وعند سعر ١٩٩ ج: هامش ١٠٧٫٤ · تعادل **٣٢٨ عبوة** · ربح ٥٠١٬٧٥٠ ج.

## الحدود
- نموذج مبسط: مش محاسبة، ولا ضرائب، ولا إهلاك أصول.
- منحنى التشغيل التدريجي افتراض (ramp) — غيّره بالواقع.
- التكلفة المتغيرة المفروض تشمل الخامة والتعبئة والشحن، مش المصنعيات الثابتة.

## المصادر
- الكود في المستودع: skills/sanad-cost-model/
- مرجع سعر الخامة: UN Comtrade — https://comtradeapi.un.org/

## الكود الكامل (انسخه كملف `sanad_cost_model.py`)

```python
#!/usr/bin/env python3
"""نموذج تكلفة سند: تكلفة متغيرة، تكلفة أرضية، تعادل، تدفق نقدي، سيناريوهات.
usage: python3 sanad_cost_model.py --var 91.6 --fixed 35250 --price 208.3 --packs 5000
"""
import argparse, json

def model(var, fixed, price, packs, ramp=0.6):
    cm = price - var
    be = fixed / cm if cm > 0 else float("inf")
    profit = cm*packs - fixed
    # تدفق نقدي مبسط لـ12 شهر مع منحنى تشغيل تدريجي
    cash=[]; cum=-fixed*2
    for m in range(1,13):
        vol = packs * min(1.0, ramp + (1-ramp)*m/12)
        cum += cm*vol - fixed
        cash.append(round(cum,0))
    return dict(variable_cost=var, fixed_cost_month=fixed, price=price,
                contribution_margin=round(cm,1), break_even_packs_month=round(be,0),
                break_even_share_of_plan=round(be/packs*100,1) if packs else None,
                profit_at_plan=round(profit,0), cash_12m=cash,
                floor_price_at_plan=round(var + fixed/packs,1) if packs else None)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--var",type=float,default=91.6); ap.add_argument("--fixed",type=float,default=35250)
    ap.add_argument("--price",type=float,default=208.3); ap.add_argument("--packs",type=int,default=5000)
    ap.add_argument("--ramp",type=float,default=0.6)
    a=ap.parse_args()
    print(json.dumps(model(a.var,a.fixed,a.price,a.packs,a.ramp),ensure_ascii=False,indent=1))
```
