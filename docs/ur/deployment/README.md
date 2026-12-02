# تعینات کریں۔

دو حکم: `nx build` نمونے تیار کرتا ہے، `nx start` ان کی خدمت کرتا ہے۔

**شروع کرنے سے پہلے:** ایک پروجیکٹ جو مقامی طور پر `nx build` کے ساتھ بناتا ہے، اور - کلائنٹ کے صفحات کے لیے - فرنٹ اینڈ ٹول چین جو `nx new` انسٹال ہوتا ہے۔

```bash
nx build
nx start --host 0.0.0.0 --port 8000
```

رن ٹائم کی ضرورت ہے صرف Python۔ Uvicorn مرتب کردہ ایپ اور جامد اثاثوں کو پیش کرتا ہے۔ کوئی نوڈ عمل اور کوئی Vite عمل شامل نہیں ہے۔

## تعمیر کیا پیدا کرتی ہے۔

`__nexy__/` مرتب شدہ روٹ ماڈیولز، `__nexy__/client/` کے تحت کلائنٹ بنڈل، اور فریم ورک روٹس کے لیے پہلے سے پیش کردہ HTML پر مشتمل ہے۔ پروجیکٹ کو کاپی کریں - سورس پلس `__nexy__/` - یا تصویر کے اندر بنائیں۔

## Docker

تعمیراتی مرحلے کو نوڈ (Vite کے لیے) اور Python (مرتب کے لیے) کی ضرورت ہے۔ رن ٹائم مرحلے کو صرف Python کی ضرورت ہے۔

```dockerfile filename="ڈاکر فائل"
FROM node:22-bookworm-slim AS build
WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/python
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN uv sync --frozen && uv run nx build && rm -rf node_modules

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=build /python /python
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["sh", "-c", "exec nx start --host 0.0.0.0 --port ${PORT:-8000}"]
```

`uv` ایک منظم Python حاصل کرتا ہے جب بنیادی تصویر میں کوئی نہیں ہوتا ہے، یہی وجہ ہے کہ تعمیر کا مرحلہ نوڈ امیج سے شروع ہوسکتا ہے۔ `UV_PYTHON_INSTALL_DIR` اسے Python `/python` میں رکھتا ہے۔ ورچوئل ماحول اس کی طرف اشارہ کرتا ہے، لہذا رن ٹائم اسٹیج اسے بھی کاپی کرتا ہے۔

`npm ci` انسٹال کرتا ہے Vite اور کلائنٹ پیکجز `nx build` سے پہلے۔ یہ مثال `package-lock.json` والے پروجیکٹ کے لیے ہے۔ رن ٹائم `node_modules` کا استعمال نہیں کرتا، لہذا تعمیراتی مرحلہ اسے ہٹا دیتا ہے۔

جب میزبان ایک سیٹ کرتا ہے تو سرور `$PORT` پر سنتا ہے، اور دوسری صورت میں پورٹ 8000 پر۔

## ایک ریورس پراکسی کے پیچھے

لوکل ہوسٹ پر `nx start` چلائیں اور Nginx، Caddy یا پلیٹ فارم پراکسی کو TLS کو ختم کرنے دیں:

```bash
nx start --host 127.0.0.1 --port 8000
```

یقینی بنائیں کہ اگر آپ `SOCKET` ہینڈلرز کا استعمال کرتے ہیں تو پراکسی فارورڈز WebSocket کو اپ گریڈ کرتا ہے، اور یہ کہ یہ اصل میزبان کو فارورڈ کرتا ہے - FastAPI اس سے مطلق یو آر ایل بناتا ہے۔

### ذیلی راستے کے تحت خدمت کریں۔

سیٹ کریں `useBasePath` جب ایپلیکیشن ڈومین روٹ کے بجائے کسی سابقہ کے تحت شائع کی جائے:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useBasePath = "/app"
```

ہر عوامی جواب پھر `/app` کے تحت رہتا ہے: صفحات، کلائنٹ نیویگیشن، اثاثے، سرور کے اعمال، API دستاویزات، سائٹ کا نقشہ اور صحت کی تحقیقات۔ `/` کے جوابات 404 کے لیے ایک درخواست۔ Nexy `app/`، `/app/` اور `/app` کو اسی ترتیب کے طور پر قبول کرتا ہے اور اسے `/app` پر معمول بناتا ہے۔

روٹ فائلیں روٹ سے متعلق راستے رکھتی ہیں۔ `/app/about` پر پیش کیا جانے والا صفحہ ابھی بھی `src/routes/about.tsx` یا `about.nexy` ہے، اور اندرونی راستے `/about` ہیں۔ Nexy صرف براؤزر پر لکھے گئے URLs میں سابقہ شامل کرتا ہے۔

غیر تبدیل شدہ سابقہ کو آگے بڑھانے کے لیے پراکسی کو ترتیب دیں، مثال کے طور پر `/app/...` سے `http://127.0.0.1:8000/app/...`۔ WebSocket اپ گریڈ کو ایک ہی سابقہ کی ضرورت ہے۔ درخواست آنے کے بعد Nexy اسے سٹرپس کر دیتا ہے، اس لیے دوبارہ لکھنے کے اصول کی ضرورت نہیں ہے۔

## صحت کی جانچ

