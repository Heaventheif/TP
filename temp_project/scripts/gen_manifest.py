#!/usr/bin/env python3
"""توليد بيان sha256 لمحتوى التزام git معين — بديل موثوق عن النقل اليدوي.

الاستخدام:
    python3 gen_manifest.py e9b9a57 > MANIFEST-sha256.txt
    sha256sum -c MANIFEST-sha256.txt

المرساة: سطر واحد في baseline/MANIFEST-ANCHOR.txt يحتوي sha256 لهذا الملف
المولَّد. لا يُنقل بيان كامل يدوياً عبر أي قناة نصية أبداً (جرَّبنا 3 مرات
وفي كل مرة تسربت أخطاء نسخ في hex). المسار الموثوق:
    unzip الأصلي -> git init/commit (أو git am كامل) -> هذا السكربت على
    الالتزام الأساس -> قارن الهاش مع المرساة.

يقرأ محتوى الملفات من git نفسها (git cat-file) وليس من شجرة العمل، فلا
تؤثر التعديلات الجارية على الناتج.
"""
import hashlib
import subprocess
import sys


def main() -> int:
    ref = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    paths = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", "-z", ref],
        check=True,
        capture_output=True,
    ).stdout.decode().split("\0")
    out = []
    for path in sorted(p for p in paths if p):
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"{ref}:{path}"],
            check=True,
            capture_output=True,
        ).stdout
        digest = hashlib.sha256(blob).hexdigest()
        out.append(f"{digest}  {path}")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
