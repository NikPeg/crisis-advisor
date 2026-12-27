![A king holds a weak hand of cards while his rival smiles and moves soldiers across the map](docs/banner.jpg)

# Crisis Advisor

Two countries are in a crisis, and you advise one of the rulers. You ask questions, say what to do and judge how likely war is. The names are invented, but the crisis really happened. At the end you find out which one it was and how it ended.

You play in a chat with your AI agent, such as Claude Code. The agent hosts the game and speaks for the ruler, and you do the thinking.

![A shortened game: the one-line install, a briefing, a question, advice, a forecast of 50%, and the result card](docs/demo.gif)

## Why play

Once a war has started, it is easy to say that everyone should have seen it coming. If nothing happens, it is just as easy to say that it was all a bluff. Here you have to decide before you know the ending, with only what the ruler's side knew at the time.

The other side may be lying about its strength or its plans. Moving troops to the border may be the only sensible answer, and it may also bring war closer. Giving way may settle the matter or invite the next demand. The game lets you try your judgment on real cases in four ways:

- **Forecast.** Give the chance of war three times as the crisis unfolds. This is your score. Claude has forecast the same crises, so you can try to beat it.
- **Advise.** Threaten, strike, wait, bargain or give way. The final decision is the ruler's, and at the end you can set your advice against it.
- **Find out which reports were wrong.** You hear what the ruler heard, and some of it may be mistaken, too confident or untrue. If a report is known to have been wrong, you will learn that at the end of the game.
- **See what moved events.** After each game you get one or two levers, such as a threat that was believed or a truce that helped one side more than the other. Many of them work in both directions.

A game takes 15–20 minutes. There are seventeen crises, from the 19th century to the 1990s. Some ended in war and some did not. The game does not count peace as a win or war as a loss: the score is only about how accurate your forecasts were.

## Who might like it

- People who love history but usually know how the story ends.
- People who follow politics and want to test their instincts where there is a right answer.
- Forecasters who want to practise giving honest percentages.
- Teachers of history or international relations who need a short case to argue about in class.

You do not need to know any history to play. If you recognise the crisis, that game stays out of your record.

## Install

You need Python 3.8 or newer. The game itself needs no packages, API keys or network.

### Claude Code

Run this in a terminal, not in a chat:

```bash
claude plugin marketplace add NikPeg/crisis-advisor && claude plugin install crisis-advisor@crisis-advisor
```

Then start a new session and say "let's play Crisis Advisor". When Claude asks for permission to run the game's script, choose the answer that stops it from asking again, or it will ask at every move.

### Any agent, with npx

```bash
npx skills add NikPeg/crisis-advisor
```

The [skills](https://github.com/vercel-labs/skills) tool asks which of your agents should get the game. It needs Node.js.

### By hand

Codex, Antigravity, OpenCode, Cursor, GitHub Copilot CLI and Gemini CLI all read skills from `~/.agents/skills`, so one copy serves them all:

```bash
git clone https://github.com/NikPeg/crisis-advisor.git
mkdir -p ~/.agents/skills
cp -R crisis-advisor/skills/crisis-advisor ~/.agents/skills/
```

To install it for one project only, copy the folder to `.agents/skills/` in that project. For Claude Code without the plugin, use `~/.claude/skills/` or `.claude/skills/`.

## Play

Say "let's play Crisis Advisor". That should work in any agent that reads skills. Some also have a command:

| Client | Command |
|---|---|
| Claude Code, plugin | `/crisis-advisor:crisis-advisor` |
| Claude Code, copied skill | `/crisis-advisor` |
| Codex | `$crisis-advisor` |
| Antigravity | `/crisis-advisor` |
| Cursor | `/crisis-advisor` |
| OpenCode, GitHub Copilot CLI, Gemini CLI | just ask |

Answer in your own words, in any language: "ask the second one", "tell him to stall", "about 40%". You can stop at any point and say "continue the crisis" later. Ask for "my record" to see your scores.

## How it works

**The host is not told the answer.** The case files are sealed, and a script gives your agent one scene at a time. The model will often recognise the crisis anyway: in testing, even a small one named all sixteen that existed then. So the skill has rules against accidental hints, the script repeats them at every step, and the ruler's objections are written in advance. The seal is plain encoding, not encryption, so you can peek if you really want to.

**The score measures your forecasts.** The [Brier score](https://en.wikipedia.org/wiki/Brier_score) is the mean squared distance between your forecasts and what happened. Zero is perfect, and always answering 50% gives 0.25.

**You play against Claude Haiku 5.5.** It read the same briefings in advance and was told to judge by the text alone. When asked separately, it recognised every crisis, so it may have had an edge. Its mean Brier score is still only 0.25, the same as a coin, and [another run could change that](LIMITS.md#the-score).

**You can post the result card.** It shows your score and how close each forecast came to the truth. It does not show which way you leaned, what happened or which crisis it was. Cards are saved in `~/.crisis-advisor/cards`, as a PNG if your computer can make one and as an SVG if not.

**Explanations are labelled.** *Documented*, *disputed* and *unknown* tell you how firm each one is. *Hypothesis* marks the game's own guess about what moved events. The sources are listed at the end of every game.

The game has [limits](LIMITS.md): what your score can and cannot tell you, and where the facts come from.

## Your data

The unfinished game and your record stay on your computer in `~/.crisis-advisor`. If the home folder is read-only, as in some sandboxes, they go to `.crisis-advisor` in the current folder. Set `CRISIS_ADVISOR_HOME` to choose another place. Delete the folder to start over.

## Contributing

See [AGENTS.md](AGENTS.md) for the layout, the rules for writing a case and the checks. The readable cases are full of spoilers, so they are kept out of this repository.

## More from the author

If you want to hear about my new projects, subscribe to my Telegram channel: [@nikpeg_dramas](https://t.me/nikpeg_dramas).

## License

[MIT](LICENSE)
