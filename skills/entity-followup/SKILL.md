---
name: entity-followup
description: طبقة متابعة وتذكير فوق قاعدة الجهات — تسجّل كل تواصل (مكالمة/إيميل/زيارة)، آخر تواصل، الخطوة الجاية، وتطلّع المستحق والمتأخر. SQLite وبايثون فقط، بلا سيرفر. استخدمها لمتابعة الموردين والرعاة بدل ما الرد يضيع.
---

# متابعة الجهات — CRM خفيف فوق `entity-registry`

## المشكلة
`entity-registry` بيخزن الجهات، لكن مفيش ذاكرة للتواصل: مين اتكلمنا معاه، امتى، وإيه الخطوة الجاية.

## الحل
جدول `interaction` في نفس قاعدة SQLite: `entity_id · kind · note · next_action · due_on · done`.

## الاستخدام (مُختبر ٢٨ ديسمبر ٢٠٢٦)
```bash
python3 entity_followup.py init crm.db
python3 entity_followup.py log crm.db --entity 1 --kind call \
  --note "سألنا أليكس فور تريد عن سعر SMP" --next "إرسال عرض سعر" --due 2026-12-29
python3 entity_followup.py due crm.db --within 7
python3 entity_followup.py history crm.db --entity 1
```
نتيجة حقيقية: بعد تفاعلين، `due --within 7` رجّع عنصر واحد (entity 1، «إرسال عرض سعر»، 2026-12-29، overdue=false).

## ليه ده مش Twenty أو EspoCRM
- Twenty (٦٢٬٨٢٦ ⭐) وKrayin (٢٤٬٤٣٦) وEspoCRM (٣٬٧٥٧) أنظمة كاملة، لكن كلها محتاجة Docker + Postgres أو PHP + MySQL. مفيش docker ولا php في بيئتنا (اتأكدنا).
- الحل ده ملف واحد + جدولين: بيشتغل في أي مكان، وبيتكامل مع قاعدة الجهات.

## الحدود
- مفيش واجهة ويب ولا إشعارات تلقائية؛ التنبيه بقراءة `due` (تقدر توصله بـwake schedule).
- مستخدم واحد يكتب؛ مش متعدد المستخدمين. مفيش صفقات ولا مرفقات.

## الكود الكامل (انسخه كملف `entity_followup.py`)

```python
#!/usr/bin/env python3
"""طبقة متابعة فوق قاعدة الجهات: تفاعلات، آخر تواصل، الخطوة الجاية، تذكيرات مستحقة.
usage:
  python3 entity_followup.py init crm.db
  python3 entity_followup.py log crm.db --entity 1 --kind call --note "سألنا عن سعر SMP" --next "إرسال عرض" --due 2026-12-30
  python3 entity_followup.py due crm.db
  python3 entity_followup.py history crm.db --entity 1
"""
import sqlite3, argparse, datetime, json

SCHEMA = """
CREATE TABLE IF NOT EXISTS interaction(
 id INTEGER PRIMARY KEY,
 entity_id INTEGER NOT NULL,
 kind TEXT NOT NULL,            -- call | email | visit | whatsapp | meeting
 note TEXT,
 next_action TEXT,
 due_on TEXT,
 done INTEGER DEFAULT 0,
 created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_due ON interaction(due_on, done);
"""

def con(p):
    c=sqlite3.connect(p); c.executescript(SCHEMA); c.row_factory=sqlite3.Row; return c

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("init"); s.add_argument("db")
    s=sub.add_parser("log"); s.add_argument("db")
    s.add_argument("--entity",type=int,required=True); s.add_argument("--kind",default="call")
    s.add_argument("--note"); s.add_argument("--next"); s.add_argument("--due")
    s=sub.add_parser("due"); s.add_argument("db"); s.add_argument("--within",type=int,default=7)
    s=sub.add_parser("history"); s.add_argument("db"); s.add_argument("--entity",type=int,required=True)
    s=sub.add_parser("close"); s.add_argument("db"); s.add_argument("--id",type=int,required=True)
    a=ap.parse_args(); c=con(a.db)
    if a.cmd=="init": print("ready:",a.db)
    elif a.cmd=="log":
        c.execute("INSERT INTO interaction(entity_id,kind,note,next_action,due_on) VALUES(?,?,?,?,?)",
                  (a.entity,a.kind,a.note,a.next,a.due)); c.commit()
        print("logged", c.execute("select last_insert_rowid()").fetchone()[0])
    elif a.cmd=="due":
        today=datetime.date.today(); end=today+datetime.timedelta(days=a.within)
        rows=c.execute("""SELECT i.id,i.entity_id,i.next_action,i.due_on,i.kind FROM interaction i
                          WHERE i.done=0 AND i.due_on IS NOT NULL AND i.due_on<=?
                          ORDER BY i.due_on""",(end.isoformat(),)).fetchall()
        out=[]
        for r in rows:
            d=dict(r); d["overdue"]=d["due_on"]<today.isoformat(); out.append(d)
        print(json.dumps({"today":today.isoformat(),"count":len(out),"items":out},ensure_ascii=False,indent=1))
    elif a.cmd=="history":
        rows=c.execute("SELECT * FROM interaction WHERE entity_id=? ORDER BY created_at DESC",(a.entity,)).fetchall()
        for r in rows: print(dict(r))
        last=c.execute("SELECT max(created_at) FROM interaction WHERE entity_id=?",(a.entity,)).fetchone()[0]
        print("آخر تواصل:", last or "مفيش")
    elif a.cmd=="close":
        c.execute("UPDATE interaction SET done=1 WHERE id=?",(a.id,)); c.commit(); print("closed",a.id)

if __name__=="__main__": main()
```
