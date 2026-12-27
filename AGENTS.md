# Working on this repository

`cases/` holds the answers. If the user is going to play, do not quote from it.

## Do not give a crisis away

Players clone this repository and read its commits, and agents recognise most of the crises at once. A hint is usually involuntary. So, everywhere outside `cases/`:

- Never write the real name, place, person or year of a crisis: not in code, tests, docs, commit messages, issues or pull requests. Use the code name of the case. A test checks the files, but it cannot check commits.
- In conversation, do not say how a case ends or which ones end in war until the user has said that they do not mind spoilers. "This one is well known" is a hint too.
- **Swap test:** if the crisis had ended the other way, would you write the same sentence? If not, cut it.
- The script may tell the host only what the player already knows. Do not add ending-dependent text to anything printed before the reveal, the result card included.
- While hosting a game here, do not open `cases/`, `tools/`, `tests/` or the sealed files.

## Point of view

This is a historical and research project. It shows how rulers decided in real crises: what they knew, what they wanted, what they hid and what followed. It does not argue for or against the use of force, and it does not judge which side was right.

- Report an outcome, whether war or no war, as a fact. It is neither a success nor a failure of the player, the ruler or the game.
- Describe force, threats, bluff, delay, bargaining and concessions in the same way: the reason for the step, its cost, and what the record shows.
- A step can be reasonable for one side and still make war more likely. Say both when both are true.
- Do not claim that another choice would have prevented, won or caused a war. Nobody can check it.
- **Reversal test:** put the opposite policy into the sentence, a strike for a concession or the other way round. If the tone would have to change, rewrite it.

This applies to cases, levers, docs, images and the way the host talks.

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

Get the sources first: `git clone https://github.com/NikPeg/crisis-advisor-cases.git cases`. A changed case needs two commits, one in each repository.

Run both checks after any change to a case. `seal.py` rejects a case if a real name or a year is visible before the reveal.

## Writing a case

Copy the structure of an existing file in `cases/`.

1. **Prefer a crisis that few people would recognise**, between two states, with a clear outcome under the game's definition of war: regular forces on both sides and at least 1,000 killed in combat.
2. **Change names and withhold dates, but do not change facts.** Invented names should not hint at the region. Round off numbers that would identify the crisis.
3. **Show only what the ruler's side could know at that moment.** Everything learned later goes into `hidden`. If a source says that the ruler was misinformed, write the report as he received it, without a hint that it is wrong, and correct it in `misjudged`. The same field is for overconfidence and wrong estimates on either side. `told` quotes words from a briefing or an answer, and `seal.py` checks that they are there. Do not invent a deception: leave the field out if no source describes one.
   The player is an adviser, not the ruler. Write "we" and "our" for the country and name the ruler by title: "our envoy", "the President's inauguration". Only the ruler's objections say "you" to the player. `seal.py` checks this.
4. **Make it clear who is meant and whose side they are on.** Hosts translate the text, and in many languages countries, armies and people share the same pronouns.
   - Name the country of a foreign ruler, general, envoy or minister: "COUNTRY's general", not "the general". Write "our" for our own: "our chief of staff".
   - If two people hold the same office, name the country or place each time: "COUNTRY's governor", "the governor of the city".
   - Do not open a question, an answer, an option, an objection or an `echo` with "he", "she", "it" or "they" for a person or a country, unless the line just before it, the question or the option, names only one candidate. Write "COUNTRY will ask", not "They will ask".
   - A `told` quotation must make sense alone, because the debrief shows it without the question. Not "The minister thinks so", but what the minister thinks. Change the briefing or answer and `told` together.
   - Look at the nearest noun before each pronoun. In "The newspapers say that they hate us", it is the newspapers that hate us. If the wrong reading is possible, repeat the name.
   - If the sources do not say who is meant, do not guess: find out or leave it out.
5. **Include signals in both directions** at each stage. If a reader can tell the ending from the tone, rewrite it.
6. **Offer options that a serious adviser could defend.** Each needs an objection and an `echo` that says what the record shows. If the record is silent, say so. At every stage at least one option must use, threaten or prepare force, and at least one must not. Mark the first kind with `"force": true`; `seal.py` checks this. Make both kinds equally serious, with objections of equal weight.
7. **Label every explanation**: `documented`, `disputed` or `unknown`. An outcome that followed an action was not necessarily caused by it.
8. **Add one or two levers**: what moved events or could have moved them, by whom, and in which direction. Include what raised the risk or paid off as well as what lowered it, and say so when a lever works both ways. Mark a lever `documented` or `disputed` only if a listed source says so. If you see it only with hindsight, mark it `hypothesis`. Pick the ones that matter most: the player wants a page, not a treatise.
9. **List only sources you have read**, and check each number against them.
10. **Try it on someone who has not seen the file**, a person or an agent, and ask when they recognised the crisis.
11. **Record the AI opponent** with `tools/rival.py`. Its docstring explains how. Do it again for a case whose briefings or answers have changed. Do not touch up its forecasts.

To propose a case without giving it away, open a pull request in the repository of the cases. In an issue here, describe it by its type only.

Do not add a case about a conflict that is still going on: its outcome cannot be scored.

## Releases

The version is stored in `SKILL.md` and in three `plugin.json` files. The tests fail if they differ.
