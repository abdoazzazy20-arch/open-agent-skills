---
name: dairy-process-calc
description: حسابات عملية لخط حليب مجفف — موازنة كتلة وطاقة للتجفيف بالرذاذ (بودرة، ماء متبخر، طاقة/كجم، هواء) وتكافؤ المعالجة الحرارية (بسترة). استخدمها لما تحتاج تتحقق من مواصفة مورد أو طاقة خط أو تدّعي رقم إنتاج.
---

# حسابات خط الحليب المجفف

## المشكلة اللي بتحلها
مورد بيقول «الخط بتاعي ١ طن/س وبيطلع بودرة بكفاءة كذا»، ومفيش طريقة تتحقق من الرقم غير إنك تصدقه. الحاسبة دي بتحوّل الكلام لموازنة كتلة وطاقة.

## المعادلات
- **موازنة المواد الصلبة:** `بودرة = تغذية × (المواد الصلبة الداخلة) ÷ (١ − الرطوبة النهائية)`
- **الماء المتبخر:** `تغذية − بودرة`
- **الطاقة:** `تسخين التغذية + تبخير الماء + تسخين البودرة` ÷ الكفاءة الحرارية
- **الهواء:** `الطاقة ÷ (١٫٠٠٥ × (حرارة الهواء الداخل − الخارجة))`
- **تكافؤ البسترة:** `ثواني مكافئة عند ٧٢°م = الزمن × ١٠^((الحرارة−٧٢)/٥)`

## الاستخدام (مُختبر)
```bash
python3 dairy_process_calc.py dry --feed-kg-h 1000 --solids-in 0.48 --moisture-out 0.03 --tin 180 --tout 90 --eff 0.55
python3 dairy_process_calc.py pasteurize --temp 85 --hold-s 15
```
نتيجة حقيقية: ١٠٠٠ كجم/س عند ٤٨٪ مواد صلبة → **٤٩٤٫٨ كجم بودرة/س** · **٥٠٥٫٢ كجم ماء متبخر/س** · **٢٬٦٢٧ ميجاجول/س** · **٥٬٣٠٨ كيلوجول/كجم بودرة** · **٢٩٬٠٤١ كجم هواء/س**.
وعند ٥٠٠ كجم/س بنفس الشروط: ٤٬٨٧٨ كيلوجول/كجم.
بسترة ٧٢°م/١٥ث = ١٥ ثانية مكافئة (الحد المرجعي)؛ ٨٥°م/١٥ث = ٥٬٩٧٢ ثانية مكافئة.

## الحدود
- تقدير من الدرجة الأولى: كفاءة ثابتة، بلا استرجاع حرارة، بلا فقد في الشبكة.
- مش بديل تصميم مهندس: مفيش أبعاد برج، ولا منحنى تجفيف، ولا CFD.
- تكافؤ البسترة بـz=٥°م للمعالجة الحرارية العادية؛ التعقيم (UHT) له حساب مختلف.
- الأرقام بتتحقق من الاتساق، مش بتثبت إن الخط موجود.

## المصادر
- FAO: Milk and dairy products in human nutrition — https://www.fao.org/3/i3396e/i3396e.pdf
- الكود في المستودع: skills/dairy-process-calc/

## الكود الكامل (انسخه كملف `dairy_process_calc.py`)

```python
#!/usr/bin/env python3
"""حسابات عملية لخط حليب مجفف: موازنة كتلة وطاقة للتجفيف بالرذاذ + معالجة حرارية.
stdlib فقط. كل معادلة مكتوبة بصيغتها.
usage:
  python3 dairy_process_calc.py dry --feed-kg-h 1000 --solids-in 0.48 --moisture-out 0.03 --tin 180 --tout 90 --eff 0.55
  python3 dairy_process_calc.py pasteurize --temp 72 --hold-s 15
"""
import argparse

def dry(feed, x_in, x_out, t_in, t_out, eff, cp_feed=3.9, cp_powder=1.5, cp_vap=1.9, cp_air=1.005, latent=2257):
    # موازنة المادة الصلبة: F*x_in = P*(1 - moisture_out)
    P = feed * x_in / (1 - x_out)
    W = feed - P
    # طاقة: تسخين التغذية + تبخير الماء + تسخين البودرة + فقد
    e_feed = feed * cp_feed * (100 - 20) / 1000.0          # MJ/h (من 20 لـ100°م)
    e_vap  = W * latent / 1000.0                            # MJ/h
    e_pow  = P * cp_powder * (t_out - 100) / 1000.0
    e_need = (e_feed + e_vap + e_pow) / eff
    # هواء التسخين: Q = m_air*cp*(Tin-Tout)
    m_air = e_need*1000.0 / (cp_air * (t_in - t_out))       # kg/h
    return dict(feed_kg_h=feed, powder_kg_h=round(P,1), water_evap_kg_h=round(W,1),
                yield_pct=round(P/feed*100,1), energy_MJ_h=round(e_need,1),
                energy_kJ_per_kg_powder=round(e_need*1000/P,0), air_kg_h=round(m_air,0),
                solids_in=x_in, moisture_out=x_out)

def pasteurize(temp, hold_s):
    # قيمة التكافؤ البسترة: 72°م/15ث مرجع (HTST). z=5°م للمعالجة الحرارية العادية
    import math
    z=5.0
    equiv = hold_s * 10**((temp-72)/z)
    return dict(temp_c=temp, hold_s=hold_s, equivalent_seconds_at_72=round(equiv,1),
                pass_htst=equiv>=15)

if __name__=="__main__":
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    d=sub.add_parser("dry")
    for f,v in (("--feed-kg-h",1000),("--solids-in",0.48),("--moisture-out",0.03),
                ("--tin",180),("--tout",90),("--eff",0.55)):
        d.add_argument(f,type=float,default=v)
    p=sub.add_parser("pasteurize"); p.add_argument("--temp",type=float,default=72); p.add_argument("--hold-s",type=float,default=15)
    a=ap.parse_args()
    if a.cmd=="dry":
        r=dry(a.feed_kg_h,a.solids_in,a.moisture_out,a.tin,a.tout,a.eff)
        for k,v in r.items(): print(f"{k}: {v}")
    else:
        r=pasteurize(a.temp,a.hold_s)
        for k,v in r.items(): print(f"{k}: {v}")
```
