# وضع الخادم ووضع العميل

مشروع Nexy هو إما **يتم تقديمه بواسطة الخادم** أو **يتم توجيهه بواسطة العميل**، مثل مشروع Next.js يكون إما صفحات يتم عرضها على الخادم أو تطبيق عميل. `useCSR` في `nexyconfig.py` يختار. يمكن لوضع الخادم أيضًا اختيار المسارات الفردية في تنقل العميل.

## وضع الخادم (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- الصفحات هي `.nexy`، `.md` أو `.mdx` ملفات ضمن `src/routes/`.
- الجذر `layout.nexy` يملك `<!DOCTYPE html>`، `<html>`، `<head>`، و `<body>`.
- يُسمح بمكونات العميل (React أو Vue أو Svelte أو Solid أو Preact) كـ **جزر**: يمكنك استيراد واحدة من صفحة `.nexy` ويتم ترطيبها في المتصفح. انظر [الجزر](../../rendering/islands.md).
- لا يعد مكون العميل مسارًا أبدًا ما لم يحمل العلامة `@nexy csr`. احتفظ بالمكونات غير المميزة في `src/components/`.
- إطار عميل واحد في كل مرة.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## وضع العميل (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- الصفحات هي ملفات إطار عمل العميل الخاص بك: `.tsx` لـ React، `.vue`، `.svelte`.
- تظل ملفات `.md` و `.mdx` مسارات صالحة: يعرضها Nexy على الخادم داخل تخطيط العميل، ويتولى جهاز توجيه العميل التنقل من هناك.
- يمتلك التخطيط الجذر لأي إطار عمل (`layout.tsx`، `layout.vue`، `layout.svelte`) `<!DOCTYPE html>`، `<html>`، `<head>` و `<body>`، مثل التخطيط الجذري لجهاز توجيه التطبيقات Next.js. يعرضه Nexy في Node للاستجابة الأولى ويقوم الإطار بترطيب المستند بأكمله. انظر [layout.tsx](../../views/react/differences.md).
- `.py` الملفات هي معالجات واجهة برمجة التطبيقات (API) التي يتم تقديمها بواسطة FastAPI، بجوار مسارات العميل.
- لا يوجد ملف `.nexy` على الإطلاق، ولا يوجد `layout.nexy`.
- يتم التنقل بين الصفحات في المتصفح.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## مسار CSR واحد في مشروع الخادم

نعم، يمكن لمشروع وضع الخادم تسليم مجموعة توجيه واحدة إلى جهاز توجيه العميل بينما تظل كل صفحة أخرى مقدمة من الخادم. احتفظ بـ `useCSR = False` وحدد الطريق.

وفي صفحة `.nexy`، ضع `csr = True` في المقدمة:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

في مسار إطار العمل، أضف `// @nexy csr` كسطر أول:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

لا يزال الجذر `layout.nexy` يمتلك مستند صفحات الخادم. يمكن لمسار إطار العمل المحدد استخدام تخطيط إطار العمل في الدليل الخاص به باعتباره مالك المستند الخاص به:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

ينشر Nexy وضع المسار في `meta.json` وجدول التوجيه. يقوم المتصفح بتشغيل جهاز توجيه العميل فقط على المسارات المحددة. تقوم Nexy بكتابة إدخال عميل واحد لكل مجموعة توجيه CSR، بحيث تحتفظ صفحة الخادم بـ HTML الخاص بها ويتم ترطيب صفحة CSR في مكانها. تحتفظ الروابط والإجراءات و `useBasePath` بنفس عناوين URL العامة على كلا الجانبين.

لا تزال عمليات فحص الملفات المستحيلة سارية: يتم رفض ملف عميل غير مميز ضمن `src/routes/`، ويرفض مشروع العميل الكامل كل مسار `.nexy`، ولا يمكن لصفحة `.nexy` مشاركة دليل بمسار CSR محدد. انقل المكونات غير المميزة إلى `src/components/`.

## ما مرفوض

يقوم Nexy بفحص المشروع قبل `nx dev` و `nx start` و `nx build` ويتوقف عند قائمة الملفات:

| الوضع | مرفوض | رسالة |
|---|---|---|
| الخادم | غير مميزة `.tsx` أو `.jsx` أو `.vue` أو `.svelte` ضمن `src/routes/` | حدد المسار بـ `@nexy csr`، أو انقل المكون إلى `src/components/`، أو اضبط `useCSR = True` |
| الخادم | صفحة `.nexy` في نفس الدليل كمسار محدد للمسؤولية الاجتماعية للشركات | انقل صفحة `.nexy` أو اكتب المسار كصفحة `.nexy` |
| العميل | أي `.nexy` ملف ضمن `src/routes/` | كتابتها كمكونات إطار عمل، أو تعيينها `useCSR = False` |
| على حد سواء | أكثر من إطار أمامي في `useFF` | `useFF must configure exactly one frontend framework` |
| العميل | `useRouter` (جهاز توجيه معياري) | `useCSR requires file-based routing` |
| العميل | لا `useFF` | `useCSR requires a client framework` |

يتم تجاهل الملفات والمجلدات التي تبدأ بـ `_` أو `.` من خلال هذا الفحص.

## أي واحد

- **المحتوى، التسويق، المستندات، مواقع SEO الأولى**: وضع الخادم مع الجزر.
- **لوحات المعلومات والتطبيقات ذات التنقل الغني بالعميل**: وضع العميل.
- **موقع محتوى يحتوي على قسم واحد يشبه التطبيق**: وضع الخادم مع مجموعة مسارات CSR واحدة محددة.
- **واجهة برمجة التطبيقات Python مع تطبيق العميل في الأعلى**: وضع العميل، مع معالجات `.py` بجوار الصفحات.

## الخطوات التالية

- [التخطيطات](layouts/README.md)
- [التقديم](../../rendering/README.md)
- [التكوين](../../reference/config.md)
