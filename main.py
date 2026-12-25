from __future__ import annotations
import argparse
import json
import logging
from pathlib import Path

from nexora.core import Command, build_registry
from nexora.games import GuessGame, play_rps

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"

def load_config() -> dict:
    if not CONFIG_PATH.exists():
        example = ROOT / "config.example.json"
        raise SystemExit("config.json پیدا نشد. ابتدا: cp config.example.json config.json")
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def make_registry():
    registry = build_registry()
    guess = GuessGame()
    registry.register(Command("games", ".games", "فهرست بازی‌ها",
                              lambda _a, _c: "🎮 بازی‌ها: حدس عدد (.guess start) و سنگ‌کاغذقیچی (.rps rock)"))
    registry.register(Command("guess", ".guess start | .guess 42", "بازی حدس عدد",
                              lambda a, _c: guess.start() if a.lower() == "start" else guess.guess(a)))
    registry.register(Command("rps", ".rps rock|paper|scissors", "سنگ‌کاغذقیچی",
                              lambda a, _c: play_rps(a)))
    registry.register(Command("help", ".help", "راهنمای کامل",
                              lambda _a, ctx: ctx["registry"].help_text()))
    return registry

def main():
    parser = argparse.ArgumentParser(description="NEXORA ULTRA SELF")
    parser.add_argument("--check", action="store_true", help="بررسی تنظیمات و هسته")
    args = parser.parse_args()
    config = load_config()
    logging.basicConfig(level=getattr(logging, config.get("log_level", "INFO").upper(), logging.INFO))
    registry = make_registry()
    if args.check:
        print("✅ تنظیمات و هسته سالم هستند.")
        print(f"نسخه: 0.1.0-dev | پیشوند: {config.get('prefix', '.')}")
        return
    print("NEXORA ULTRA SELF 0.1.0-dev")
    print("حالت آزمایشی هسته؛ برای خروج exit را بنویس.")
    while True:
        try:
            line = input("NEXORA> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.lower() in {"exit", "quit", "خروج"}:
            break
        context = {"registry": registry}
        output = registry.dispatch(line, context, config.get("prefix", "."))
        if output:
            print(output)

if __name__ == "__main__":
    main()
