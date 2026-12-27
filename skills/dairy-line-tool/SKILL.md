---
name: dairy-line-tool
description: أداة تنفيذ لخط حليب مجفف: توازن كتلي وطاقي، حرارة كامنة فعلية من CoolProp، قطر دهن بعد التجانس، وتكافؤ المعالجة الحرارية (F0 والبسترة). تحسب مش بتشرح.
---

# dairy-line-tool

## بتعمل إيه
مدخلات: تغذية كجم/س، مواد صلبة، رطوبة نهائية، حرارة هواء داخل/خارج، كفاءة، ضغط تجانس، حرارة/زمن معالجة.
مخرجات: بودرة/س، ماء متبخر/س، محصول %، طاقة ميجاجول/س، كيلوجول/كجم بودرة، هواء/س، قطر دهن (ميكرومتر)، F0، ومكافئة البسترة عند ٧٢°م.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
`--feed 1000 --solids 0.48 --moist 0.03 --tin 180 --tout 90 --eff 0.55 --homog 180 --temp 85 --hold 15`
→ ٤٩٤٫٨ كجم بودرة/س · ٥٠٥٫٢ كجم ماء متبخر · ٥٣٥٦ كيلوجول/كجم · حرارة كامنة 2282.5 kJ/kg (CoolProp) · قطر دهن 0.351 ميكرومتر · مكافئة بسترة ٥٩٧٢ ث.

## الحدود
- تقدير من الدرجة الأولى (كفاءة ثابتة، بلا استرجاع حرارة).
- قطر الدهن معايرة صناعية شائعة (d32 ∝ p^-0.6) مش قياس.
- F0 بـz=10°م للتعقيم، والبسترة بـz=5°م؛ مش بديل تصميم حراري معتمد.

## الاستخدام
```bash
python3 dairy_line.py --feed 1000 --solids 0.48 --moist 0.03 --tin 180 --tout 90 --eff 0.55 --homog 180 --temp 85 --hold 15
```

## الكود الكامل (انسخه كملف `dairy_line.py`)

```python
#!/usr/bin/env python3
"""أداة تنفيذ لخط حليب مجفف: كتلة وطاقة + تجانس + معالجة حرارية (F0/بسترة)."""
import argparse
try:
    import CoolProp.CoolProp as CP
    HAVE_CP=True
except Exception:
    HAVE_CP=False

def props(t_c):
    if HAVE_CP:
        T=t_c+273.15
        return dict(cp_water=CP.PropsSI('C','T',T,'P',101325,'Water')/1000,
                    latent=abs(CP.PropsSI('H','T',T,'Q',1,'Water')-CP.PropsSI('H','T',T,'Q',0,'Water'))/1000,
                    source="CoolProp")
    return dict(cp_water=4.18, latent=2257, source="defaults")

ap=argparse.ArgumentParser()
for f,d in (("--feed",1000.0),("--solids",0.48),("--moist",0.03),("--tin",180.0),("--tout",90.0),
            ("--eff",0.55),("--homog",180.0),("--temp",85.0),("--hold",15.0)):
    ap.add_argument(f,type=float,default=d)
a=ap.parse_args()
P=a.feed*a.solids/(1-a.moist); W=a.feed-P
p=props(a.tout)
e=(a.feed*3.9*(100-20)/1000 + W*p["latent"]/1000 + P*1.5*(a.tout-100)/1000)/a.eff
air=e*1000/(1.005*(a.tin-a.tout))
d32=0.5*(a.homog/100)**-0.6
F0=a.hold*10**((a.temp-121)/10); pasteq=a.hold*10**((a.temp-72)/5)
print(f"بودرة كجم/س: {P:.1f} | ماء متبخر كجم/س: {W:.1f} | محصول: {P/a.feed*100:.1f}%")
print(f"طاقة ميجاجول/س: {e:.1f} | كيلوجول/كجم بودرة: {e*1000/P:.0f} | هواء كجم/س: {air:.0f}")
print(f"خصائص ({p['source']}): حرارة كامنة {p['latent']:.1f} kJ/kg | cp ماء {p['cp_water']:.3f}")
print(f"تجانس {a.homog:.0f} بار -> قطر دهن {d32:.3f} ميكرومتر (المدى 0.3-1.0)")
print(f"معالجة {a.temp:.0f}م/{a.hold:.0f}ث -> F0={F0:.2f} دقيقة | مكافئة 72م={pasteq:.0f} ث (الحد 15) -> {'مقبول' if pasteq>=15 else 'غير كافٍ'}")
```
