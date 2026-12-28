---
name: lab-tracker
description: أداة إدارة معامل: قايمة معامل (اعتماد، مدينة، سعر كل تحليل، مدة التسليم)، وتتبع عينة من السحب للتقرير مع تنبيه المتأخر.
---

# lab-tracker

## بتعمل إيه
تسجّل المعامل (مع اعتماد أو لا، وسعر ومدة كل تحليل)، وتسجّل سحب عينة بتاريخ استحقاق، وتطلّع حالة كل عينة: مرسلة / **متأخر** / مستلمة، مع النتيجة وقرار الاجتياز.

## نتيجة حقيقية (٢٨ ديسمبر ٢٠٢٦)
معمل أ (معتمد · رطوبة ١٥٠٠ ج · ٧ أيام) ومعمل ب (بروتين ٩٠٠ ج · ١٠ أيام):
S-001 استحقاق 2026-12-27 → **متأخر** · S-002 استحقاق 2027-01-05 → مرسلة. بعد التسجيل: S-001 مستلمة ومقبولة.

## الحدود
- مش بتحقق من الاعتماد نفسه — لازم تتأكد من شهادة ISO 17025 قبل ما تحط العلامة.
- مفيش مرفقات (ملف النتيجة بيتخزن كمسار/نص).
- مفيش إشعار تلقائي؛ الحالة بتتقرأ بـ`status`.

## الاستخدام
```bash
python3 lab_tracker.py status labs.db
```

## الكود الكامل (انسخه كملف `lab_tracker.py`)

```python
#!/usr/bin/env python3
"""إدارة معامل: قايمة معامل (اعتماد · أسعار)، وتتبع عينات من السحب للتقرير.
usage:
  python3 lab_tracker.py add-lab labs.db --name "..." --accredited --price 1500 --test "رطوبة"
  python3 lab_tracker.py send labs.db --sample S-001 --lab 1 --test "رطوبة" --sent 2026-12-28 --days 7
  python3 lab_tracker.py status labs.db
  python3 lab_tracker.py receive labs.db --sample S-001 --result "2.4%" --pass
"""
import sqlite3, argparse, datetime
S="""CREATE TABLE IF NOT EXISTS lab(id INTEGER PRIMARY KEY,name TEXT,accredited INTEGER DEFAULT 0,city TEXT,phone TEXT);
CREATE TABLE IF NOT EXISTS test_price(lab_id INTEGER,test TEXT,price REAL,days INTEGER DEFAULT 7);
CREATE TABLE IF NOT EXISTS sample(id INTEGER PRIMARY KEY,sample_code TEXT,lab_id INTEGER,test TEXT,sent_on TEXT,due_on TEXT,
 result TEXT,passed INTEGER,status TEXT DEFAULT 'مرسلة');"""
def con(p):
    c=sqlite3.connect(p); c.executescript(S); return c
ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
a1=sub.add_parser("add-lab"); a1.add_argument("db"); a1.add_argument("--name",required=True); a1.add_argument("--accredited",action="store_true")
a1.add_argument("--city"); a1.add_argument("--price",type=float); a1.add_argument("--test"); a1.add_argument("--days",type=int,default=7)
a2=sub.add_parser("send"); a2.add_argument("db"); a2.add_argument("--sample",required=True); a2.add_argument("--lab",type=int,required=True)
a2.add_argument("--test",required=True); a2.add_argument("--sent",default=str(datetime.date.today())); a2.add_argument("--days",type=int,default=7)
a3=sub.add_parser("status"); a3.add_argument("db")
a4=sub.add_parser("receive"); a4.add_argument("db"); a4.add_argument("--sample",required=True); a4.add_argument("--result",required=True); a4.add_argument("--pass",dest="ok",action="store_true")
a=ap.parse_args(); c=con(a.db)
if a.cmd=="add-lab":
    c.execute("INSERT INTO lab(name,accredited,city) VALUES(?,?,?)",(a.name,1 if a.accredited else 0,a.city))
    lid=c.execute("select last_insert_rowid()").fetchone()[0]
    if a.test: c.execute("INSERT INTO test_price(lab_id,test,price,days) VALUES(?,?,?,?)",(lid,a.test,a.price,a.days))
    c.commit(); print("lab",lid)
elif a.cmd=="send":
    due=(datetime.date.fromisoformat(a.sent)+datetime.timedelta(days=a.days)).isoformat()
    c.execute("INSERT INTO sample(sample_code,lab_id,test,sent_on,due_on) VALUES(?,?,?,?,?)",(a.sample,a.lab,a.test,a.sent,due)); c.commit(); print(f"{a.sample} مستحق {due}")
elif a.cmd=="status":
    today=datetime.date.today().isoformat()
    for r in c.execute("""SELECT s.sample_code,l.name,s.test,s.due_on,s.status,
        CASE WHEN s.status='مرسلة' AND s.due_on<? THEN 'متأخر' ELSE s.status END
        FROM sample s LEFT JOIN lab l ON l.id=s.lab_id ORDER BY s.due_on""",(today,)):
        print(" | ".join(str(x) for x in r))
elif a.cmd=="receive":
    c.execute("UPDATE sample SET result=?,passed=?,status='مستلمة' WHERE sample_code=?",(a.result,1 if a.ok else 0,a.sample)); c.commit()
    print("received",a.sample,"passed" if a.ok else "failed")
```
