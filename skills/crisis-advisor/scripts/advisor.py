#!/usr/bin/env python3
"""Game engine for Crisis Advisor. Python 3.8+, standard library only.

The case files are sealed so that the agent hosting the game does not know which
crisis it is running. This script hands out one scene at a time, keeps the state
and does the scoring. Run it with --help for the commands.
"""

import argparse
import base64
import json
import os
import random
import re
import sys
import tempfile
import unicodedata
import zlib
from pathlib import Path

import card

CASES = Path(__file__).resolve().parent.parent / "assets" / "cases"
QUESTIONS_PER_STAGE = 2
COIN_FLIP = 0.25  # Brier score of answering 50% every time
SMALL_SAMPLE = 8  # below this many crises, calibration is mostly noise
WAR_MEANS = (
    "War means organised fighting between the regular forces of the two states "
    "with at least 1,000 people killed in combat."
)
# Repeated in every note before the reveal: long games push the instructions out of mind.
NO_HINTS = (
    "Before you send: had this crisis ended the other way, would you write the same "
    "words? Cut whatever would change. If you think you know the crisis, do not say so "
    "or name it anywhere the player can look, visible reasoning and command "
    "descriptions included."
)


class GameError(Exception):
    """A mistake the host can fix. The message says how."""


# --- storage -----------------------------------------------------------------


def home():
    """Folder for saved games: $CRISIS_ADVISOR_HOME, else ~, else the workspace.

    Codex and other sandboxes may forbid writing to the home folder, so the
    fallback is a self-ignoring folder in the current directory.
    """
    override = os.environ.get("CRISIS_ADVISOR_HOME")
    if override:
        folder = Path(override).expanduser()
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    for folder in (Path.home() / ".crisis-advisor", Path.cwd() / ".crisis-advisor"):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryFile(dir=str(folder)):
                pass
        except OSError:
            continue
        if folder.parent == Path.cwd():
            (folder / ".gitignore").write_text("*\n", encoding="utf-8")
        return folder
    raise GameError(
        "No writable folder for the saved game. Set CRISIS_ADVISOR_HOME to one."
    )


def load(name, default):
    path = home() / name
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise GameError(
            f"{path} is damaged. Tell the player, and move it aside only if they agree."
        )


def save(name, data):
    """Write through a temporary file so an interrupted save cannot truncate it."""
    path = home() / name
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(part, path)


