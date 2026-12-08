import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "svg.fonttype": "none"})

C_MG, C_XT, C_SUP, C_BASE = "#2f6db3", "#d27b1f", "#3a8f5c", "#555555"
R = 0.42
DX, Y_MG, Y_XT, Y_BASE, Y_SUP = 1.7, 3.0, 1.4, 2.2, 0.0
Y_FIN = 1.05

nodes = {
    # key: (x, y, label, count, color)
    "mg0": (0 * DX, Y_MG, "ModelGraph\nprojects", "7,937", C_MG),
    "mg1": (1 * DX, Y_MG, "With file\nrecords", "7,538", C_MG),
    "mg2": (2 * DX, Y_MG, "Duplicate paths\nmerged", "7,415", C_MG),
    "mg3": (3 * DX, Y_MG, "Auxiliary-only\nexcluded", "7,361", C_MG),
    "xt0": (0 * DX, Y_XT, "Xtext dataset\nrepositories", "1,002", C_XT),
    "xt1": (1 * DX, Y_XT, "With Xtext\ngrammar files", "722", C_XT),
    "xt2": (2 * DX, Y_XT, "Unrelated\nexcluded", "721", C_XT),
    "b0": (4 * DX, Y_BASE, "Baseline merged\n(overlap 428)", "7,654", C_BASE),
    "b1": (5 * DX, Y_BASE, "Accessible,\ndistinct IDs", "7,552", C_BASE),
    "s0": (3 * DX, Y_SUP, "Code search hits\n(non-fork, new)", "1,710", C_SUP),
    "s1": (4 * DX, Y_SUP, "Strong-evidence\nextensions", "1,200", C_SUP),
    "fin": (6 * DX, Y_FIN, "Study\ncorpus", "8,752", "#222222"),
}
edges = [("mg0", "mg1"), ("mg1", "mg2"), ("mg2", "mg3"), ("mg3", "b0"),
         ("xt0", "xt1"), ("xt1", "xt2"), ("xt2", "b0"),
         ("b0", "b1"), ("b1", "fin"), ("s0", "s1"), ("s1", "fin")]

fig, ax = plt.subplots(figsize=(11, 4.6))
for a, b in edges:
    xa, ya = nodes[a][:2]
    xb, yb = nodes[b][:2]
    ax.plot([xa, xb], [ya, yb], color="#9a9a9a", lw=1.6, zorder=1, solid_capstyle="round")
for key, (x, y, label, count, col) in nodes.items():
    ax.add_patch(Circle((x, y), R, facecolor="white", edgecolor=col, lw=2.2, zorder=2))
    ax.text(x, y, count, ha="center", va="center", fontsize=9.5, fontweight="bold", color=col, zorder=3)
    ax.text(x, y + R + 0.08, label, ha="center", va="bottom", fontsize=8.8, color="#222222",
            linespacing=1.15, zorder=3)

# route names on the left
for y, name, col in ((Y_MG, "Baseline:\nModelGraph", C_MG), (Y_XT, "Baseline:\nXtext dataset", C_XT),
                     (Y_SUP, "Supplementary\nsearch", C_SUP)):
    ax.text(-R - 0.25 if y != Y_SUP else 3 * DX - R - 0.25, y, name, ha="right", va="center",
            fontsize=9, color=col, fontweight="bold")

ax.set_xlim(-1.9, 6 * DX + 0.6)
ax.set_ylim(Y_SUP - 0.65, Y_MG + 1.25)
ax.set_aspect("equal")
ax.axis("off")
fig.savefig("repository_collection.pdf", bbox_inches="tight")
fig.savefig("repository_collection.svg", bbox_inches="tight")
fig.savefig("repository_collection.png", dpi=600, bbox_inches="tight")
