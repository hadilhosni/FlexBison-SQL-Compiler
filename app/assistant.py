from typing import Any

from app.compiler_c import analyze_sql
from app.nl2sql import translate_natural_language


def build_assistant_reply(message: str) -> dict[str, Any]:
    text = message.strip()
    lower = text.lower()

    if not text:
        return {"ok": False, "reply": "Ask me a SQL question or paste a query."}

    if any(keyword in lower for keyword in ["traduis", "translate", "convertis", "en sql"]):
        translated = translate_natural_language(text)
        return {
            "ok": translated.get("ok", False),
            "reply": translated.get("sql", ""),
            "kind": "translation",
        }

    if any(keyword in lower for keyword in ["analyse", "analyze", "syntax", "semant", "lexical"]):
        result = analyze_sql(text)
        return {
            "ok": result["ok"],
            "reply": result["suggestion"],
            "kind": "analysis",
        }

    if "select" in lower:
        return {
            "ok": True,
            "reply": "SELECT is valid when it follows the pattern: SELECT columns FROM table [WHERE condition].",
            "kind": "hint",
        }

    return {
        "ok": True,
        "reply": "You can ask me to translate a sentence to SQL, analyze a query, or explain SELECT, INSERT, UPDATE, and DELETE.",
        "kind": "help",
    }
