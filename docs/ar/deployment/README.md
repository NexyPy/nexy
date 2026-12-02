# نشر

أمران: `nx build` ينتج المصنوعات، `nx start` يخدمها.

**قبل أن تبدأ:** مشروع يتم إنشاؤه محليًا باستخدام `nx build`، و- بالنسبة لصفحات العميل - سلسلة أدوات الواجهة الأمامية التي تم تثبيتها `nx new`.

```bash
nx build
nx start --host 0.0.0.0 --port 8000
```

يحتاج وقت التشغيل إلى Python فقط. Uvicorn يخدم التطبيق المترجم والأصول الثابتة؛ لا توجد عملية عقدة ولا توجد عملية Vite متضمنة.

## ما ينتج البناء

`__nexy__/` يحتوي على وحدات المسار المترجمة، وحزمة العميل ضمن `__nexy__/client/`، وHTML المعروض مسبقًا لمسارات إطار العمل. انسخ المشروع - المصدر بالإضافة إلى `__nexy__/` - أو أنشئ داخل الصورة.

## Docker

تحتاج مرحلة البناء إلى العقدة (لـ Vite) و Python (للمترجم). تحتاج مرحلة التشغيل إلى Python فقط.

```dockerfile filename="ملف الإرساء"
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

`uv` يجلب Python مُدارًا عندما لا تحتوي الصورة الأساسية على أي شيء، ولهذا السبب يمكن أن تبدأ مرحلة البناء من صورة العقدة. `UV_PYTHON_INSTALL_DIR` يضع ذلك Python في `/python`. تشير البيئة الافتراضية إليه، لذا تقوم مرحلة وقت التشغيل بنسخه أيضًا.

`npm ci` يقوم بتثبيت Vite وحزم العميل قبل `nx build`. هذا المثال خاص بمشروع يحتوي على `package-lock.json`. لا يستخدم وقت التشغيل `node_modules`، لذا تقوم مرحلة الإنشاء بإزالته.

يستمع الخادم على `$PORT` عندما يقوم المضيف بتعيين واحد، وعلى المنفذ 8000 بخلاف ذلك.

## خلف وكيل عكسي

قم بتشغيل `nx start` على المضيف المحلي واترك Nginx أو Caddy أو وكيل النظام الأساسي ينهي TLS:

```bash
nx start --host 127.0.0.1 --port 8000
```

تأكد من أن الوكيل يعيد توجيه ترقيات WebSocket إذا كنت تستخدم معالجات `SOCKET`، وأنه يعيد توجيه المضيف الأصلي - FastAPI ينشئ عناوين URL مطلقة منه.

### يخدم تحت مسار فرعي

قم بتعيين `useBasePath` عند نشر التطبيق تحت بادئة بدلاً من جذر المجال:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useBasePath = "/app"
```

تقع كل إجابة عامة ضمن `/app`: الصفحات، وملاحة العميل، والأصول، وإجراءات الخادم، ووثائق واجهة برمجة التطبيقات، وخريطة الموقع، وتحقيقات الصحة. طلب `/` يجيب على 404. يقبل Nexy `app/` و `/app/` و `/app` بنفس الإعداد ويقوم بتطبيعه إلى `/app`.

تحتفظ ملفات المسار بالمسارات النسبية للجذر. الصفحة المقدمة في `/app/about` لا تزال `src/routes/about.tsx` أو `about.nexy`، وتبقى المسارات الداخلية `/about`. يضيف Nexy البادئة فقط إلى عناوين URL المكتوبة في المتصفح.

قم بتكوين الوكيل لإعادة توجيه البادئة دون تغيير، على سبيل المثال `/app/...` إلى `http://127.0.0.1:8000/app/...`. WebSocket الترقيات تحتاج إلى نفس البادئة. يقوم Nexy بتجريده بعد وصول الطلب، لذلك ليست هناك حاجة إلى قاعدة إعادة الكتابة.

## فحص الصحة

