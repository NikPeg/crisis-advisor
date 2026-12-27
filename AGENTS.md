# Working on this repository

`cases/` holds the answers. If the user is going to play, do not quote from it.

## Do not give a crisis away

Players clone this repository and read its commits, and agents recognise most of the crises at once. A hint is usually involuntary. So, everywhere outside `cases/`:

- Never write the real name, place, person or year of a crisis: not in code, tests, docs, commit messages, issues or pull requests. Use the code name of the case. A test checks the files, but it cannot check commits.
- In conversation, do not say how a case ends or which ones end in war until the user has said that they do not mind spoilers. "This one is well known" is a hint too.
- **Swap test:** if the crisis had ended the other way, would you write the same sentence? If not, cut it.
- The script may tell the host only what the player already knows. Do not add ending-dependent text to anything printed before the reveal, the result card included.
- While hosting a game here, do not open `cases/`, `tools/`, `tests/` or the sealed files.

## Layout

- `skills/crisis-advisor/SKILL.md`: instructions for the agent that hosts the game.
- `skills/crisis-advisor/scripts/advisor.py`: the engine. Standard library only, Python 3.8+.
- `skills/crisis-advisor/assets/cases/*.case`: sealed cases, generated. Do not edit them.
- `skills/crisis-advisor/scripts/card.py`: draws the result card.
- `LIMITS.md`: what the score and the facts can be trusted for.
- `cases/*.json`: the readable sources of the cases. They are in a separate repository, because installing a plugin copies this one whole, and they are ignored by git here.
- `tools/seal.py`: checks the cases and seals them. Without the sources it checks the sealed copies.
- `tools/rival.py`: records the forecasts of the AI opponent.
- `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`: manifests for each client.

The skill folder must work when it is copied on its own, so nothing in it may depend on the rest of the repository.

## Checks

```bash
python3 tools/seal.py
python3 -m unittest discover tests
```

Get the sources first, if you have access: `git clone git@github.com:NikPeg/crisis-advisor-cases.git cases`. A changed case needs two commits, one in each repository.

Run both checks after any change to a case. `seal.py` rejects a case if a real name or a year is visible before the reveal.

## Writing a case

Copy the structure of an existing file in `cases/`.

1. **Prefer a crisis that few people would recognise**, between two states, with a clear outcome under the game's definition of war: regular forces on both sides and at least 1,000 killed in combat.
2. **Change names and withhold dates, but do not change facts.** Invented names should not hint at the region. Round off numbers that would identify the crisis.
3. **Show only what the ruler's side could know at that moment.** Everything learned later goes into `hidden`.
4. **Include signals in both directions** at each stage. If a reader can tell the ending from the tone, rewrite it.
5. **Offer options that a serious adviser could defend.** Each needs an objection and an `echo` that says what the record shows. If the record is silent, say so.
6. **Label every explanation**: `documented`, `disputed` or `unknown`. An outcome that followed an action was not necessarily caused by it.
7. **Add one or two levers**: who could have moved the outcome, and how. Mark a lever `documented` or `disputed` only if a listed source says so. If you see it only with hindsight, mark it `hypothesis`. Pick the ones that matter most: the player wants a page, not a treatise.
8. **List only sources you have read**, and check each number against them.
9. **Try it on someone who has not seen the file**, a person or an agent, and ask when they recognised the crisis.
10. **Record the AI opponent** with `tools/rival.py`. Its docstring explains how. Do not touch up its forecasts.

Without access to the sources, propose a case in an issue by its type and sources only, or send the file to the maintainer privately.

Do not add a case about a conflict that is still going on: its outcome cannot be scored.

## Releases

The version is stored in `SKILL.md` and in three `plugin.json` files. The tests fail if they differ.
