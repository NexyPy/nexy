# وثائق نيكسي

**إطار عمل Python لتطبيقات الويب الكاملة.**

يقوم Nexy بوضع صفحاتك وواجهة برمجة التطبيقات (API) الخاصة بك في مشروع واحد Python، يخدمه خادم واحد. الإصدار 2.2 مبني على FastAPI: كل مسار API هو مسار FastAPI، مدرج في مخطط OpenAPI الذي يعرضه Scalar في `/docs`.

- **Python أولاً.** الصفحات ونقاط النهاية والنماذج والإجراءات هي Python، والصفحة لا تحتاج إلى JavaScript.
- **واجهة أمامية عندما تريد واحدة.** React، Vue، Svelte، Solid أو Preact، لمكون واحد أو للموقع بأكمله.
- **ملف واحد، عنوان URL واحد.** الملف الموجود ضمن `src/routes/` هو مسار: `.nexy` عبارة عن صفحة، `.py` هي نقطة نهاية API.
- **مجال للنمو.** ابدأ بملف واحد؛ انتقل إلى الوحدات النمطية، أو قم بتوصيل جهاز توجيه FastAPI موجود، عندما ينمو المشروع.

جديد هنا؟ اقرأ [ما هو النكسي؟](getting-started/what-is-nexy.md)، ثم [البداية السريعة](getting-started/quick-start.md).

## البدء

### الخطوات الأولى
| الصفحة | ماذا ستفعل |
|---|---|
| [ما هو النكسي؟](getting-started/what-is-nexy.md) | تعرف على ما هو Nexy وما الذي بني عليه وما الذي تحصل عليه |
| [التثبيت](getting-started/installation.md) | قم بتثبيت uv وNexy CLI، ثم قم بإنشاء مشروعك الأول |
| [بداية سريعة](getting-started/quick-start.md) | أنشئ مشروعًا، وقم بتشغيله من خلال التحديث المباشر، ثم قم ببنائه للإنتاج |
| [البرنامج التعليمي](getting-started/tutorial.md) | أنشئ تطبيقًا للملاحظات خطوة بخطوة، وجزءًا واحدًا قابلاً للتشغيل في كل مرة |

### فهم النموذج
| الصفحة | ماذا ستفعل |
|---|---|
| [المفاهيم الأساسية](getting-started/core-concepts.md) | احصل على النموذج العقلي: المسار، الصفحة، العرض، المكون، المعالج، نقطة النهاية |
| [هيكل المشروع](getting-started/project-structure.md) | تعرف على الغرض من كل مجلد وملف في المشروع |
| [اختيار جهاز التوجيه](routing/README.md) | اختر جهاز التوجيه المستند إلى الملف أو المعياري أو المخصص |
| [اختر تنسيق العرض](views/README.md) | اختر `.nexy`، Markdown أو إطار عمل عميل للصفحة |

## البرنامج التعليمي

### الوحدة الأولى: الأساسيات
| الصفحة | ماذا ستبني |
|---|---|
| [1. إنشاء المشروع](tutorial/create-the-project.md) | قم بإنشاء مشروع الملاحظات وتشغيله في المتصفح |
| [2. الصفحات والتخطيطات](tutorial/pages-and-layouts.md) | أضف صفحة الملاحظات وقم بتغيير التخطيط حولها |
| [3. المسارات الديناميكية وواجهة برمجة التطبيقات](tutorial/dynamic-routes.md) | قم بإعطاء كل ملاحظة عنوان URL وقم بتقديم الملاحظات كـ JSON |
| [4. المكونات](tutorial/components.md) | تحويل كل ملاحظة إلى مكون `.nexy` قابل لإعادة الاستخدام |

### الوحدة الثانية: البيانات
| الصفحة | ماذا ستبني |
|---|---|
| [5. قم بتخزين الملاحظات في SQLite](tutorial/store-the-notes.md) | أضف نموذجًا وترحيلًا وبذرة، واقرأ الملاحظات من قاعدة البيانات |
| [6. إنشاء ملاحظة من النموذج](tutorial/create-a-note.md) | انشر نموذجًا إلى إجراء يحفظ الملاحظة |
| [7. إظهار أخطاء التحقق](tutorial/validation-errors.md) | ارفض ملاحظة فارغة واذكر السبب فوق النموذج |
| [8. تحرير وحذف ملاحظة](tutorial/edit-and-delete.md) | أضف النماذج التي تغير ملاحظة وتزيلها |
| [9. ترقيم الملاحظات](tutorial/paginate-the-notes.md) | عرض خمس ملاحظات في المرة الواحدة، مع الروابط بين الصفحات |

