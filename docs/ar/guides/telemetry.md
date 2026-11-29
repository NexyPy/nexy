# ما الذي يجمعه جهاز Nexy للقياس عن بعد، وكيف يمكنني إيقاف تشغيله؟

يسجل Nexy اسم أمر CLI والإصدار ونظام التشغيل في `~/.nexy/telemetry.jsonl`؛ قم بتشغيل `nx telemetry disable` أو اضبط `NEXY_TELEMETRY_DISABLED=1` لإيقافه.

## ما يتم تسجيله

سطر واحد لكل أمر CLI، باستثناء `nx telemetry` نفسه:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

اسم الأمر وإصدار الإطار و `platform.system()`. لا يوجد مسار، ولا قيمة بيئية، ولا محتوى ملف، ولا اسم مشروع، ولا معرف مستخدم أو جهاز.

## أطفئه

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` يكتب `{"enabled": false}` إلى `~/.nexy/telemetry.json`؛ `enable` يزيل الاختيار. يفوز متغير البيئة على الاختيار المحفوظ:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`، `true` و `yes` جميعها تعمل على تعطيل القياس عن بعد. أمر معطل لا يكتب أي حدث ولا يرسل أي حدث.

## شاهد الحدث قبل كتابته

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

يقوم تصحيح الأخطاء بطباعة `[telemetry] {...}` إلى stderr ولا يكتب شيئًا. لم يتم إنشاء ملف الحدث.

## إرسال الأحداث إلى جامع الخاص بك

لا شيء يترك الجهاز بشكل افتراضي. قم بتعيين عنوان URL صريح لـ http(s) لنشر كل حدث أيضًا:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

يتم قبول `http://` و `https://` فقط؛ يتم تجاهل أي قيمة أخرى. تتم كتابة الحدث في الملف المحلي أولاً، ثم يتم نشره بتنسيق JSON من سلسلة محادثات خلفية مع مهلة ثانيتين. فشل الشبكة لا يفشل الأمر أبدًا. استخدم وضع التصحيح لاختبار نقطة النهاية دون كتابة أو إرسال أي شيء.

## الخطوات التالية

- [سطر الأوامر](../reference/cli.md): كل أمر
- [التكوين](../reference/config.md): الخيار `usePoweredByHeader` وكل حقل آخر
