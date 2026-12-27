---
name: price-watch
description: مراقبة سعر منتج من صفحة ويب — سحب الصفحة، استخراج السعر من JSON-LD أو meta أو regex، تخزين تاريخ في SQLite، وتنبيه عند تغيّر ٥٪ أو أكتر.
---

# مراقبة سعر منتج

## الاستخدام (مُختبر ٢٨ ديسمبر ٢٠٢٦)
```bash
python3 price_watch.py --url "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html" \
  --label "test-book" --state prices.db
# النتيجة: price 51.77 · method regex · prev null · alert false
```
بيجرّب بالترتيب: JSON-LD، ثم meta (product:price:amount / itemprop=price)، ثم regex لعملات الجنيه والدولار واليورو. وبيحفظ كل قراءة بتاريخها، فالتشغيل التاني بيرجّع السعر السابق ونسبة التغيّر وتنبيه لو ≥ ٥٪.

## اللي اتقاس على متاجر مصرية (٢٨ ديسمبر ٢٠٢٦)
| المتجر | طلب مباشر | متصفح |
|---|---|---|
| Jumia Egypt | 403 | Cloudflare loop «Verifying you are human» — اتقفل |
| Carrefour Egypt | 200 لكن الصفحة ٥٣ بايت (تطبيق JS) | محتاج متصفح |
| Spinneys Egypt | 200 | محتاج متصفح للسعر |
| Amazon.eg | 200 | محتاج متصفح |
| books.toscrape (اختبار) | 200 | السعر اتستخرج 51.77 |

**الخلاصة:** السحب المباشر بيشتغل على صفحات HTML عادية؛ المتاجر المصرية إما بتحجب أو تطبيقات JS. للمتاجر دي استخدم changedetection.io (بيستخدم متصفح) أو سحب يدوي أسبوعي في نفس القاعدة.

## الحدود
- مش بيتجاوز Cloudflare ولا بيكسر حماية؛ لو الموقع بيمنع، بيقول.
- لو السعر نطاق، بياخد أول رقم.
- مفيش سعر حسب الفرع أو المدينة. التشغيل المتكرر بسرعة ممكن يتقفل، مرة يوميًا كفاية.

## المصادر
- changedetection.io: https://github.com/dgtlmoon/changedetection.io

## الكود الكامل (انسخه كملف `price_watch.py`)

```python
#!/usr/bin/env python3
"""مراقبة سعر منتج: سحب الصفحة، استخراج السعر (JSON-LD أو regex)، تخزين تاريخ، وتنبيه عند التغيّر.
usage: python3 price_watch.py --url "https://..." --label "SMP 400g" --state prices.db [--selector-json "price"]
"""
import argparse, json, re, sqlite3, datetime, urllib.request, gzip, io

UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
    "Accept-Language":"ar,en;q=0.9"}

def fetch(url):
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        raw=r.read()
        if r.headers.get("Content-Encoding")=="gzip": raw=gzip.decompress(raw)
        return raw.decode("utf-8","ignore")

def extract(html):
    # 1) JSON-LD
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            d=json.loads(m.group(1).strip())
        except Exception: continue
        stack=[d]
        while stack:
            x=stack.pop()
            if isinstance(x,dict):
                if "price" in x and ("priceCurrency" in x or "offers" in x):
                    try: return float(str(x["price"]).replace(",","")), "json-ld"
                    except Exception: pass
                stack.extend(x.values())
            elif isinstance(x,list): stack.extend(x)
    # 2) meta tags
    for pat in [r'property="product:price:amount"\s+content="([0-9.,]+)"',
                r'itemprop="price"\s+content="([0-9.,]+)"',
                r'content="([0-9.,]+)"\s+property="product:price:amount"']:
        m=re.search(pat,html)
        if m: return float(m.group(1).replace(",","")), "meta"
    # 3) currency regex
    m=re.search(r'(?:£|\$|€|EGP|ج\.م|جنيه)\s*([0-9][0-9,\.]*)', html) or re.search(r'([0-9][0-9,\.]*)\s*(?:£|\$|€|EGP|ج\.م|جنيه)', html)
    if m: return float(m.group(1).replace(",","")), "regex"
    return None, None

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--url",required=True); ap.add_argument("--label",required=True)
    ap.add_argument("--state",default="prices.db"); ap.add_argument("--currency",default="EGP")
    a=ap.parse_args()
    c=sqlite3.connect(a.state)
    c.execute("""CREATE TABLE IF NOT EXISTS price(
        id INTEGER PRIMARY KEY, label TEXT, url TEXT, price REAL, currency TEXT, method TEXT,
        seen_at TEXT DEFAULT (datetime('now')))""")
    try:
        html=fetch(a.url); price,method=extract(html)
    except Exception as e:
        print(json.dumps({"label":a.label,"error":str(e)[:100]},ensure_ascii=False)); return
    prev=c.execute("SELECT price FROM price WHERE label=? ORDER BY id DESC LIMIT 1",(a.label,)).fetchone()
    if price is not None:
        c.execute("INSERT INTO price(label,url,price,currency,method) VALUES(?,?,?,?,?)",(a.label,a.url,price,a.currency,method)); c.commit()
    change=None
    if prev and price is not None and prev[0]:
        change=round((price-prev[0])/prev[0]*100,1)
    print(json.dumps({"label":a.label,"price":price,"method":method,"prev":prev[0] if prev else None,
                      "change_pct":change,"alert":bool(change is not None and abs(change)>=5)},ensure_ascii=False,indent=1))

if __name__=="__main__": main()
```
