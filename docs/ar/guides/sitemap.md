# كيف أقوم بإضافة sitemap.xml وrobots.txt إلى موقع Nexy؟

تعيين `useSiteUrl` في `nexyconfig.py`: يقوم Nexy بعد ذلك بتقديم `/sitemap.xml`، الذي يسرد كل صفحة ثابتة من المشروع، و `/robots.txt` الذي يوجه محركات البحث إليها.

## تشغيله مع `useSiteUrl`

`useSiteUrl` هو الأصل العام للموقع، وهو ما تراه محركات البحث:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` و `nx start` ثم قم بالإجابة على كلا الملفين. بدون `useSiteUrl` لا يوجد أي منهما، لذلك لا ينشر المشروع أبدًا عنوان URL لخادم التطوير الخاص به عن طريق الخطأ.

## ما يسرده خريطة الموقع

يمنح خريطة الموقع كل صفحة كعنوان URL مطلق على `useSiteUrl`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

يتم إدراج المسار عندما يجيب HTML على `GET` على مسار ثابت:

<!-- router:fbr,custom -->
- صفحة (`.nexy`، `.md`، `.mdx`، `.tsx`، `.jsx`، `.vue`، `.svelte`) مدرجة؛
- يتم إدراج صفحة ديناميكية، مثل `src/routes/blog/[slug].nexy`، عندما تحدد `static_params()` (انظر أدناه)، ويتم استبعادها بخلاف ذلك: لا يمكن لـ Nexy معرفة قيمها؛
- يجيب معالج المسار Python على JSON، لذلك يتم استبعاده.
<!-- /router -->

<!-- router:modular -->
- تم إدراج مسار وحدة التحكم الذي يجيب على HTML، مع `@UseResponse(response_class=HTMLResponse)`؛
- تم استبعاد المسار الذي يحتوي على معلمة مسار، مثل `/users/{id}`: لا يمكن لـ Nexy معرفة قيمه، لذلك [اكتب خريطة الموقع الخاصة بك](#write-your-own-instead)؛
- تم استبعاد المسار الذي يجيب على JSON.
<!-- /router -->

تم استبعاد المسار المخفي من مخطط واجهة برمجة التطبيقات (`include_in_schema=False`) أيضًا.

## قم بإدراج صفحات المسار الديناميكي باستخدام static_params

لا تحتوي الصفحة الديناميكية على مسار ثابت، لذا يحتاج خريطة الموقع إلى قيمها. حدد `static_params()` في الجزء الأمامي من الصفحة وقم بإرجاع إملاء واحد لكل صفحة، مع مفتاح واحد لكل معلمة:

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

يسرد ملف Sitemap بعد ذلك عنوان URL واحدًا لكل إملاء:

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` يمكن أن يكون `async`، لقراءة القيم من قاعدة بيانات أو واجهة برمجة التطبيقات.
- يتم ترميز كل قيمة بعنوان URL. صفحة استقبال الرسائل الخاطئة، مثل `[...path].nexy`، تحافظ على `/` من قيمتها.
- إذا تم رفع الدالة، أو كان الإملاء يفتقر إلى معلمة، فسيتم ترك الصفحة. يقوم Nexy بطباعة تحذير واحد في الجهاز ولا تزال خريطة الموقع تجيب.
- يقوم Nexy بنقل الوظيفة إلى أعلى الوحدة التي تم إنشاؤها. فهو يرى واردات المادة الأمامية والأسماء المحددة على مستوى الوحدة، وليس المتغيرات الأخرى للمادة الأمامية.
<!-- /router -->

<!-- router:modular -->
`static_params()` ينتمي إلى صفحات `src/routes`. لم يتم تغطية مسار وحدة التحكم مع معلمة المسار: [اكتب خريطة الموقع الخاصة بك](#write-your-own-instead) لسرد عناوين URL الخاصة بها.
<!-- /router -->

## و `robots.txt` يخدم

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## اكتب بنفسك بدلا من ذلك

يفوز ملفك دائمًا، ولا يقوم Nexy بالكتابة فوقه أبدًا:

- يتم تقديم `public/robots.txt` أو `public/sitemap.xml` كما هو، كما هو الحال مع كل ملف من `public/`؛
- مسار المشروع عند `/robots.txt` أو `/sitemap.xml` يحافظ على مساره.

اكتب خريطة الموقع الخاصة بك للصفحات التي لا يمكن إدراجها `static_params()`، مثل مسار وحدة التحكم مع معلمة المسار.

## الخطوات التالية

- [البيانات الوصفية للصفحة](../routing/fbr/pages/metadata.md): تظهر محركات البحث العنوان والوصف
- [التكوين](../reference/config.md): كل إعداد `nexyconfig.py`
- [نشر](../deployment/README.md): يخدم المشروع في الإنتاج
