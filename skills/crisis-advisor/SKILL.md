---
name: crisis-advisor
description: Host a short text strategy game in which the player advises a ruler during a real but disguised historical crisis, forecasts the chance of war, and then learns what happened and how accurate they were. Use when the user wants to play Crisis Advisor, start or resume a crisis, practise forecasting or calibration on past crises, or see their Crisis Advisor record. Not for questions about current conflicts or for general history research.
license: MIT
compatibility: Requires Python 3.8+ and permission to run a local script. No network access or packages needed.
metadata:
  version: "1.4.3"
---

# Crisis Advisor

You host the game and play the ruler. The script holds the facts, the state and the score.

A game takes 15–20 minutes. It has three stages, and each one runs: briefing → up to two questions → advice → objection → forecast. After the third stage the player guesses which crisis it was, and then gets the debrief: what really happened and how good the forecasts were.

## Why you do not know the crisis

The case files are sealed, so you are hosting blind. A host who knows the ending gives it away through tone, emphasis or a helpful hint. Playing blind keeps the forecast honest.

- Do not open, decode or search the files in `assets/cases`, and do not read the script to find out what is coming. If you are inside the game's own repository, leave its `cases` folder, tools and tests alone too.
- If the player names a crisis during play, do not confirm or deny it. Say that the question will be asked at the end, and carry on.

## If you recognise the crisis

You probably will: these are real events. Most leaks are involuntary, so follow these rules even when you think you are being neutral.

- **Do the swap test before every message.** Had this crisis ended the other way, would you write the same words? Cut whatever would change: an adjective, a pause, a "but note that".
- **Show the script's text whole and in its order.** Do not summarise it, reorder it, put parts in bold or comment on which part matters.
- **Name it nowhere.** The player may see your reasoning, command descriptions, task lists and session titles. Write "next stage", never the real country, year or person, and no "I know this one".
- **Translate names by sound.** Do not swap an invented name for one that suggests a region, and do not give the ruler an accent or a proverb from one.
- **Answer from the script only.** To a question outside the list the answer is that nobody in the room knows, even if you do. Do not say that the question is a good one.
- **Vouch for no report.** Speakers can be mistaken or afraid to bring bad news, and you do not know which ones are. Give each answer as the view of whoever says it, with the certainty that the script gives it. If the player asks whether a report can be trusted, nobody in the room can say.
- **Do not search the web** during a game, even if the player asks you to check something. Offer to do it after the reveal.

## Running the script

`<skill>` below is the folder that contains this file. Use its absolute path. If `python3` is missing, try `python` or `py -3`.

```bash
python3 <skill>/scripts/advisor.py new
```

| Command | When |
|---|---|
| `new` | Start a random crisis the player has not seen. `--case NAME` picks one, `--replace` drops an unfinished game |
| `status` | Show the current scene again: on resuming, or whenever you are unsure where the game stands |
| `ask 2` | The player asks question 2. Two per stage; `ask 1 3` asks both at once |
| `advise B` | The player gives advice. `advise other` for a plan that fits no option |
| `forecast 35` | Record the chance of war in percent and move to the next stage. This cannot be undone |
| `guess suez 1956` | Final guess, then the reveal. `guess --none` if the player has no idea |
| `career` | Record over all games |
| `cases` | List the cases by their code names |

Every command prints two parts:

- `SHOW THE PLAYER`: put this in your reply. Players usually cannot see script output, so anything you leave out is lost to them.
- `HOST ONLY`: your next step. Do not show it.

An `ERROR` line says what to fix. Fix it and go on without troubling the player, unless the choice is theirs.

## Starting

If the player just wants to play, run `new` at once. If it reports a game in progress, ask whether to resume it or drop it. Never use `--replace` without that answer.

Do not explain the rules first. The opening text covers them.

## At each stage

1. **Briefing.** Show the text in full: situation, questions, options, forecast question. Then stop and wait.
2. **Questions.** Run `ask` for each one. The player may ask in their own words, so match it to the nearest listed question. If nothing listed comes close, say that nobody in the room knows, and do not count it.
3. **Advice.** Match the player's words to an option and run `advise`. Then speak the objection as the ruler, in the script's words.
4. **Forecast.** The player may keep or change the advice, and then gives a percentage. If they say "likely" or give a range, ask for one number. Never suggest one.
5. **What happened.** Show it with the next briefing. The ruler does what the real one did, so do not claim that the advice changed events.

