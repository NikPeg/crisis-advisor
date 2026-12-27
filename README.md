# Crisis Advisor

A text strategy game for AI coding agents. You advise a ruler in a crisis that really happened, under changed names. You say how likely war is. Then the file is opened, and you see what happened and how good your forecast was.

![A shortened game: the one-line install, a briefing, a question, advice, a forecast of 50%, and the result card](docs/demo.gif)

Works in **Claude Code**, **Codex**, **Antigravity**, **OpenCode** and other agents that read skills. It needs Python 3.8+ and nothing else: no API keys, no packages, no network.

A game takes 15–20 minutes. There are sixteen crises, from the 19th century to the 1990s. Some ended in war and some did not. After each one you see how you did against an AI that forecast the same crisis, and you get a picture of the result that gives nothing away.

## Install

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

### Codex, Antigravity and OpenCode, by hand

All three read skills from `~/.agents/skills`, so one copy serves them all:

```bash
git clone https://github.com/NikPeg/crisis-advisor.git
mkdir -p ~/.agents/skills
cp -R crisis-advisor/skills/crisis-advisor ~/.agents/skills/
```

To install it for one project only, copy the folder to `.agents/skills/` in that project. For Claude Code without the plugin, use `~/.claude/skills/` or `.claude/skills/`.

## Play

| Client | Start |
|---|---|
| Claude Code | `/crisis-advisor:crisis-advisor` as a plugin, `/crisis-advisor` as a copied skill |
| Codex | `$crisis-advisor` |
| Antigravity | `/crisis-advisor` |
| OpenCode | "Let's play Crisis Advisor" |
| Any | "Let's play Crisis Advisor" |

Answer in your own words, in any language: "ask the second one", "tell him to stall", "about 40%". You can stop at any point and say "continue the crisis" later. Ask for "my record" to see your scores.

## How it works

**The host is not told the answer.** Your agent runs the game, but the case files are sealed, and a script hands over one scene at a time. A strong model will often recognise the crisis anyway: in testing, even a small one named all sixteen. So the skill gives it rules against involuntary hints, the script repeats them at every step, and the objections come from the script, not from the model. The seal is plain encoding, not encryption. It prevents accidents, not cheating.

**Your advice does not change history.** The ruler hears you out, objects, and then does what the real one did. Nobody knows what your plan would have led to, and the game does not pretend to. At the end it sets your advice against what was actually tried.

**Your forecast is what gets scored.** You give the chance of war three times. The [Brier score](https://en.wikipedia.org/wiki/Brier_score) is the mean squared distance from the outcome: 0 is perfect, and always answering 50% gives 0.25. If you recognise the crisis, the game does not go into your record.

**You play against Claude.** Claude Haiku 5.5 read the same briefings in advance and gave its own three forecasts, stage by stage. It was told to judge by the text alone. Asked separately, it recognised every crisis, so it may have had an edge. Even so, its mean Brier score is 0.21, not much better than a coin. The duel counts only if you did not recognise the crisis.

**The card is safe to post.** It shows the score and how close each forecast came to the truth, but not which way you leaned, what happened or which crisis it was. It is saved in `~/.crisis-advisor/cards` as a PNG if your computer has a tool to make one (macOS does; elsewhere Chrome, Edge or `rsvg-convert` will do), and as an SVG otherwise.

**Causes carry a label.** The reveal marks each explanation as *documented*, *disputed* or *unknown*, and lists its sources.

## Limits

- Sixteen crises is a small set, picked by hand. Your score says how you did on these cases, not how well you would forecast the next war.
- The facts in the briefings come from the listed sources, many of which are encyclopaedia articles. The characters' lines, and some of the judgments your advisers offer, were written for the game.
- The AI's forecasts were recorded once, by one model. Another run would give other numbers.
- If you know diplomatic history well, you will recognise some of the crises. Those games are scored for you but stay out of your record.
- The author of each briefing knew the ending. Both kinds of signal are included on purpose, but some hindsight may have slipped in, and the last stage of a crisis is often easier to call than the first.
- The three forecasts within a crisis share one outcome, so they are not three independent tests.

## Your data

The unfinished game and your record stay on your computer in `~/.crisis-advisor`. If the home folder is read-only, as in some sandboxes, they go to `.crisis-advisor` in the current folder. Set `CRISIS_ADVISOR_HOME` to choose another place. Delete the folder to start over.

## Contributing

> [!WARNING]
> The readable cases are full of spoilers, so they are kept out of this repository.

See [AGENTS.md](AGENTS.md) for the layout, the rules for writing a case and the checks.

## More from the author

If you want to hear about my new projects, subscribe to my Telegram channel: [@nikpeg_dramas](https://t.me/nikpeg_dramas).

## License

[MIT](LICENSE)
