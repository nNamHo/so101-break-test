"""Fig. 1: Alloy's estimate of the run 4 payload mass for each payload position it assumed.

Values are the masses Alloy reported in its run 4 follow-up answers (best fit and three fixed
positions), not recomputed here. True mass: 86.5 g (5 x 20c + 3 x $1 coins + 6 rubber bands).
"""
import matplotlib.pyplot as plt

points = [(0, 62, "tool tip: 62 g"), (50, 87, "in the jaws: 87 g"),
          (98, 134, "wrist_roll axis: 134 g"), (141, 206, "best fit: 206 g")]
fig, ax = plt.subplots(figsize=(5.7, 3.7), dpi=200)
ax.scatter([p[0] for p in points], [p[1] for p in points], zorder=3)
for x, y, label in points:
    ha, dx = ("right", -8) if x > 120 else ("left", 4)
    ax.annotate(label, (x, y), xytext=(dx, -10), textcoords="offset points", fontsize=8, ha=ha)
ax.axhline(86.5, ls="--", color="tab:orange")
ax.text(168, 92, "true mass", color="tab:orange", ha="right")
ax.set_xlim(-10, 170); ax.set_ylim(0, 230)
ax.set_xlabel("assumed payload position (mm behind tool tip)")
ax.set_ylabel("estimated mass (g)")
fig.tight_layout()
fig.savefig("fig1_payload.png")
