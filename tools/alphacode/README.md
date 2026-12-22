# AlphaCode — أداة الفريق

AlphaCode وكيل برمجة بيشتغل في التيرمنال (Rust، رخصة MIT). بيقرا المستودع، بيعدّل ملفات، بيشغّل أوامر واختبارات، و بيرجع نتيجة. فيه مزوّد مجاني مدمج بيشتغل من غير أي API key.

التركيب هنا **مثبّت على إصدار واحد (v1.1.50)** ومتحقَّق بالـSHA-256، مش `curl | bash` من `main`.

## اللي في الفولدر

| الملف | إيه ده |
|---|---|
| `install.sh` | تركيب v1.1.50 بالظبط، مع تحقق SHA-256 من ملف الـrelease. مفيش أي كود من النت بيتنفّذ. |
| `config.toml` | كونفيج مقترح للفريق (تليمتري محتواه مقفول، child agents محدودين). |
| `check-no-secrets.sh` | فحص سريع للمستودع قبل أي تشغيل: ملفات زي `.env` أو توكنات بشكل مفتاح. |
| `../../.github/workflows/alphacode-smoke.yml` | بيشغّل الأداة فعليًا في Actions: تركيب، `--version`، `doctor`، ومهمة حقيقية. |

## التركيب

```bash
git clone https://github.com/abdoazzazy20-arch/open-agent-skills.git
cd open-agent-skills
bash tools/alphacode/install.sh
export PATH="$HOME/.local/bin:$PATH"
alphacode --version      # alphacode v1.1.50
```

خيارات: `ALPHACODE_PREFIX=/opt/tools bash tools/alphacode/install.sh` للتركيب في مكان تاني، و`--link` يعمل symlink في `/usr/local/bin`، و`--verify-only` ينزّل ويتحقق من غير تركيب.

## التشغيل على مهمة

```bash
cd /مجلد/المشروع
alphacode run "ضيف حماية من القسمة على صفر في calc.py واختبرها" --no-update
alphacode usage        # استهلاك التوكنز
alphacode doctor       # فحص البيئة
```

- `--no-update` يمنع الأداة من تحديث نفسها في نص الشغل، عشان الإصدار يفضل مثبّت.
- `--provider` بيبدّل المزوّد لو حد عنده مفتاح أو موديل محلي.
- الكونفيج بيتقرا من `~/.alphacode/config.toml` (أو `ALPHACODE_HOME`). انسخ `config.toml` من هنا لو عايز نفس إعدادات الفريق.

## تحذير أمني — اقرأه قبل أول تشغيل

1. **الأداة بتبعت محتوى الملفات وسياق المهمة للمزوّد.** المزوّد المجاني المدمج **مش مسمّى** وخصوصيته مش موثّقة. متشغّلهاش في مجلد فيه مفاتيح: `.env`، توكنات n8n، Azure، أي `credentials`.
2. **مفيش أي مفتاح في المستودع ده، وممنوع يتضاف.** شغّل `bash tools/alphacode/check-no-secrets.sh` قبل أي تشغيل على كود جديد.
3. **الريبو الأصلي عمره ٣ شهور ونص** (اتعمل ١ سبتمبر ٢٠٢٦) وأكبر مساهم فيه مش صاحبه. عشان كده التركيب مثبّت على إصدار وبتحقق، ومفيش تحديث تلقائي.
4. على GitHub Actions الأداة بتشتغل على كود المستودع ده بس، في رَنر مؤقت بيتشال بعد الجوب.

## تحديث الإصدار (لما يبقى فيه سبب)

1. هات `SHA256SUMS` من صفحة الـrelease الجديدة.
2. عدّل `VERSION` و الـ4 هاشات في `install.sh` (linux-x86_64، linux-arm64، macos-x86_64، macos-arm64).
3. شغّل `bash tools/alphacode/install.sh --verify-only` الأول، وبعدها الـworkflow على البرانش.

متحوّلش لـ`latest` — الـpin هو الحماية الوحيدة هنا.

## إيه اللي الـworkflow بيثبته فعليًا

`alphacode-smoke` (`.github/workflows/alphacode-smoke.yml`) بيتشغّل على أي push على برانش `tools/alphacode`، وبيدّي:

- `alphacode-guard: clean` — مفيش أسرار في الشجرة.
- `alphacode v1.1.50` — الإصدار المثبّت.
- `doctor` — فحص البيئة.
- مهمة حقيقية في مجلد فاضي: ينشئ `hello.py` يطبع `6*7`، يشغّله، ويتأكد إن الناتج `42`. لو أي خطوة فشلت، الجوب يفشل.
- `alphacode usage` — استهلاك التوكنز.

## المصدر

- الموقع: https://alphacli.github.io/
- المستودع: https://github.com/dragonked2/alphacode
- الرخصة: MIT
