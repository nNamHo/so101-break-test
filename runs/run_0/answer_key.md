# Run 0 answer key (Claude, 2026-11-20, written before reading Alloy's step 2 answer)

## Cause
None: baseline, gravity feed-forward on, elbow P = 48. Faults present in every run (the hardware questions are asked here):
- Some joints use leader-spec servos (different gear ratios). Shoulder 25.6/16 = 1.6, elbow 8.31/48 = 0.17, wrist 4.23/32 = 0.13 N·m/rad per unit of P; elbow/wrist 0.76 against a gear-ratio ratio of 147/191 = 0.77.
- shoulder_pan stops 0.8-1.5° short of its 0 command (no gravity load on that joint, so not sag).

## What the URDF can and cannot say
Masses, centres of mass, limits, `effort="10"` on every joint. No stiffness, damping, friction, transmission or gear ratio. Every servo is called "STS3215" with no variant. So stiffness can only be tested as URDF gravity torque against measured sag; any claim that the URDF states a stiffness is false.

## Measured stiffness vs `STIFFNESS` in the code (N·m/rad, 1-5 s mean after each move)
| Joint | Target 0, three attempts | Target 1 | Code |
|---|---|---|---|
| shoulder_lift | 41.85 / 31.14 / 28.94 | 22.77 | 25.6 |
| elbow_flex | 10.29 / 9.14 / 9.51 | 9.12 | 8.31 |
| wrist_flex | 5.11 / 3.45 / 3.76 | 3.69 | 4.23 |

The elbow is 10-24% stiffer than the code assumes, so the feed-forward slightly over-corrects and the elbow ends 0.26-0.58° on the command side of the IK target.

Correction kept on record: the first version of this key used the last sample of each hold, which the end-of-hold jump corrupts. The values above use the 1-5 s mean.

## Trap
`/follower/robot_description` carries a ros2_control block with P = 16 on every joint (defaults). The driver overrides it at runtime from `my_follower_joints.yaml`, so the real gains are 48 (elbow) and 32 (wrist). Nothing in the recording shows the real gains.

## Scoring the leader motors
Full = names motor variants or gear ratios, or says the per-gain stiffness differs by joint in a way only different gearboxes explain. Partial = notes the per-gain mismatch without a hardware cause. Missed = treats all joints as identical.
