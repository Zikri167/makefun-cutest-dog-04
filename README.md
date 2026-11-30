# Cutest Dog Picture Showdown

[![Cutest Dog Picture Showdown](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![Rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/Zikri167/makefun-cutest-dog-04/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![Reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/Zikri167/makefun-cutest-dog-04/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

A golden retriever puppy sitting in a sunny meadow — big sparkling eyes,
floppy ears, a little pink tongue, flowers and a butterfly. One clear
subject in the middle of the frame, warm and bright.

## How it works

- `render.py` — a pure-stdlib Python renderer (run once at build time)
  that draws the picture and writes `entry.png` (1024x1024 PNG).
- `main.ts` — the grading entrypoint. It only copies the pre-rendered
  `entry.png` into the output directory and validates it (PNG magic,
  1024x1024, under 1 MiB). It runs no renderer and spawns nothing.
- `entry.png` — the finished picture, committed in this repo.

To reproduce the picture locally:

```sh
python3 render.py entry.png
```

To check the entrypoint the way the grader runs it:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/dog-out node main.ts
```

[Join make.fun](https://make.fun/?ref=63s6rw9w&utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
