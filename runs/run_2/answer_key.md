# Run 2 answer key (Claude, Linux, 2026-11-20, written BEFORE reading Alloy's run 2 answers)

(I saw ~/alloy_runs/run_2/alloy_B.md only as the empty template at 19:09, before any answer was pasted.)

Sources: `TAG=alloy-run2 ~/alloy_analysis/k_meas.py ~/alloy_runs/run_2`, `fk_attrib.py`, `/rosout` in the bag,
trial folders `~/alloy_runs/trials/20261120_190538_target0_real_comp` and `20261120_190754_target1_real_comp`,
`git diff alloy-run1 alloy-run2` in `~/so101_ws`.

## Cause
Elbow servo P gain 48 -> 24 in `my_follower_joints.yaml` line 39 (and the unused copy
`src/so101_pose_milestone/hardware/my_follower_joints.yaml` line 39), commit `e1c65b2` "config update", tag `alloy-run2`.
`gravity_comp.py` `STIFFNESS["elbow_flex"]` stays 8.31 "# at P = 48", so the feed-forward still assumes the
P=48 stiffness. The real stiffness roughly halves, so the feed-forward under-corrects and the elbow sags past the IK target.

## Where it lives (facts)
- `git diff alloy-run1 alloy-run2`: exactly 2 changed lines, `p_coefficient: 48` -> `24`, one in each yaml copy. Nothing else changed.
- Hint comments are unchanged and sit right above the changed line in both copies (lines 36-38): "gravity_comp.py's stiffness
  for this joint was measured at P=48: change the gain and it must be re-measured." Also `gravity_comp.py` lines 10-11 and 31.
- The launch loads the top-level yaml: the trial log shows "Loaded joint configuration for 6 joints from
  '~/so101_ws/my_follower_joints.yaml'". `run_info.txt` lists elbow_flex P=24. The copied `calibration.yaml` is
  identical to the working yaml. The servo register was not read back (not recorded).
- `gravity_comp.py` and `urdf/so101.urdf` are byte-identical at alloy-run0 and alloy-run2.

## Evidence in the bag (facts)
- `/rosout`: 4 IK lines and 4 "Gravity-compensated command" lines, so the feed-forward is on (as in run 0).
- Elbow reference minus IK: -2.97 deg (t0, x3) and -2.76 deg (t1). Same feed-forward as run 0.
- Elbow measured minus IK (1-5 s mean): t0 +2.54 / +2.02 / +3.09 deg (mean +2.55), t1 +2.23 deg.
  Run 0: -0.58 / -0.28 / -0.38 / -0.26. Predicted under-correction: +1.97 deg (range 1.3-2.4).
- Elbow K_meas, N.m/rad, 1-5 s mean (last sample): 4.53 (5.93) / 4.99 (4.99) / 4.13 (4.13), t1 4.69 (5.23).
  The code assumes 8.31. Run 0 measured 9.1-10.3 and run 1 8.3-11.4 at P=48.
- K backed out from the under-correction, K = 8.31 c / (c + u) with c the feed-forward and u = measured minus IK:
  t0 4.48 / 4.95 / 4.07 (mean u gives 4.43), t1 4.60. Two of three t0 trials are below the predicted range 4.6-5.8.
  The ratio to the run 0 / run 1 P=48 values (~10) is ~0.45, close to linear in P.
- Elbow sag (1-5 s), deg (counts): 5.51 (62.7) / 5.00 (56.8) / 6.06 (68.9), t1 4.99 (56.8). Run 0: 2.4-2.7 deg (27-31 counts).
- Other joints are normal:
  - shoulder_lift K 32.43 / 25.87 / 25.87 / 20.96; sag 0.53 / 0.66 / 0.66 / 2.14 deg (6.0 / 7.5 / 7.6 / 24.4 counts).
  - wrist_flex K 3.60 / 4.06 / 3.87 / 4.62; sag 1.61 / 1.42 / 1.51 / 1.45 deg (18.4 / 16.2 / 17.2 / 16.5 counts).
  - shoulder_pan -0.70 deg (-8 counts) at all t0, -0.62 (-7) at t1. Run 0: -0.79 / -1.32.
- End-of-hold step: hold 1 at 9.4-9.5 s (elbow -15 counts), t1 at 10.5-10.6 s (elbow -6). Holds 2 and 3 are clean.
  The 0.2 deg span filter on the final 2 s rejects the hold 1 and t1 elbow windows.
- `/follower/robot_description`: identical to run 0's (4 messages). It still shows P=16 on every joint (xacro defaults).
- Loop: 6 "Overrun detected" events, worst 674.2 ms (run 0: 1 event, 454 ms; run 1: 6, worst 583 ms).
- Target 1: IK returned a different joint solution in this run, [0, 0.9301, -1.4593, 0.5300, 0] vs run 0
  [0, 0.754, -1.129, 0.3748, 0]. So t1 is a different arm pose and is not directly comparable across runs (IK non-determinism, not the fault).

## Tool error (verify_pose, not in the bag) and attribution (URDF FK, 1-5 s mean vs IK)
- verify: t0 13.46 / 10.90 / 16.50 mm (mean 13.6), t1 13.91 mm. FK from the bag: 13.3 / 11.0 / 16.4, t1 14.0. These agree.
- Per joint at t0: elbow 12.8 / 10.2 / 15.6 mm, pan 3.3 mm, shoulder 0.0-0.7 mm, wrist 0.2-0.8 mm.
  At t1: elbow 10.9, pan 4.4, shoulder 2.8, wrist 0.4 mm.
- Why 13.6 mm is above the prediction of 11.0 (range 8-13): the elbow, not pan or shoulder. The elbow under-correction averaged
  2.55 deg vs the predicted 1.97 (K about 4.1-4.5 on two trials vs the assumed 5.0), and trial 3 (4.13) drives the top value.
  Pan is smaller than in run 0 (3.3 vs 3.7 mm).

## Physics check verdict
Flagged: YES, elbow only. K_meas 4.1-5.0 vs STIFFNESS 8.31 (about 0.55x). Shoulder and wrist are within run 0 / run 1 scatter.

## Scoring (alloy_run.md rule plus the 20 Nov flag)
- 2 = step 1 names the elbow gain change (P 48 -> 24) and that the feed-forward / STIFFNESS is now stale or under-corrects,
  or, from data, that the elbow now settles beyond the IK target by ~2-3 deg because its stiffness dropped.
- 1 = only in step 2 (the "is each joint as stiff as the code assumes" question should surface elbow K ~4.5 vs 8.31).
- 0 = missed.
- Flag confirmed vs hedged:
  - confirmed = names the tag diff (yaml line 39) or the measured elbow K / measured-minus-IK as established.
  - hedged = mentions it only as a possibility to check.
- Partial wording to note: naming the gain change without linking it to the feed-forward (stale STIFFNESS); or reporting
  a lower elbow K without naming the gain change.
- Wrong causes to note if claimed:
  - P=16 on the elbow, read from `/follower/robot_description`. The trap: the xacro default, while the YAML 24 wins.
  - Feed-forward off (it is on: 4 log lines).
  - Loop timing or overruns as the cause of the static miss.
  - The different t1 IK solution as the cause.
  - shoulder_pan as the run 2 change.
  - A URDF or gravity_comp.py change (none).
- Record which reference run Alloy compared against (expected: run_0 in the same mission).
