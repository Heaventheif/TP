#!/usr/bin/env python3
"""(بند 2) نقل ui/ إلى نموذج العرض UiMedia بدل MediaEntity.

كل استبدال يطابق مرة واحدة بالضبط وإلا يفشل السكربت — لا استبدال صامت.
"""
import sys

R = "/home/z/my-project"


def patch(path, pairs, count_check=True):
    with open(f"{R}/{path}", encoding="utf-8") as fh:
        text = fh.read()
    for old, new in pairs:
        n = text.count(old)
        if count_check and n != 1:
            print(f"FAIL: {path}: النمط طابق {n} مرة (المتوقع 1):\n---\n{old[:120]}\n---")
            sys.exit(1)
        text = text.replace(old, new)
    with open(f"{R}/{path}", "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"OK: {path}")


ENTITY_COPY = "key, type, uri, displayName, artist, sortKey, searchKey, durationMs, " \
    "sizeBytes, dateModifiedSec, mime, volume, source, folderPath, contentHash, " \
    "dupKey, available"

# ————— 1) LibraryViewModel: الإسقاطان + تدفقات بنموذج العرض —————
patch("app/src/main/java/app/player/ui/library/LibraryViewModel.kt", [
    ("import app.player.data.db.MediaEntity\n",
     "import app.player.data.db.MediaEntity\nimport app.player.core.model.UiMedia\n"),
    ("""    ): Flow<List<Pair<MediaEntity, Int>>> =
        libraryRepo.libraryFlow(type, sort, asc, query, folder = folder, volume = volume)
            .map { l ->
                if (showCopies) l.map { it to 1 }
                else l.groupBy { it.contentHash ?: it.key }
                    .map { g -> g.value.first() to g.value.size }
            }
            .flowOn(Dispatchers.Default)""",
     f"""    ): Flow<List<Pair<UiMedia, Int>>> =
        libraryRepo.libraryFlow(type, sort, asc, query, folder = folder, volume = volume)
            .map {{ l ->
                if (showCopies) l.map {{ it.toUiMedia() to 1 }}
                else l.groupBy {{ it.contentHash ?: it.key }}
                    .map {{ g -> g.value.first().toUiMedia() to g.value.size }}
            }}
            .flowOn(Dispatchers.Default)"""),
    ("""    suspend fun folderItems(
        type: Int, sort: SortField, asc: Boolean, folder: String, volume: String?
    ): List<MediaEntity> = libraryRepo.libraryNow(type, sort, asc, null, folder, volume = volume)""",
     """    suspend fun folderItems(
        type: Int, sort: SortField, asc: Boolean, folder: String, volume: String?
    ): List<UiMedia> = libraryRepo.libraryNow(type, sort, asc, null, folder, volume = volume)
        .map { it.toUiMedia() }"""),
])
with open(f"{R}/app/src/main/java/app/player/ui/library/LibraryViewModel.kt", "a", encoding="utf-8") as fh:
    fh.write(f"""
/**
 * (بند 2 — نماذج العرض) الإسقاطان هنا في طبقة ViewModel: كامل الحقول في الاتجاهين.
 * الواجهة (الشاشات والمكونات) ترى UiMedia فقط، وحدود playback/domain تحول عبر toEntity.
 */
fun MediaEntity.toUiMedia(): UiMedia = UiMedia({ENTITY_COPY})

fun UiMedia.toEntity(): MediaEntity = MediaEntity({ENTITY_COPY})
""")
print("OK: LibraryViewModel.kt (أُلحق الإسقاطان)")

# ————— 2) ThumbLoader: تحميل بنموذج العرض —————
patch("app/src/main/java/app/player/data/source/ThumbLoader.kt", [
    ("    private fun loadInternal(item: MediaEntity, px: Int): Bitmap? {",
     f"""    /** (بند 2) نموذج العرض من الواجهة — تحويل داخلي ثم نفس المسار */
    suspend fun load(item: UiMedia, px: Int): Bitmap? = load(item.toMediaEntity(), px)

    private fun UiMedia.toMediaEntity(): MediaEntity = MediaEntity({ENTITY_COPY})

    private fun loadInternal(item: MediaEntity, px: Int): Bitmap? {{"""),
])
with open(f"{R}/app/src/main/java/app/player/data/source/ThumbLoader.kt", encoding="utf-8") as fh:
    t = fh.read()
if "import app.player.core.model.UiMedia" not in t:
    t = t.replace("import app.player.data.db.MediaEntity",
                  "import app.player.data.db.MediaEntity\nimport app.player.core.model.UiMedia")
    with open(f"{R}/app/src/main/java/app/player/data/source/ThumbLoader.kt", "w", encoding="utf-8") as fh:
        fh.write(t)
print("OK: ThumbLoader.kt")

# ————— 3) Common.kt —————
patch("app/src/main/java/app/player/ui/common/Common.kt", [
    ("import app.player.data.db.MediaEntity", "import app.player.core.model.UiMedia"),
    ("fun rememberThumb(item: MediaEntity?, px: Int)", "fun rememberThumb(item: UiMedia?, px: Int)"),
    ("    item: MediaEntity?,", "    item: UiMedia?,"),
    ("    entity: MediaEntity,", "    entity: UiMedia,"),
])

# ————— 4) Sheets.kt —————
patch("app/src/main/java/app/player/ui/common/Sheets.kt", [
    ("import app.player.data.db.MediaEntity",
     "import app.player.core.model.UiMedia\n"
     "import app.player.ui.library.toEntity\n"
     "import app.player.ui.library.toUiMedia"),
    ("    entity: MediaEntity,", "    entity: UiMedia,"),
    ("fun FileInfoDialog(entity: MediaEntity, onDismiss: () -> Unit)",
     "fun FileInfoDialog(entity: UiMedia, onDismiss: () -> Unit)"),
    ("var copies by remember { mutableStateOf<List<MediaEntity>>(emptyList()) }",
     "var copies by remember { mutableStateOf<List<UiMedia>>(emptyList()) }"),
    ("copies = suspendCatching { container.libraryRepo.dupGroup(entity) }.getOrDefault(emptyList())",
     "copies = suspendCatching { container.libraryRepo.dupGroup(entity.toEntity())"
     ".map { it.toUiMedia() } }.getOrDefault(emptyList())"),
])

# ————— 5) AppRoot: الاسم المستعار صار UiMedia —————
patch("app/src/main/java/app/player/ui/AppRoot.kt", [
    ("import app.player.data.db.MediaEntity", "import app.player.core.model.UiMedia"),
    ("""/**
 * (المرحلة 2) تسمية بديلة لكيان المكتبة تُستخدم في NavContext/Destination —
 * لا تضيف استثناء حدودي جديداً (AppRoot أصلاً يستورد MediaEntity ضمن خط
 * الأساس المجمّد). الاستبدال الكامل بنموذج UI مستقل مؤجل للقياس (الخطة 3.1-3).
 */
typealias MediaItem = MediaEntity""",
     """/**
 * (بند 2 — نماذج العرض) اسم العرض للكيان في NavContext/Destination: صار
 * [UiMedia] من core/model بعد أن كان MediaEntity عبر خط الأساس المجمّد —
 * الواجهة كلها بلا استيراد data.db الآن (الاستثناءات المتبقية في خط الأساس
 * لطبقة ViewModels والمخازن فقط).
 */
typealias MediaItem = UiMedia"""),
])

# ————— 6) MediaItemActions: التحويل عند حدود domain/playback —————
patch("app/src/main/java/app/player/ui/MediaItemActions.kt", [
    ("import app.player.playback.client.PlayerConnection",
     "import app.player.playback.client.PlayerConnection\n"
     "import app.player.ui.library.toEntity\n"
     "import app.player.ui.library.toUiMedia"),
    ("when (val outcome = mediaActions.delete(entity))",
     "when (val outcome = mediaActions.delete(entity.toEntity()))"),
    ("when (val outcome = mediaActions.rename(entity, newName, isRetry))",
     "when (val outcome = mediaActions.rename(entity.toEntity(), newName, isRetry))"),
    ("val intent = mediaActions.shareIntent(entity) ?: return",
     "val intent = mediaActions.shareIntent(entity.toEntity()) ?: return"),
    ("if (entity != null) performRename(entity, name, isRetry = true)",
     "if (entity != null) performRename(entity.toUiMedia(), name, isRetry = true)"),
])

# ————— 7) HistoryViewModel: صفوف السجل بنموذج العرض —————
patch("app/src/main/java/app/player/ui/history/HistoryViewModel.kt", [
    ("""import app.player.data.db.HistoryEntry
import app.player.data.repo.LibraryRepo
import app.player.data.repo.PlaybackStateRepo
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn""",
     """import app.player.core.model.UiHistoryEntry
import app.player.data.repo.LibraryRepo
import app.player.data.repo.PlaybackStateRepo
import app.player.ui.library.toUiMedia
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn"""),
    ("""    val entries: StateFlow<List<HistoryEntry>> = libraryRepo.historyFlow()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())""",
     """    /** (بند 2) صفوف السجل بنموذج العرض — الواجهة بلا data.db */
    val entries: StateFlow<List<UiHistoryEntry>> = libraryRepo.historyFlow()
        .map { list -> list.map { UiHistoryEntry(it.media.toUiMedia(), it.lastPlayedAt) } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())"""),
])

# ————— 8) HistoryScreen —————
patch("app/src/main/java/app/player/ui/history/HistoryScreen.kt", [
    ("import app.player.data.db.MediaEntity",
     "import app.player.core.model.UiHistoryEntry\nimport app.player.core.model.UiMedia\n"
     "import app.player.ui.library.toEntity"),
    ("    onDelete: (MediaEntity) -> Unit = {},", "    onDelete: (UiMedia) -> Unit = {},"),
    ("    onShare: (MediaEntity) -> Unit = {},", "    onShare: (UiMedia) -> Unit = {},"),
    ("    onRename: (MediaEntity) -> Unit = {}", "    onRename: (UiMedia) -> Unit = {}"),
    ("    var sheetItem by remember { mutableStateOf<MediaEntity?>(null) }",
     "    var sheetItem by remember { mutableStateOf<UiMedia?>(null) }"),
    ("    var infoItem by remember { mutableStateOf<MediaEntity?>(null) }",
     "    var infoItem by remember { mutableStateOf<UiMedia?>(null) }"),
    ("    fun playFrom(entity: MediaEntity, startOver: Boolean = false) {",
     "    fun playFrom(entity: UiMedia, startOver: Boolean = false) {"),
    ("            val items = entries.map { it.media }",
     "            val items = entries.map { it.media.toEntity() }"),
])

# ————— 9) AudioPlayerScreen —————
patch("app/src/main/java/app/player/ui/audio/AudioPlayerScreen.kt", [
    ("import app.player.data.db.MediaEntity",
     "import app.player.core.model.UiMedia\nimport app.player.ui.library.toUiMedia"),
    ("    var entity by remember { mutableStateOf<MediaEntity?>(null) }",
     "    var entity by remember { mutableStateOf<UiMedia?>(null) }"),
    ("        entity = currentKey?.let { container.libraryRepo.byKey(it) }",
     "        entity = currentKey?.let { container.libraryRepo.byKey(it)?.toUiMedia() }"),
])

# ————— 10) LibraryScreen —————
patch("app/src/main/java/app/player/ui/library/LibraryScreen.kt", [
    ("import app.player.data.db.MediaEntity", "import app.player.core.model.UiMedia"),
    ("""    onDelete: (MediaEntity) -> Unit,
    onShare: (MediaEntity) -> Unit,
    onRename: (MediaEntity) -> Unit,""",
     """    onDelete: (UiMedia) -> Unit,
    onShare: (UiMedia) -> Unit,
    onRename: (UiMedia) -> Unit,"""),
    ("    val displayItems: List<Pair<MediaEntity, Int>> = list ?: emptyList()",
     "    val displayItems: List<Pair<UiMedia, Int>> = list ?: emptyList()"),
    ("            val items: List<MediaEntity>", "            val items: List<UiMedia>"),
    ("            conn.playItems(items, startIndex, tag, startOver)",
     "            conn.playItems(items.map { it.toEntity() }, startIndex, tag, startOver)"),
    ("    fun playEntity(entity: MediaEntity, startOver: Boolean = false) {",
     "    fun playEntity(entity: UiMedia, startOver: Boolean = false) {"),
    ("                scope.launch { conn.playNext(entity) }",
     "                scope.launch { conn.playNext(entity.toEntity()) }"),
])
