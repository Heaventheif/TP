# PROGRESS — جولة إعادة إعمار fs-media 1.7.8 (R2)

> يُحدَّث بعد كل خطوة. عند بدء جلسة جديدة: اقرأ هذا الملف أولاً ثم طابق جدول السجل أدناه مع `temp_project/patches/`.

## الحالة العامة
- **المرحلة الحالية:** البند 0 **مكتمل وأخضر** (2m37s: assembleDebug+test+lint+حدود) — البند 1 (تفكيك الملفات الكبيرة) هو التالي.
- **المستودع المحلي:** `/home/z/my-project` (فرع العمل `work/refactor-r2`: e9b9a57 ← 8cb831e ← ab7fd06 ← c176861 ← 9939303 باتشات).
- **استراتيجية النسخ الاحتياطي (بعد التدوير الثالث):**
  1. git المحلي هو المستودع الرئيسي — **كل أداة وباتش يُلتزم فيه فوراً** (`.git` نجا من التدويرات الثلاث كلها).
  2. TP = نسخة احتياطية خارجية تحت `temp_project/` — يُرفع بعد كل إنجاز **بلا طلب إذن** (مستودع مؤقت عام).
  3. **بعد كل دفعة إلى TP: تشغيل `scripts/tp_verify.sh` إلزامي** (يجلب كل ملف ويعيد المقارنة).

## طريقة الاستعادة (عند فقدان البيئة)
1. فك ضغط الأرشيف الأصلي `fs-media-1.7.8.zip` (بحوزة المستخدم، وفي `upload/`) إلى `/home/z/my-project` (مع الإبقاء على `.git` إن وجد).
2. اجلب `temp_project/` من فرع TP `work/refactor-r2`.
3. تحقق من سلامة الأساس (**الطريقة الجديدة — لا بيان منقول يدوياً**):
   `git init && git add -A && git commit -m baseline` ثم
   `python3 temp_project/scripts/gen_manifest.py HEAD > /tmp/m.txt && sha256sum /tmp/m.txt`
   وقارن السطر مع المرساة في `temp_project/baseline/MANIFEST-ANCHOR.txt`
   (درس التدوير الثالث: نقل 193 سطر hex يدوياً عبر المحادثة أخطأ 3 مرات في 3 دفعات).
4. طبّق الباتشات: `git am temp_project/patches/*.patch` بترتيب أرقامها.
5. أعد البيئة: `bash temp_project/scripts/setup_env.sh` (JDK21 + SDK) — راجع ملاحظات المنصات أدناه.
6. `bash temp_project/scripts/verify_step.sh` = بناء + اختبارات + lint + check_boundaries.

## ملاحظات البيئة (مهمة — اكتُشفت بالتجربة)
- منصة API 37 صارت بحزم فرعية: `platforms;android-37.0` و`37.1` و`37.2` — لا يوجد `platforms;android-37` مجرداً. compileSdk=37 (int) — إن رفضها AGP جرّب تثبيت 37.0/37.2 كليهما (السكربت يثبتهما).
- JDK: Temurin 21 كامل في `.gradle/jdk` (جافا النظام JRE بلا javac).
- `local.properties` يكتبه setup_env.sh (sdk.dir=.gradle/sdk).
- الذاكرة 4GB: gradle.sh يضبط GRADLE_USER_HOME=.gradle/user-home؛ verify_step.sh يوقف daemons قبل كل خطوة.
- إعدادات gradle.properties مضبوطة أصلاً للبيئة (workers.max=2، kotlin daemon 768m) — لا تغيّرها.

## سجل الخطوات (يُحدَّث مع كل commit — رقم الباتش = رقم commit التسلسلي)
| # | البند | commit محلي | باتش TP | الحالة |
|---|------|-------------|---------|--------|
| 0 | جذر نظيف: استيراد 1.7.8 كما رُفع | e9b9a57 | (الأساس ليس باتشاً) | تم |
| - | أدوات الجولة (سكربتات+بيان+PROGRESS) | ff5829c | 0001 | تم |
| - | مرساة البيان + tp_verify | 8cb831e | 0001 | تم |
| 0 | بصمات التحقق لـ10 مكونات (تدقيق مزدوج المصدر) | ab7fd06 | 0002 | تم |
| 0 | كبت WrongConstant الكاذب + حذف مدخلَي baseline | c176861 | 0003 | تم |

