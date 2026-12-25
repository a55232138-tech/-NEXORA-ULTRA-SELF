#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
pkg update -y
pkg install -y python git
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
[ -f config.json ] || cp config.example.json config.json
python main.py --check
echo "نصب هسته NEXORA ULTRA انجام شد."
