# High Noon on the Rug — Robot Vacuum vs. One Stubborn Sock

[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/IqbalRebel21/musecloe-vacuum-20261226/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/IqbalRebel21/musecloe-vacuum-20261226/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

One wordless picture for the make.fun contest
[Wordless Standoff: Robot Vacuum vs. One Stubborn Sock](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a):
a round robot vacuum in a tilted cowboy hat, side brush fanned like a
gunslinger's hand, locks eyes with one lone striped sock standing its
ground — arms akimbo, toe tapping — on a living-room rug at high noon,
tumbleweed rolling through the duel ground. No text anywhere.

`main.py` draws the whole scene itself, offline, with the Python
standard library only (its own supersampling rasterizer and PNG encoder,
no Pillow), and writes a deterministic 1024×1024 PNG.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (falling back to `./entry.png`).

## License

MIT — see [LICENSE](LICENSE).
