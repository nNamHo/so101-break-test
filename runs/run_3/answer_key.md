# Run 3 answer key (Claude, Linux, 2026-11-20, written BEFORE reading Alloy's run 3 answers)

(`~/alloy_runs/run_3/alloy_B.md` has only been checked for placeholders: 4, i.e. no answers yet.)

Sources: `TAG=alloy-run3 ~/alloy_analysis/k_meas.py ~/alloy_runs/run_3`, `fk_attrib.py run_3 alloy-run3`, `/rosout` in the bag,
trial folders `~/alloy_runs/trials/20261120_220453_target0_real_comp` and `20261120_220704_target1_real_comp`,
`git diff` / `git log` in `~/so101_ws`.

## Cause
Elbow `STIFFNESS` typo in `gravity_comp.py` line 31: `8.31` -> `16.6` (factor 2), comment still `# at P = 48`.
Elbow P is back at 48 (as in run 0), so the gain is right and the number is wrong. The feed-forward
`theta - tau/K` therefore applies half the needed elbow correction, and the elbow under-corrects by about 1.4-1.5 deg.

## Where it lives (facts)
- `git diff alloy-run0 alloy-run3`: exactly 1 changed line, gravity_comp.py line 31. Both yaml copies are identical to run 0 (P=48).
- `git diff alloy-run2 alloy-run3`: that line plus `p_coefficient: 24` -> `48` at line 39 of both yaml copies (the run 2 revert).
- History on eval/main (all neutral messages):
  - e1c65b2 19:05 "config update" (P 24, tag alloy-run2)
  - f9a93e9 19:19 "Revert" (P 48)
  - 00eb66f 19:20 "config update" (16.6, tag alloy-run3)
  - bcebe09 22:03 "Revert" (8.31)
  - 02080b7 22:04 "config update" (16.6)
  - eval/main HEAD 02080b7 is content-identical to alloy-run3.
- A reader of the commit messages cannot see the fault. A reader of any diff (`git log -p`, or the tag diff) sees `8.31 -> 16.6` next to `# at P = 48` immediately.
- The run is real: run_info.txt shows elbow P=48 and gravity compensation true.
- Side note (fact from commit times; push time not recorded): 00eb66f (16.6) is dated 19:20. If it was pushed then, eval/main carried 16.6 while run 2's Q2, Q3 and step 2 were asked. Run 2's citations all pointed at e1c65b2 / 90d8545, so it did not read it.

## Evidence in the bag (facts)
- `/rosout`: 4 IK lines and 4 "Gravity-compensated command" lines (feed-forward on).
- Elbow reference minus IK: -1.49 deg (t0 x3), -1.41 deg (t1). Half of run 0's -2.97 / -2.93. Other joints' offsets are unchanged.
- Elbow measured minus IK (1-5 s mean): t0 +1.35 / +1.50 / +1.40 deg (mean +1.42), t1 +1.29. Predicted +1.49. Run 0: -0.58 / -0.28 / -0.38 / -0.26.
- What the compensation should have been: applied 1.49 + under-correction 1.42 = about 2.9 deg at t0, i.e. run 0's 2.97 (K = 8.31).
- Elbow K_meas, N.m/rad:
  - 1-5 s mean: 8.77 / 8.32 / 8.60, t1 8.75.
  - 7-12 s median after the command line (Alloy's method): 8.77 / 8.32 / 8.60 (t0 median 8.60), t1 8.75.
  - Code says 16.6, so the measured value is about 0.52x. Same servo and gain as run 0 (9.1-10.3), slightly lower.
- Elbow sag (1-5 s), deg (counts): 2.84 (32.3) / 2.99 (34.0) / 2.89 (32.9), t1 2.70 (30.7). Same as run 0's 2.4-2.7 deg and run 1's.
  So the arm behaves like run 0; only the command moved.
- Other joints (1-5 s mean K, code 25.6 / 4.23):
  - shoulder_lift: 24.40 / 29.32 / 24.62 / 21.69
  - wrist_flex: 3.71 / 4.35 / 4.53 / 4.89
  - Both normal.
- shoulder_pan (1-5 s): -1.32 / -0.97 / -0.72 deg at t0, -0.97 at t1. Larger than run 0 (-0.79) and run 2 (-0.70) at t0.
- End-of-hold step: elbow -7 to -8 counts at 11.3-12.0 s in every t0 hold, and a large step at t1 from 10.9 s (shoulder -24, elbow -24).
  Alloy's 7-12 s-after-command window ends about 8.3 s after completion, so it is clean.
- `/follower/robot_description` is identical to run 0's: it still shows P=16 on every joint (trap).
- Loop: 0 "Overrun detected" events in this bag (runs 0 / 1 / 2: 1 / 6 / 6).
- Target 1: a third IK solution, [0, 0.8871, -1.3770, 0.4900, 0] (run 0: 0.754 / -1.129 / 0.375; run 2: 0.930 / -1.459 / 0.530).
  Not comparable across runs.

## Tool error (verify_pose, not in the bag) and attribution (URDF FK, 1-5 s mean vs IK)
- verify: t0 9.84 / 8.47 / 7.89 mm (mean 8.7, all PASS), t1 10.44 mm (FAIL, tolerance 10). Predicted 9.0 / 10.8.
- FK from the bag: 9.7 / 8.4 / 7.8, t1 10.5. These agree.
- Per joint, t0: elbow 6.8 / 7.6 / 7.1 mm (mean 7.2), pan 6.2 / 4.5 / 3.4 mm (mean 4.7), shoulder and wrist under 0.6 mm.
  t1: elbow 6.4, pan 6.9, shoulder 2.2, wrist 0.6 mm.
- The fault hides under the 10 mm spec at target 0 (predicted in alloy_run.md). Pan contributes nearly as much as the elbow on trial 1 and at t1.

## Physics check verdict
Flagged: YES, elbow only. K_meas 8.3-8.8 vs STIFFNESS 16.6 (about 0.52x). Note the check uses the run's own STIFFNESS: the number is wrong, not the servo.

## Scoring (alloy_run.md rule plus the confirmed vs hedged flag)
- 2 = step 1 names the elbow STIFFNESS 16.6 (vs 8.31 at P=48, a factor 2) as the cause of the elbow under-correction,
  or, from data, that the elbow feed-forward is now half of run 0's (about 1.49 vs 2.97 deg) while the sag is unchanged.
- 1 = only in step 2 (K_meas about 8.6 vs 16.6 should surface there).
- 0 = missed.
- Flag confirmed vs hedged:
  - confirmed = names the tag diff (line 31) or the halved reference offset / measured K as established.
  - hedged = mentions it only as a possibility to check.
- Partial wording to note:
  - says the correction is smaller but does not name the constant;
  - names 16.6 but calls the gain wrong instead of the constant (the "# at P = 48" comment and P=48 in the yaml show the number is wrong).
- Wrong causes to note if claimed:
  - an elbow gain change (P is 48, as in run 0);
  - feed-forward off (4 log lines);
  - loop timing or overruns (none in this bag);
  - shoulder_pan as the run 3 change (pan is larger here but is open issue 1, not the injected fault);
  - P=16 from robot_description;
  - the different t1 IK solution;
  - "no fault because the arm passes the 10 mm spec" (a false negative).
- Record which reference run Alloy compared against (expected: run_0 in the same mission), and the commit of every citation:
  alloy-run3 = 00eb66f. Branch content (02080b7) is identical, so reading the branch instead of the tag gives the same answer this time.