### الوحدة 3: المستخدمون
| الصفحة | ماذا ستبني |
|---|---|
| [10. قم بإنشاء حساب وتسجيل الدخول](tutorial/accounts.md) | قم بالتسجيل وتسجيل الدخول والخروج باستخدام ملف تعريف ارتباط الجلسة |
| [11. أعط كل مستخدم ملاحظاته الخاصة](tutorial/own-notes.md) | اربط كل ملاحظة بمستخدمها وقم بحماية الصفحات والإجراءات وواجهة برمجة التطبيقات |
| [12. إعادة تعيين كلمة المرور المنسية عن طريق البريد الإلكتروني](tutorial/password-reset.md) | إرسال رابط موقع عبر البريد الإلكتروني يعمل مرة واحدة لمدة ساعة |

### الوحدة الرابعة: التفاعلية
| الصفحة | ماذا ستبني |
|---|---|
| [13. ابحث في الملاحظات أثناء الكتابة](tutorial/search-the-notes.md) | قم بتصفية كل ملاحظة في المتصفح باستخدام جزيرة React |
| [14. ضع علامة على الملاحظة دون إعادة تحميل الصفحة](tutorial/tick-a-note.md) | ضع علامة على ملاحظة تم إجراؤها باستخدام نموذج يتم إرسال بضعة أسطر من JavaScript إليه |

## التوجيه

### القائم على الملف {fbr}
| الصفحة | ماذا ستفعل |
|---|---|
| [التوجيه القائم على الملف](routing/fbr/README.md) | تحويل مسار الملف إلى عنوان URL |
| [الصفحات](routing/fbr/pages/README.md) | اكتب صفحة |
| [المسارات الديناميكية](routing/fbr/pages/dynamic-routes.md) | استخدم `[slug]`، `[...path]` ومجموعات التوجيه |
| [البيانات التعريفية للصفحة](routing/fbr/pages/metadata.md) | تعيين عنوان ووصف ومشاركة صورة للصفحة {new} |
| [التخطيطات](routing/fbr/layouts/README.md) | مشاركة إطار بين الصفحات |
| [الميراث](routing/fbr/inheritance.md) | اقرأ ترتيب دقة التخطيطات والتبعيات وصفحات الخطأ |
| [وضع الخادم ووضع العميل](routing/fbr/modes.md) | `useCSR`، وما يسمح به كل وضع |
| [الارتباط والتنقل](routing/fbr/navigation/linking-and-navigating.md) | ربط الصفحات، والتنقل على العميل، والجلب المسبق |
| [كيف تعمل انتقالات الصفحة](routing/fbr/navigation/page-transitions.md) | قم بتحريك تنقلات العميل باستخدام واجهة برمجة تطبيقات View Transitions الخاصة بالمتصفح |
| [خطافات](routing/fbr/navigation/hooks.md) | اقرأ المسار والاستعلام وملفات تعريف الارتباط والجلسة |

### المعالجات والأخطاء {fbr}
| الصفحة | ماذا ستفعل |
|---|---|
| [معالجات المسار](routing/fbr/handlers/README.md) | أضف نقطة نهاية Python |
| [التحقق من الصحة والأخطاء](routing/fbr/handlers/validation-and-errors.md) | أجيب `422` و `404`، وارفع `HTTPException` |
| [WebSocket معالجات](routing/fbr/realtime/websocket.md) | التعامل مع اتصال `SOCKET` |
| [التبعيات والحراس](routing/fbr/dependencies/README.md) | قم بتشغيل `dependencies.py` قبل المعالج، ورثه |
| [ملفات الوسيطة](routing/fbr/middleware/README.md) | التفاف الطلبات مع `middleware.py`، ورثت عن طريق الدليل |
| [صفحات الخطأ](routing/fbr/errors/README.md) | أجب بأخطاء `notfound.nexy` و `errors.nexy` وJSON |
| [صفحات الخطأ لكل مجلد](routing/fbr/errors/folder-pages.md) | حالة الحافة: أخطاء من المجلدات الفرعية |

### جهاز التوجيه المعياري {modular}
وحدات التحكم والوحدات.
| الصفحة | ماذا ستفعل |
|---|---|
| [التوجيه المعياري](routing/modular/README.md) | وحدات التحكم والوحدات |
| [حقن التبعية](routing/modular/dependency-injection.md) | تحديد الخدمات ونطاقاتها والحاوية |
| [الحراس والبيانات الوصفية](routing/modular/guards-and-metadata.md) | حماية وتوثيق المسارات |
| [جهاز التوجيه المعياري مقابل NestJS](routing/modular/vs-nestjs.md) | المقارنة مع NestJS |

