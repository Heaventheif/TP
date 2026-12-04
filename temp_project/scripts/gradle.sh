#!/usr/bin/env bash
# تشغيل gradlew ببيئة JDK/GRADLE_USER_HOME المحلية داخل المشروع
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
export JAVA_HOME="$R/.gradle/jdk"
export GRADLE_USER_HOME="$R/.gradle/user-home"
export ANDROID_HOME="$R/.gradle/sdk"
export ANDROID_SDK_ROOT="$R/.gradle/sdk"
cd "$R"
exec ./gradlew "$@"
