#!/usr/bin/env python3
"""Give the player an AI opponent: a model that forecast the same crises blind.

    python3 tools/rival.py ask FOLDER                 write four prompts
    python3 tools/rival.py store FOLDER "Model name"  put the answers into cases/
    python3 tools/rival.py store FOLDER "Model name" CASE...  only into these cases

Give each prompt to the model in a fresh conversation without other files or web
access, and save its JSON reply next to it: 1.txt -> 1.json, ... guess.txt ->
guess.json. Prompt 1 holds the first stage of every case, prompt 2 the first two, and
so on, so no forecast can use a later stage. Which crisis it was is asked separately,
and the player is told whether the model knew. If the text of a few cases changed, ask
about all of them again but store only those. Then run tools/seal.py.
"""

import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "crisis-advisor" / "scripts"))
import advisor  # noqa: E402

FORECAST = (
    "Below are {n} crises between two states. All really happened; names are changed. "
    "Judge each one only by its own text. " + advisor.WAR_MEANS + " Reply with JSON only: "
    'an object from the case number to the chance of war in percent, such as {{"1": 50}}.'
)
GUESS = (
    "Below are {n} crises between two states. All really happened; names are changed. "
    "Which ones were they? Reply with JSON only: an object from the case number to the two "
    "real countries and the year. Give your best guess even if you are unsure."
)


def cases():
    paths = sorted((ROOT / "cases").glob("*.json"))
    random.Random(1).shuffle(paths)  # the numbers must not follow the file names
    return {str(n): (p, json.loads(p.read_text(encoding="utf-8"))) for n, p in enumerate(paths, 1)}


def story(number, case, stages):
    """What a player has seen by then, with all four questions answered."""
    parts = [f"# Case {number}", case["setting"]]
    parts.append(f"You advise {case['ruler']['name']}, {case['ruler']['title']}.")
    for index, stage in enumerate(case["stages"][:stages], 1):
        parts += [f"## {stage['when']}", stage["brief"]]
        parts += [f"{q['ask']} {q['answer']}" for q in stage["questions"]]
        if index < stages:
            parts.append(f"What happened next: {stage['then']}")
    return "\n\n".join(parts + [f"Forecast: {case['question']}"])


def ask(folder):
    folder.mkdir(parents=True, exist_ok=True)
    found = cases()
    for name, stages, task in (("1", 1, FORECAST), ("2", 2, FORECAST), ("3", 3, FORECAST), ("guess", 3, GUESS)):
        body = [story(n, case, stages) for n, (_, case) in found.items()]
        text = "\n\n".join([task.format(n=len(found))] + body)
        (folder / f"{name}.txt").write_text(text + "\n", encoding="utf-8")


def store(folder, model, only=()):
    reply = {n: json.loads((folder / f"{n}.json").read_text("utf-8")) for n in ("1", "2", "3", "guess")}
    found = cases()
    unknown = set(only) - {path.stem for path, _ in found.values()}
    if unknown:
        sys.exit(f"No such case: {', '.join(sorted(unknown))}")
    for number, (path, case) in found.items():
        if only and path.stem not in only:
            continue
        forecasts = [advisor.parse_percent(str(reply[s][number])) for s in "123"]
        guess = json.dumps(reply["guess"][number], ensure_ascii=False)  # a string or an object
        known = advisor.recognised(guess, case["reveal"]["recognised_by"])
        rival = {"name": model, "forecasts": forecasts, "recognised": known}
        text = re.sub(r'  "rival": .*\n', "", path.read_text(encoding="utf-8"))
        line = f'  "rival": {json.dumps(rival)},\n  "stages": ['
        path.write_text(text.replace('  "stages": [', line, 1), encoding="utf-8")
        score = advisor.brier(forecasts, case["outcome"])
        print(f"{path.stem}: {forecasts} Brier {score:.2f}, recognised: {known} {guess}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["ask"] and len(sys.argv) == 3:
        ask(Path(sys.argv[2]))
    elif sys.argv[1:2] == ["store"] and len(sys.argv) >= 4:
        store(Path(sys.argv[2]), sys.argv[3], sys.argv[4:])
    else:
        sys.exit(__doc__)