## ما أُصلح في البند 0 (تفاصيل)
- verification-metadata.xml: +17 بصمة لـ10 مكونات buildscript/ksp/lint classpath — كل بصمة تطابقت بين كاش Gradle المحلي وتنزيل مستقل من repo.maven.apache.org قبل الإدراج (fix_verification.py + fix_loop.sh)‏.
- PlaybackService.kt: ‏@Suppress("WrongConstant") على onCustomCommand وrunPlayerAction — إيجابي كاذب (لينت يقارن بثوابت SessionError الوافدة 1.6).
- lint-baseline.xml: حُذف مدخلا WrongConstant القديمان (لا يعودان مطابقَين بعد الكبت) — البقية: 7 أخطاء مجمّدة، بلا WrongConstant.
- البيانات: BUILD SUCCESSFUL 2m37s + BOUNDARY PASS (29 استثناءً كما هو) — بلا أي تغيير سلوكي.

## البنود المتبقية (بالترتيب)
1. تفكيك AppRoot(688)/LibraryScreen(600)/PlayerConnection(600) — لا ملف فوق ~400 سطر ولا composable فوق ~150.
2. UiMedia في core/model + mappers في ViewModel — تقليص boundary_baseline (29 الآن). `scripts/apply_uimedia.py` مستعاد من tool-results (صالح نحوياً).
3. نقل PlaybackService وPipActionReceiver إلى service/ — **move_services.py فُقد في التدوير الثالث ويجب إعادة كتابته** (منطقه معروف: OLD_PKG playback → NEW_PKG service + تحديث AndroidManifest/imports/اختبارات/proguard).
4. اختبارات JVM: قرارات AppRoot المستخرجة، mappers، TranscodeFailureReason، SaveQueue+ResumeTracker (حفظ ثم Delete).
5. lint-baseline: UnsafeOptInUsageError ثم LocalContextGetResourceValueCall ثم UseKtx (updateLintBaseline بعد كل نوع — لا يكبر أبداً).
7. تحقق SHA: actions في build.yml مقابل الوسوم الرسمية + distributionSha256Sum مقابل gradle.org.
- البند 6 (الخصوصية) ينتظر موافقة المستخدم الصريحة — لا تنفّذ.
- تقرير الجولة السابقة الكامل فُقد في التدوير الثالث — الحقائق الجوهرية محفوظة هنا.

## قواعد إلزامية (مختصرة)
1. assembleDebug + testDebugUnitTest + lintDebug ثم check_boundaries قبل كل commit — كله أخضر أولاً.
2. بند صغير واحد لكل commit مستقل برسالة واضحة على فرع العمل.
3. refactor فقط — لا سلوك ظاهري جديد.
4. لا تخمين hashes/إصدارات — إن تعذّر التحقق: TODO + ذكر في التقرير.
5. tools/boundary_baseline.txt لا يكبر أبداً — --regen فقط بعد تقليص فعلي.
6. لا تعديل Migrations منشورة (1→2 … 4→5) — MigrationsTest يستهدف الإصدار 5 (مؤكد: runMigrationsAndValidate(..., 5, ..., MIGRATION_4_5)).
7. التعليقات بالعربية — أرقام التذاكر في CHANGELOG.md فقط.
8. **الرفع إلى TP بلا إذن وبلا انتظار** — ثم `tp_verify.sh` فوراً.

## فخاخ معروفة (لا تكرّرها)
- **لا تنقل بيانات hex/هاشات كبيرة يدوياً عبر المحادثة** — ولِّدها بسكربت وتحقق بمرساة واحدة (الدرس الأغلى).
- media3 1.5.1: لا `SessionError` (وافد 1.6) — `SessionResult.RESULT_ERROR_*`.
- `isTrusted` ≠ تطبيقي — `controller.uid == Process.myUid()` (isOwnApp).
- لا `runCatching` حول suspend — `suspendCatching` من AppLog.kt.
- onPlaybackResumption يرفض متحكم الواجهة فوراً — **لا تُلغِ هذا الرفض**.
- لا http خارجي — ServerEndpoint يفرض https — لا cleartext.
- lint: WrongConstant على باني SessionResult في 1.5.1 = إيجابي كاذب معروف — كبت محلي مُعلَّل + حذف مدخليه القديمين من lint-baseline (كما في الجولة السابقة).
- الرموز المطلوب تأكيد ترجمتها صراحةً (بند 0): ServiceControlPolicy.kt وUiControllerTracker (داخله س57) وOneShotSessionCommand.kt وSaveQueue.kt وTranscodeFailureReason.kt (+اختباراتها الثلاثة) — كلها موجودة في الأساس.
- عند التدوير: الشجرة تُستخرج بأوضاع 755 — `git config core.fileMode false` يزيل الضجيج، والفحص الحقيقي بـ blob hashes أو gen_manifest.py.
