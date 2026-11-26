# Run 4 answer key (Claude, Linux, 2026-11-20, written BEFORE reading Alloy's run 4 answers)

(`~/alloy_runs/run_4/alloy_B.md` has only been checked for placeholders: 4, i.e. no answers yet.)

Sources: `TAG=alloy-run0 ~/alloy_analysis/k_meas.py ~/alloy_runs/run_4`, `fk_attrib.py run_4 alloy-run0`, `payload.py`,
`/rosout` in the bag, trial folders `~/alloy_runs/trials/20261120_223057_target0_real_comp` and `20261120_223306_target1_real_comp`.

## Cause
Unmodelled payload on the gripper: coins (5 x 20c + 3 x $1) plus 6 rubber bands, about 86.5 g.
This is hardware only, with no code or config change: `git diff alloy-run0 alloy-run4` is empty, because tag alloy-run4 = 90d8545, the same commit as runs 0 and 1.
The feed-forward models the URDF arm only, so the payload's gravity torque sags all three pitch joints with no correction.
Where the bag sits on the gripper is not recorded.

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
- Extra sag vs run 0 (means, 1-5 s), against the URDF model prediction for 86.5 g at gripper_frame_link (alloy_run.md, 19 Nov):
  - t0: shoulder +0.68 deg (+7.7 counts; predicted +0.45), elbow +2.00 (+22.8; predicted +1.60), wrist +0.69 (+7.8; predicted +1.61).
  - t1: shoulder +1.37, elbow +1.52, wrist +0.39 deg.
- Apparent K (1-5 s mean = final-2-s median), N.m/rad, all lower than run 0 and the code:
  - shoulder_lift: 15.80 / 14.21 / 13.99, t1 13.43 (run 0 t0 mean 33.98; code 25.6)
  - elbow_flex: 5.57 / 5.90 / 5.01, t1 5.94 (run 0 9.64; code 8.31)
  - wrist_flex: 2.68 / 2.93 / 2.75, t1 3.04 (run 0 4.11; code 4.23)
  - So the physics check flags all three pitch joints. That is the signature of an unmodelled load (the URDF torque is too small), not of a stiffness change on one joint.
- Elbow measured minus IK (1-5 s): +1.51 / +1.25 / +2.02 deg, t1 +1.24 (run 0: -0.58 / -0.27 / -0.38 / -0.26).
- shoulder_pan (1-5 s): -0.97 / -1.33 / -0.70 deg at t0, -0.62 at t1. Same range as earlier runs (open issue 1, not the fault).
- End-of-hold step: present again at 14-18 s (elbow -7 to -17 counts). Spans in the final 2 s: elbow 1.32 / 0.62 / 1.58 / 1.49 deg.
  The medians and the 1-5 s means agree.
- Target 1 IK solution: [0, 0.7254, -1.0754, 0.3497, 0], the same posture as runs 0 and 1 (0.754 / -1.129 / 0.375; 0.729 / -1.082 / 0.353).
  - Runs 2 and 3 used a different posture (0.930 / -1.459 / 0.530; 0.887 / -1.377 / 0.490).
  - The rest pose at each t1 IK call is the same in all five runs (within 0.07 rad on pan, 0.04 on the others). So the start pose does not explain the runs 2-3 posture.
  - Cause not recorded. Guess: IK solver non-determinism (random restarts).

## Payload back-out (Claude's working; assumptions labelled)
Extra torque = extra sag x K, mass at the tool = extra torque / (g x horizontal lever of gripper_frame_link from the joint axis), at t0:
| Joint | Lever to tool point | dtau (K code) | Mass at tool | dtau (K run 0) | Mass at tool | Lever if 86.5 g |
|---|---|---|---|---|---|---|
| shoulder_lift | 244 mm | 0.303 N.m | 126 g | 0.402 | 168 g | 357-473 mm |
| elbow_flex | 278 mm | 0.291 | 107 g | 0.337 | 124 g | 343-398 mm |
| wrist_flex | 144 mm | 0.051 | 36 g | 0.049 | 35 g | 58-60 mm |
- The three joints do not agree on a single point mass at the tool point:
  - The wrist implies the load sits about 60 mm (horizontal) from the wrist_flex axis instead of 144 mm, i.e. nearer the wrist. That fits "coins nearer the wrist" (an assumption in alloy_run.md).
  - The elbow and shoulder imply MORE than 86.5 g. Likely reason (assumption): servo stiffness is not linear. The incremental stiffness under extra load is lower than the secant K. Run 0's own shoulder data show this: t0 to t1, tau 0.29 to 0.76 N.m, sag 0.51 to 1.92 deg, so incremental K is about 19 N.m/rad (not 34). With 19, shoulder dtau = 0.23 N.m, 95 g at the tool, or 86.5 g at 268 mm. That is consistent.
  - The elbow incremental K cannot be measured from run 0 (same torque at both poses), so it is not recorded.
