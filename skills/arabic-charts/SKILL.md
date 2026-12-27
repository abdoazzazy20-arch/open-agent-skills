---
name: arabic-charts
description: رسوم بيانية بعربي سليم — matplotlib مع تشكيل عربي (arabic_reshaper + bidi) وخط بديل للاتيني، لحل الحروف المقلوبة والمربعات الفاضية في العناوين والمحاور.
---

# رسوم بيانية بعربي سليم

## المشكلة
matplotlib بيرسم العربي مقلوب ومنفصل، والخط العربي (Noto Naskh) مفيهوش حروف لاتينية — فتطلع مربعات فاضية في «SMP» والأرقام.

## الحل (مُختبر ٢٨ ديسمبر ٢٠٢٦)
```python
import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams['font.family'] = ['DejaVu Sans', 'Noto Naskh Arabic']
import matplotlib.pyplot as plt, arabic_reshaper
from bidi.algorithm import get_display
ar = lambda s: get_display(arabic_reshaper.reshape(s))
fig, ax = plt.subplots(figsize=(4, 2.2))
ax.bar([1,2,3], [2.56, 3.05, 3.98])
ax.set_xticks([1,2,3]); ax.set_xticklabels([ar(t) for t in ["٢٠٢١","٢٠٢٣","٢٠٢٦"]])
ax.set_title(ar("سعر طن SMP دولار"))
fig.savefig("chart.png", dpi=110, bbox_inches="tight")
```
النتيجة: مفيش تحذير حروف ناقصة، والعنوان والمحاور عربي متصل، و«SMP» طلع صح.

## الحدود
- محتاج خطين: عربي (Noto Naskh/Arabic) ولاتيني (DejaVu).
- الأرقام العربية-الهندية بتترسم من الخط العربي، واللاتينية من DejaVu.
- جداول RTL مش من matplotlib؛ استخدم WeasyPrint/HTML.

## المصادر
- https://github.com/AndrewRose/arabic-reshaper · https://github.com/MeirKohler/python-bidi