<!-- router:fbr,custom -->
قم بإضافة ملف معالج، `src/routes/api/health.py`، ومسبار `/api/health` - بدلاً من الصفحة التي قد يتم عرضها ببطء:

```python filename="src/routes/api/health.py"
async def GET():
    return {"status": "ok"}
```
<!-- /router -->

<!-- router:modular -->
أضف وحدة تحكم، واختبر `/health/` - بدلاً من العرض الذي قد يتم عرضه ببطء:

```python filename="src/apps/health_controller.py"
from nexy.decorators import Controller


@Controller("/health")
class HealthController:
    async def get(self):
        return {"status": "ok"}
```

أدرجها في `controllers` من الوحدة الجذرية.
<!-- /router -->

### نقاط النهاية المضمنة

يطرح موازن التحميل أو Kubernetes سؤالين: هل العملية حية، وهل يمكنها تلقي حركة المرور؟ قم بتعيين `useHealth` ويجيب Nexy على كليهما، بدون ملف معالج ولا وحدة تحكم:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useHealth = True
```

| نقطة النهاية | الإجابات 200 | الإجابات 503 |
|---|---|---|
| `GET /health/live` | بينما تجيب العملية | أبدا |
| `GET /health/ready` | بمجرد بدء التطبيق | أثناء بدء التشغيل، وبمجرد أن يطلب منه الخادم التوقف |

يضمن Nexy أن `/health/ready` يتبع بدء تشغيل الخادم وإيقاف تشغيله.

يضمن Nexy بقاء نقطتي النهاية خارج سجل الوصول وخارج مخطط OpenAPI.

يضمن Nexy أن كلا نقطتي النهاية تجيبان قبل `useTrustedHost` و `useHTTPSRedirect`، لذلك لا يتم رفض التحقيق الذي يتم إرساله عبر HTTP إلى عنوان الكبسولة.

وفقًا للاتفاقية، يمكنك إبقاء المسارات الخاصة بك خارج `/health/live` و `/health/ready` أثناء تشغيل `useHealth`: نقاط نهاية Nexy تجيب أولاً. `useHealth` هو `False` افتراضيًا، لذا فإن المشروع الذي لم يتم تعيينه يحتفظ بكلا المسارين.

تطبيقك مسؤول عن التحقق مما يعتمد عليه: `/health/ready` يُبلغ عن دورة حياة الخادم، وليس حالة قاعدة البيانات.

قم بتوجيه مجسات Kubernetes `Deployment` إليهم:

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

## استضافة ثابتة

كل صفحة هي HTML، ولكن Nexy يفترض وجود خادم للتوجيه ومعالجات API.

> [!NOTE]
> لا يوجد `--static` وضع البناء. يجب إنشاء تصدير ثابت تمامًا في خط الأنابيب الخاص بك من الإخراج `nx build`.

## قائمة التحقق

- [ ] `nx build` في CI، لا توجد تحذيرات للمسارات التي تتوقع عرضها على الخادم
- [ ] `nx start` يخرج بالرمز 1، ولا يبدأ بأي شيء، عندما لا يمكن تحميل ملف المسار
- [ ] `NEXY_ACTION_SECRET` مجموعة، أو `__nexy__/action.key` محفوظة مع البناء
- [ ] `useDocs` بقي عند `"dev"`، وبالتالي فإن الإنتاج لا يخدم `/docs` ولا `/openapi.json`
- [ ] `useTrustedHost` و `useHTTPSRedirect` تم ضبطهما للنشر العام
- [ ] `useHealth = True` عندما يقوم موازن التحميل أو Kubernetes بالتحقق من التطبيق
- [ ] `__nexy__/` غير ملتزم

## الخطوات التالية

- [التكوين ](../reference/config.md): HTTPS، المضيفين الموثوقين، الجلسات
- [الواجهة الأمامية](../guides/frontend.md): ما يبنيه Vite
- [الاختبار](../guides/testing.md): الأوامر المطلوب تشغيلها في CI