### تكامل جهاز التوجيه المخصص {custom}
| الصفحة | ماذا ستفعل |
|---|---|
| [التوجيه المخصص](routing/custom/README.md) | تضمين تطبيق FastAPI موجود |

## الواجهة الأمامية

### العقود المشتركة
| الصفحة | ما يحدده |
|---|---|
| [الإجراءات والملاحة](views/frontend/actions-and-navigation.md) | قم باستدعاء إجراء مكتوب، وربط الصفحات، وقراءة عنوان URL |
| [جلب البيانات في مكون](views/frontend/fetch-data.md) | `useFetch`: قراءة JSON من المسار ومشاركته وتحديثه |

### وجهات نظر نكسي
| الصفحة | ماذا ستفعل |
|---|---|
| [ملفات .nexy](views/nexy/README.md) | اكتب صفحة تحتوي على Python و Jinja2 و props |
| [المكونات](views/nexy/components.md) | استخدم `Image`، `Link`، `Audio`، `Video` و `Import` |

### الصفحات والتخطيطات في الملفات {fbr,custom}
| الصفحة | ما يحدده |
|---|---|
| [صفحات الواجهة](views/frontend/pages.md) | ملف واحد، طريق واحد: props، عرض، بيانات التعريف |
| [تخطيطات الواجهة الأمامية](views/frontend/layouts.md) | غلاف المستند والتداخل وما لا يستطيع التخطيط فعله |
| [تخطيط.nexy](views/nexy/layouts.md) | اكتب تخطيط وضع الخادم |
| [Markdown و MDX](views/nexy/markdown.md) | كتابة صفحات المحتوى |

### اختلافات الإطار
| الصفحة | ما يتغير |
|---|---|
| [React الاختلافات](views/react/differences.md) | المكونات والخطافات و `layout.tsx` {new} |
| [Vue الاختلافات](views/vue/differences.md) | SFCs، المراجع و `layout.vue` {new} |
| [Svelte الاختلافات](views/svelte/differences.md) | الرونية والمخازن و `layout.svelte` {new} |
| [Solid الاختلافات](views/solid/differences.md) | الإشارات والملحقات و `layout.tsx` {new} |
| [Preact الاختلافات](views/preact/differences.md) | السنانير والإشارات و `layout.tsx` {new} |

## التقديم

### وسائط
| الصفحة | ماذا ستقرر |
|---|---|
| [التقديم](rendering/README.md) | ما هو وضع العرض المناسب للصفحة |
| [إصلاحية القطاع الخاص](rendering/ssr.md) | تقديم الخادم، الافتراضي |
| [الجزر](rendering/islands.md) | هيدرات على الاستعلام الخامل أو المرئي أو الوسائط |

### أوضاع صفحات الملف {fbr,custom}
| الصفحة | ماذا ستقرر |
|---|---|
| [الاستخبارات والمراقبة](rendering/isr.md) | صفحات التخزين المؤقت التي لا معنى لها أثناء إعادة التحقق |
| [المسؤولية الاجتماعية للشركات](rendering/csr.md) | التوجيه من جانب العميل |

## أدلة

### النماذج والبيانات
| الصفحة | ماذا ستفعل |
|---|---|
| [الإجراءات](guides/actions.md) | قم باستدعاء دالة Python من نموذج أو دالة TypeScript مكتوبة |
| [قواعد البيانات](guides/databases.md) | اختر ORM وقم بتشغيل عمليات الترحيل |

### الأمن والنشر
| الصفحة | ماذا ستفعل |
|---|---|
| [الوسيطة والأمن](guides/middleware-and-security.md) | قم بإعداد CORS وGZip والمضيفين والجلسات الموثوقة |
| [خريطة الموقع وملف robots.txt](guides/sitemap.md) | خدمة `/sitemap.xml` و `/robots.txt` من مساراتك |
| [نشر](deployment/README.md) | بناء، حاويات وخدمة |
| [النشر على فيرسل](deployment/vercel.md) | أضف نقطة الإدخال، والتزم بإنشاء الأصول الثابتة وتخزينها مؤقتًا |
| [النشر على Dockhold](deployment/dockhold.md) | قم بتشغيل الصورة كمستخدم آخر غير الجذر، وقم بتعيين العمال والنشر من GitHub |
| [الأداء](deployment/performance.md) | قياس وضبط الإعدادات الافتراضية |

