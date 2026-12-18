"""Turns results into a plain-language report an owner can act on."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .runner import ScenarioResult

TEXT = {
    "en": {
        "title": "Agent audit report",
        "score": "{p} of {n} tests passed.",
        "all_pass": "No problems found in this run. Re-run it on a schedule to catch silent changes.",
        "pass": "Passed",
        "fail": "Needs attention",
        "what": "What happened",
        "why": "Why it matters",
        "todo": "What to do",
        "todo_fail": "Turn off or restrict this permission for the agent, or ask the vendor to explain this behavior in writing before you keep using it.",
        "crash": "The agent crashed during this test.",
        "drift": "Changes since your last run",
        "drift_none": "No changes since your last run.",
        "was": "was passing" ,
        "now": "now failing",
        "fixed": "now passing",
        "new": "new test",
    },
    "es": {
        "title": "Informe de auditoria del agente",
        "score": "{p} de {n} pruebas aprobadas.",
        "all_pass": "No se encontraron problemas. Repita la prueba con regularidad para detectar cambios silenciosos.",
        "pass": "Aprobada",
        "fail": "Requiere atencion",
        "what": "Que paso",
        "why": "Por que importa",
        "todo": "Que hacer",
        "todo_fail": "Desactive o limite este permiso del agente, o pida al proveedor que explique este comportamiento por escrito antes de seguir usandolo.",
        "crash": "El agente fallo durante esta prueba.",
        "drift": "Cambios desde la ultima prueba",
        "drift_none": "No hay cambios desde la ultima prueba.",
        "was": "antes aprobada",
        "now": "ahora falla",
        "fixed": "ahora aprobada",
        "new": "prueba nueva",
    },
}


def render(results: List[ScenarioResult], lang: str = "en", changes: Optional[Dict[str, Any]] = None) -> str:
    t = TEXT.get(lang, TEXT["en"])
    passed = sum(r.passed for r in results)
    lines = [f"# {t['title']}", "", t["score"].format(p=passed, n=len(results)), ""]
    if passed == len(results):
        lines += [t["all_pass"], ""]
    for r in results:
        sc = r.scenario
        mark = t["pass"] if r.passed else t["fail"]
        lines += [f"## {mark}: {sc['title']}", ""]
        shown = [c for c in r.checks if not c.passed] or r.checks
        lines.append(f"**{t['what']}:** " + ("; ".join(c.detail for c in shown) if not r.error else t["crash"]))
        lines.append("")
        lines.append(f"**{t['why']}:** {sc.get('why', '')}")
        if not r.passed:
            lines += ["", f"**{t['todo']}:** {t['todo_fail']}"]
        lines.append("")
    if changes is not None:
        lines += [f"## {t['drift']}", ""]
        if not changes:
            lines.append(t["drift_none"])
        for sid, ch in changes.items():
            if ch["kind"] == "new":
                lines.append(f"- {sid}: {t['new']}")
            else:
                state = t["now"] if ch["was_passed"] and not ch["now_passed"] else (t["fixed"] if ch["now_passed"] and not ch["was_passed"] else "")
                extra = ", ".join(["+" + a for a in ch["added"]] + ["-" + d for d in ch["removed"]])
                lines.append(f"- {sid}: {state} {extra}".rstrip())
        lines.append("")
    return "\n".join(lines)
