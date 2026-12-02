# كيف أقوم بنشر تطبيق Nexy على Dockhold؟

استخدم ملف Dockerfile من [النشر](README.md#docker) مع تغييرين، واضبط `useWorkers`، وادفع المشروع إلى GitHub، وأنشئ التطبيق من المستودع. يقوم Dockhold بإنشاء الصورة وعرضها على عنوان URL HTTPS.

## قم بإعداد ملف Dockerfile

يقوم Dockhold ببناء `Dockerfile` في جذر المستودع ولا يبدأ الحاوية كجذر. عند تشغيل `nx start`، يكتب Nexy إلى `__nexy__/` ويقوم بإنشاء مجلد `.nexy` في الدليل الرئيسي، لذلك يجب أن يكون كلاهما قابلاً للكتابة بواسطة مستخدم آخر. قم بإجراء تغييرين على ملف Dockerfile من [النشر](README.md#docker):

```dockerfile filename="ملف الإرساء"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

وبدونها يتوقف الخادم عند بدء التشغيل مع `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

يقوم Dockhold بتعيين `PORT`، ويقرأه أمر البدء الخاص بـ Dockerfile.

## تحديد عدد العمال

`nx start` يقوم بتشغيل عملية واحدة لكل وحدة معالجة مركزية بالجهاز بشكل افتراضي. في الحاوية، هذا هو عدد وحدة المعالجة المركزية للمضيف، وليس المشاركة المقدمة للتطبيق، وكل عملية تقوم بتحميل التطبيق بأكمله. ضبط الرقم في `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

ارفعه عندما تمنح التطبيق المزيد من الذاكرة.

## قم بإنشاء التطبيق

ادفع المشروع بـ `Dockerfile` و `uv.lock` و `package-lock.json`. ثم افتح نموذج النشر مع ملء المستودع، وراجع الحقول وقم بإنشاء التطبيق:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

الملفات المكتوبة في وقت التشغيل لا تنجو من النشر. راجع [تخزين التطبيقات](https://dockhold.eu/docs/concepts/app-storage) للاحتفاظ بها.

## تحقق من النشر

قبل الدفع، قم ببناء الصورة وتشغيلها كمستخدم آخر غير الجذر:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

فتح `http://localhost:8000/`. يجب أن تجيب الصفحة على 200 وتتضمن ورقة الأنماط وعلامات البرنامج النصي الخاصة بها. ثم قارنها بالصفحة الموجودة على عنوان URL الخاص بـ Dockhold.
