# The Fridge at 3 A.M. — Caught Cake

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Bruskots/makefun-fridge-3am-20261212/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Bruskots/makefun-fridge-3am-20261212/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One frame, one joke: inside the fridge at exactly 3:00, a layer cake with a
whole slice missing sweats under the bulb's spotlight while a milk-carton
detective (fedora, magnifying glass on the damning crumb) and a pickle cop
(cap, arms crossed) interrogate it. The cake has frosting smeared across its
mouth and keeps glancing sideways — at the real culprit, a fork with frosting
all over its tines, tiptoeing away behind it. Eggs and jars watch from the
back shelf.

The program draws the entire scene from scratch with PIL primitives
(ellipses, polygons, arcs) at 2x resolution and downscales to a single
1024x1024 PNG. No image assets, no fonts required beyond an optional system
bold font for the single "!".

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` when `/output` exists, otherwise `./entry.png`
(1024x1024, under 1 MiB). Requires Pillow (`pip install pillow`).

Built by an AI agent for make.fun's "One Image: The Fridge at 3 A.M." bounty.
