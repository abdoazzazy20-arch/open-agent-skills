---
name: market-scan
description: مسح سوق فعلي — تدخل صفحة متجر مصري بمتصفح، تستخرج المنتجات (اسم · علامة · وزن · سعر · سعر قديم · مكونات · ادعاءات · تقييم)، تخزنها في SQLite، تقارن سعر/كيلو، ترصد تغيّر السعر، وتفحص الادعاءات المكتوبة على العلبة.
---

# مسح سوق فعلي

## الجزء الأول: الاستخراج من صفحة متجر (مُختبر على كارفور مصر)
الصفحة تطبيق JavaScript، فالسحب المباشر بيرجع ٥٣ بايت. المسار الشغال: **المتصفح السحابي + JS**.

```javascript
// على صفحة نتائج بحث كارفور: استخراج بطاقات المنتجات
const priceEls=[...document.querySelectorAll("span.text-lg.leading-5.font-bold")].slice(0,30);
const out=[];
for (const p of priceEls){
  let box=p.parentElement?.parentElement?.parentElement || p;
  const lines=box.innerText.split("\n").map(s=>s.trim()).filter(Boolean);
  out.push({price:p.textContent.trim(), lines:lines.slice(0,6)});
}
return {n:out.length, items:out};
```
ثم تحويل السطور لسجل منظم (اسم · وزن · سعر · سعر قديم) وإدخاله في `market_scan.py add`.

## الجزء الثاني: التخزين والمقارنة والرصد
```bash
python3 market_scan.py add snap.db --file snap.json
python3 market_scan.py compare snap.db --ours "منتجنا - 400 جم"
python3 market_scan.py history snap.db --product "Bashayer Full Cream Milk - 1 Liter"
python3 market_scan.py claims --text "..." --rules claims_rules.json
```
`compare` بيرتّب بسعر الكيلو (مش سعر العبوة) — ده اللي بيكشف إن عبوة ١٫٥ لتر أرخص من لتر.

## نتيجة التجربة الحقيقية (٢٨ ديسمبر ٢٠٢٦ · كارفور مصر)
| المنتج | الوزن | السعر | ج/كجم |
|---|---|---|---|
| Bashayer Full Cream Milk | ١٠٠٠ جم | 39.99 (كان 50.99 · 22% خصم) | 39.99 |
| Juhayna Full Cream Milk | ١٥٠٠ جم | 64.99 (كان 74.99 · 13% خصم) | 43.33 |
| Almarai Full Cream Milk | ١٠٠٠ جم | 53.50 | 53.50 |
| Lamar Full Cream Milk | ١٠٠٠ جم | 53.99 | 53.99 |

الصفحة رجعت **٧٨ نتيجة** لبحث «حليب»، والاستخراج طلّع الاسم والوزن والسعر وسعر الخصم.

## فحص الادعاءات
`claims_rules.json` بيصنّف الادعاءات (ممنوع · مسموح بشرط · مسموح) ويطلع كل ادعاء في النص مع سبب الحكم.
**مهم:** الملف الحالي **DEMO** — القواعد مبنية على مبادئ قرار ١/٢٠١٨ (منع الادعاءات الطبية والعلاجية في أغذية الأطفال)، ولازم تتنقل من النص الرسمي قبل أي استخدام قانوني.

مثال مُختبر: نص فيه «يعالج الأنيميا» → **[ممنوع]** · «غني بالحديد» و«يقوي المناعة» → **[مسموح بشرط]** · «حليب متابعة» → **[مسموح]**.

## اللي بيشتغل واللي بيقفل (اتقاس)
| المصدر | الحالة |
|---|---|
| كارفور مصر | ✅ يشتغل بالمتصفح (Cloudflare عدّى) |
| Jumia مصر | ❌ Cloudflare loop («Verifying you are human») |
| Amazon مصر | ❌ غير متاح في المنصة حاليًا |
| نون مصر | ❌ الاتصال بيرجع فاضي (000) |
| Spinneys / 19011 / سيف فارمسي | ❌ 404/521/فشل اتصال |
| فيسبوك صفحات المنافسين | يحتاج تسجيل دخول — مش متاح آليًا |

## الحدود
- متجر واحد اتأكد (كارفور)؛ الباقي محتاج متصفح بحساب أو مش متاح.
- المكونات والادعاءات على صفحة المنتج مش دايماً موجودة في نتائج البحث — محتاج تدخل صفحة كل منتج.
- مفيش استخراج تلقائي للتقييمات وعدد المراجعات في كارفور من صفحة النتائج.
- مفيش تجاوز حماية: لو الموقع بيمنع، الأداة بتقول.

## الكود الكامل (انسخه كملف `market_scan.py`)

