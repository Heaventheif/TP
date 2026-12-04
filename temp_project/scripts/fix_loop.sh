#!/usr/bin/env bash
# حلقة البند 0: إصلاح بصمات التحقق (بتحقق مزدوج من المصدرين) وإعادة البناء
# حتى يخضرّ البناء أو يظهر فشل من نوع آخر — بحد أقصى 10 دورات.
set -u
cd "$(dirname "$0")/.." || exit 1
LOG=.verify-task0.log
for i in $(seq 1 10); do
  echo "===== دورة $i: fix ثم build ====="
  FIXOUT=$(python3 scripts/fix_verification.py "$LOG" 2>&1)
  echo "$FIXOUT"
  if [ $? -ne 0 ]; then echo "!! فشل سكربت الإصلاح"; exit 1; fi
  if echo "$FIXOUT" | grep -q "لا عناصر فاشلة" && ! grep -q "Dependency verification failed" "$LOG"; then
    : # السجل نظيف — ابنِ مباشرة
  fi
  if bash scripts/verify_step.sh > "$LOG" 2>&1; then
    echo "===== BUILD GREEN في الدورة $i ====="
    exit 0
  fi
  if ! grep -q "Dependency verification failed" "$LOG"; then
    echo "===== فشل ليس بصمات — توقف في الدورة $i ====="
    exit 2
  fi
  # بصمات جديدة ظهرت — لكن لو السكربت لم يصلح شيئاً هذه الجولة ففيها خطأ: أوقف
  if ! echo "$FIXOUT" | grep -q "متطابق"; then
    echo "!! فشل بصمات لكن السكربت لم يصلح شيئاً (نمط غير مفهوم؟)"; exit 3
  fi
done
echo "!! تجاوز 10 دورات"; exit 4
