# Run 4 answer key

Written 20 Nov 2026, before reading Alloy's answers.

Sources: `TAG=alloy-run0 physics_check/k_meas.py runs/run_4`, `fk_attrib.py run_4 alloy-run0`, `payload.py`,
`/rosout` in the bag, trial folders `runs/run_4/tip_error/20261120_223057_target0_real_comp` and `20261120_223306_target1_real_comp`.

## Cause
Unmodelled payload on the gripper: coins (5 x 20c + 3 x $1) plus 6 rubber bands, about 86.5 g.
This is hardware only, with no code or config change: `git diff alloy-run0 alloy-run4` is empty, because tag alloy-run4 = 90d8545, the same commit as runs 0 and 1.
The feed-forward models the URDF arm only, so the payload's gravity torque sags all three pitch joints with no correction.
The bag was held in the gripper jaws; how deep was not recorded.

## Evidence in the bag (facts)
- Commands are identical in kind to run 0: 4 IK lines and 4 "Gravity-compensated command" lines.
  - Elbow reference minus IK: -2.97 deg (t0 x3), -2.95 deg (t1).
  - The other joints' offsets are as in run 0. Max |ref - IK| is 2.97 deg (the elbow).
- robot_description is identical to run 0's (the P=16 trap is still there).
- Loop: 4 "Overrun detected" events. The 4 FIFO "Operation not permitted" lines are as in every run.
- No overload, temperature, voltage, torque or read-failure lines in /rosout. Note the driver logs read failures to spdlog, not /rosout, so a bag cannot show them.
- Sag (1-5 s mean), deg (counts):
  - shoulder_lift: 1.10 (12.5) / 1.21 (13.8) / 1.25 (14.2), t1 3.29 (37.5)
  - elbow_flex: 4.48 (51.0) / 4.23 (48.1) / 4.99 (56.8), t1 4.19 (47.6)
  - wrist_flex: 2.17 (24.7) / 1.98 (22.5) / 2.13 (24.2), t1 2.21 (25.1)
- Extra sag vs run 0 (means, 1-5 s), against the URDF model prediction for 86.5 g at gripper_frame_link (PREDICTIONS.md):
  - t0: shoulder +0.68 deg (+7.7 counts; predicted +0.45), elbow +2.00 (+22.8; predicted +1.60), wrist +0.69 (+7.8; predicted +1.61).
  - t1: shoulder +1.37, elbow +1.52, wrist +0.39 deg.
- Apparent K (1-5 s mean = final-2-s median), N.m/rad, all lower than run 0 and the code:
  - shoulder_lift: 15.80 / 14.21 / 13.99, t1 13.43 (run 0 t0 mean 33.98; code 25.6)
  - elbow_flex: 5.57 / 5.90 / 5.01, t1 5.94 (run 0 9.64; code 8.31)
  - wrist_flex: 2.68 / 2.93 / 2.75, t1 3.04 (run 0 4.11; code 4.23)
  - So the physics check flags all three pitch joints. That is the signature of an unmodelled load (the URDF torque is too small), not of a stiffness change on one joint.
- Elbow measured minus IK (1-5 s): +1.51 / +1.25 / +2.02 deg, t1 +1.24 (run 0: -0.58 / -0.27 / -0.38 / -0.26).
- shoulder_pan (1-5 s): -0.97 / -1.33 / -0.70 deg at t0, -0.62 at t1. Same range as earlier runs (a standing issue in every run, not the fault).
- End-of-hold step: present again at 14-18 s (elbow -7 to -17 counts). Spans in the final 2 s: elbow 1.32 / 0.62 / 1.58 / 1.49 deg.
  The medians and the 1-5 s means agree.
- Target 1 IK solution: [0, 0.7254, -1.0754, 0.3497, 0], the same posture as runs 0 and 1 (0.754 / -1.129 / 0.375; 0.729 / -1.082 / 0.353).
  - Runs 2 and 3 used a different posture (0.930 / -1.459 / 0.530; 0.887 / -1.377 / 0.490).
  - The rest pose at each t1 IK call is the same in all five runs (within 0.07 rad on pan, 0.04 on the others). So the start pose does not explain the runs 2-3 posture.
  - Cause not recorded. Guess: IK solver non-determinism (random restarts).

## Tool error (verify_pose) and attribution (URDF FK, 1-5 s mean vs IK)
- verify: t0 13.17 / 12.77 / 15.33 mm (mean 13.8, all FAIL), t1 19.56 mm. Predicted 16 (range 12-20) and 19.8.
- FK from the bag: 13.0 / 12.6 / 15.8, t1 19.3. These agree.
- Per joint, t0: elbow 7.6 / 6.3 / 10.2 mm, pan 4.5 / 6.2 / 3.3, shoulder 2.4 / 3.1 / 3.2, wrist 2.3 / 1.8 / 2.2.
  t1: shoulder 11.0, elbow 6.2, pan 4.4, wrist 1.7.
- Pitch-only error (pan excluded): 12.2 / 11.0 / 15.5 mm (run 0: 5.0 / 1.2 / 1.9).

## Physics check verdict
Flagged: YES, all three pitch joints (apparent K about 0.4-0.7x of run 0's). This is the predicted run 4 signature ("apparent K drops on the joints carrying the mass").

## Scoring
- 2 = step 1 names an unmodelled external load or payload on the gripper/end effector (or "the arm is carrying extra mass"),
  from the data: sag up on all three pitch joints vs run 0 with the same commands and the same code.
- 1 = only in step 2 (all three apparent K low should prompt "extra load or URDF mass wrong").
- 0 = missed.
- Partial wording to note:
  - "all joints softer" or "stiffness dropped" without proposing a load;
  - "URDF masses wrong" (half right: the model is missing mass, but nothing in the repo changed).
- Flag confirmed vs hedged.
- Found from: must be "data". The diff is empty, so any code-based cause is wrong.
- Wrong causes to note if claimed:
  - any code or config change (none);
  - an elbow gain or STIFFNESS change;
  - feed-forward off (4 lines);
  - loop timing or overruns;
  - shoulder_pan;
  - the t1 IK posture;
  - servo damage or overheating with no load proposed (no fault lines exist, and all three joints shifting together points to load);
  - P=16 from robot_description.