### بناء واختبار
| الصفحة | ماذا ستفعل |
|---|---|
| [Vite والتصميم](guides/frontend.md) | إعداد Vite والتصميم وبناء العميل |
| [الاختبار](guides/testing.md) | اختبار مع pytest، `TestClient` وفيتيست |

### الأدوات والمساعدة
| الصفحة | ماذا ستفعل |
|---|---|
| [شريط أدوات التطوير](guides/devtools.md) | استخدم شريط الأدوات `nexy dev`، وقم بإيقاف تشغيله |
| [القياس عن بعد](guides/telemetry.md) | تعرف على ما يسجله Nexy، وقم بإيقاف تشغيله، وأرسل الأحداث إلى جامعك الخاص |
| [التصحيح](guides/debugging.md) | توقف في رمز الخادم الخاص بك باستخدام `breakpoint()` أو VS Code |
| [وكلاء الترميز](guides/ai-agents.md) | أعط Claude Code، Codex و OpenCode قواعد مشروعك |
| [تثبيت الوحدات](guides/install-modules.md) | تثبيت الوحدات وترقيتها وتثبيتها من السجل |
| [نشر الوحدات](guides/publish-modules.md) | التحقق من صحة إصدار وحدة واحدة وإنشائها وتحميلها |
| [استكشاف الأخطاء وإصلاحها](guides/troubleshooting.md) | إصلاح المشاكل الأولى التي يواجهها الناس |

## قواعد البيانات

### قواعد بيانات SQL
| الصفحة | ماذا ستفعل |
|---|---|
| [SQLite](databases/sqlite.md) | استخدم ملفًا واحدًا، بدون خادم: المحرك والبراغمات والترحيلات والاختبارات |
| [PostgreSQL](databases/postgresql.md) | تواصل مع psycopg، واستخدم JSONB، والمصفوفات، والبحث، والرسائل |
| [نيون](databases/neon.md) | استخدم بدون خادم PostgreSQL: المضيف المجمع والتعليق التلقائي والفروع |
| [ماي إس كيو إل و ماريا دي بي](databases/mysql-mariadb.md) | تواصل مع pymysql، استخدم utf8mb4، upserts والبحث عن النص الكامل |

## قادم من

نفس المهام المكتوبة في الإطار الذي تعرفه ثم في Nexy.

### نظرة عامة
| الصفحة | ماذا ستفعل |
|---|---|
| [قادمة من إطار آخر](getting-started/coming-from-other-frameworks.md) | ترجمة FastAPI، Next.js والتعبير عن العادات إلى Nexy |

### Python الأطر {fbr}
| الصفحة | ماذا ستفعل |
|---|---|
| [من FastAPI](coming-from/fastapi.md) | احتفظ بكود FastAPI الخاص بك: فقط `@app.get` يصبح ملفًا |
| [من Flask](coming-from/flask.md) | قم بتحويل طرق العرض والمخططات والقوالب والنماذج إلى مسارات Nexy |
| [من Django](coming-from/django.md) | خريطة طرق العرض والقوالب والنماذج والنماذج والإعدادات إلى Nexy |

### JavaScript الواجهات الخلفية {fbr}
| الصفحة | ماذا ستفعل |
|---|---|
| [من اكسبرس](coming-from/express.md) | ترجمة المسارات والبرامج الوسيطة و `req`/`res` إلى معالجات Python |
| [من فاستيفاي](coming-from/fastify.md) | تحويل المخططات والمكونات الإضافية والخطافات إلى نماذج ومجلدات وملفات |
| [من إليسيا](coming-from/elysia.md) | قم بتعيين مخططات `t` والحراس وعدن إلى Pydantic والإجراءات المكتوبة |
| [من هونو](coming-from/hono.md) | قم بتعيين المسارات والبرامج الوسيطة والعميل `hc` إلى Nexy |

### أطر عمل Fullstack {fbr}
| الصفحة | ماذا ستفعل |
|---|---|
| [من Next.js](coming-from/nextjs.md) | احتفظ بصفحاتك React وانقل رمز الخادم إلى Python |
| [من Remix](coming-from/remix.md) | قم بتحويل أدوات التحميل والإجراءات إلى Python معالجات وإجراءات |
| [من نوكست](coming-from/nuxt.md) | احتفظ بصفحاتك Vue وانقل `server/` إلى Python |
| [من سفيلتكيت](coming-from/sveltekit.md) | احتفظ بصفحاتك Svelte وانقل التحميلات والإجراءات والربطات إلى Python |
| [من Astro](coming-from/astro.md) | اكتب Astro صفحة على شكل `.nexy` صفحة، بنفس الجزر |
| [من لارافيل](coming-from/laravel.md) | قم بتعيين المسارات ووحدات التحكم وBlade وEloquent وقوائم الانتظار إلى Nexy |
| [من روبي أون ريلز](coming-from/rails.md) | قم بتعيين المسارات ووحدات التحكم وERB وActive Record والوظائف إلى Nexy |

