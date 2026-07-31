"""Orky presentation — wording only. Never changes ACP or outcomes."""

from __future__ import annotations


def skin(kind: str, **kwargs: str) -> str:
    templates = {
        "boot": "OI WARBOSS.\nWorkshop awake.\nOrkestrator ready.",
        "job_start": "Job heard.\nFinding Foreman...",
        "foreman_up": "Foreman up.\nCrew: {crew}",
        "mob_built": "Mob built.\nPlanner. Developer. Reviewer.",
        "mek_work": "Mek {role} workin'.\nCrew: {crew}",
        "validate": "Boss Check...\nLookin' at loot.",
        "ok": "GOOD.\nJob done.\nLoot in Logbook.",
        "bad": "BAD.\nNeed fix.\n{reason}",
        "shutdown": "Workshop quiet.\nSession dead.",
        "propose_reject": "Foreman shout no fit.\nOrkestrator say no.\n{reason}",
    }
    return templates.get(kind, kind).format(**kwargs)
