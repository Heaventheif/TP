#!/usr/bin/env bash
# إعداد بيئة البناء داخل .gradle/ (غير المتتبع في git) — قابل لإعادة التشغيل بأمان.
# JDK Temurin 21 كامل (جافا النظام JRE بلا javac) + Android SDK (platform 37 + NDK + CMake).
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
G="$R/.gradle"
mkdir -p "$G"

# ————— 1) JDK كامل —————
if [ ! -x "$G/jdk/bin/javac" ]; then
  echo "== تنزيل Temurin JDK 21 =="
  curl -fL -o /tmp/jdk21.tar.gz \
    "https://api.adoptium.net/v3/binary/latest/21/ga/linux/x64/jdk/hotspot/normal/eclipse"
  rm -rf "$G/jdk" "$G/jdk-tmp"
  mkdir -p "$G/jdk-tmp"
  tar -xzf /tmp/jdk21.tar.gz -C "$G/jdk-tmp" --strip-components=1
  mv "$G/jdk-tmp" "$G/jdk"
  rm -f /tmp/jdk21.tar.gz
fi
echo "javac: $("$G/jdk/bin/javac" -version)"

# ————— 2) Android cmdline-tools —————
SDK="$G/sdk"
mkdir -p "$SDK"
if [ ! -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ]; then
  echo "== تنزيل Android cmdline-tools =="
  curl -fL -o /tmp/clt.zip \
    "https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
  rm -rf "$SDK/cmdline-tools" /tmp/clt
  unzip -q /tmp/clt.zip -d /tmp/clt
  mkdir -p "$SDK/cmdline-tools/latest"
  mv /tmp/clt/cmdline-tools/* "$SDK/cmdline-tools/latest/"
  rm -rf /tmp/clt /tmp/clt.zip
fi

export JAVA_HOME="$G/jdk"
export ANDROID_HOME="$SDK"
export ANDROID_SDK_ROOT="$SDK"
SDM="$SDK/cmdline-tools/latest/bin/sdkmanager"

# ————— 3) قبول التراخيص ثم المكونات —————
echo "== قبول تراخيص SDK =="
yes | "$SDM" --licenses >/dev/null 2>&1 || true

echo "== تثبيت مكونات SDK (قد يستغرق دقائق) =="
# ملاحظة: منصة 37 بحزم فرعية منذ إصدار SDK الجديد — لا يوجد android-37 مجرداً
"$SDM" --install "platform-tools" "platforms;android-37.0" "platforms;android-37.2" "ndk;28.2.13676358" "cmake;3.22.1"

# build-tools: يثبّت AGP إصداره المفضل تلقائياً عند الحاجة (التراخيص مقبولة)
# لكن نثبّت 36 مسبقاً لأنه المطلوب في AGP 9.x لتوفير الوقت
"$SDM" --install "build-tools;36.0.0" || echo "(تحذير: build-tools;36.0.0 لم يثبت الآن — سيجلبه AGP عند الحاجة)"

# ————— 4) local.properties —————
cat > "$R/local.properties" <<EOF
sdk.dir=$SDK
EOF
echo "== تم. local.properties:"
cat "$R/local.properties"
echo "== المكونات المثبتة =="
"$SDM" --list_installed 2>/dev/null | head -20 || true
