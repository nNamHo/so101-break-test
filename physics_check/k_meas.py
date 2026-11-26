#!/usr/bin/env python3
"""K_meas per hold for one run (rebuilt 2026-11-20).

K = tau_URDF(theta_meas) / (theta_meas - theta_cmd), per pitch joint, at each hold.
theta_cmd = controller_state reference (includes the gravity feed-forward).
gravity_comp.compensate() commands theta - tau/K, so the arm settles at
theta_cmd + tau/K: with that sign convention K comes out positive.

Two methods per hold:
  (a) last  = last controller_state sample before the next move (or bag end)
  (b) mean  = mean over 1-5 s after completion (reference stops changing)

Inputs: ../runs/run_N (MCAP), ./<tag>/{so101.urdf,gravity_comp.py} made by ./export_tags.sh.
Run: source /opt/ros/jazzy/setup.bash && TAG=alloy-run0 python3 k_meas.py ../runs/run_0
"""
import importlib.util
import math
import os
import subprocess
import sys

import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

HERE = os.path.dirname(os.path.abspath(__file__))
BAGS = os.environ.get("BAGS", os.path.join(HERE, "..", "runs"))
BAG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BAGS, "run_0")
TAG_DIR = os.path.join(HERE, os.environ.get("TAG", "alloy-run0"))
CS = "/follower/arm_trajectory_controller/controller_state"
COUNTS_PER_RAD = 4096 / (2 * math.pi)
PITCH = ["shoulder_lift", "elbow_flex", "wrist_flex"]

spec = importlib.util.spec_from_file_location("gravity_comp", os.path.join(TAG_DIR, "gravity_comp.py"))
gc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gc)
MODEL = gc.load_model(os.path.join(TAG_DIR, "so101.urdf"))


def read_bag(path):
    r = rosbag2_py.SequentialReader()
    r.open(rosbag2_py.StorageOptions(uri=path, storage_id="mcap"), rosbag2_py.ConverterOptions("", ""))
    types = {t.name: t.type for t in r.get_all_topics_and_types()}
    t_cs, ref, fb, rosout, desc = [], [], [], [], []
    names, t0 = None, None
    while r.has_next():
        topic, data, t = r.read_next()
        t0 = t if t0 is None else t0
        ts = (t - t0) / 1e9
        if topic == CS:
            m = deserialize_message(data, get_message(types[topic]))
            names = list(m.joint_names)
            t_cs.append(ts)
            ref.append(m.reference.positions)
            fb.append(m.feedback.positions)
        elif topic == "/rosout":
            m = deserialize_message(data, get_message(types[topic]))
            rosout.append((ts, m.msg))
        elif topic == "/follower/robot_description":
            desc.append(deserialize_message(data, get_message(types[topic])).data)
    return names, np.array(t_cs), np.array(ref), np.array(fb), rosout, desc


def find_holds(t, ref, tol=1e-6):
    """Segments where the reference is constant after a move. Returns
    (t_complete, i_complete, i_end) per hold; the initial rest is skipped."""
    moving = np.r_[False, np.any(np.abs(np.diff(ref, axis=0)) > tol, axis=1)]
    holds, i = [], 1
    while i < len(t):
        if moving[i]:
            j = i
            while j < len(t) and moving[j]:
                j += 1
            if j >= len(t):
                break
            k = j
            while k < len(t) and not moving[k]:
                k += 1
            holds.append((t[j - 1], j - 1, k - 1))  # reference reaches its final value at j-1
            i = k
        else:
            i += 1
    return holds


def k_at(theta_cmd, theta_meas, names):
    tau = gc.gravity_torques(list(theta_meas[: len(gc.CHAIN)]), MODEL)
    out = {}
    for j in PITCH:
        i = names.index(j)
        sag = theta_meas[i] - theta_cmd[i]
        out[j] = dict(tau=tau[j], sag=sag, K=tau[j] / sag if sag != 0 else float("nan"))
    i = names.index("shoulder_pan")
    out["shoulder_pan"] = dict(tau=0.0, sag=theta_meas[i] - theta_cmd[i], K=float("nan"))
    return out


