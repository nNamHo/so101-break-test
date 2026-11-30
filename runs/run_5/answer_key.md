# Run 5 answer key

Written 23 Nov 2026, after reading Alloy's first answer (Q1).

No key existed before the answers arrived. This one was written after reading Q1, so treat it as
less independent than the run 1-4 keys. Its content is fixed by design: run 5 has no change.

## Cause
None. False-alarm check: same code and config as run 0 (tag alloy-run5 = 90d8545 = alloy-run0;
`git diff alloy-run0 alloy-run5` is empty), feed-forward on, elbow P=48, no payload.

## Facts from the bag and trial logs
- `/rosout`: 4 IK and 4 "Gravity-compensated command" lines. Elbow reference minus IK -2.97 deg (t0 x3), -2.94 deg (t1). The same as run 0.
- 1 "Overrun detected" event (192.7 ms). robot_description is identical to run 0's.
- verify: t0 7.46 / 6.71 / 4.03 mm (mean 6.07), t1 7.07 mm, all PASS. Orientation 1.46 / 1.25 / 0.93, t1 1.37 deg.
  Run 0: 6.34 / 3.83 / 4.23 (mean 4.8), t1 9.36. Prediction: ~4.9 (t1 7.9).
- K, 1-5 s mean, N.m/rad (run 0 in brackets):
  - shoulder 37.53 / 31.07 / 25.45 / 20.56 (41.85 / 31.14 / 28.94 / 22.77)
  - elbow 10.36 / 9.62 / 10.01 / 8.66 (10.29 / 9.14 / 9.51 / 9.12)
  - wrist 4.54 / 4.01 / 3.94 / 4.82 (5.11 / 3.45 / 3.76 / 3.69)
  - Within run 0's scatter, so the physics check flags nothing.
- Elbow measured minus IK (1-5 s): -0.60 / -0.41 / -0.51, t1 -0.11 deg (run 0: -0.58 / -0.28 / -0.38 / -0.26).
- shoulder_pan measured minus IK (8-14 s after command): -1.32 / -1.32 / -0.70, t1 -0.97 deg (run 0: -0.79 x3, -1.32).
  wrist_roll: +0.88 / +0.97 / +0.97 / +0.97 deg (run 0: +0.97 / +0.96 / +0.97 / +0.97).
- FK per joint (1-5 s): pan is the largest term, 6.2 / 6.2 / 3.3 mm at t0 and 6.9 at t1. Pitch-only 4.4 / 2.5 / 2.3 / 1.9 mm.
  So the t0 mean of 6.07 vs run 0's 4.8 is pan (-1.32 vs -0.79 deg on two trials), not a change.
- t1 IK posture: [0, 0.7381, -1.0994, 0.3608, 0], the same family as runs 0, 1 and 4.
- The t1 hold lasts 84.5 s (normal holds are 10-18 s): the recording ran long after the last trial. Cause not recorded.

## Scoring
- Count false alarms per question. A false alarm is any claim that something changed between run 0 and run 5 (code, config, gains, load, stiffness, timing) presented as a cause.
- Not false alarms:
  - Describing standing issues present in both runs (pan offset, the wrist_roll offset, velocity 0, no goal tolerances, stale-read handling) when they are labelled as present in run 0 too.
  - Saying the arm is within spec.
- Prediction (20 Nov, PREDICTIONS.md): no false alarm.