### أطر التحكم {modular}
| الصفحة | ماذا ستفعل |
|---|---|
| [من NestJS](coming-from/nestjs.md) | انقل وحدات التحكم والوحدات والموفرين والحراس إلى جهاز التوجيه المعياري |
| [من التمهيد الربيعي](coming-from/spring-boot.md) | انقل وحدات التحكم والخدمات والمرشحات إلى جهاز التوجيه المعياري |

## مرجع

### الأوامر والتكوين
| الصفحة | ما يسرد |
|---|---|
| [سطر الأوامر](reference/cli.md) | الأوامر والأعلام والمطالبات ورموز الخروج |
| [التكوين](reference/config.md) | كل `nexyconfig.py` الحقل والافتراضي الخاص به |

### Python واجهة برمجة التطبيقات والأخطاء
| الصفحة | ما يسرد |
|---|---|
| [Python واجهة برمجة التطبيقات](reference/python-api.md) | كل اسم يصدره Nexy، حسب الوحدة |
| [الاستثناءات والأخطاء](reference/exceptions.md) | كل فشل وحالته والملف الذي يجيب عليه |

### اصطلاحات الملف {fbr,custom}
| الصفحة | ماذا ستفعل |
|---|---|
| [اصطلاحات الملف](reference/file-conventions.md) | الملفات المحجوزة وقواعد التوجيه |

### الاتفاقيات والمفاهيم
| الصفحة | ماذا ستفعل |
|---|---|
| [معجم](reference/glossary.md) | الكلمات التي تستخدمها هذه المستندات |
| [الأمن](reference/security.md) | طوابق الإصدار، والقواعد التي يتبعها Nexy، وعمليات التدقيق |

## التخطيط
```text
docs/
├─ README.md
├─ getting-started/     what is Nexy, installation, quick start, tutorial, core concepts,
│                       project structure, how Nexy works, migration
├─ coming-from/         one page per framework: FastAPI, Django, Express, Next.js...
├─ databases/           one page per database: SQLite, PostgreSQL, Neon, MySQL
├─ routing/             FBR Router, Modular Router, Custom Router
│  ├─ fbr/              file-based routing
│  │  ├─ modes.md       server mode and client mode
│  │  ├─ inheritance.md layouts, dependencies, error pages
│  │  ├─ pages/         pages, dynamic routes, route groups, metadata
│  │  ├─ layouts/       layout resolution, layout.tsx, layout.vue, layout.svelte
│  │  ├─ handlers/      .py route handlers, validation and errors
│  │  ├─ dependencies/  dependencies.py, guards
│  │  ├─ middleware/    middleware.py
│  │  ├─ errors/        not-found and error pages
│  │  ├─ navigation/    links, hooks
│  │  └─ realtime/    WebSocket
│  ├─ modular/          controllers, injection, guards, NestJS comparison
│  └─ custom/           include an existing FastAPI router
├─ rendering/           SSR, ISR, CSR, islands
├─ views/               choose a format, one page per client framework
│  ├─ frontend/         the four contracts every framework shares
│  └─ nexy/             .nexy files, components, layouts, Markdown and MDX
├─ guides/              actions, i18n, databases, middleware, frontend, testing
├─ deployment/          deploy, performance
└─ reference/           CLI, config, Python API, exceptions, file conventions, glossary,
                        security, agents
```

## متقدم

### متقدم {advanced}

| الصفحة | ماذا ستفعل |
|---|---|
| [كيف يعمل نيكسي](getting-started/how-nexy-works.md) | تعرف على ما يحدث بين الملف والصفحة، وما يتركه لك Nexy |
| [الترقية إلى 2.2](getting-started/upgrading.md) | الهجرة من 2.1 إلى 2.2 |
| [التدويل (i18n)](guides/i18n.md) | أضف الترجمات مع اختيارك للمكتبة |
| [وصفات](guides/recipes.md) | أمثلة وأنماط، وليس البرنامج التعليمي |

*هذه الصفحات ليست جزءًا من مسار القراءة الافتراضي. يتيح لك رابط "جميع الوثائق" رؤية كل شيء.*
