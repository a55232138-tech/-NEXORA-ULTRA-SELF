from __future__ import annotations

import ast
import logging
import operator
import time
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Command:
    name: str
    usage: str
    description: str
    handler: Callable[[str, dict], str]

class CommandRegistry:
    def __init__(self) -> None:
        self._commands: dict[str, Command] = {}

    def register(self, command: Command) -> None:
        if command.name in self._commands:
            raise ValueError(f"duplicate command: {command.name}")
        self._commands[command.name] = command

    def dispatch(self, text: str, context: dict | None = None, prefix: str = ".") -> str | None:
        context = context or {}
        text = text.strip()
        if not text.startswith(prefix):
            return None
        head, _, args = text[len(prefix):].partition(" ")
        command = self._commands.get(head.lower())
        if command is None:
            return "❌ فرمان شناخته نشد؛ .help را بزن."
        try:
            return command.handler(args.strip(), context)
        except Exception:
            logging.exception("Command failed: %s", command.name)
            return "❌ اجرای فرمان با خطا روبه‌رو شد؛ جزئیات در فایل لاگ ثبت شد."

    def help_text(self) -> str:
        rows = ["📚 راهنمای NEXORA ULTRA"]
        for command in sorted(self._commands.values(), key=lambda c: c.name):
            rows.append(f"{command.usage} — {command.description}")
        return "\n".join(rows)

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_calculate(expression: str) -> int | float:
    if not expression or len(expression) > 100:
        raise ValueError("invalid expression")
    tree = ast.parse(expression, mode="eval")
    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("power too large")
            result = _ALLOWED_BINOPS[type(node.op)](left, right)
            if abs(result) > 10**15:
                raise ValueError("result too large")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        raise ValueError("unsupported expression")
    return visit(tree)

def build_registry() -> CommandRegistry:
    registry = CommandRegistry()
    started = time.monotonic()
    registry.register(Command("help", ".help", "نمایش راهنمای فرمان‌ها",
                              lambda _a, ctx: ctx["registry"].help_text()))
    registry.register(Command("panel", ".panel", "نمایش پنل اصلی",
                              lambda _a, _ctx: "⚡ NEXORA ULTRA\\n.help راهنما | .tools ابزارها | .games بازی‌ها | .status وضعیت"))
    registry.register(Command("menu", ".menu", "میانبر پنل اصلی",
                              lambda _a, ctx: ctx["registry"].dispatch(".panel", ctx)))
    registry.register(Command("tools", ".tools", "راهنمای ابزارهای متن",
                              lambda _a, _ctx: ".count متن | .reverse متن | .clean متن | .style bold متن | .urlenc متن | .urldec متن | .b64enc متن | .b64dec متن | .sha256 متن"))
    registry.register(Command("ping", ".ping", "بررسی پاسخ‌گویی", lambda _a, _c: "🏓 Pong"))
    registry.register(Command("status", ".status", "وضعیت هسته", lambda _a, _c: "✅ هسته فعال است"))
    registry.register(Command("calc", ".calc 12*8", "ماشین‌حساب امن",
                              lambda a, _c: f"🧮 {safe_calculate(a)}"))
    return registry
