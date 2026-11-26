"""Run 4 payload back-out and t1 IK seed check (2026-11-20)."""
import sys, os, math, numpy as np, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BAGS = os.environ.get('BAGS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'))
G = 9.81
def load(run, tag):
    os.environ['TAG'] = tag; sys.argv = ['x', os.path.join(BAGS, run)]
    import k_meas; k = importlib.reload(k_meas)
    names, t, ref, fb, ros, desc = k.read_bag(k.BAG)
    pit = [names.index(j) for j in k.PITCH]
    holds = [h for h in k.find_holds(t, ref) if np.abs(ref[h[2]][pit]-fb[h[2]][pit]).max()*k.COUNTS_PER_RAD > 3]
    out = []
    for tc, ic, ie in holds:
        w = (t >= tc+1) & (t <= tc+5)
        th = fb[w].mean(axis=0); cm = ref[w].mean(axis=0)
        tau = k.gc.gravity_torques(list(th[:5]), k.MODEL)
        out.append(dict(th=th, sag={j: th[names.index(j)]-cm[names.index(j)] for j in k.PITCH}, tau=tau))
    iks = [(ts, [float(v) for v in s.split('[')[1].split(']')[0].split(',')]) for ts, s in ros if 'IK solution' in s]
    seeds = []
    for ts, q in iks:
        i = np.searchsorted(t, ts) - 1
        seeds.append((np.round(fb[max(i, 0)][:5], 3).tolist(), [round(x, 4) for x in q[:5]]))
    return k, names, out, seeds

k, names, r0, s0 = load('run_0', 'alloy-run0')
_, _, r4, s4 = load('run_4', 'alloy-run0')
gc, M = k.gc, k.MODEL
K0 = {j: np.mean([h['tau'][j]/h['sag'][j] for h in r0[:3]]) for j in k.PITCH}
print('run0 t0 mean K (1-5 s):', {j: round(v, 2) for j, v in K0.items()})
def lever(th, joint):
    """horizontal moment arm of gripper_frame_link about joint axis: torque per unit downward force."""
    lp, ja = gc._frames(list(th[:5]), M[0]); p = lp['gripper_frame_link'][:3, 3]
    o, a = ja[joint]; a = a/np.linalg.norm(a)
    return float(a @ np.cross(p - o, np.array([0, 0, -1.0])))  # N.m per N
for label, sel0, sel4 in [('t0', slice(0, 3), slice(0, 3)), ('t1', slice(3, 4), slice(3, 4))]:
    print(f'\n== {label}')
    for j in k.PITCH:
        s0m = np.mean([h['sag'][j] for h in r0[sel0]]); s4m = np.mean([h['sag'][j] for h in r4[sel4]])
        extra = s4m - s0m
        th4 = np.mean([h['th'] for h in r4[sel4]], axis=0)
        d = lever(th4, j)
        row = f'  {j:13s} sag run0 {math.degrees(s0m):.2f} run4 {math.degrees(s4m):.2f} extra {math.degrees(extra):+.2f} deg ({extra*k.COUNTS_PER_RAD:+.1f} counts) | tool lever {d*1000:6.1f} mm'
        for kn, Kv in [('Kcode', gc.STIFFNESS[j]), ('Krun0', K0[j])]:
            dtau = extra*Kv; m = dtau/(G*d) if abs(d) > 1e-6 else float('nan')
            row += f' | {kn} {Kv:.2f}: dtau {dtau:.3f} N.m, mass@tool {m*1000:5.0f} g, lever@86.5g {dtau/(0.0865*G)*1000:5.0f} mm'
        print(row)
print('\nIK seed (feedback at IK log) and IK solution, run 0 and run 4:')
for name, s in [('run_0', s0), ('run_4', s4)]:
    for seed, q in s: print(f'  {name} seed {seed} -> IK {q}')
