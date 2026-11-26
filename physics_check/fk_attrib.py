"""Per-joint tool displacement (URDF FK, gripper_frame_link), measured (1-5 s mean) vs IK target. 2026-11-20."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BAGS = os.environ.get('BAGS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'))
run, tag = sys.argv[1], sys.argv[2]
os.environ['TAG'] = tag; sys.argv = ['x', os.path.join(BAGS, run)]
import k_meas as k
gc, M = k.gc, k.MODEL
def tool(th):
    lp, _ = gc._frames(list(th), M[0]); return lp['gripper_frame_link'][:3, 3]
names, t, ref, fb, ros, desc = k.read_bag(k.BAG)
ik = [(ts, [float(v) for v in s.split('[')[1].split(']')[0].split(',')]) for ts, s in ros if 'IK solution' in s]
pit = [names.index(j) for j in k.PITCH]
def real(h):
    w = (t >= h[0] + 1) & (t <= h[0] + 5)
    return np.abs(ref[w][:, pit] - fb[w][:, pit]).mean(axis=0).max() * k.COUNTS_PER_RAD > 3
holds = [h for h in k.find_holds(t, ref) if real(h)]
print(f'== {run}')
for n, (tc, ic, ie) in enumerate(holds):
    q_ik = np.array([v for ts, v in ik if ts <= tc][-1][:5])
    w = (t >= tc + 1) & (t <= tc + 5)
    q_m = fb[w].mean(axis=0)[:5]
    tot = np.linalg.norm(tool(q_m) - tool(q_ik)) * 1000
    parts = []
    for i, j in enumerate(gc.CHAIN[:4]):
        q = q_ik.copy(); q[i] = q_m[i]
        parts.append(f'{j} {math.degrees(q_m[i]-q_ik[i]):+.2f}deg {np.linalg.norm(tool(q)-tool(q_ik))*1000:5.1f}mm')
    pitch = q_ik.copy(); pitch[1:4] = q_m[1:4]
    print(f'  hold {n+1}: IK {np.round(q_ik,4).tolist()}  total {tot:5.1f} mm | pitch-only {np.linalg.norm(tool(pitch)-tool(q_ik))*1000:5.1f} mm | ' + ' | '.join(parts))
