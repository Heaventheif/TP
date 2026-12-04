#!/usr/bin/env bash
# تحقق خطوة كامل: إيقاف daemons (منع OOM على 4GB) ثم بناء + اختبارات + lint + حدود الطبقات
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
cd "$R"
"$R/scripts/gradle.sh" --stop >/dev/null 2>&1 || true
"$R/scripts/gradle.sh" assembleDebug testDebugUnitTest lintDebug
python3 tools/check_boundaries.py
