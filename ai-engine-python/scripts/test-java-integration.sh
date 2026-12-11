#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${LIFEOS_INTERNAL_API_TOKEN:?Set LIFEOS_INTERNAL_API_TOKEN first}"
javac -d integration integration/JavaAiServiceSmokeTest.java
java -cp integration JavaAiServiceSmokeTest
