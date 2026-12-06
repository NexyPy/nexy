# میں Nexy سائٹ میں sitemap.xml اور robots.txt کیسے شامل کروں؟

`useSiteUrl` کو `nexyconfig.py` میں سیٹ کریں: Nexy پھر پیش کرتا ہے `/sitemap.xml`، جس میں پروجیکٹ کے ہر جامد صفحہ کی فہرست ہوتی ہے، اور ایک `/robots.txt` جو سرچ انجنوں کو اس کی طرف اشارہ کرتا ہے۔

## اسے `useSiteUrl` کے ساتھ آن کریں۔

`useSiteUrl` سائٹ کی عوامی اصل ہے، ایک سرچ انجن دیکھتے ہیں:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` اور `nx start` پھر دونوں فائلوں کا جواب دیں۔ بغیر `useSiteUrl` دونوں میں سے کوئی بھی موجود نہیں ہے، اس لیے کوئی پروجیکٹ کبھی بھی غلطی سے اپنے دیو سرور کا URL شائع نہیں کرتا ہے۔

## سائٹ کا نقشہ کیا درج کرتا ہے۔

سائٹ کا نقشہ ہر صفحہ کو `useSiteUrl` پر ایک مطلق URL کے طور پر دیتا ہے:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

ایک راستہ اس وقت درج ہوتا ہے جب وہ ایک مقررہ راستے پر `GET` کو HTML کا جواب دیتا ہے:

<!-- router:fbr,custom -->
- ایک صفحہ (`.nexy`، `.md`، `.mdx`، `.tsx`، `.jsx`، `.vue`، `.svelte`) درج ہے۔
- ایک متحرک صفحہ، جیسا کہ `src/routes/blog/[slug].nexy`، اس وقت درج ہوتا ہے جب یہ `static_params()` کی وضاحت کرتا ہے (نیچے ملاحظہ کریں)، اور بصورت دیگر چھوڑ دیا جاتا ہے: Nexy اپنی اقدار کو نہیں جان سکتا۔
- a Python روٹ ہینڈلر JSON کا جواب دیتا ہے، لہذا اسے چھوڑ دیا جاتا ہے۔
<!-- /router -->

<!-- router:modular -->
- ایک کنٹرولر روٹ جو HTML کا جواب دیتا ہے، `@UseResponse(response_class=HTMLResponse)` کے ساتھ، درج ہے۔
- پاتھ پیرامیٹر والا روٹ، جیسے `/users/{id}`، چھوڑ دیا جاتا ہے: Nexy اپنی قدروں کو نہیں جان سکتا، اس لیے [اپنا سائٹ کا نقشہ خود لکھیں](#write-your-own-instead)؛
- ایک راستہ جو JSON کا جواب دیتا ہے چھوڑ دیا گیا ہے۔
<!-- /router -->

API اسکیما (`include_in_schema=False`) سے چھپا ہوا راستہ بھی چھوڑ دیا گیا ہے۔

## static_params کے ساتھ متحرک راستے کے صفحات کی فہرست بنائیں

ایک متحرک صفحہ کا کوئی مقررہ راستہ نہیں ہے، لہذا سائٹ کے نقشے کو اس کی اقدار کی ضرورت ہے۔ صفحہ کے فرنٹ میٹر میں `static_params()` کی وضاحت کریں اور فی پیرامیٹر ایک کلید کے ساتھ فی صفحہ ایک ڈکٹ واپس کریں:

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

سائٹ کا نقشہ پھر ایک یو آر ایل فی ڈکٹ کی فہرست دیتا ہے:

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- ڈیٹا بیس یا API سے اقدار کو پڑھنے کے لیے `static_params()` `async` ہوسکتا ہے۔
- ہر قدر URL انکوڈ شدہ ہے۔ ایک کیچ آل صفحہ، جیسا کہ `[...path].nexy`، اپنی قیمت `/` کو برقرار رکھتا ہے۔
- اگر فنکشن بڑھتا ہے، یا ڈکٹ میں پیرامیٹر کی کمی ہوتی ہے، تو صفحہ چھوڑ دیا جاتا ہے۔ Nexy ٹرمینل میں ایک انتباہ پرنٹ کرتا ہے اور سائٹ کا نقشہ اب بھی جواب دیتا ہے۔
- Nexy فنکشن کو تیار کردہ ماڈیول کے اوپر لے جاتا ہے۔ یہ فرنٹ میٹر کی درآمدات اور ماڈیول کی سطح پر بیان کردہ ناموں کو دیکھتا ہے، نہ کہ فرنٹ میٹر کے دوسرے متغیرات کو۔
<!-- /router -->

<!-- router:modular -->
`static_params()` کا تعلق `src/routes` کے صفحات سے ہے۔ پاتھ پیرامیٹر کے ساتھ کنٹرولر روٹ کا احاطہ نہیں کیا گیا ہے: [اپنا خود سائٹ کا نقشہ لکھیں](#write-your-own-instead) تاکہ اس کے یو آر ایل درج ہوں۔
<!-- /router -->

## `robots.txt` یہ کام کرتا ہے۔

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## اس کے بجائے اپنا لکھیں۔

آپ کی اپنی فائل ہمیشہ جیت جاتی ہے، اور Nexy اسے کبھی بھی اوور رائٹ نہیں کرتا ہے۔

- `public/robots.txt` یا `public/sitemap.xml` کو اسی طرح پیش کیا جاتا ہے، جس طرح `public/` کی ہر فائل ہے۔
- `/robots.txt` یا `/sitemap.xml` پر پروجیکٹ کا ایک راستہ اپنا راستہ رکھتا ہے۔

ان صفحات کے لیے اپنا سائٹ کا نقشہ لکھیں `static_params()` جن کی فہرست نہیں بن سکتی، جیسے کہ ایک کنٹرولر روٹ جس میں پاتھ پیرامیٹر ہو۔

## اگلے اقدامات

- [صفحہ میٹا ڈیٹا](../routing/fbr/pages/metadata.md): عنوان اور تفصیل سرچ انجن دکھاتے ہیں۔
- [ترتیب ](../reference/config.md): `nexyconfig.py` کی ہر ترتیب
- [تعینات کریں ](../deployment/README.md): پروڈکشن میں پروجیکٹ کی خدمت کریں۔
