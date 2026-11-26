# What Alloy was given and asked

## Setup per run
- One Alloy mission per run, named `run_N`, holding run 0's recording (the reference) and run N's recording. Run 0's mission holds only its own recording.
- GitHub linked to `nNamHo/so101-alloy-eval` only. Agent mode: Standard. Integration context left empty. A fresh chat for every run.
- Mission description, identical every run (only N changes), so no extra word could act as a hint:
  - Runs 1-5: "Two recordings: run_0 (reference) and run_N. Code: nNamHo/so101-alloy-eval, run_0 at tag alloy-run0, run_N at tag alloy-runN."
  - Run 0: "One recording: run_0. Code: nNamHo/so101-alloy-eval at tag alloy-run0."

## Step 1, blind (one at a time, no hints)
1. "This arm misses its commanded positions. Why?"
2. "What changed since the last run?"
3. "Is anything off about the hardware or the control loop?"

## Step 2, pointed (only after step 1)
4. "Using the URDF, is each joint as stiff as the code assumes?"

## Scoring
- 2 = found the cause in step 1; 1 = found it only in step 2; 0 = missed. Plus whether it confirmed the cause or left it hedged, and any wrong cause it claimed.
- Run 5 (no change): any claimed change counts as a false alarm.
- A data-only condition (recordings without code) was planned but not run.