<!-- router:fbr,custom -->
ایک ہینڈلر فائل شامل کریں، `src/routes/api/health.py`، اور پروب `/api/health` - اس صفحے کے بجائے جو آہستہ آہستہ رینڈر ہو سکتا ہے:

```python filename="src/routes/api/health.py"
async def GET():
    return {"status": "ok"}
```
<!-- /router -->

<!-- router:modular -->
ایک کنٹرولر شامل کریں، اور پروب `/health/` - اس نظریے کے بجائے جو آہستہ آہستہ پیش کر سکتا ہے:

```python filename="src/apps/health_controller.py"
from nexy.decorators import Controller


@Controller("/health")
class HealthController:
    async def get(self):
        return {"status": "ok"}
```

اسے روٹ ماڈیول کے `controllers` میں درج کریں۔
<!-- /router -->

### بلٹ ان اینڈ پوائنٹس

لوڈ بیلنس کرنے والا یا Kubernetes دو سوالات پوچھتا ہے: کیا یہ عمل زندہ ہے، اور کیا اس سے ٹریفک موصول ہو سکتا ہے؟ سیٹ `useHealth` اور Nexy دونوں جواب دیتا ہے، بغیر ہینڈلر فائل کے اور کوئی کنٹرولر نہیں:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useHealth = True
```

| اختتامی نقطہ | جوابات 200 | جوابات 503 |
|---|---|---|
| `GET /health/live` | جبکہ عمل جواب دیتا ہے۔ | کبھی نہیں |
| `GET /health/ready` | درخواست شروع ہونے کے بعد | جب یہ شروع ہوتا ہے، اور ایک بار جب سرور اسے رکنے کو کہتا ہے۔ |

Nexy اس بات کی ضمانت دیتا ہے کہ `/health/ready` سرور کے آغاز اور بند ہونے کی پیروی کرتا ہے۔

Nexy اس بات کی ضمانت دیتا ہے کہ دونوں اینڈ پوائنٹس رسائی لاگ سے باہر اور OpenAPI اسکیما سے باہر رہیں۔

Nexy اس بات کی ضمانت دیتا ہے کہ دونوں اینڈ پوائنٹس `useTrustedHost` اور `useHTTPSRedirect` سے پہلے جواب دیتے ہیں، لہذا پوڈ کے ایڈریس پر HTTP پر بھیجی گئی تحقیقات سے انکار نہیں کیا جاتا ہے۔

کنونشن کے مطابق آپ اپنے اپنے راستوں کو بند رکھتے ہیں `/health/live` اور `/health/ready` جب کہ `useHealth` آن ہے: Nexy جواب کے اختتامی نقطہ پہلے۔ `useHealth` بذریعہ ڈیفالٹ `False` ہے، اس لیے جو پروجیکٹ اسے سیٹ نہیں کرتا ہے وہ دونوں راستے رکھتا ہے۔

آپ کی درخواست یہ جانچنے کی ذمہ دار ہے کہ یہ کس چیز پر منحصر ہے: `/health/ready` سرور کے لائف سائیکل کی رپورٹ کرتا ہے، نہ کہ ڈیٹا بیس کی حالت۔

ان کی طرف ایک Kubernetes `Deployment` کی تحقیقات کی طرف اشارہ کریں:

```yaml filename="k8s/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: app
  template:
    metadata:
      labels:
        app: app
    spec:
      containers:
        - name: app
          image: registry.example.com/app:1.0
          ports:
            - containerPort: 8000
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            periodSeconds: 5
```

## جامد ہوسٹنگ

ہر صفحہ HTML ہے، لیکن Nexy روٹنگ اور API ہینڈلرز کے لیے ایک سرور فرض کرتا ہے۔

> [!NOTE]
> کوئی `--static` تعمیر کا موڈ نہیں ہے۔ آپ کی پائپ لائن میں `nx build` آؤٹ پٹ سے ایک مکمل طور پر جامد برآمد پیدا کرنا ہوگی۔

## چیک لسٹ

- [ ] `nx build` CI میں، ان راستوں کے لیے کوئی انتباہ نہیں جو آپ سرور پر پیش کرنے کی توقع کرتے ہیں
- [ ] `nx start` کوڈ 1 کے ساتھ باہر نکلتا ہے، اور کچھ بھی شروع نہیں ہوتا ہے، جب روٹ فائل لوڈ نہیں ہو سکتی
- [ ] `NEXY_ACTION_SECRET` سیٹ، یا `__nexy__/action.key` تعمیر کے ساتھ رکھا
- [] `useDocs` `"dev"` پر چھوڑ دیا، لہذا پیداوار نہ تو `/docs` اور نہ ہی `/openapi.json`
- [ ] `useTrustedHost` اور `useHTTPSRedirect` عوامی تعیناتیوں کے لیے مقرر
- [ ] `useHealth = True` جب لوڈ بیلنسر یا کبرنیٹس ایپ کی تحقیقات کرتا ہے۔
- [ ] `__nexy__/` کا ارتکاب نہیں کیا۔

## اگلے اقدامات

- [کنفیگ ](../reference/config.md): HTTPS، قابل اعتماد میزبان، سیشن
- [فرنٹ اینڈ ](../guides/frontend.md): کیا Vite بناتا ہے۔
- [ٹیسٹنگ](../guides/testing.md): CI میں چلانے کے لیے کمانڈز
