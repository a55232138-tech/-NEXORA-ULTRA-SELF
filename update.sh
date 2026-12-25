#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -n "$(git status --porcelain)" ]; then
  echo "❌ تغییرات محلی وجود دارد؛ ابتدا از آن‌ها نسخه پشتیبان بگیر یا commit کن."
  exit 1
fi
git pull --ff-only
python -m pip install -r requirements.txt
python main.py --check
echo "✅ به‌روزرسانی انجام شد."
