# Limits

## Which crises and which sources

- **The crises were picked by hand.** There is no written procedure for choosing them. The rules prefer crises that few people would recognise and that have a clear outcome, and leave out conflicts that are still going on. Another author would have picked others. Sixteen is also a small set: your score says how you did on these cases, not how well you would forecast the next war.
- **The share of wars was not sampled.** Do not carry it over to the real world, where most crises do not end in war.
- **You know from the start that it is a crisis.** Every case is here because it turned out to be worth telling. The rulers did not have that hint: for them it was one more report among many, and most border incidents are soon forgotten. You can use the hint without recognising anything: "an ordinary skirmish would not have made it into the game".
- **The game may therefore teach a wrong habit.** After many games you may see a crisis in every incident, or feel that something must be done each time. Doing nothing and waiting for the other side to lose interest is also a choice, with its own risks, but there are no quiet incidents here to practise it on. Good forecasts in the game do not show that you can pick the dangerous report out of a thousand ordinary ones. Do not rely on the game alone to train people who make such decisions.
- **Every crisis is cut into three stages.** Real ones had more turns, or fewer, and gave no notice of when the next decision was due. The cut was made afterwards by someone who knew which moments mattered. It also tells you how much is still to come, which no ruler knew.
- **The sources were not chosen by a set procedure either.** What was searched for, and what was read and rejected, is not recorded. A source that contradicts a case could have been missed without any sign of it.
- **Most sources are encyclopaedias.** About six links in ten lead to Wikipedia. Five cases rest on it alone, and two of those on a single article. Wikipedia retells the work of others and anyone can edit it, so academic writing does not normally accept it as a source. Take the facts here as a starting point and do not cite them. These links should be replaced by documents of the time and by the work of historians. That has not been done yet.
- **Sources are listed for a case, not for a sentence.** To check a claim you have to search all the sources of that case.
- **Voices are missing.** Most sources are in English. For many cases nothing was read in the languages of the two countries, and you see the crisis from one side only.

## What you are told after the game

- **You can check the texts yourself.** The readable sources of all the cases, with the history of their edits, are in [crisis-advisor-cases](https://github.com/NikPeg/crisis-advisor-cases). They give away every crisis, so play first. To see that the game uses the same texts, clone them into `cases/` and run `python3 tools/seal.py --check`: it names every copy that differs.
- **It was written by people who knew the ending.** Both kinds of signal are included on purpose, but some hindsight may have slipped in. The last stage of a crisis is often easier to call than the first.
- **Every case has levers because the format asks for them.** That can make events look easier to steer than they were. Most levers are marked as hypotheses, and nobody can rerun the crisis to check them. The game does not collect cases where the same lever was used and changed nothing.
- **Wrong reports were looked for afterwards, and not equally hard in every case.** Some briefings repeat an error because the ruler was given it. A crisis without a note on this may still contain errors. A wrong report does not show that it caused what followed: rulers are misinformed in crises of both kinds.
- **The labels are judgments.** Whether a claim is *documented* or *disputed* was decided for this game, without a second person to check it. *Documented* means that a listed source says so, not that historians agree.
- **AI took part.** Claude helped to write the cases, and models tend to share blind spots. There is no record of a review by a historian, by a model of another family or by readers with opposite views on the use of force. The rules ask for a neutral tone, but the choice of facts can still lean.
- **The talk after the reveal is not checked.** Your host adds its own knowledge there and may drift towards your opinion. Ask it for the strongest case against its explanation, and for sources.
- The characters' lines, and some of the judgments your advisers offer, were written for the game.

## The score

- **War has a threshold: 1,000 people killed in combat between regular forces.** Research on war uses the same number. [Correlates of War](https://correlatesofwar.org/data-sets/cow-war/) counts 1,000 battle-related deaths of combatants within twelve months, and [UCDP](https://www.uu.se/en/department/peace-and-conflict-research/research/ucdp/ucdp-definitions) counts 1,000 in a calendar year and calls smaller conflicts, from 25 deaths, minor. The game sets no period for the deaths. The number is a convention that makes cases comparable, not a natural border: a clash with 900 dead is "no war" here. So "no war" does not always mean that nobody was killed.
- **The three forecasts within a crisis share one outcome**, so they are not three independent tests.
- **The AI opponent is one roll of the dice.** Its forecasts come from single answers of one model. In an early test the same model was asked twice about fifteen unchanged cases. Its forecasts moved by 11 points on average, and its mean Brier score went from 0.20 to 0.27, from better than a coin to worse. In version 1.4.2 the wording of all sixteen cases changed, though not the facts, and the model was asked once more: the forecasts moved by 10 points, and the mean score went from 0.22 to 0.25. The setup of the runs may have differed. The game keeps the latest answers, whatever their score. Beating the AI once says little.
- **If you know diplomatic history well, you will recognise some of the crises.** Those games are scored for you but stay out of your record.