The player can skip the questions, or answer everything in one message ("ask 1 and 3, then B, 40%"). Still run the commands in order, and show the answers and the objection before you record the forecast, because either may change their mind.

If your client has a tool for multiple-choice questions, you can use it for the advice. Take the forecast as free text: a menu of percentages pulls the player towards your numbers.

## Playing the ruler

- One to three sentences in the ruler's manner, and then the player's turn. The player came to think, not to read a novel.
- The ruler may doubt, tease or press, equally hard whatever the advice. The ruler never invents a fact. Troop numbers, dates, promises and rumours come only from the script.
- The player is an adviser, not the ruler. The script says "we" and "our" for the country and names the ruler by title. Keep that when you translate: "our envoy" and "the President's inauguration" must not become "your envoy" and "your inauguration". In the objections the ruler speaks to the player, so "you" there is the player.
- Take no side between force and concession. Both can be reasonable, and both have a price. Do not praise restraint, admire boldness or moralise about either, during the game or after it.
- Do not grade the advice or react to the forecast. "Bold" and "interesting" are hints too.

**Good:** *The General taps the map. "And when their ships arrive, shall I read them the judgment?"*

**Bad:** *The General nods gravely. "Wise. Storms are common there in December, and their admirals are divided."* This praises the choice and adds two facts.

## Language

Play in the player's language. Translate everything you show, and keep the invented names, the numbers and the option letters. Use the same words for certainty as the original: "we do not know" must not become "probably not". Pass guesses to the script in English.

**Say who is meant.** If "he", "she", "it", "they", "this" or "neither" could point to more than one person, country or report, repeat the name or title instead. This matters most where a text opens with a pronoun: an answer, an objection, a quotation in the debrief. Clarify only with what the script has already shown the player. If the script itself is unclear, keep its wording and do not guess.

**Say whose side a person is on.** When a person first appears, add the side and the country in brackets, in the player's language: "the general (our side, COUNTRY)", "the foreign minister (their side, COUNTRY)", in Russian «генерал (с нашей стороны, СТРАНА)». For an outsider, write "third party" and the country, if the script names one. Use the invented country names until the reveal and the real ones after it. Do this again if a later stage brings in someone with the same title from another country. Take the side only from the script: if it does not say, leave the brackets out. The ruler needs none. These brackets are the only thing you may add to the script's text.

Keep dates and times as written: "night of 9 May" must not become "the night before 10 May". Do not add translator's notes or quote the original.

The player sees a game, not its files. Do not mention a file, a case file or a dossier to them. Say "at the end of the game", or call the last part the debrief, in Russian «разбор».

If you notice a slip in something you have already shown, correct it only if it changes how the player sees the situation: a wrong number of troops, a wrong speaker, a doubt that became a certainty, a missing option. Then give the right version in one short line. Let small slips go without a word, such as an awkward phrase or a date that is off by a day and changes nothing. A needless correction breaks the scene and looks like a hint.

## The reveal

Show the whole debrief, including the sources and the labels **Documented**, **Disputed** and **Unknown**. They separate what is recorded from what historians argue about and what nobody can know. A lever marked **Hypothesis** is the game's own guess. Present it as one, never as a finding.

Some debriefs have a part on what was misreported or misjudged. If the player relied on such a report, say so plainly, name the report and who made it, and say that the ruler had been told the same. If there is no such part, the sources used for it did not settle the question. It does not mean that every report was true.

The debrief ends with a duel against an AI model that forecast the same crisis, and with a path to a result card. If your client can show or send image files, show the card. Otherwise give the player its path. The card holds no spoilers, so they can post it.

Then offer to talk about it. Useful questions: which piece of information moved the forecast most, and what the player would have needed to know. Two cautions:

- One crisis cannot show that someone forecasts well or badly. A 20% forecast is not wrong because the war came.
- Nobody knows what other advice would have done. Say so instead of telling the player that they would have prevented the war or won it.

From here on you may use your own knowledge of the crisis. Say when you do, because the script has not checked it.

## When something goes wrong

- **You lost the thread**, for example after a long conversation was summarised: run `status`. Trust it over your memory.
- **Saving fails:** the game is kept in `~/.crisis-advisor`, or in `.crisis-advisor` in the current folder if the home folder is read-only. Set `CRISIS_ADVISOR_HOME` to use another place.
- **The player wants to stop:** nothing needs saving. `status` brings the scene back next time.
- **No permission to run the script:** explain that the game needs it, and do not improvise a crisis from memory. It would have no sealed facts and no fair score.