def main():
    names, t, ref, fb, rosout, desc = read_bag(BAG)
    assert names[: len(gc.CHAIN)] == gc.CHAIN, names
    ik = [(ts, s) for ts, s in rosout if "IK solution" in s]
    gcmd = [(ts, s) for ts, s in rosout if "Gravity-compensated command" in s]
    # Rest-pose segments after each launch's controller activation have
    # reference == feedback exactly (no sag to measure); drop them.
    # A real hold sits away from rest with > 3 counts of error on some pitch joint;
    # rest segments show 0-1 count. Filter on the 1-5 s window.
    pit = [names.index(j) for j in PITCH]
    def real(h):
        w = (t >= h[0] + 1.0) & (t <= h[0] + 5.0)
        return np.abs(ref[w][:, pit] - fb[w][:, pit]).mean(axis=0).max() * COUNTS_PER_RAD > 3
    holds = [h for h in find_holds(t, ref) if real(h)]
    print(f"bag {BAG}: {len(t)} controller_state samples, {len(holds)} holds, "
          f"{len(ik)} IK lines, {len(gcmd)} feed-forward lines")
    labels = ["t0 #1", "t0 #2", "t0 #3", "t1"]
    rows = []
    for h, (tc, ic, ie) in enumerate(holds):
        lab = labels[h] if h < len(labels) else f"hold {h}"
        win = (t >= tc + 1.0) & (t <= tc + 5.0) & (np.arange(len(t)) <= ie)
        last = k_at(ref[ie], fb[ie], names)
        mean = k_at(ref[win].mean(axis=0), fb[win].mean(axis=0), names)
        dur = t[ie] - tc
        print(f"\n== {lab}: complete at {tc:.2f} s, hold {dur:.1f} s, last sample {t[ie]:.2f} s, "
              f"{win.sum()} samples in 1-5 s window")
        print(f"   {'joint':13s} {'K_last':>7s} {'K_1-5s':>7s}  {'sag_last deg':>12s} {'counts':>6s}"
              f"  {'sag_mean deg':>12s} {'counts':>6s}  {'tau N.m':>7s}  STIFFNESS")
        for j in PITCH + ["shoulder_pan"]:
            a, b = last[j], mean[j]
            print(f"   {j:13s} {a['K']:7.2f} {b['K']:7.2f}  {math.degrees(a['sag']):12.3f} "
                  f"{a['sag'] * COUNTS_PER_RAD:6.1f}  {math.degrees(b['sag']):12.3f} "
                  f"{b['sag'] * COUNTS_PER_RAD:6.1f}  {a['tau']:7.3f}  {gc.STIFFNESS.get(j, '-')}")
        # drift over the hold, per pitch joint, in counts (feedback only)
        seg = fb[ic: ie + 1]
        for j in PITCH:
            i = names.index(j)
            d = (seg[:, i] - seg[0, i]) * COUNTS_PER_RAD
            uniq = np.unique(np.round(seg[:, i] * COUNTS_PER_RAD, 3))
            print(f"   drift {j:13s} first->last {d[-1]:+5.1f} counts, range {d.min():+5.1f}..{d.max():+5.1f}, "
                  f"{len(uniq)} distinct values")
        # controller reference vs IK target (elbow) for the launch preceding this hold
        prev_ik = [s for ts, s in ik if ts <= tc]
        if prev_ik:
            vals = [float(v) for v in prev_ik[-1].split("[")[1].split("]")[0].split(",")]
            e = names.index("elbow_flex")
            print(f"   elbow: IK {vals[2]:.4f}  reference {ref[ie][e]:.4f}  meas(last) {fb[ie][e]:.4f}  "
                  f"meas(1-5s) {fb[win][:, e].mean():.4f} rad;  meas-IK {math.degrees(fb[ie][e] - vals[2]):+.2f} deg "
                  f"(last), {math.degrees(fb[win][:, e].mean() - vals[2]):+.2f} deg (1-5s), "
                  f"ref-IK {math.degrees(ref[ie][e] - vals[2]):+.2f} deg")
            n5 = len(gc.CHAIN)
            print(f"   max |ref-IK| over 5 joints: "
                  f"{np.degrees(np.abs(ref[ie][:n5] - np.array(vals[:n5]))).max():.3f} deg")
        rows.append((lab, last, mean))

    print("\nSummary K (N.m/rad), last / 1-5 s mean")
    for j in PITCH:
        print(f"  {j:13s} last: " + " / ".join(f"{r[1][j]['K']:.2f}" for r in rows)
              + "   mean: " + " / ".join(f"{r[2][j]['K']:.2f}" for r in rows))

    # robot_description vs urdf/so101.urdf at alloy-run0
    with open(os.path.join(TAG_DIR, "so101.urdf")) as f:
        tag_urdf = f.read()
    print(f"\n/follower/robot_description: {len(desc)} message(s)")
    for k, d in enumerate(desc):
        same = d == tag_urdf
        print(f"  msg {k}: {len(d)} chars, identical to urdf/so101.urdf@alloy-run0: {same}")
        if not same:
            p = os.path.join(HERE, f"robot_description_{k}.urdf")
            with open(p, "w") as f:
                f.write(d)
            diff = subprocess.run(["diff", "-w", os.path.join(TAG_DIR, "so101.urdf"), p],
                                  capture_output=True, text=True).stdout
            print(f"  diff -w lines: {len(diff.splitlines())} (saved {p})")


if __name__ == "__main__":
    main()
