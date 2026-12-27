# Limits

## Which crises and which sources

- **The crises were picked by hand.** There is no written procedure for choosing them. The rules prefer crises that few people would recognise and that have a clear outcome, and leave out conflicts that are still going on. Another author would have picked others. Sixteen is also a small set: your score says how you did on these cases, not how well you would forecast the next war.
- **The share of wars was not sampled.** Do not carry it over to the real world, where most crises do not end in war.
- **The sources were not chosen by a set procedure either.** What was searched for, and what was read and rejected, is not recorded. A source that contradicts a case could have been missed without any sign of it.
- **Most sources are encyclopaedias.** About six links in ten lead to Wikipedia. Five cases rest on it alone, and two of those on a single article.
- **Sources are listed for a case, not for a sentence.** To check a claim you have to search all the sources of that case.
- **Voices are missing.** Most sources are in English. For many cases nothing was read in the languages of the two countries, and you see the crisis from one side only.

## What the file tells you after the game

- **You can check the texts yourself.** The readable sources of all the cases, with the history of their edits, are in [crisis-advisor-cases](https://github.com/NikPeg/crisis-advisor-cases). They give away every crisis, so play first. To see that the game uses the same texts, clone them into `cases/` and run `python3 tools/seal.py --check`: it names every copy that differs.
- **It was written by people who knew the ending.** Both kinds of signal are included on purpose, but some hindsight may have slipped in. The last stage of a crisis is often easier to call than the first.
- **Every case has levers because the format asks for them.** That can make events look easier to steer than they were. Most levers are marked as hypotheses, and nobody can rerun the crisis to check them. The game does not collect cases where the same lever was used and changed nothing.
- **Wrong reports were looked for afterwards, and not equally hard in every case.** Some briefings repeat an error because the ruler was given it. A file without a note on this may still contain errors. A wrong report in a file does not show that it caused what followed: rulers are misinformed in crises of both kinds.
- **The labels are judgments.** Whether a claim is *documented* or *disputed* was decided for this game, without a second person to check it. *Documented* means that a listed source says so, not that historians agree.
- **AI took part.** Claude helped to write the cases, and models tend to share blind spots. There is no record of a review by a historian, by a model of another family or by readers with opposite views on the use of force. The rules ask for a neutral tone, but the choice of facts can still lean.
- **The talk after the reveal is not checked.** Your host adds its own knowledge there and may drift towards your opinion. Ask it for the strongest case against its explanation, and for sources.
- The characters' lines, and some of the judgments your advisers offer, were written for the game.

## The score

- **The three forecasts within a crisis share one outcome**, so they are not three independent tests.
- **The AI opponent is one roll of the dice.** Its forecasts come from single answers of one model. When the same model was asked again, its forecasts for the fifteen unchanged cases moved by 11 points on average, and its mean Brier score on them went from 0.20 to 0.27, from better than a coin to worse. The setup of the two runs may have differed. The game keeps the first answers, except for one case whose briefing was corrected. Beating the AI once says little.
- **If you know diplomatic history well, you will recognise some of the crises.** Those games are scored for you but stay out of your record.
