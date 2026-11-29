# سرور موڈ اور کلائنٹ موڈ

ایک Nexy پروجیکٹ یا تو **سرور سے رینڈرڈ** یا **کلائنٹ کے ذریعے روٹڈ** ہوتا ہے، جیسے Next.js پروجیکٹ یا تو سرور پر پیش کیے گئے صفحات ہیں یا کلائنٹ ایپ۔ `useCSR` میں `nexyconfig.py` چنتا ہے۔ سرور موڈ کلائنٹ نیویگیشن میں انفرادی راستوں کا انتخاب بھی کر سکتا ہے۔

## سرور موڈ (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- صفحات `.nexy`، `.md` یا `.mdx` فائلیں `src/routes/` کے تحت ہیں۔
- جڑ `layout.nexy` کا مالک ہے `<!DOCTYPE html>`، `<html>`، `<head>` اور `<body>`۔
- کلائنٹ کے اجزاء (React، Vue، Svelte، Solid یا Preact) کو **جزیروں** کے طور پر اجازت ہے: آپ ایک `.nexy` صفحہ سے درآمد کرتے ہیں اور یہ براؤزر میں ہائیڈریٹ ہوتا ہے۔ دیکھیں [جزیرے](../../rendering/islands.md)۔
- کلائنٹ کا جزو کبھی بھی راستہ نہیں ہوتا جب تک کہ اس میں `@nexy csr` مارکر نہ ہو۔ غیر نشان زدہ اجزاء کو `src/components/` میں رکھیں۔
- ایک وقت میں ایک کلائنٹ فریم ورک۔

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## کلائنٹ موڈ (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- صفحات آپ کے کلائنٹ فریم ورک کی فائلیں ہیں: `.tsx` React، `.vue`، `.svelte` کے لیے۔
- `.md` اور `.mdx` فائلیں درست روٹس رہتی ہیں: Nexy انہیں کلائنٹ لے آؤٹ کے اندر سرور پر رینڈر کرتا ہے، اور کلائنٹ راؤٹر وہاں سے نیویگیشن سنبھال لیتا ہے۔
- کسی بھی فریم ورک کا روٹ لے آؤٹ (`layout.tsx`، `layout.vue`، `layout.svelte`) `<!DOCTYPE html>`، `<html>`، `<head>` اور `<body>` کا مالک ہوتا ہے، جیسا کہ Next.js ایپ راؤٹر کی روٹ لے آؤٹ۔ Nexy اسے پہلے جواب کے لیے نوڈ میں پیش کرتا ہے اور فریم ورک پوری دستاویز کو ہائیڈریٹ کرتا ہے۔ دیکھیں [layout.tsx](../../views/react/differences.md)۔
- `.py` فائلیں API ہینڈلر ہیں جو کلائنٹ کے راستوں کے ساتھ FastAPI کے ذریعہ پیش کی جاتی ہیں۔
- کوئی `.nexy` فائل بالکل نہیں ہے، اور کوئی `layout.nexy` نہیں ہے۔
- صفحات کے درمیان نیویگیشن براؤزر میں ہوتا ہے۔

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## سرور پروجیکٹ میں ایک CSR روٹ

جی ہاں، سرور موڈ پروجیکٹ ایک روٹ گروپ کو کلائنٹ راؤٹر کے حوالے کر سکتا ہے جبکہ ہر دوسرا صفحہ سرور کے ذریعے فراہم کیا جاتا ہے۔ `useCSR = False` رکھیں اور راستے کو نشان زد کریں۔

صفحہ `.nexy` میں، `csr = True` کو فرنٹ میٹر میں ڈالیں:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

فریم ورک کے راستے میں، پہلی لائن کے طور پر `// @nexy csr` شامل کریں:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

روٹ `layout.nexy` اب بھی سرور کے صفحات کے لیے دستاویز کا مالک ہے۔ ایک نشان زدہ فریم ورک روٹ اپنی ڈائرکٹری میں اپنے دستاویز کے مالک کے طور پر فریم ورک لے آؤٹ کا استعمال کر سکتا ہے:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy روٹ موڈ کو `meta.json` اور روٹ ٹیبل میں شائع کرتا ہے۔ براؤزر کلائنٹ روٹر کو صرف نشان زدہ راستوں پر بوٹ کرتا ہے۔ Nexy ہر CSR روٹ گروپ میں ایک کلائنٹ کا اندراج لکھتا ہے، لہذا ایک سرور صفحہ اپنا HTML اور ایک CSR صفحہ ہائیڈریٹ رکھتا ہے۔ لنکس، ایکشنز اور `useBasePath` دونوں طرف یکساں عوامی URLs رکھتے ہیں۔

ناممکن فائل چیک اب بھی لاگو ہوتے ہیں: `src/routes/` کے تحت ایک غیر نشان زدہ کلائنٹ فائل کو مسترد کر دیا جاتا ہے، ایک مکمل کلائنٹ پروجیکٹ ہر `.nexy` روٹ کو مسترد کر دیتا ہے، اور ایک `.nexy` صفحہ نشان زد CSR روٹ کے ساتھ ڈائریکٹری کا اشتراک نہیں کر سکتا۔ غیر نشان زد اجزاء کو `src/components/` میں منتقل کریں۔

## جو رد کیا جاتا ہے۔

Nexy پروجیکٹ کو `nx dev`، `nx start` اور `nx build` سے پہلے چیک کرتا ہے اور فائلوں کی فہرست کے ساتھ رک جاتا ہے:

| موڈ | مسترد | پیغام |
|---|---|---|
| سرور | غیر نشان زد `.tsx`، `.jsx`، `.vue` یا `.svelte` کے تحت `src/routes/` | راستے کو `@nexy csr` سے نشان زد کریں، جز کو `src/components/` پر منتقل کریں، یا `useCSR = True` سیٹ کریں |
| سرور | اسی ڈائرکٹری میں ایک `.nexy` صفحہ نشان زد CSR روٹ کے طور پر | `.nexy` صفحہ کو منتقل کریں یا روٹ کو بطور `.nexy` صفحہ لکھیں۔ |
| کلائنٹ | `src/routes/` کے تحت کوئی بھی `.nexy` فائل | انہیں فریم ورک کے اجزاء کے طور پر لکھیں، یا سیٹ کریں `useCSR = False` |
| دونوں | `useFF` میں ایک سے زیادہ فرنٹ اینڈ فریم ورک | `useFF must configure exactly one frontend framework` |
| کلائنٹ | `useRouter` (ماڈیولر راؤٹر) | `useCSR requires file-based routing` |
| کلائنٹ | نہیں `useFF` | `useCSR requires a client framework` |

`_` یا `.` سے شروع ہونے والی فائلوں اور فولڈرز کو اس چیک سے نظر انداز کیا جاتا ہے۔

## کون سا

- **مواد، مارکیٹنگ، دستاویزات، SEO-پہلی سائٹس**: جزائر کے ساتھ سرور موڈ۔
- **ڈیش بورڈز اور ایپس کے ساتھ بھرپور کلائنٹ نیویگیشن**: کلائنٹ موڈ۔
- **ایک ایپ نما سیکشن کے ساتھ مواد کی سائٹ**: ایک نشان زدہ CSR روٹ گروپ کے ساتھ سرور موڈ۔
- **ایک Python API جس کے اوپر کلائنٹ ایپ ہے**: کلائنٹ موڈ، صفحات کے آگے `.py` ہینڈلرز کے ساتھ۔

## اگلے اقدامات

- [لے آؤٹ](layouts/README.md)
- [انجام دینا](../../rendering/README.md)
- [ترتیب ](../../reference/config.md)
