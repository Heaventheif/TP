# PROGRESS — جولة إعادة إعمار fs-media 1.7.8 (R2)

> يُحدَّث بعد كل خطوة. عند بدء جلسة جديدة: اقرأ هذا الملف أولاً ثم طابق جدول السجل أدناه مع `temp_project/patches/`.

## الحالة العامة
- **المرحلة الحالية:** إعداد البيئة ثم البند 0 (التحقق من البناء).
- **المستودع المحلي:** `/home/z/my-project` (فرع العمل `work/refactor-r2`، الجذر النظيف `e9b9a57`).
- **هذا الفرع (TP `work/refactor-r2`):** نسخة احتياطية تحت `temp_project/` — PROGRESS + باتشات git + سكربتات + بيان الأساس.
- **النتائج النهائية:** تُرفع على فرع TP `results-r2` عند نهاية الجولة.

## طريقة الاستعادة (عند فقدان البيئة)
1. فك ضغط الأرشيف الأصلي `fs-media-1.7.8.zip` (بحوزة المستخدم، وفي `upload/`) إلى `/home/z/my-project`.
2. تحقق من سلامة الأساس: `sha256sum -c temp_project/baseline/MANIFEST-sha256.txt` (من جذر المشروع).
3. `git init && git add -A && git commit -m "baseline"` ثم `git am temp_project/patches/*.patch` بترتيب أرقامها.
4. أعد البيئة: `bash temp_project/scripts/setup_env.sh` (JDK21 + SDK) — راجع ملاحظات المنصات أدناه.
5. `bash temp_project/scripts/verify_step.sh` = بناء + اختبارات + lint + check_boundaries.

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

## البنود المتبقية (بالترتيب)
0. بناء + اختبارات + lint + check_boundaries وإصلاح أي خلل (إلزامي أولاً).
1. تفكيك AppRoot(688)/LibraryScreen(600)/PlayerConnection(600) — لا ملف فوق ~400 سطر ولا composable فوق ~150.
2. UiMedia في core/model + mappers في ViewModel — تقليص boundary_baseline (29 الآن).
3. نقل PlaybackService وPipActionReceiver إلى service/ (move_services.py جاهز).
4. اختبارات JVM: قرارات AppRoot المستخرجة، mappers، TranscodeFailureReason، SaveQueue+ResumeTracker (حفظ ثم Delete).
5. lint-baseline: UnsafeOptInUsageError ثم LocalContextGetResourceValueCall ثم UseKtx (updateLintBaseline بعد كل نوع — لا يكبر أبداً).
7. تحقق SHA: actions في build.yml مقابل الوسوم الرسمية + distributionSha256Sum مقابل gradle.org.
- البند 6 (الخصوصية) ينتظر موافقة المستخدم الصريحة — لا تنفّذ.

## قواعد إلزامية (مختصرة)
1. assembleDebug + testDebugUnitTest + lintDebug ثم check_boundaries قبل كل commit — كله أخضر أولاً.
2. بند صغير واحد لكل commit مستقل برسالة واضحة على فرع العمل.
3. refactor فقط — لا سلوك ظاهري جديد.
4. لا تخمين hashes/إصدارات — إن تعذّر التحقق: TODO + ذكر في التقرير.
5. tools/boundary_baseline.txt لا يكبر أبداً — --regen فقط بعد تقليص فعلي.
6. لا تعديل Migrations منشورة (1→2 … 4→5) — MigrationsTest يستهدف الإصدار 5 (مؤكد: runMigrationsAndValidate(..., 5, ..., MIGRATION_4_5)).
7. التعليقات بالعربية — أرقام التذاكر في CHANGELOG.md فقط.

## فخاخ معروفة (لا تكرّرها)
- media3 1.5.1: لا `SessionError` (وافد 1.6) — `SessionResult.RESULT_ERROR_*`.
- `isTrusted` ≠ تطبيقي — `controller.uid == Process.myUid()` (isOwnApp).
- لا `runCatching` حول suspend — `suspendCatching` من AppLog.kt.
- onPlaybackResumption يرفض متحكم الواجهة فوراً — **لا تُلغِ هذا الرفض**.
- لا http خارجي — ServerEndpoint يفرض https — لا cleartext.
- lint: WrongConstant على باني SessionResult في 1.5.1 = إيجابي كاذب معروف — كبت محلي مُعلَّل + حذف مدخليه القديمين من lint-baseline (كما في الجولة السابقة).
- الرموز المطلوب تأكيد ترجمتها صراحةً (بند 0): ServiceControlPolicy.kt وUiControllerTracker (داخله س57) وOneShotSessionCommand.kt وSaveQueue.kt وTranscodeFailureReason.kt (+اختباراتها الثلاثة) — كلها موجودة في الأساس.
