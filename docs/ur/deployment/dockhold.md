# میں Dockhold پر Nexy ایپ کیسے تعینات کروں؟

دو تبدیلیوں کے ساتھ [ڈپلائے](README.md#docker) سے Dockerfile استعمال کریں، `useWorkers` سیٹ کریں، پروجیکٹ کو GitHub پر دھکیلیں، اور ریپوزٹری سے ایپ بنائیں۔ ڈاک ہولڈ تصویر بناتا ہے اور اسے HTTPS URL پر پیش کرتا ہے۔

## Dockerfile تیار کریں۔

ڈاک ہولڈ ذخیرہ کی جڑ میں `Dockerfile` بناتا ہے اور کنٹینر کو جڑ کے طور پر شروع نہیں کرتا ہے۔ جب `nx start` چلتا ہے، Nexy `__nexy__/` کو لکھتا ہے اور ہوم ڈائرکٹری میں ایک `.nexy` فولڈر بناتا ہے، اس لیے دونوں کو دوسرے صارف کے لکھنے کے قابل ہونا چاہیے۔ [تعینات](README.md#docker) سے ڈاکر فائل میں دو تبدیلیاں کریں:

```dockerfile filename="ڈاکر فائل"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

ان کے بغیر سرور `PermissionError: [Errno 13] Permission denied: '/.nexy'` کے ساتھ شروع ہونے پر رک جاتا ہے۔

Dockhold سیٹ کرتا ہے `PORT`، اور Dockerfile کی ابتدائی کمانڈ اسے پڑھتی ہے۔

## کارکنوں کی تعداد مقرر کریں۔

`nx start` بطور ڈیفالٹ مشین کے فی CPU ایک عمل چلاتا ہے۔ ایک کنٹینر میں، یہ میزبان کا CPU شمار ہوتا ہے، نہ کہ ایپ کو دیا جانے والا حصہ، اور ہر عمل پوری ایپلیکیشن کو لوڈ کرتا ہے۔ نمبر `nexyconfig.py` میں مقرر کریں:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

جب آپ ایپ کو زیادہ میموری دیتے ہیں تو اسے بڑھائیں۔

## ایپ بنائیں

پروجیکٹ کو `Dockerfile`، `uv.lock` اور `package-lock.json` کے ساتھ پش کریں۔ پھر بھرے ہوئے ریپوزٹری کے ساتھ تعیناتی فارم کھولیں، فیلڈز کا جائزہ لیں اور ایپ بنائیں:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

رن ٹائم پر لکھی گئی فائلیں تعیناتی سے زندہ نہیں رہتی ہیں۔ انہیں رکھنے کے لیے [ایپ اسٹوریج](https://dockhold.eu/docs/concepts/app-storage) دیکھیں۔

## تعیناتی چیک کریں۔

آگے بڑھانے سے پہلے، تصویر بنائیں اور اسے روٹ کے علاوہ صارف کے طور پر چلائیں:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

کھولیں `http://localhost:8000/`۔ صفحہ کا جواب 200 ہونا چاہیے اور اس میں اس کی اسٹائل شیٹ اور اسکرپٹ ٹیگز شامل ہوں۔ پھر اس کا موازنہ Dockhold URL پر موجود صفحہ سے کریں۔
