#!/usr/bin/env python3
"""إضافة استيرادات امتدادات الترجمة (PlayerConnectionSubtitles.kt) إلى مواضع الاستدعاء.

كل ملف يستعمل امتداداً من (attachSubtitleFile, attachAndSelectSubtitle,
attachExternalSubtitle, setExternalVisible, clearExternalSubtitle, attachSubtitle,
setSubtitleDelay, externalSubs, externalName, externalVisible, subDelayUs) يحتاج
استيراده صراحة بعد أن صار امتداداً بدل عضواً.
"""
import re

NAMES = [
    "attachSubtitleFile", "attachAndSelectSubtitle", "attachExternalSubtitle",
    "setExternalVisible", "clearExternalSubtitle", "attachSubtitle",
    "setSubtitleDelay", "externalSubs", "externalName", "externalVisible",
    "subDelayUs",
]
FILES = [
    "app/src/main/java/app/player/ui/video/OnlineSubtitleSheet.kt",
    "app/src/main/java/app/player/ui/video/SubtitleOverlaySync.kt",
    "app/src/main/java/app/player/ui/video/VideoPlayerScreen.kt",
    "app/src/main/java/app/player/ui/video/VideoTrackSheets.kt",
]
ANCHOR = "import app.player.playback.client.PlayerConnection"

for path in FILES:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    used = [n for n in NAMES if re.search(rf"\.{n}\b", text)]
    missing = [
        f"import app.player.playback.client.{n}"
        for n in used
        if f"import app.player.playback.client.{n}\n" not in text
    ]
    if not missing:
        print(f"OK: {path}: لا شيء ناقص")
        continue
    assert ANCHOR + "\n" in text, f"مفصل الاستيراد غير موجود في {path}"
    text = text.replace(ANCHOR + "\n", ANCHOR + "\n" + "\n".join(missing) + "\n")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"OK: {path}: أُضيف {len(missing)} استيراداً ({', '.join(missing)})")
