---
name: esign-free
description: توقيع مستندات PDF إلكترونيًا مجانًا — pyHanko محليًا (توقيع رقمي + تحقق) أو DocuSeal مفتوح المصدر باستضافة ذاتية (نموذج توقيع بمسارات تدقيق). استخدمها لعقود التصنيع والتوريد وخطابات النوايا.
---

# توقيع إلكتروني مجاني

## المشكلة اللي بتحلها
عقد التصنيع أو التوريد لازم يتوقّع، والخدمات المعروفة (DocuSign وأمثالها) بفلوس أو trial بيخلص.

## الأدوات
1. **pyHanko** (Python، مجاني) — توقيع PDF رقمي، ختم زمني، تحقق من التوقيع.
   - مُختبر: تم توقيع PDF تجريبي، والنتيجة توقيع مضمّن واحد بنوع `adbe.pkcs7.detached` على الحقل `Signature1`، والتحقق بيرجّع التوقيع.
2. **DocuSeal** (AGPL-3.0، مفتوح المصدر) — منصة توقيع كاملة: نموذج حقول، عدة موقّعين، إيميلات، API وWebhooks.
   - استضافة ذاتية **مجانية بلا حد** لعدد الطلبات، بإيميلك (SMTP) — وده اللي بيفرق.
   - السحابة: خطة Basic بـ٠ دولار لكن **١٠ رسائل طلب توقيع شهريًا** فقط.
   - مصدر: https://github.com/docusealco/docuseal · https://www.docuseal.com/pricing

## الاستخدام (مُختبر)
```bash
pip install pyhanko
openssl req -x509 -newkey rsa:2048 -keyout k.pem -out c.pem -days 365 -nodes -subj "/CN=اسم الموقّع"
python3 - <<'EOF'
from pyhanko.sign import signers
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
signer = signers.SimpleSigner.load('k.pem','c.pem')
with open('contract.pdf','rb') as f:
    w = IncrementalPdfFileWriter(f)
    out = signers.sign_pdf(w, signers.PdfSignatureMetadata(field_name='Signature1'), signer=signer)
    open('contract-signed.pdf','wb').write(out.getbuffer())
EOF
```
DocuSeal محليًا: `docker run --name docuseal -p 3000:3000 -v.:/data docuseal/docuseal`

## الحد القانوني — لازم يتقال
قانون التوقيع الإلكتروني المصري رقم ١٥ لسنة ٢٠٠٤ وبيئة الثقة المصرية (EG Trusted List) بيعرّفوا «التوقيع الإلكتروني المعتمد» بارتباط بشهادة من مزوّد مرخّص تحت إشراف ITIDA. يعني:
- توقيع pyHanko/DocuSeal = توقيع تقني + سجل تدقيق ومنع تعديل. **مش** توقيع معتمد قانونًا في مصر.
- لو العقد محتاج توقيع معتمد، لازم مزوّد من EG Trusted List: https://rootca.itida.gov.eg/EGSchemeRules/
- نص القانون: https://itida.gov.eg/English/Documents/law-no-15-of-2004-itida-e-signature.pdf

## الحدود
- pyHanko: مفيش واجهة للموقّع البشري؛ التوقيع بيفضل بتاع الطرف اللي معاه المفتاح — أي توقيع باسم طرف تاني مش صحيح.
- شهادة ذاتية التوقيع مابتثبتش هوية الموقّع لطرف تالت؛ إثبات الهوية محتاج جهة إصدار.
- DocuSeal استضافة ذاتية: انت مسؤول عن الإيميل والتخزين والنسخ الاحتياطي.
