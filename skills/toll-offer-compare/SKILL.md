---
name: toll-offer-compare
description: مقارنة عروض تصنيع (toll): التكلفة الحقيقية للعبوة بعد الخامات والهالك وتمويل المقدم وتخزين الزيادة، وترتيب العروض وأسوأ بند.
---

# toll-offer-compare

## بتعمل إيه
- بتدخل عروض مصانع: سعر التصنيع للعبوة · الحد الأدنى · مدة التنفيذ · مين بيدفع الخامات · نسبة المقدم · نسبة الهالك.
- بتحسب: تكلفة حقيقية = تصنيع + خامات + هالك + تمويل المقدم + تخزين الكمية الزيادة عن شهر.
- المخرج: جدول مرتب + أسوأ بند في كل عرض + توصية، والعروض اللي الخامات جوّه سعرها بتستبعد من الترتيب لأنها مش قابلة للمقارنة.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
٣ عروض تجريبية على أرقام سند (خامات ٩١٫٦ ج/عبوة، إنتاج ٥٬٠٠٠ عبوة/شهر): مصنع أ = ١١٦٫٠٣ ج · مصنع ب = ١١٨٫٨٣ ج · مصنع ج مستبعد (الخامات جوّه السعر). التوصية: أ بفارق ٢٫٨٠ ج، مع تحذير إن الحد الأدنى ٢٠٬٠٠٠ عبوة = ٤ شهور مخزون ومقدم ٥٠٪.

## الحدود
- أرقام العروض لازم تكون من عروض حقيقية؛ الأداة مش بتخمّن سعر تصنيع.
- فائدة المقدم (٢٪ شهري) وتكلفة التخزين (٠٫٥ ج/عبوة/شهر) افتراضات ظاهرة في المخرج — عدّلها لبياناتك.
- مش بتحسب تكاليف نقل أو ضرائب.

## الاستخدام
```bash
python3 toll_offer_compare.py --file offers.json
```

## الكود الكامل (انسخه كملف `toll_offer_compare.py`)

```python
# -*- coding: utf-8 -*-
"""toll-offer-compare — مقارنة عروض تصنيع (toll) بالتكلفة الحقيقية للعبوة.

usage: python3 toll_offer_compare.py --file offers.json [--json]

offers.json:
{
 "pack_g":400, "raw_cost_per_pack":91.6, "monthly_packs":5000,
 "assumptions":{"finance_rate_monthly_pct":2.0,"storage_per_pack_month":0.5},
 "offers":[
  {"factory":"لاكتو","process_per_pack":18,"moq":20000,"lead_days":45,
   "raws_by":"buyer","advance_pct":50,"waste_pct":3.0,"note":"سعر تصنيع فقط"}
 ]
}
raws_by: buyer = المشتري بيدفع الخامات · factory = الخامات داخل سعر التصنيع
التكلفة الحقيقية = تصنيع + خامات + هالك + تمويل المقدم + تخزين الزيادة عن الشهر
"""
import argparse, json

def evaluate(d):
    a = d.get("assumptions", {})
    rate = float(a.get("finance_rate_monthly_pct", 2.0))
    stor = float(a.get("storage_per_pack_month", 0.5))
    raw = float(d.get("raw_cost_per_pack", 0.0))
    monthly = float(d.get("monthly_packs", 1) or 1)
    rows = []
    for o in d.get("offers", []):
        proc = float(o.get("process_per_pack", 0))
        raws_by = o.get("raws_by", "buyer")
        raws = raw if raws_by == "buyer" else 0.0
        waste = float(o.get("waste_pct", 0)) / 100.0 * (proc + raws)
        lead = float(o.get("lead_days", 0))
        adv = float(o.get("advance_pct", 0)) / 100.0
        fin = (proc + raws) * adv * rate / 100.0 * lead / 30.0
        moq = float(o.get("moq", 0))
        excess_months = max(0.0, moq / monthly - 1.0)
        store = stor * excess_months
        total = proc + raws + waste + fin + store
        adders = {"تصنيع": proc, "خامات": raws, "هالك": waste, "تمويل مقدم": fin, "تخزين": store}
        worst = max(adders.items(), key=lambda kv: kv[1])
        flags = []
        if moq and moq > monthly * 2: flags.append("الحد الأدنى %.0f عبوة = %.1f شهر مخزون" % (moq, moq / monthly))
        if raws_by != "buyer": flags.append("الخامات جوّه سعر التصنيع — المقارنة مش متساوية")
        if adv >= 0.5: flags.append("مقدم %.0f%%" % (adv * 100))
        if lead >= 45: flags.append("تنفيذ %d يوم" % lead)
        rows.append({"factory": o.get("factory", "?"), "process": proc, "raws": raws, "waste": waste,
                     "finance": fin, "storage": store, "total": total,
                     "worst": "%s (%.2f)" % (worst[0], worst[1]), "flags": flags,
                     "moq": moq, "lead": lead, "raws_by": raws_by, "note": o.get("note", "")})
    for r in rows:
        r["comparable"] = (r["raws_by"] == "buyer")
    rows.sort(key=lambda r: (not r["comparable"], r["total"]))
    return rows, {"rate": rate, "storage": stor, "raw": raw, "monthly": monthly}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.file, encoding="utf-8"))
    rows, ass = evaluate(d)
    if a.json:
        print(json.dumps({"offers": rows, "assumptions": ass}, ensure_ascii=False, indent=1)); return
    print("مقارنة عروض التصنيع — التكلفة الحقيقية للعبوة (جنيه)\n")
    print("%-3s %-16s %8s %8s %7s %8s %8s %9s" % ("#", "المصنع", "تصنيع", "خامات", "هالك", "تمويل", "تخزين", "الإجمالي"))
    for i, r in enumerate(rows, 1):
        print("%-3d %-16s %8.2f %8.2f %7.2f %8.2f %8.2f %9.2f" % (i, r["factory"][:16], r["process"], r["raws"],
              r["waste"], r["finance"], r["storage"], r["total"]))
    print("\nأسوأ بند في كل عرض:")
    for i, r in enumerate(rows, 1):
        print("  %d. %s — %s%s" % (i, r["factory"], r["worst"], (" | " + " · ".join(r["flags"])) if r["flags"] else ""))
    comp = [r for r in rows if r["comparable"]]
    best = comp[0] if comp else None
    if best:
        second = comp[1] if len(comp) > 1 else None
        gap = (" بفارق %.2f جنيه عن التالي" % (second["total"] - best["total"])) if second else ""
        print("\nالتوصية (بين العروض القابلة للمقارنة): %s%s" % (best["factory"], gap))
    nc = [r for r in rows if not r["comparable"]]
    if nc:
        print("  عروض مستبعدة من الترتيب (الخامات جوّه السعر — مش قابلة للمقارنة): " + " · ".join(r["factory"] for r in nc))
    print("\nافتراضات الحساب: فائدة شهرية %.1f%% على المقدم · تخزين %.2f جنيه/عبوة/شهر · خامات %.2f جنيه/عبوة · إنتاج شهري %.0f عبوة"
          % (ass["rate"], ass["storage"], ass["raw"], ass["monthly"]))

if __name__ == "__main__":
    main()

```