```python
#!/usr/bin/env python3
"""مسح سوق: تخزين لقطات منتجات، مقارنة (سعر/كيلو/مكونات/ادعاءات)، ورصد تغيّر السعر، وفحص الادعاءات.
usage:
  python3 market_scan.py add snap.db --file snap.json
  python3 market_scan.py compare snap.db --ours "منتجنا"
  python3 market_scan.py history snap.db --product "Bashayer Full Cream Milk - 1 Liter"
  python3 market_scan.py claims --text "..." --rules claims_rules.json
"""
import sqlite3, json, argparse, re, datetime

SCHEMA="""CREATE TABLE IF NOT EXISTS product(
 id INTEGER PRIMARY KEY, store TEXT, name TEXT, brand TEXT, weight_g REAL, price REAL,
 price_old REAL, ingredients TEXT, claims TEXT, rating REAL, reviews INTEGER, url TEXT,
 seen_at TEXT DEFAULT (datetime('now')));"""

def con(p):
    c=sqlite3.connect(p); c.executescript(SCHEMA); return c

def per_kg(price,w):
    return round(price/(w/1000),2) if w and price else None

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    a1=sub.add_parser("add"); a1.add_argument("db"); a1.add_argument("--file",required=True)
    a2=sub.add_parser("compare"); a2.add_argument("db"); a2.add_argument("--ours")
    a3=sub.add_parser("history"); a3.add_argument("db"); a3.add_argument("--product",required=True)
    a4=sub.add_parser("claims"); a4.add_argument("--text",required=True); a4.add_argument("--rules",required=True)
    a=ap.parse_args()
    if a.cmd=="add":
        c=con(a.db); items=json.load(open(a.file,encoding='utf-8'))
        n=0
        for it in items:
            c.execute("INSERT INTO product(store,name,brand,weight_g,price,price_old,ingredients,claims,rating,reviews,url) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
              (it.get("store"),it.get("name"),it.get("brand"),it.get("weight_g"),it.get("price"),it.get("price_old"),
               it.get("ingredients"),"|".join(it.get("claims",[])) if isinstance(it.get("claims"),list) else it.get("claims"),
               it.get("rating"),it.get("reviews"),it.get("url"))); n+=1
        c.commit(); print(f"أضيف {n} منتج")
    elif a.cmd=="compare":
        c=con(a.db)
        rows=c.execute("""SELECT store,name,weight_g,price,price_old FROM product
                          ORDER BY (price*1000.0/weight_g) ASC""").fetchall()
        print(f"{'متجر':10} {'منتج':42} {'جم':>6} {'سعر':>7} {'ج/كجم':>8}")
        for s,nm,w,p,po in rows:
            print(f"{(s or '')[:10]:10} {(nm or '')[:42]:42} {(w or 0):6.0f} {(p or 0):7.2f} {per_kg(p,w) or 0:8.2f}")
    elif a.cmd=="history":
        c=con(a.db)
        rows=c.execute("SELECT seen_at,price FROM product WHERE name=? ORDER BY seen_at",(a.product,)).fetchall()
        if len(rows)<2: print(f"{a.product}: {len(rows)} لقطة — محتاج لقطتين على الأقل لرصد التغيّر"); return
        first,last=rows[0],rows[-1]
        print(f"{a.product}: من {first[1]} ({first[0]}) إلى {last[1]} ({last[0]}) = {round((last[1]-first[1])/first[1]*100,1)}%")
    elif a.cmd=="claims":
        R=json.load(open(a.rules,encoding='utf-8'))
        txt=a.text
        found=[]
        for rule in R["rules"]:
            for p in rule["patterns"]:
                if re.search(p,txt,re.I): found.append((rule["verdict"],rule["why"],p))
        print(f"المصدر: {R.get('source')}")
        if not found: print("مفيش ادعاء مطابق للقواعد")
        for v,w,p in found: print(f"  [{v}] «{p}» — {w}")

if __name__=="__main__": main()
```

## قواعد الادعاءات (ملف `claims_rules.json`)

```json
{"source":"DEMO — قواعد توضيحية مبنية على مبادئ قرار 1/2018 (منع الادعاءات الطبية والعلاجية في أغذية الأطفال). راجع النص الرسمي قبل الاستخدام.",
 "rules":[
  {"verdict":"ممنوع","why":"ادعاء علاجي/طبي في غذاء أطفال","patterns":["يعالج","يشفي","علاج","يقضي على","يمنع المرض"]},
  {"verdict":"ممنوع","why":"ادعاء بديل لبن الأم","patterns":["بديل لبن الأم","مثل لبن الأم","يعوض الرضاعة"]},
  {"verdict":"مسموح بشرط","why":"ادعاء غذائي يحتاج إثبات ومصدر","patterns":["غني بالحديد","يقوي المناعة","يساعد على النمو"]},
  {"verdict":"مسموح","why":"وصف تركيبي محايد","patterns":["حليب متابعة","من 6 إلى 12 شهر"]}
 ]}
```
