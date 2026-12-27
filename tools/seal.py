#!/usr/bin/env python3
"""Seal cases/*.json into the skill, or check that they are sealed and sound.

    python3 tools/seal.py          write the sealed copies
    python3 tools/seal.py --check  fail if a copy is stale or a case is malformed

The readable sources live in a separate repository, cloned into cases/. Without them
the sealed copies are checked on their own.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "crisis-advisor" / "scripts"))
import advisor  # noqa: E402

LABELS = {"documented", "disputed", "unknown"}
LEVER_LABELS = {"documented", "disputed", "hypothesis"}


def shown_before_reveal(case):
    """Every string that can reach the player or the host before the reveal."""
    yield from (case["title"], case["setting"], case["question"])
    yield from case["ruler"].values()
    for stage in case["stages"]:
        yield from (stage["when"], stage["brief"], stage["then"])
        for question in stage["questions"]:
            yield from (question["ask"], question["answer"])
        for option in stage["options"]:
            yield from (option["text"], option["objection"])


def narration(case):
    """Texts where "you" would confuse the player with the ruler. Objections may use it."""
    yield case["setting"]
    for stage in case["stages"]:
        yield from (stage["brief"], stage["then"])
        yield from (question["answer"] for question in stage["questions"])
        yield from (option["text"] for option in stage["options"])


def problems(case):
    for told in narration(case):
        if re.search(r"\byou(r|rs)?\b", told, re.I):
            yield f"say 'we' or name the ruler instead of 'you': {told[:60]}"
    text = "\n".join(shown_before_reveal(case))
    if case["outcome"] not in (0, 1):
        yield "outcome must be 0 or 1"
    if len(case["stages"]) != 3:
        yield "a case has three stages"
    for number, stage in enumerate(case["stages"], 1):
        if [q["key"] for q in stage["questions"]] != ["1", "2", "3", "4"]:
            yield f"stage {number}: questions must be numbered 1 to 4"
        keys = [o["key"] for o in stage["options"]]
        if keys != list("ABCDE")[: len(keys)] or len(keys) < 3:
            yield f"stage {number}: options must be A, B, C and optionally D and E"
        if not all(o["echo"] and o["objection"] for o in stage["options"]):
            yield f"stage {number}: every option needs an objection and an echo"
        if {bool(o.get("force")) for o in stage["options"]} != {True, False}:
            yield f"stage {number}: offer both an option with force and one without"
        if bool(stage["then"]) != (number < 3):
            yield f"stage {number}: only the first two stages have a 'then'"
    if re.search(r"\b1[789]\d\d\b|\b20\d\d\b", text):
        yield "a year is visible before the reveal"
    reveal = case["reveal"]
    for alias, real in reveal["who"].items():
        if real.lower() in text.lower():
            yield f"'{real}' is visible before the reveal"
        if alias[0].isupper() and alias not in text:
            yield f"'{alias}' is explained but never appears"
    if advisor.recognised(text, reveal["recognised_by"]):
        yield "the text shown before the reveal names the crisis"
    if not advisor.recognised(reveal["name"], reveal["recognised_by"]):
        yield "the real name of the crisis does not count as recognising it"
    if not {t["evidence"] for t in reveal["turning"]} <= LABELS:
        yield f"evidence must be one of {sorted(LABELS)}"
    for item in reveal.get("misjudged", []):
        if item["evidence"] not in LABELS:
            yield f"evidence must be one of {sorted(LABELS)}"
        if item.get("told", "") not in text:
            yield f"no briefing or answer says '{item['told']}'"
    levers = reveal.get("levers", [])
    if not 1 <= len(levers) <= 2 or not {x["evidence"] for x in levers} <= LEVER_LABELS:
        yield f"a case has one or two levers, each marked as one of {sorted(LEVER_LABELS)}"
    if not reveal["sources"]:
        yield "no sources"


def main(check):
    failed = False
    sources = {p.stem: p for p in (ROOT / "cases").glob("*.json")}
    if not sources:
        for name in advisor.case_ids():
            for problem in problems(advisor.load_case(name)):
                print(f"{name}: {problem}")
                failed = True
        print("cases/ is empty: checked the sealed copies only")
        return int(failed)
    for name, path in sorted(sources.items()):
        case = json.loads(path.read_text(encoding="utf-8"))
        for problem in problems(case):
            print(f"{name}: {problem}")
            failed = True
        target = advisor.CASES / f"{name}.case"
        # Compare contents: zlib output differs between Python builds.
        fresh = target.exists() and advisor.unseal(target.read_text("ascii")) == case
        if not fresh and check:
            print(f"{name}: sealed copy is stale, run tools/seal.py")
            failed = True
        elif not fresh:
            target.write_text(advisor.seal(case), encoding="ascii")
            print(f"{name}: sealed")
    for orphan in set(advisor.case_ids()) - set(sources):
        print(f"{orphan}: sealed copy without a source")
        failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