def seal(case):
    raw = json.dumps(case, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return base64.b64encode(zlib.compress(raw, 9)).decode("ascii") + "\n"


def unseal(text):
    return json.loads(zlib.decompress(base64.b64decode(text)).decode("utf-8"))


def case_ids():
    return sorted(p.stem for p in CASES.glob("*.case"))


def load_case(case_id):
    if case_id not in case_ids():
        raise GameError(f"No case '{case_id}'. Available: {', '.join(case_ids())}")
    return unseal((CASES / f"{case_id}.case").read_text(encoding="ascii"))


def current_game():
    game = load("game.json", None)
    if not game:
        raise GameError("No game in progress. Start one with: new")
    return game, load_case(game["case"])


# --- output ------------------------------------------------------------------


def emit(player, host, playing=True):
    """Print the player's text, then a private note on what the host does next."""
    print("===== SHOW THE PLAYER =====\n")
    print(player.strip())
    print("\n===== HOST ONLY =====\n")
    print(host.strip())
    if playing:
        print("\n" + NO_HINTS)


def bar(percent):
    filled = int(percent / 5 + 0.5)
    return "█" * filled + "░" * (20 - filled)


def questions_left(game):
    return QUESTIONS_PER_STAGE - len(game["asked"])


def scene(game, case):
    """The current stage as the player should see it, and the host's note."""
    number = game["stage"]
    stage = case["stages"][number]
    lines = [f"## {case['title']} · {number + 1} of {len(case['stages'])}"]
    lines.append(f"**{stage['when']}**")
    lines.append(stage["brief"])
    open_questions = [q for q in stage["questions"] if q["key"] not in game["asked"]]
    if questions_left(game):
        count = questions_left(game)
        lines.append(f"**You have time for {count} question{'s' if count > 1 else ''}:**")
        lines.append("\n".join(f"{q['key']}. {q['ask']}" for q in open_questions))
    lines.append("**You could advise:**")
    lines.append("\n".join(f"{o['key']}. {o['text']}" for o in stage["options"]))
    lines.append(f"**Your forecast, 0–100%:** {case['question']}")

    ruler = case["ruler"]
    host = (
        f"You speak for {ruler['name']}: {ruler['manner']}\n"
        "Next: `ask N` or `ask N M` for the questions, `advise X` for the advice, then `forecast P`.\n"
        "If advice fits no option, use the nearest one; if none is near, `advise other`."
    )
    if game["asked"]:
        host += f"\nAlready asked at this stage: {', '.join(game['asked'])}."
    if game["advice"]:
        host += f"\nAdvice so far: {game['advice']}. Only the forecast is missing."
    return "\n\n".join(lines), host


# --- commands ----------------------------------------------------------------


def cmd_new(args):
    if load("game.json", None) and not args.replace:
        raise GameError(
            "A game is already in progress. Resume it with `status`, or, if the player "
            "wants to drop it, run `new --replace`."
        )
    played = [g["case"] for g in load("career.json", [])]
    fresh = [c for c in case_ids() if c not in played]
    if args.case:
        case_id = args.case
    elif fresh:
        case_id = random.choice(fresh)
    else:
        raise GameError(
            "Every case has been played. Offer a replay with `new --case NAME`; "
            "replays are not scored."
        )
    case = load_case(case_id)
    game = {
        "case": case_id,
        "replay": case_id in played,
        "stage": 0,
        "asked": [],
        "advice": None,
        "log": [],
    }
    save("game.json", game)
    intro = (
        f"# {case['title']}\n\n{case['setting']}\n\n"
        f"You advise **{case['ruler']['name']}**, {case['ruler']['title']}.\n\n"
        "**Your task.** Tell the ruler what serves the country best, by force or "
        "without it, and judge how likely war is. The other side may be bluffing, and "
        "so may yours. The crisis really happened. Names are changed, dates are "
        "withheld, and you get only what could be known at the time, in three stages.\n\n"
        "You hear what the ruler heard. Officers, envoys and ministers can be mistaken, too "
        "sure of themselves or afraid to bring bad news. If a report is known to have been "
        "wrong, you will learn that at the end of the game.\n\n"
        "The ruler hears other advisers too, and the final decision is the ruler's. "
        "At the end you can set your advice against what was really done, see how good your "
        "forecasts were, and learn what pushed events one way or the other.\n\n"
        f"*{WAR_MEANS}*"
    )
    player, host = scene(game, case)
    if game["replay"]:
        host += "\nThis is a replay, so it will not count towards the record."
    emit(intro + "\n\n---\n\n" + player, host)


def cmd_status(_args):
    game, case = current_game()
    if game["stage"] >= len(case["stages"]):
        emit(*guess_prompt(case))
    else:
        emit(*scene(game, case))


def active_stage():
    game, case = current_game()
    if game["stage"] >= len(case["stages"]):
        raise GameError("All forecasts are in. The next command is `guess`.")
    return game, case, case["stages"][game["stage"]]


def cmd_ask(args):
    game, _case, stage = active_stage()
    by_key = {q["key"]: q for q in stage["questions"]}
    keys = list(dict.fromkeys(args.keys))
    for key in keys:
        if key not in by_key:
            raise GameError(f"No question '{key}'. Choose from {', '.join(by_key)}.")
    new = [key for key in keys if key not in game["asked"]]
    left = questions_left(game)
    if len(new) > left:
        raise GameError(
            f"There is time for only {left} more. Let the player choose."
            if left
            else "No time left for questions at this stage. Ask for advice."
        )
    game["asked"] += new
    save("game.json", game)
    left = questions_left(game)
    answers = "\n\n".join(f"**{by_key[k]['ask']}**\n\n{by_key[k]['answer']}" for k in keys)
    emit(
        f"{answers}\n\n*Questions left at this stage: {left}*",
        "Voice the answer through whoever would know, without adding facts. Then "
        + ("offer another question or the advice." if left else "ask for the advice."),
    )


def cmd_advise(args):
    game, case, stage = active_stage()
    by_key = {o["key"]: o for o in stage["options"]}
    key = args.key.upper()
    if key != "OTHER" and key not in by_key:
        raise GameError(f"No option '{args.key}'. Use {', '.join(by_key)} or other.")
    changed = game["advice"] not in (None, key)
    game["advice"] = key
    save("game.json", game)
    name = case["ruler"]["name"]
    if changed:
        emit(
            f"{name} notes the change.\n\n**Your forecast, 0–100%:** {case['question']}",
            "Do not argue again. Get a number, then `forecast P`.",
        )
        return
    # A fixed line for unlisted plans: an objection made up by the host could be a hint.
    objection = (
        "And what do we do on the day it goes wrong?"
        if key == "OTHER"
        else by_key[key]["objection"]
    )
    emit(
        f"{name}: \u201c{objection}\u201d\n\nDo you stand by your advice?\n\n"
        f"**Your forecast, 0–100%:** {case['question']}",
        "If the player changes the advice, run `advise` again once. Then "
        "`forecast P`. A forecast is final.",
    )


def parse_percent(text):
    try:
        value = float(text.strip().rstrip("%"))
    except ValueError:
        value = -1
    if not 0 <= value <= 100:  # also rejects nan
        raise GameError("The forecast must be a number from 0 to 100, such as 35.")
    return value


def cmd_forecast(args):
    game, case, stage = active_stage()
    if not game["advice"]:
        raise GameError("Advice comes first: `advise X`, then `forecast P`.")
    percent = parse_percent(args.percent)
    game["log"].append(
        {"asked": game["asked"], "advice": game["advice"], "forecast": percent}
    )
    game.update(stage=game["stage"] + 1, asked=[], advice=None)
    save("game.json", game)
    done = f"*Forecast recorded: {percent:g}%.*"
    if game["stage"] >= len(case["stages"]):
        player, host = guess_prompt(case)
        emit(f"{done}\n\n{player}", host)
    else:
        player, host = scene(game, case)
        emit(f"{done}\n\n### What happened\n\n{stage['then']}\n\n---\n\n{player}", host)


def guess_prompt(case):
    return (
        f"## {case['title']} · before the reveal\n\n"
        "Which crisis do you think this was? Name the countries or the year, or say "
        "you do not know. If you recognised it, the score is shown but kept out of "
        "your record.",
        "Run `guess WORDS` with letters, digits and spaces only, or `guess --none`. "
        "Do not offer your own guess.",
    )


def normalise(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " " + " ".join(re.findall(r"\w+", text)) + " "


def recognised(guess, groups):
    """True if the guess hits every term of a group. Terms match word beginnings."""
    words = normalise(guess)
    return any(all(normalise(term).rstrip() in words for term in group) for group in groups)


def brier(forecasts, outcome):
    return sum((f / 100 - outcome) ** 2 for f in forecasts) / len(forecasts)


def verdict(score):
    if score < COIN_FLIP - 0.02:
        return "better than answering 50% every time"
    if score > COIN_FLIP + 0.02:
        return "worse than answering 50% every time"
    return "about the same as answering 50% every time"


def duel(case, score, knew):
    """The model's forecasts against the player's: (text, the model's score if it counts)."""
    rival = case.get("rival")
    if not rival:
        return None, None
    name, theirs = rival["name"], brier(rival["forecasts"], case["outcome"])
    said = ", ".join(f"{f:g}%" for f in rival["forecasts"])
    text = f"### You against {name}\n\n"
    if knew:
        text += "No duel this time: you recognised the crisis. "
    else:
        result = "You win" if score < theirs else "It wins" if score > theirs else "A draw"
        text += f"**{result}**: your {score:.2f} against its {theirs:.2f}. The lower score is better. "
    text += (
        f"It forecast {said} earlier, from the same briefings, with the answers to all "
        "four questions at each stage."
    )
    if rival["recognised"]:
        text += (
            " It was told to judge by the text alone. Asked separately, it named the "
            "crisis correctly, so it may have had an edge over you."
        )
    return text, None if knew else theirs


def result_card(case, case_id, forecasts, score, theirs, counted):
    """Path of the picture, or None. A failed picture must never cost the reveal."""
    if theirs is not None and counted:
        name = case["rival"]["name"]
        headline = (
            f"I beat {name}" if score < theirs else f"{name} beat me" if score > theirs else f"I tied with {name}"
        )
        note = f"Brier {score:.2f} against {theirs:.2f} on the same facts"
    else:
        headline = "Better than a coin" if score < COIN_FLIP else "The coin did better" if score > COIN_FLIP else "As good as a coin"
        note = "Three forecasts, one outcome" if counted else "Off the record: I knew this one"
    closeness = [100 - abs(f - 100 * case["outcome"]) for f in forecasts]
    try:
        return card.save(home() / "cards", case_id, card.svg(case["title"], closeness, score, headline, note))
    except OSError:
        return None


def misjudged(items):
    """Wrong reports and estimates, on either side, next to the words the player could have seen."""
    for item in items:
        told = f"Your side said: \u201c{item['told']}\u201d " if item.get("told") else ""
        yield f"- **{item['evidence'].capitalize()}.** {told}{item['text']}"


def cmd_guess(args):
    game, case = current_game()
    if game["stage"] < len(case["stages"]):
        raise GameError("Not yet: all three forecasts come before the reveal.")
    guess = " ".join(args.words)
    if not guess and not args.none:
        raise GameError("Give the player's guess, or use --none.")
    reveal = case["reveal"]
    knew = bool(guess) and recognised(guess, reveal["recognised_by"])
    forecasts = [turn["forecast"] for turn in game["log"]]
    score = brier(forecasts, case["outcome"])

    out = [f"# {reveal['name']}", f"**{'War' if case['outcome'] else 'No war'}.** {reveal['ending']}"]
    out.append("**Who was who.** " + "; ".join(f"{k}: {v}" for k, v in reveal["who"].items()) + ".")
    path = "\n".join(
        f"{i}  {bar(f)} {f:3.0f}%" for i, f in enumerate(forecasts, 1)
    )
    out.append(
        f"### Your forecasts\n\n```text\n{path}\n```\n\n"
        f"Brier score **{score:.2f}**, {verdict(score)}. "
        "0 is perfect, 0.25 is a coin flip, 1 is certain and wrong."
    )
    counted = not knew and not game["replay"]
    versus, theirs = duel(case, score, knew)
    if versus:
        out.append(versus)
    echoes = []
    for number, (turn, stage) in enumerate(zip(game["log"], case["stages"]), 1):
        option = next((o for o in stage["options"] if o["key"] == turn["advice"]), None)
        if option:
            echoes.append(f"{number}. *{option['text']}* {option['echo']}")
        else:
            echoes.append(f"{number}. *Your own plan.* There is no record to set it against.")
    out.append("### Your advice against the record\n\n" + "\n".join(echoes))
    out.append("### What you could not see\n\n" + "\n".join(f"- {x}" for x in reveal["hidden"]))
    if reveal.get("misjudged"):
        out.append("### What was misreported or misjudged\n\n" + "\n".join(misjudged(reveal["misjudged"])))
    out.append(
        "### What turned it\n\n"
        + "\n".join(f"- **{t['evidence'].capitalize()}.** {t['text']}" for t in reveal["turning"])
    )
    levers = [f"- **{x['evidence'].capitalize()}.** {x['text']}" for x in reveal["levers"]]
    out.append("### What moved it, or could have\n\n" + "\n".join(levers))
    if any(x["evidence"] == "hypothesis" for x in reveal["levers"]):
        out.append("*A hypothesis is the game's own guess, made with hindsight. It is not taken from the sources.*")
    out.append("### Sources\n\n" + "\n".join(f"- [{s['title']}]({s['url']})" for s in reveal["sources"]))

    if not counted:
        why = "you recognised the crisis" if knew else "this was a replay"
        out.append(f"*Not added to your record: {why}.*")
    career = load("career.json", [])
    if not game["replay"]:
        career.append(
            {
                "case": game["case"],
                "forecasts": forecasts,
                "outcome": case["outcome"],
                "counted": counted,
                "rival": theirs,
            }
        )
        save("career.json", career)
    (home() / "game.json").unlink()
    picture = result_card(case, game["case"], forecasts, score, theirs, counted)
    if picture:
        out.append(f"### Your card\n\nA picture to share, free of spoilers: `{picture}`")
    emit(
        "\n\n".join(out),
        ("Show the card itself if your client can display or send image files. " if picture else "")
        + "You may now name the real crisis. Offer to talk it over, `career` for the "
        "record, or `new` for another case. Keep the evidence labels when you discuss "
        "causes, and say so when you go beyond this text.",
        playing=False,
    )


def cmd_career(_args):
    career = load("career.json", [])
    games = [g for g in career if g["counted"]]
    skipped = len(career) - len(games)
    if not games:
        note = f" {skipped} recognised, so not counted." if skipped else ""
        emit(f"No scored crises yet.{note}", "Offer a new case.", playing=False)
        return
    scores = [brier(g["forecasts"], g["outcome"]) for g in games]
    mean = sum(scores) / len(scores)
    lines = [
        "## Your record",
        f"Crises scored: **{len(games)}**. Recognised and left out: {skipped}.",
        f"Mean Brier score: **{mean:.2f}**, {verdict(mean)}.",
        "| You said | Forecasts | Average forecast | Ended in war |\n|---|---|---|---|\n"
        + "\n".join(calibration(games)),
    ]
    duels = [(s, g["rival"]) for s, g in zip(scores, games) if g.get("rival") is not None]
    if duels:
        won = sum(mine < theirs for mine, theirs in duels)
        lines.insert(3, f"Duels with the AI: won **{won}** of {len(duels)}.")
    if len(games) < SMALL_SAMPLE:
        lines.append(
            "*Too few crises to judge your calibration. The three forecasts within one "
            "crisis share an outcome, so they are not independent evidence.*"
        )
    emit("\n\n".join(lines), "Do not read a trend into a handful of crises.", playing=False)


def calibration(games):
    pairs = [(f, g["outcome"]) for g in games for f in g["forecasts"]]
    for low in range(0, 100, 20):
        high = low + 20
        group = [p for p in pairs if low <= p[0] < high or (high == 100 and p[0] == 100)]
        if group:
            said = sum(p[0] for p in group) / len(group)
            came = 100 * sum(p[1] for p in group) / len(group)
            yield f"| {low}–{high}% | {len(group)} | {said:.0f}% | {came:.0f}% |"


def cmd_cases(_args):
    played = [g["case"] for g in load("career.json", [])]
    rows = [f"- `{c}`{' (played)' if c in played else ''}" for c in case_ids()]
    emit("## Cases\n\n" + "\n".join(rows), "Start one with `new --case NAME`.", playing=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Crisis Advisor game engine")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("new", help="start a crisis (random unplayed one by default)")
    p.add_argument("--case", help="start this case")
    p.add_argument("--replace", action="store_true", help="drop the game in progress")
    p.set_defaults(run=cmd_new)
    sub.add_parser("status", help="show the current scene again").set_defaults(run=cmd_status)
    p = sub.add_parser("ask", help="ask one or two of the numbered questions")
    p.add_argument("keys", nargs="+")
    p.set_defaults(run=cmd_ask)
    p = sub.add_parser("advise", help="give advice: an option letter, or 'other'")
    p.add_argument("key")
    p.set_defaults(run=cmd_advise)
    p = sub.add_parser("forecast", help="record the chance of war and move on")
    p.add_argument("percent")
    p.set_defaults(run=cmd_forecast)
    p = sub.add_parser("guess", help="name the crisis and see the debrief")
    p.add_argument("words", nargs="*")
    p.add_argument("--none", action="store_true", help="the player has no idea")
    p.set_defaults(run=cmd_guess)
    sub.add_parser("career", help="score and calibration so far").set_defaults(run=cmd_career)
    sub.add_parser("cases", help="list the cases").set_defaults(run=cmd_cases)
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except GameError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    sys.exit(main())