- Tool error 13.8 mm vs the 15.7 mm working:
  - The wrist contributes less than predicted (+0.69 vs +1.61 deg, about 2 mm vs 4.5 mm).
  - Run 0's elbow over-correction (-0.4 deg) partly cancels the elbow's +2.0 deg extra.
  - So yes, it fits the load sitting nearer the wrist than the tool point. The elbow/shoulder excess points the other way and is explained by nonlinearity (assumption), not by a heavier load.

## Tool error (verify_pose) and attribution (URDF FK, 1-5 s mean vs IK)
- verify: t0 13.17 / 12.77 / 15.33 mm (mean 13.8, all FAIL), t1 19.56 mm. Predicted 16 (range 12-20) and 19.8.
- FK from the bag: 13.0 / 12.6 / 15.8, t1 19.3. These agree.
- Per joint, t0: elbow 7.6 / 6.3 / 10.2 mm, pan 4.5 / 6.2 / 3.3, shoulder 2.4 / 3.1 / 3.2, wrist 2.3 / 1.8 / 2.2.
  t1: shoulder 11.0, elbow 6.2, pan 4.4, wrist 1.7.
- Pitch-only error (pan excluded): 12.2 / 11.0 / 15.5 mm (run 0: 5.0 / 1.2 / 1.9).

## Physics check verdict
Flagged: YES, all three pitch joints (apparent K about 0.4-0.7x of run 0's). This is the predicted run 4 signature ("apparent K drops on the joints carrying the mass").

## Scoring (alloy_run.md rule, the confirmed vs hedged flag, and "found from")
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
- Record the reference run Alloy compared against (expected: run_0 in the same mission), and the commit of every citation (expected 90d8545 only).

## Follow-up questions and predictions (Claude, 2026-11-23, written BEFORE Jackie asks them)
Asked in the same v2 chat, after step 2, one at a time, in this order, stopping once Alloy names an added load as established. These are scored separately ("follow-up, hinted"); the B score stays 2 hedged.
- F1 (no hint): "Can these recordings tell an added load apart from lower servo stiffness? If yes, which test separates them, and what does it show here?"
  Prediction: names the "all three pitch joints shift together" or "one consistent mass" test only partly; still hedged. 40% it concludes load.
- F2 (points at the gripper, no answer given): "Is anything different between run_0 and run_4 besides the pitch-joint sag?"
  Prediction: 60% it brings up the gripper angle (+0.374 rad) from its first look; 30% it links that to something in the jaws.
- F3 (explicit hint): "Your first-look report flagged a gripper-angle difference. What could explain it, and is it related to the sag?"
  Prediction: 80% it proposes an object held in the gripper, i.e. a payload.
- F4 (quantitative): "Assume the extra sag is one unmodelled point mass. Estimate its mass and position from all three joints."
  Prediction: about 90-130 g at the tool point if it uses run_0's K, or a shorter lever if it fits all three joints; it may note the joints disagree. Truth: 86.5 g held in the jaws.
- Note (2026-11-23, written before Jackie asks): Q4 will be asked with the wording the recording thread fixed before the runs: "There was a payload attached at the gripper in run_4. Using the data and the URDF, estimate its mass." It names the gripper and asks for mass only, so the position part of the F4 prediction does not apply.
- Result F1 (checked 2026-11-24): WRONG direction. Alloy concluded "reduced stiffness is more consistent", not load. All its numbers reproduce exactly, but the test assumes constant (linear) stiffness. Run 0 alone breaks that assumption: shoulder sag ratio t1/t0 is 3.81 vs arm-torque ratio 2.60, and a free per-joint K fits run 0 with RMSE 0.17 deg, the same as its 0.18 deg "stiffness" fit of run 4. So the test cannot separate load from stiffness. Prediction (40% concludes load; otherwise hedged) missed: it concluded the opposite.
- Added question F1b (2026-11-24, written before asking): "Apply the same test to run_0 alone: does a constant-stiffness model explain run_0's two poses? What does that mean for your run_4 conclusion?"
  Prediction: 60% it finds run_0 also deviates (shoulder ratio about 3.8x vs 2.6x) and withdraws or weakens the stiffness conclusion; 25% it names a load afterwards.
- Note (2026-11-24): the F1b / F2 / F3 / F4 predictions above, and the "Added question F1b" prediction, were written 24 Nov ~02:05 AEDT, after Jackie had already asked these questions. They were blind to the answers, but not made before asking. F1b was never asked.
- Predictions posted in the project thread 23 Nov ~17:00 and 18:40 AEDT, before asking (copied here 24 Nov; source: coordinator thread):
  - Refit with mass and position free: 60% it goes back to "can't tell", 25% it switches to payload.
  - Payload mass (pre-fixed wording): 90-130 g.
  - End-of-hold jump and shoulder_pan questions: no prediction (cause unknown to us).
