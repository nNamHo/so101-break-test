# Breaking my robot arm on purpose to test Alloy

Peter Ho, 20-23 November 2026

I broke my SO-101 arm in 4 known ways, one per run, and asked Alloy to find each cause from the recording and the code. Run 0 is the normal arm. Run 5 is the normal arm again, to check for false alarms.

## Results

| Run | What I broke | In the code? | Tip error (normal: 4.8 mm) | Alloy |
|---|---|---|---|---|
| 1 | Turned off gravity correction | No | 20.0 mm | **Suspected, not proven** |
| 2 | Halved the elbow gain, left the old stiffness number | Yes | 13.6 mm | **Proven** |
| 3 | Elbow stiffness typo: 8.31 became 16.6 | Yes | 8.7 mm (still inside the 10 mm spec) | **Proven** |
| 4 | 86.5 g of coins in the gripper | No | 13.8 mm | **Suspected, not proven** |
| 5 | Nothing | n/a | 6.1 mm | **No false cause** |

## What stood out

- **Code faults: solid.** It proved both, and every number it gave matched my own check.
- **Physical faults: right idea, never closed.** It pointed to the right cause for runs 1 and 4 but never confirmed it, though the recordings held the proof:
  - Run 1: the recording logs the planner's target. With gravity correction off, the command matches it to 0.002°. Normally the elbow command sits 2.97° below it. One comparison settles it.
  - Run 4: its automatic summary already saw the gripper sitting 21° more open (the coin bag), but never linked it to a load.
- **The automatic first look misses faults that move the command.** It compares the command with what the arm did, so run 1 wasn't flagged and run 3 was called "similar to run_0".
- **Weighing the coins.** After scoring, I told it there was a weight in the gripper. It said **about 210 g**, with the weight behind the wrist. With the weight in the jaws, its own fit gives **87 g** (real: 86.5 g).
- **Two finds I didn't expect.** It caught a mistake in my own test (I was lifting the arm just before the motors switched off), and found that the driver reports stale positions as OK after failed reads.

![Alloy's estimated coin weight for each assumed position of the weight](fig1_payload.png)

Fig. 1. Alloy's coin-weight estimate for each position it assumed. With only two arm poses, weight and position trade off. Four or more poses would settle it.

## How far to trust this

One arm, 4 attempts per run, 2 poses. Alloy always had the code and knew both code versions, so runs 2 and 3 were the easy case. I wrote run 5's answer key after Alloy's first reply.

## In the repo

The recordings, tip-error logs, answer keys, my predictions (written before run 0), and a physics check that works out each joint's real stiffness from the URDF gravity load and the sag, and compares it with the number in the code. It caught runs 2, 3 and 4 and missed run 1, the one Alloy picked up from the logs (I set its alarm level after seeing these runs, and it raised one false flag on run 5, so it needs testing on new data). Code for each run: [nNamHo/so101-alloy-eval](https://github.com/nNamHo/so101-alloy-eval), tags `alloy-run0` to `alloy-run5`.

```
.
├── README.md
├── QUESTIONS.md        the four questions and how I scored the answers
├── PREDICTIONS.md      my predictions, written before run 0
├── fig1_payload.png
├── make_fig1.py        makes fig1_payload.png
├── runs/run_0 … run_5  recording (MCAP), answer key and tip-error logs
└── physics_check/      stiffness script and its results table
```

Happy to make more of these (a dragging cable, a loose part, worn gears) in whatever format is most useful to you.

---

Claude assisted with code, analysis and writing. The hardware, experiments and design decisions are mine.
