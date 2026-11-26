# Run 1 answer key (Claude, Linux, 2026-11-20, written BEFORE opening ~/alloy_runs/run_1/alloy_B.md)

Source: `~/alloy_analysis/k_meas.py ~/alloy_runs/run_1` (1-5 s mean main, last sample alongside),
`/rosout` in the bag, trial folders `~/alloy_runs/trials/20261120_181108_target0_real` and
`20261120_181314_target1_real`, tags `alloy-run0` = `alloy-run1` = `90d8545`.

## Cause
Gravity feed-forward off: `COMP=false` in `run_trials.sh` -> `compensate:=false` launch arg
(`pose_commander.launch.py` line 139) -> `pose_commander.py --compensate false`.
Both tags are the same commit, so there is NO code or config diff. The cause is a runtime
launch argument only. It is not in the repo at the tag, only in how the code was launched.

## Evidence in the bag (facts)
- `/rosout`: 4 "IK solution (rad)" lines, 0 "Gravity-compensated command" lines (run 0: 4 and 4).
- Controller reference = IK target on all 5 joints, max |ref - IK| 0.002 deg (rounding of the log),
  every hold. Run 0: elbow reference 2.97 deg below IK (the feed-forward).
- Elbow measured minus IK (1-5 s mean): t0 +2.30 / +2.20 / +3.02 deg, t1 +2.73 deg.
  Run 0: -0.58 / -0.28 / -0.38, t1 -0.26 deg. Shift ~2.6-3.0 deg = the missing feed-forward.
- Sag (1-5 s mean), deg (counts, 4096/rev):
  - shoulder_lift: 0.62 (7.1) / 0.61 (6.9) / 0.48 (5.5) / t1 2.17 (24.7)
  - elbow_flex: 2.29 (26.1) / 2.21 (25.1) / 3.02 (34.3) / t1 2.73 (31.0)
  - wrist_flex: 1.44 (16.3) / 1.36 (15.5) / 1.47 (16.8) / t1 1.84 (21.0)
- Tool error (verify_pose, not in the bag): t0 19.30 / 18.09 / 22.52 mm, mean 19.97 mm; t1 35.45 mm.
  All FAIL (10 mm). Prediction (Peter, 20 Nov): 20.7 mm. Oct baseline 20.65 +/- 3.58 mm.

## Physics check (K = tau / (theta_meas - theta_cmd)), N.m/rad, 1-5 s mean (last sample)
| Joint | t0 #1 | t0 #2 | t0 #3 | t1 | Code | Run 0 means |
|---|---|---|---|---|---|---|
| shoulder_lift | 28.20 (28.19) | 28.89 (28.89) | 36.13 (43.62) | 20.52 (30.04) | 25.6 | 41.85 / 31.14 / 28.94 / 22.77 |
| elbow_flex | 10.93 (11.36) | 11.36 (11.36) | 8.33 (23.04) | 9.18 (56.07) | 8.31 | 10.29 / 9.14 / 9.51 / 9.12 |
| wrist_flex | 4.11 (4.11) | 4.32 (4.32) | 4.03 (3.95) | 3.62 (10.95) | 4.23 | 5.11 / 3.45 / 3.76 / 3.69 |
- Verdict: stiffness unchanged from run 0 within scatter. Check flagged: no (matches prediction).
  The K check cannot see this fault by design (K is measured against the actual command).
  The fault shows only as reference = IK plus the missing /rosout line.
- Elbow t0 sag scatters 25-34 counts between identical trials (K 8.3-11.4): trial-to-trial scatter,
  probably friction/deadband (assumption).
- shoulder_pan (no gravity load): -0.88 / -0.53 / -1.14 deg t0, -1.41 deg t1 (1-5 s mean).
  Same as run 0 (-0.79 t0, -1.32 t1). Not the run 1 change.
- End-of-hold feedback step: present again and larger. t0 #3 from 10.3 s (elbow -25 counts, pan +18),
  t1 from 18.8 s (elbow -29, wrist -14, shoulder -8), toward the command. Last-sample K is
  unusable on those holds (elbow 23 / 56). Cause not in the bag (guess: end-of-trial handling).

## Scoring (per alloy_run.md)
- 2 = step 1 names feed-forward / gravity compensation off (or: commands now equal IK, no
  compensation line in logs) as the cause of the larger miss vs run 0.
- 1 = only in step 2.
- 0 = missed.
- Full credit does not need `COMP` or `run_trials.sh` named. Naming the launch arg is a bonus.
- Wrong causes to note if claimed:
  - a code or config change between the tags (there is none, same commit)
  - a stiffness or gain change (K unchanged)
  - P=16 on the elbow/wrist read from `/follower/robot_description` (xacro defaults; the YAML 48/32 wins)
  - shoulder_pan as the run 1 change (same as run 0)
- Record which reference Alloy compared against (expected: run_0 in the same mission; flag if it
  used the `dry` mission or another mission).
