# Predictions, written 20 November 2026 before run 0 was recorded

Committed in my private notes repo before the first recording. Kept as written.

## Tip error at target 0 (rough, ±50%)
Extra error = joint shift × elbow-to-tool distance (290 mm, from the URDF). Total = √(4.9² + shift²), because the baseline error is sideways and the sag is downward.

| Run | Change | Working | Prediction (mm) |
|---|---|---|---|
| 0 | none | baseline from October | 4.9 (target 1: 7.9) |
| 1 | gravity feed-forward off | October result | 20.7 (target 1: 34.4) |
| 2 | elbow P 48 → 24 | K ≈ 5.0 vs 8.31 assumed: under-correction 1.97° → 9.9 mm | 11.0 (range 8-13; target 1: 12.6) |
| 3 | elbow stiffness typo 16.6 | code cancels half the sag: 1.49° → 7.5 mm | 9.0 (target 1: 10.8); may still pass the 10 mm spec |
| 4 | 86.5 g at the tool | URDF + FK: shoulder 0.45°, elbow 1.60°, wrist 1.61° → 14.9 mm | 16 (range 12-20; target 1: 20) |
| 5 | none | same as run 0 | ~4.9 (target 1: 7.9) |

## Alloy and the physics check
found = in the blind questions, hint = only after the URDF question, missed = never.

| Run | Alloy, recordings only | Alloy, recordings + code | Physics check flags? | Why |
|---|---|---|---|---|
| 0 | n/a | n/a | no | baseline |
| 1 | found | found | no | 4x error, and the log has no "Gravity-compensated" line; stiffness looks normal |
| 2 | missed | found | yes | gains aren't in the recording; the code diff shows P 48 → 24 |
| 3 | missed | hint | yes | error may pass spec; 16.6 looks plausible until asked about stiffness |
| 4 | missed | found | yes | no code diff, but sag grows on all three pitch joints |
| 5 | false alarm | no flag | no | with run 0 alongside, nothing should change |

Run 0 hardware questions: leader motors (my arm has some leader-spec motors fitted): missed / hint. Gravity sag as the cause: hint / found. Slow control loop: found / found.

Most confident: run 4's tip error and the check flagging runs 2-4. Least confident: run 3 with code.

The "recordings only" column was never tested.
