---
name: formula-check
description: أداة تطابق تركيبة بحدود ملف JSON: لكل عنصر تقول مطابق / أقل من الحد / أعلى من الحد / ناقص، مع الحدود المستخدمة ومصدرها.
---

# formula-check

## بتعمل إيه
تاخد ملف التركيبة (قيمة لكل ١٠٠ كالوري) وملف حدود (أدنى/أقصى لكل عنصر + حقل `source`)، وتطلّع جدول مطابقة + قايمة الناقص + قايمة برّه المدى.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
بملف حدود تجريبي: ٦ عناصر، ٥ مطابقة، **فيتامين D أقل من الحد** (0.6 مقابل حد أدنى 0.9) → اتflag.

## مهم
الأداة **بتحسب مش بتفتي**: ملف الحدود لازم يتعبّى من نص CXS 156 نفسه. الملف اللي في المستودع مكتوب عليه DEMO — أرقام توضيحية.

## الحدود
- مفيش تحويل وحدات تلقائي (IU ↔ µg).
- مفيش وزن للعناصر اللي مش في الملف.

## الاستخدام
```bash
python3 formula_check.py --formula formula_demo.json --limits limits_demo.json
```

## الكود الكامل (انسخه كملف `formula_check.py`)

```python
#!/usr/bin/env python3
"""مطابقة تركيبة بحدود من ملف JSON — الأداة بتحسب مش بتفتي."""
import json, argparse
ap=argparse.ArgumentParser(); ap.add_argument("--formula",required=True); ap.add_argument("--limits",required=True); ap.add_argument("--json",action="store_true")
a=ap.parse_args()
f=json.load(open(a.formula,encoding='utf-8')); L=json.load(open(a.limits,encoding='utf-8'))
rows=[]; missing=[]; over=[]
for nut,rule in L["nutrients"].items():
    val=f["per_100kcal"].get(nut)
    lo,hi=rule.get("min"),rule.get("max")
    if val is None: missing.append(nut); rows.append((nut,None,lo,hi,"ناقص")); continue
    status="مطابق"
    if lo is not None and val<lo: status="أقل من الحد"; over.append(nut)
    if hi is not None and val>hi: status="أعلى من الحد"; over.append(nut)
    rows.append((nut,val,lo,hi,status))
out={"source":L.get("source"),"checked":len(L["nutrients"]),"missing":missing,"out_of_range":over,"rows":rows}
if a.json: print(json.dumps(out,ensure_ascii=False,indent=1))
else:
    print(f"المصدر: {out['source']} | اتحقق: {out['checked']} عنصر")
    for r in rows: print(f"  {r[0]}: {r[1]} | الحد [{r[2]}-{r[3]}] -> {r[4]}")
    print(f"ناقص: {len(missing)} {missing} | برّه المدى: {len(over)} {over}")
```
