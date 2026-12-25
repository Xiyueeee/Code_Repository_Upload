"""Generate publication-ready figures for D11 auxiliary experiments.

All numbers are recomputed from the frozen scorer (score_v2.mark) on the
merged main + auxiliary logs: runs/test_v2.jsonl + aux_test.jsonl +
aux_test_budget.jsonl. Figures are in English so they can be inserted
directly into the NeurIPS-template LaTeX report.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "axes.axisbelow": True,
    "figure.dpi": 300,
})

OUT = "runs/output/figures"  # <-- 本地运行时改成你自己的目录，如 OUT = "."

# ---- Verified data (2 repeats x 18 held-out questions = 36 observations) ----
CONDS = ["B0", "B1", "B2", "B0+", "B3", "B2k1", "B2k2", "B2k4", "B2k5"]
F1 = [0.960, 0.844, 0.471, 1.000, 0.960, 0.471, 0.471, 0.700, 0.981]
VIS = [26, 20, 8, 26, 26, 8, 8, 14, 26]          # visible conflict pairs out of 26
NOT_VIS = [0, 6, 18, 0, 0, 18, 18, 12, 0]        # not_visible failures
VIS_NOT_REP = [2, 1, 0, 0, 2, 0, 0, 0, 0]        # visible_not_reported failures

MAIN = np.array([True, True, True, False, False, False, False, False, False])
C_MAIN = "#3B6EA5"      # main conditions: steel blue
C_AUX = "#2E9E7B"       # auxiliary fixes: teal-green
C_SWEEP = "#E08A3C"     # budget sweep: amber
C_RED = "#C85A53"       # not visible (access failure)
C_DARK = "#7A3B3B"      # visible but not reported (recognition failure)


def bar_colors(main_color, aux_color, sweep_color=None):
    cols = []
    for c, m in zip(CONDS, MAIN):
        if m:
            cols.append(main_color)
        elif c.startswith("B2k") and sweep_color:
            cols.append(sweep_color)
        else:
            cols.append(aux_color)
    return cols


# ============ Figure 1: Main vs auxiliary, F1 + visible pairs ============
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))
x = np.arange(len(CONDS))
cols = bar_colors(C_MAIN, C_AUX, C_SWEEP)

ax = axes[0]
b = ax.bar(x, F1, color=cols, width=0.72, edgecolor="white", linewidth=0.6)
for xi, v in zip(x, F1):
    ax.text(xi, v + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=7.5)
ax.axhline(1.0, color="gray", lw=0.8, ls=":")
ax.set_ylim(0, 1.14)
ax.set_ylabel("Corpus-level conflict F1")
ax.set_title("(a) Conflict detection F1")
ax.set_xticks(x)
ax.set_xticklabels(CONDS, rotation=30, ha="right")
ax.axvline(2.5, color="gray", lw=1.0, ls="--")
ax.text(1.0, 1.05, "Main", ha="center", fontsize=8, color="#444")
ax.text(6.0, 1.05, "Auxiliary", ha="center", fontsize=8, color="#444")

ax = axes[1]
b = ax.bar(x, VIS, color=cols, width=0.72, edgecolor="white", linewidth=0.6)
for xi, v in zip(x, VIS):
    ax.text(xi, v + 0.5, f"{v}", ha="center", va="bottom", fontsize=7.5)
ax.axhline(26, color="gray", lw=0.8, ls=":")
ax.set_ylim(0, 30)
ax.set_ylabel("Visible conflict pairs / 26")
ax.set_title("(b) Competing evidence exposed")
ax.set_xticks(x)
ax.set_xticklabels(CONDS, rotation=30, ha="right")
ax.axvline(2.5, color="gray", lw=1.0, ls="--")
ax.text(1.0, 27.5, "Main", ha="center", fontsize=8, color="#444")
ax.text(6.0, 27.5, "Auxiliary", ha="center", fontsize=8, color="#444")

handles = [Patch(color=C_MAIN, label="Main policies"),
           Patch(color=C_AUX, label="Auxiliary fixes (B0+, B3)"),
           Patch(color=C_SWEEP, label="Budget sweep (B2k)")]
fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False,
           bbox_to_anchor=(0.5, 1.02), fontsize=8)
fig.suptitle("Conflict F1 tracks evidence visibility, not answer accuracy",
             y=1.10, fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUT}/fig1_main_vs_aux.png", bbox_inches="tight")
plt.close(fig)


# ============ Figure 2: Budget sweep + equal-budget B3 contrast ============
ks = [1, 2, 3, 4, 5]
sweep_vis = [8, 8, 8, 14, 26]      # k=3 is B2
sweep_f1 = [0.471, 0.471, 0.471, 0.700, 0.981]

fig, ax = plt.subplots(figsize=(7.4, 4.0))
ax.plot(ks, sweep_vis, marker="o", color=C_SWEEP, lw=2.2, ms=7,
        label="Version-first (B2k): visible pairs (left axis)")
ax.set_ylabel("Visible conflict pairs / 26", color=C_SWEEP)
ax.set_xlabel("Retrieved-passage budget k  (k = 3 is main B2)")
ax.set_xticks(ks)
ax.set_ylim(0, 30)
ax2 = ax.twinx()
ax2.set_ylim(0, 1.12)
ax2.set_ylabel("Conflict F1", color="#3B6EA5")
for k, f1 in zip(ks, sweep_f1):
    ax2.plot(k, f1, marker="D", color="#3B6EA5", lw=1.8, ms=5.5, alpha=0.85)
ax2.plot([], [], marker="D", color="#3B6EA5", lw=1.8, ms=5.5,
         label="Conflict F1 (right axis)")
ax2.grid(False)

# Equal-budget causal contrast at k=3
ax.scatter([3], [26], marker="*", s=260, color=C_AUX, zorder=6, edgecolor="black", linewidth=0.5)
ax.annotate("B3: same k=3, one rival slot\n26/26 visible, F1=.960",
            xy=(3, 26), xytext=(3.35, 22.5),
            arrowprops=dict(arrowstyle="->", color=C_AUX, lw=1.3),
            fontsize=8, color="#17694E", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#EAF7F2", ec=C_AUX, lw=0.8))
ax.axhline(1.0, color="#3B6EA5", lw=0.8, ls=":", alpha=0.6)
ax.text(1.03, 1.02, "B0+ (prompt-only) = 1.000", fontsize=7.5, color="#3B6EA5")
ax.annotate("B2 plateau: 8/26\nrival version displaced",
            xy=(2, 8), xytext=(1.15, 13.5),
            arrowprops=dict(arrowstyle="->", color="#A65E1E", lw=1.1),
            fontsize=8, color="#A65E1E")
ax.set_title("Visibility recovers monotonically with budget; B3 fixes it at fixed budget",
             fontsize=10, fontweight="bold")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, fontsize=7.8)
fig.tight_layout()
fig.savefig(f"{OUT}/fig2_budget_sweep.png", bbox_inches="tight")
plt.close(fig)


# ============ Figure 3: Failure taxonomy (stacked) ============
fig, ax = plt.subplots(figsize=(9.6, 3.8))
x = np.arange(len(CONDS))
ax.bar(x, NOT_VIS, color=C_RED, width=0.72, label="Not visible (evidence access)")
ax.bar(x, VIS_NOT_REP, bottom=NOT_VIS, color=C_DARK, width=0.72,
       label="Visible but not reported (recognition)")
for xi, nv, vnr in zip(x, NOT_VIS, VIS_NOT_REP):
    tot = nv + vnr
    if tot:
        ax.text(xi, tot + 0.4, f"{tot}", ha="center", va="bottom", fontsize=8)
ax.axvline(2.5, color="gray", lw=1.0, ls="--")
ax.set_xticks(x)
ax.set_xticklabels(CONDS, rotation=30, ha="right")
ax.set_ylabel("Missed conflict observations / 26")
ax.set_ylim(0, 21)
ax.set_title("Two distinct failure mechanisms: access vs. recognition",
             fontsize=10.5, fontweight="bold")
ax.legend(loc="upper right", frameon=True, fontsize=8.5)
ax.annotate("B2: 18/18 access failures", xy=(2, 18), xytext=(2.7, 19.2),
            arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.0),
            fontsize=7.8, color=C_RED)
ax.annotate("B0+: 0 failures", xy=(3, 0.3), xytext=(3.2, 3.0),
            arrowprops=dict(arrowstyle="->", color=C_AUX, lw=1.0),
            fontsize=7.8, color="#17694E")
fig.tight_layout()
fig.savefig(f"{OUT}/fig3_failure_taxonomy.png", bbox_inches="tight")
plt.close(fig)


# ============ Figure 4: Human annotation audit ============
labels = ["Answer match", "Version match", "Conflict match\n(primary label)"]
vals = [0.9444, 0.8889, 1.0000]
counts = ["17/18", "16/18", "18/18"]
cols4 = ["#6C8EBF", "#6C8EBF", "#2E9E7B"]

fig, ax = plt.subplots(figsize=(7.4, 3.0))
y = np.arange(len(labels))
ax.barh(y, vals, color=cols4, height=0.55, edgecolor="white")
for yi, v, c in zip(y, vals, counts):
    ax.text(v + 0.012, yi, f"{v*100:.1f}%  ({c})", va="center", fontsize=8.5)
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.set_xlim(0, 1.22)
ax.set_xlabel("Agreement with frozen gold labels")
ax.axvline(1.0, color="gray", lw=0.9, ls=":")
ax.set_title("Independent single-annotator audit of the 18 held-out labels",
             fontsize=10, fontweight="bold", pad=22)
ax.text(0.5, 1.04, "Conflict Cohen's κ = 1.000 (only h04 answer/version disagreed)",
        ha="center", fontsize=8.2, color="#17694E", style="italic",
        transform=ax.transAxes)
ax.grid(axis="y", visible=False)
fig.subplots_adjust(top=0.78)
fig.savefig(f"{OUT}/fig4_human_annotation.png", bbox_inches="tight")
plt.close(fig)

print("Figures written:", [f for f in __import__("os").listdir(OUT) if f.endswith(".png")])
