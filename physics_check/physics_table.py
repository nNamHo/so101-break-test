"""Physics check table, runs 0-5 (2026-11-24). K = tau_URDF / (theta_meas - theta_cmd),
1-5 s mean after the reference stops, rest-pose filter (k_meas.py). Flag rule (chosen AFTER the runs,
none was written before): flag a joint if K_meas/K_code is outside run 0's ratio range for the same
target by more than 15% (i.e. below 0.85*min or above 1.15*max). Runs 2-3: t1 used a different IK
posture, so they are flagged on t0 only."""
import sys, os, csv, importlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BAGS = os.environ.get('BAGS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'))
TAGS = {0: 'alloy-run0', 1: 'alloy-run0', 2: 'alloy-run2', 3: 'alloy-run3', 4: 'alloy-run0', 5: 'alloy-run0'}
rows = {}
for n, tag in TAGS.items():
    os.environ['TAG'] = tag; sys.argv = ['x', os.path.join(BAGS, f'run_{n}')]
    import k_meas; k = importlib.reload(k_meas)
    names, t, ref, fb, ros, desc = k.read_bag(k.BAG); pit = [names.index(j) for j in k.PITCH]
    def real(h):
        w = (t >= h[0]+1) & (t <= h[0]+5)
        return np.abs(ref[w][:, pit]-fb[w][:, pit]).mean(axis=0).max()*k.COUNTS_PER_RAD > 3
    hs = [h for h in k.find_holds(t, ref) if real(h)]
    for i, (tc, ic, ie) in enumerate(hs):
        w = (t >= tc+1) & (t <= tc+5)
        res = k.k_at(ref[w].mean(axis=0), fb[w].mean(axis=0), names)
        tgt = 't0' if i < 3 else 't1'
        for j in k.PITCH:
            rows.setdefault((n, tgt, j), []).append((res[j]['K'], k.gc.STIFFNESS[j]))
out = []
for (n, tgt, j), v in sorted(rows.items()):
    Ks = np.array([a for a, _ in v]); Kc = v[0][1]
    r0 = np.array([a for a, _ in rows[(0, tgt, j)]]) / rows[(0, tgt, j)][0][1]
    ratio = Ks / Kc
    lo, hi = 0.85*r0.min(), 1.15*r0.max()
    used = not (n in (2, 3) and tgt == 't1')
    flag = bool(used and n != 0 and (ratio.mean() < lo or ratio.mean() > hi))
    out.append(dict(run=n, target=tgt, joint=j, K_mean=round(Ks.mean(), 2), K_min=round(Ks.min(), 2), K_max=round(Ks.max(), 2),
                    K_code=Kc, ratio=round(ratio.mean(), 2), run0_ratio_range=f'{r0.min():.2f}-{r0.max():.2f}',
                    flag=('baseline' if n == 0 else ('FLAG' if flag else ('t1 not used' if not used else 'no')))))
with open('physics_table.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
for o in out: print('|', ' | '.join(str(o[c]) for c in o), '|')
