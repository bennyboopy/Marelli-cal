#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v node >/dev/null
command -v npm >/dev/null
command -v cargo >/dev/null
npm ci
npm run app:build
