# ترتیب

کنفیگریشن پروجیکٹ کی جڑ میں `nexyconfig.py` میں ایک کلاس ہے۔ Nexy اسے اس ڈائریکٹری سے لوڈ کرتا ہے جس میں یہ چلتی ہے۔ فائل کے بغیر ایک پروجیکٹ ڈیفالٹس کا استعمال کرتا ہے۔

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
    usePort = 3000
    useTitle = "My App"
    useAliases = {"@": "src"}
```

## سرور

| میدان | طے شدہ | مطلب |
|---|---|---|
| `usePort` | `3000` | `dev` اور `start` کے لیے بندرگاہ |
| `useHost` | `"0.0.0.0"` | پتہ باندھنا |
| `useSslKeyfile`، `useSslCertfile` | `None` | HTTPS کو براہ راست پیش کریں۔ |
| `useDevTools` | `True` | ٹول بار `nexy dev` ہر صفحہ میں اضافہ کرتا ہے (صفحہ کی معلومات، راستے، غلطیاں، تشکیل)؛ `False` اسے ہٹاتا ہے۔ پروڈکشن میں کبھی موجود نہ ہوں۔ |
| `usePoweredByHeader` | `True` | ہر HTTP جواب میں `x-powered-by: Nexy <version>` شامل کریں۔ `False` ہیڈر کو چھوڑ دیتا ہے۔ ایک ہیڈر جو ایپلی کیشن خود سیٹ کرتا ہے رکھا جاتا ہے۔ |
| `useHealth` | `False` | لوڈ بیلنسرز اور کبرنیٹس پروبس کے لیے `GET /health/live` اور `GET /health/ready` کی خدمت کریں۔ دیکھیں [تعینات کریں](../deployment/README.md#built-in-endpoints) |
| `useMaxBodySize` | `1048576` | سب سے بڑی درخواست کا باڈی جسے کارکن پڑھتا ہے، بائٹس میں (1 MiB)؛ ایک بڑا ایک `413` ہے، اور `0` حد کو بند کر دیتا ہے۔ اسے اس راستے کے لیے اٹھائیں جو فائل اپ لوڈ کرتا ہے۔ |
| `useSiteUrl` | `None` | سائٹ کی عوامی اصل، جیسے `"https://example.com"`؛ ایک بار سیٹ ہونے کے بعد، Nexy `/sitemap.xml` اور `/robots.txt` کی خدمت کرتا ہے۔ دیکھیں [Sitemap and robots.txt](../guides/sitemap.md) |
| `useWorkers` | `0` | عمل `nx start` چلتا ہے؛ `0` لینکس اور میک او ایس پر ایک فی سی پی یو ہے، ونڈوز پر ایک |
| `useCSR` | `False` | کلائنٹ سائڈ روٹنگ موڈ؛ `.nexy` راستے غیر فعال ہیں۔ |
| `useBasePath` | `None` | پوری درخواست کے لیے عوامی سابقہ، جیسے `"/app"`؛ اس سے باہر کی درخواستیں 404 کا جواب دیتی ہیں، اور جنریٹڈ لنکس، کلائنٹ روٹس، ایکشن کالز اور اثاثے اس کا سابقہ رکھتے ہیں۔ دیکھیں [تعینات کریں](../deployment/README.md#serve-under-a-sub-path) |
| `useImageWidths` | `[320, 640, 960, 1280]` | پکسل کی چوڑائی `nx build` مقامی تصاویر کے لیے پیدا کرتی ہے۔ تبادلوں کی ضرورت ہے `Pillow`، اور اس کے بغیر تصاویر اپنا اصل URL رکھتی ہیں۔ دیکھیں [تصویر](../routing/fbr/navigation/linking-and-navigating.md#image) |
| `useISRCache` | `None` | ISR اسٹور: `None` یا `"memory"` ایک عمل کے لیے، `"file"` ایک میزبان کے لیے، `"redis"` کئی کارکنوں کے لیے، `type` اور اختیارات کے ساتھ ایک نقشہ سازی، یا `get`، `set` اور `invalidate` کے ساتھ ایک آبجیکٹ۔ دیکھیں [ISR](../rendering/isr.md#choose-a-store) |

## ماڈیولز

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useModuleRegistry` | `"https://registry.nexypy.dev"` | بیس یو آر ایل `nx add` انسٹال کرتے وقت پڑھتا ہے `@scope/name`؛ صرف https، مقامی رجسٹری کے لیے لوپ بیک HTTP کے ساتھ |
| `useRequireSignedModules` | `False` | تصدیق شدہ دستخط کے بغیر رہائی سے انکار؛ دیکھیں [انسٹال ماڈیولز](../guides/install-modules.md#set-the-registry-and-its-trust-rules) |

## ڈیٹا بیس

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useORM` | `None` | پروجیکٹ کا ORM: `"SQLModel"`، `"SQLAlchemy"` یا `"Tortoise-ORM"`۔ `nx new` اسے لکھتا ہے، اور `nx migrate` اس سے Alembic یا Aerich چنتا ہے۔ اس کے بغیر، `nx migrate` پہلا ORM انسٹال ہوتا ہے۔ دیکھیں [ڈیٹا بیس](../guides/databases.md#migrations) |

## راستے

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useRouter` | `None` | ایک `APIRouter` مثال یا کلاس فائل پر مبنی راستوں کے ساتھ نصب؛ `None` کا مطلب صرف فائل پر مبنی ہے۔ |
| `excludeDirs` | `["templates", "extension", "docs"]` | راستوں کو اسکین کرتے وقت ڈائریکٹریز کو چھوڑ دیا گیا۔ |
| `useAliases` | `None` | عرفی نام درآمد کریں، جیسے `{"@": "src"}` (`@/components/Counter.tsx` کا مطلب ہے `src/components/Counter.tsx`)؛ `nx new` لکھتا ہے جسے آپ نے منتخب کیا ہے، اور Vite اور `tsconfig.json` اس پر عمل کریں |

## فرنٹ اینڈ

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useFF` | `None` | کلائنٹ فریم ورک فیکٹری: `react()`، `vue()`، `svelte()`، `solid()`، `preact()` |
| `useVite` | `True` | Vite کے ساتھ کلائنٹ بنڈل بنائیں اور پیش کریں۔ |
| `useMarkdownExtensions` | `[]` | `.md`/`.mdx` رینڈرنگ کے لیے اضافی توسیع |
| `useWatchExtensions` | `None` | اضافی ایکسٹینشنز جو ڈیو سرور دیکھتا ہے۔ |
| `useWatchExcludePatterns` | `None` | گلوب پیٹرن جنہیں ڈیو سرور نظر انداز کرتا ہے۔ |

> **جاننا اچھا ہے**: `NexyConfigModel` اعلان کرتا ہے `useVite = False`; رن ٹائم `Config` ڈیفالٹ `True` ہے۔

## محفوظ فائل کے نام

ہر فیلڈ ایک مخصوص کردار میں توسیعات کا اضافہ کرتا ہے۔ `useLayoutExtensions = ["md"]` `layout.md` کو مخصوص بناتا ہے، بالکل `layout.nexy` کی طرح۔

| میدان | میں توسیعات شامل کرتا ہے۔ |
|---|---|
| `useLayoutExtensions` | `layout.*` |
| `useNotFoundExtensions` | `notfound.*` |
| `useErrorsExtensions` | `errors.*` |
| `useForbiddenExtensions` | `forbidden.*` |
| `useUnauthorizedExtensions` | `unauthorized.*` |
| `useLoadingExtensions` | `loading.*` |

## API دستاویزات

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useDocs` | `"dev"` | جہاں اسکیلر حوالہ صفحہ اور `/openapi.json` پیش کیا جاتا ہے: `"dev"` صرف `nx dev` پر، `True` پیداوار میں بھی (اسکیما ہر راستے اور سرور کی کارروائی کی فہرست دیتا ہے)، `False` کہیں نہیں |
| `useAutoescape` | `True` | HTML-escape ہر `{{ value }}` ایک `.nexy` ٹیمپلیٹ میں؛ اجزاء، `children` اور `| safe` مارک اپ رہیں۔ `False` پرانے رویے کو بحال کرتا ہے |
| `useDocsUrl` | `"/docs"` | API حوالہ صفحہ کا راستہ |
| `useRedocsUrl` | `"/redocs"` | اعلان کیا گیا ہے لیکن کوئی راستہ نہیں لگایا گیا ہے۔ |
| `useTitle` | `"Nexy App"` | OpenAPI عنوان اور صفحہ کا عنوان (`"Nexy"` `NexyConfigModel` میں) |

### منصوبے کے ایک صفحے کے لیے مفت `/docs`

API کا حوالہ کسی بھی راستے سے پہلے `/docs` کا جواب دیتا ہے، اس لیے وہاں کبھی بھی `src/routes/docs.nexy` یا `src/routes/docs/[[...slug]].nexy` پیش نہیں کیا جاتا۔ `nx dev` اور `nx start` شروع میں ایسے صفحہ کا نام دیں۔ حوالہ `useDocsUrl` کے ساتھ منتقل کریں:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useDocsUrl = "/api-reference"
```

یا اسے `useDocs = False` کے ساتھ بند کر دیں، جس سے سرونگ بھی بند ہو جاتی ہے `/openapi.json`۔ جب حوالہ آن ہو، پروجیکٹ کے راستوں کو اس راستے سے دور رکھیں۔

## مڈل ویئر

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useMiddlewares` | `[]` | ASGI مڈل ویئر کلاسز |
| `useCORS` | `None` | `CORSMiddleware` کے لیے کوارگز |
| `useGZip` | `None` | kwargs `GZipMiddleware` کے لیے |
| `useTrustedHost` | `None` | kwargs `TrustedHostMiddleware` کے لیے |
| `useSession` | `None` | `SessionMiddleware` کے لیے kwargs |
| `useAuth` | `None` | توثیق مڈل ویئر کی تشکیل |
| `useHTTPSRedirect` | `False` | HTTP کو HTTPS پر ری ڈائریکٹ کریں۔ |
| `useRateLimit` | `None` | درخواستیں ایک کلائنٹ ایڈریس فی ونڈو بھیج سکتا ہے، جیسے `{"requests": 60, "per": 60}`؛ ایک اور ہے `429` کے ساتھ `Retry-After`، اور `"paths": ["/api/"]` صرف ان سابقوں کو محدود کرتا ہے۔ ہر کارکن اپنے طور پر شمار کرتا ہے۔ دیکھیں [ریٹ محدود کرنا](../guides/middleware-and-security.md#rate-limiting) |

## Markdown

| میدان | طے شدہ | مطلب |
|---|---|---|
| `useTocDepth` | `"2-6"` | مندرجات کے جدول میں سرخی کی سطحیں شامل ہیں۔ |
| `useTocTitle` | `"Table of Contents"` | TOC عنوان |
| `useTocAuto` | `True` | Markdown صفحات کے لیے مندرجات کا جدول تیار کریں۔ |

## فائل ٹری سے باہر کے راستے

ایک FastAPI `APIRouter` بنائیں اور اسے `useRouter` کے ساتھ چڑھائیں۔ یہ فائل پر مبنی راستوں کے آگے پیش کیا جاتا ہے:

```python filename="nexyconfig.py"
from fastapi import APIRouter
from nexy.core.models import NexyConfigModel

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


class NexyConfig(NexyConfigModel):
    useRouter = router
```

اوپر ڈیفالٹس `nexy/core/config.py` سے پڑھے جاتے ہیں۔

## اعلان کیا، ابھی پڑھا نہیں۔

یہ فیلڈز `NexyConfigModel` میں موجود ہیں لیکن کوئی کوڈ انہیں استعمال نہیں کرتا۔ ان کی ترتیب کا کوئی اثر نہیں ہے:

`useViteDevUrl`، `useRTL`۔

## اگلے اقدامات

- [i18n](../guides/i18n.md): بین الاقوامی کاری
- [فرنٹ اینڈ ](../guides/frontend.md): `useFF` اور کلائنٹ کی تعمیر
- [تعینات ](../deployment/README.md): پیداوار کے اختیارات
