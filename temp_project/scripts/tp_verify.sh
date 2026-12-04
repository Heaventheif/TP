#!/usr/bin/env bash
# التحقق ذهاباً وإياباً من محتوى TP: يجلب كل ملف من raw.githubusercontent ويقارنه بالنظير المحلي.
# الاستخدام: bash tp_verify.sh [branch]
# القاعدة: كل دفعة بعد push_files يجب أن تمر عبر هذا السكربت — لا استثناءات.
# عند إضافة ملفات جديدة إلى temp_project/ أضفها للقائمة أدناه.
set -u
BR="${1:-work/refactor-r2}"
BASE="https://raw.githubusercontent.com/Heaventheif/TP/$BR/temp_project"
cd "$(dirname "$0")/.." || exit 1
FAIL=0
check() { # <path-in-temp_project> <local-path>
  local remote local_
  remote="$1"; local_="$2"
  if curl -sfL "$BASE/$remote" -o /tmp/_tpcheck; then
    if diff -q /tmp/_tpcheck "$local_" >/dev/null 2>&1; then
      echo "OK      $remote"
    else
      echo "DIFFERS $remote"
      FAIL=$((FAIL+1))
    fi
  else
    echo "MISSING-REMOTE $remote"
    FAIL=$((FAIL+1))
  fi
}
# ---- قائمة ملفات temp_project/ ----
check "PROGRESS.md" ".patches/PROGRESS.md"
check "baseline/MANIFEST-ANCHOR.txt" ".patches/baseline/MANIFEST-ANCHOR.txt"
check "baseline/MANIFEST-sha256.txt" ".patches/baseline/MANIFEST-stub.txt"
check "scripts/gen_manifest.py" "scripts/gen_manifest.py"
check "scripts/setup_env.sh" "scripts/setup_env.sh"
check "scripts/gradle.sh" "scripts/gradle.sh"
check "scripts/verify_step.sh" "scripts/verify_step.sh"
check "scripts/tp_verify.sh" "scripts/tp_verify.sh"
check "scripts/add_subtitle_imports.py" "scripts/add_subtitle_imports.py"
check "scripts/apply_uimedia.py" "scripts/apply_uimedia.py"
check "scripts/fix_verification.py" "scripts/fix_verification.py"
check "scripts/fix_loop.sh" "scripts/fix_loop.sh"
check "patches/0001-tp_verify-PROGRESS.patch" ".patches/patches/0001-tp_verify-PROGRESS.patch"
check "patches/0002-0-7-buildscript.patch" ".patches/patches/0002-0-7-buildscript.patch"
check "patches/0003-0-WrongConstant-media3-1.5.1-baseline.patch" ".patches/patches/0003-0-WrongConstant-media3-1.5.1-baseline.patch"
echo "----"
if [ "$FAIL" -eq 0 ]; then echo "الكل متطابق ✓"; else echo "فشل: $FAIL ملف" >&2; exit 1; fi
