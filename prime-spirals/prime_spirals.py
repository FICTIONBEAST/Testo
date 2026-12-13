"""Static renders of three prime-spiral layouts, each flat (2D) and lifted into 3D.

Rows: Sacks spiral, Ulam spiral, polar prime plot.
Columns: flat view, lifted view (height = sqrt(n) or p, which turns each into a cone/pyramid).

Run:  python prime_spirals.py   ->  prime_spirals.png next to this file.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

BG, DIM, PATH = "#070914", "#2c3561", "#4a5590"
PRIME, SQ, EUL, INK, MUT = "#ffe9d6", "#6ec6ff", "#ff7a45", "#eceff8", "#9aa3c6"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK})


def sieve(n):
    s = np.ones(n + 1, bool)
    s[:2] = False
    for i in range(2, int(n**0.5) + 1):
        if s[i]:
            s[i * i :: i] = False
    return s


def masks(N):
    n = np.arange(N + 1)
    prime = sieve(N)
    square = np.zeros(N + 1, bool)
    square[np.arange(1, int(N**0.5) + 1) ** 2] = True
    euler = np.zeros(N + 1, bool)  # prime values of k^2 + k + 41
    k = np.arange(0, int(N**0.5) + 2)
    v = k * k + k + 41
    v = v[v <= N]
    euler[v[prime[v]]] = True
    return n, prime, square, euler


def ulam_xy(N):
    xs, ys = np.zeros(N + 1, int), np.zeros(N + 1, int)
    x = y = 0
    n, step, d = 1, 1, 0
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    while n < N:
        for _ in range(2):
            dx, dy = dirs[d % 4]
            for _ in range(step):
                if n >= N:
                    break
                x, y, n = x + dx, y + dy, n + 1
                xs[n], ys[n] = x, y
            d += 1
        step += 1
    return xs.astype(float), ys.astype(float)


def style2d(ax, title, sub):
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{title}\n", fontsize=17, fontweight="semibold", loc="left", color=INK)
    ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=11.5, color=MUT, va="bottom")


def style3d(ax, title, sub, elev=20, azim=-58):
    ax.set_facecolor(BG)
    ax.set_axis_off()
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(f"{title}\n", fontsize=17, fontweight="semibold", loc="left", color=INK)
    ax.text2D(0, 1.0, sub, transform=ax.transAxes, fontsize=11.5, color=MUT, va="bottom")


def dots(ax, X, Y, pr, sq, eu, s=2.0, Z=None, marker="o"):
    """All integers faint, primes bright, squares and Euler primes accented."""
    args = (X, Y) if Z is None else (X, Y, Z)
    kw = {} if Z is None else {"depthshade": False}
    pick = lambda m: [a[m] for a in args]
    ax.scatter(*pick(~pr & ~sq), s=s * 0.35, c=DIM, marker=marker, linewidths=0, **kw)
    ax.scatter(*pick(pr & ~eu), s=s, c=PRIME, marker=marker, linewidths=0, **kw)
    ax.scatter(*pick(eu), s=s * 2.6, c=EUL, marker=marker, linewidths=0, **kw)
    ax.scatter(*pick(sq), s=s * 2.6, c=SQ, marker=marker, linewidths=0, **kw)


def tail2d(ax, x, y, label, dx=0.0, dy=0.0):
    ax.scatter([x], [y], s=120, facecolors="none", edgecolors=EUL, linewidths=1.6, zorder=5)
    ax.annotate(label, (x, y), xytext=(x + dx, y + dy), color=INK, fontsize=11,
                arrowprops=dict(arrowstyle="-", color=MUT, lw=0.8), ha="center")


def tail3d(ax, x, y, z, label):
    ax.scatter([x], [y], [z], s=120, facecolors="none", edgecolors=EUL, linewidths=1.6, depthshade=False)
    ax.text(x, y, z * 1.06, label, color=INK, fontsize=11)


fig = plt.figure(figsize=(15, 23), facecolor=BG)
gs = fig.add_gridspec(3, 2, left=0.03, right=0.97, top=0.9, bottom=0.015, hspace=0.13, wspace=0.04)

# ---------- Row 1: Sacks spiral ----------
N = 8000
n, pr, sq, eu = masks(N)
r, th = np.sqrt(n), 2 * np.pi * np.sqrt(n)
X, Y = r * np.cos(th), r * np.sin(th)
ax = fig.add_subplot(gs[0, 0])
style2d(ax, "Sacks spiral · flat", f"n at radius √n, angle 2π√n · one turn per square · n ≤ {N:,}")
s = np.linspace(0, np.sqrt(N), 40000)
ax.plot(s * np.cos(2 * np.pi * s), s * np.sin(2 * np.pi * s), color=PATH, lw=0.25, alpha=0.6)
ax.plot([0, np.sqrt(N)], [0, 0], color=SQ, lw=0.8, alpha=0.6)
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=2.2)
ax.text(np.sqrt(N) * 0.55, 2.0, "spine: 1, 4, 9, 16 … on one ray", color=SQ, fontsize=11)
tail2d(ax, X[N], Y[N], f"outer tail\nn = {N:,}", dx=-14, dy=10)

N3 = 2500
n, pr, sq, eu = masks(N3)
r, th = np.sqrt(n), 2 * np.pi * np.sqrt(n)
X, Y, Z = r * np.cos(th), r * np.sin(th), np.sqrt(n)
ax = fig.add_subplot(gs[0, 1], projection="3d", computed_zorder=False)
style3d(ax, "Sacks spiral · cone", f"same, lifted to height √n → a cone, apex at n = 1 · n ≤ {N3:,}")
s = np.linspace(0, np.sqrt(N3), 30000)
ax.plot(s * np.cos(2 * np.pi * s), s * np.sin(2 * np.pi * s), s, color=PATH, lw=0.35, alpha=0.7)
ax.plot([0, 50], [0, 0], [0, 50], color=SQ, lw=1.2, alpha=0.8)
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=3.2, Z=Z[1:])
tail3d(ax, X[N3], Y[N3], Z[N3], f"tail n = {N3:,}")
ax.text(52, 0, 46, "spine of squares", color=SQ, fontsize=11)
ax.set_box_aspect((1, 1, 0.6), zoom=1.45)

# ---------- Row 2: Ulam spiral ----------
N = 101 * 101
n, pr, sq, eu = masks(N)
X, Y = ulam_xy(N)
ax = fig.add_subplot(gs[1, 0])
style2d(ax, "Ulam spiral · flat", f"integers walked in a square spiral on a grid · n ≤ {N:,} (101 × 101)")
ax.plot(X[1:], Y[1:], color=PATH, lw=0.25, alpha=0.55)
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=5.0, marker="s")
tail2d(ax, X[N], Y[N], f"outer tail\nn = {N:,}", dx=-12, dy=-9)
ax.text(-49, 51.5, "squares: two neighbouring diagonals", color=SQ, fontsize=11)

N3 = 51 * 51
n, pr, sq, eu = masks(N3)
X, Y = ulam_xy(N3)
Z = np.sqrt(n)
ax = fig.add_subplot(gs[1, 1], projection="3d", computed_zorder=False)
style3d(ax, "Ulam spiral · stepped pyramid", f"same walk, lifted to height √n → a square cone · n ≤ {N3:,}")
ax.plot(X[1:], Y[1:], Z[1:], color=PATH, lw=0.4, alpha=0.75)
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=4.0, Z=Z[1:], marker="s")
tail3d(ax, X[N3], Y[N3], Z[N3], f"tail n = {N3:,}")
ax.set_box_aspect((1, 1, 0.6), zoom=1.2)

# ---------- Row 3: polar prime plot ----------
N = 12000
n, pr, sq, eu = masks(N)
X, Y = n * np.cos(n), n * np.sin(n)
ax = fig.add_subplot(gs[2, 0])
style2d(ax, "Polar plot · flat", f"each n at radius n, angle n radians · n ≤ {N:,}")
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=3.4)
last_p = int(np.flatnonzero(pr)[-1])
tail2d(ax, X[last_p], Y[last_p], f"outer tail\np = {last_p:,}", dx=4200, dy=-600)
ax.text(-N, -N * 1.16, "primes form 20 spiral arms (2π ≈ 44/7, and 20 of the 44 classes hold primes)",
        color=MUT, fontsize=11)

N3 = 6000
n, pr, sq, eu = masks(N3)
X, Y, Z = n * np.cos(n), n * np.sin(n), n.astype(float)
ax = fig.add_subplot(gs[2, 1], projection="3d", computed_zorder=False)
style3d(ax, "Polar plot · cone", f"same, lifted to height n → arms become helices on a cone · n ≤ {N3:,}")
dots(ax, X[1:], Y[1:], pr[1:], sq[1:], eu[1:], s=2.6, Z=Z[1:])
last_p = int(np.flatnonzero(pr)[-1])
tail3d(ax, X[last_p], Y[last_p], Z[last_p], f"tail p = {last_p:,}")
ax.set_box_aspect((1, 1, 0.6), zoom=1.45)

# ---------- header and key ----------
fig.text(0.03, 0.975, "Prime spirals: three layouts, flat and lifted into 3D", fontsize=26,
         fontweight="bold", color=INK, va="top")
key = [Line2D([], [], marker="o", ls="", color=c, markersize=8, label=l) for c, l in
       [(PRIME, "prime"), (SQ, "perfect square"), (EUL, "prime of the form k² + k + 41 (Euler)"),
        (DIM, "other integer")]]
key.append(Line2D([], [], color=PATH, lw=1.5, label="path through consecutive integers"))
fig.legend(handles=key, loc="upper left", bbox_to_anchor=(0.03, 0.962), ncol=5, frameon=False,
           fontsize=12, labelcolor=INK, handletextpad=0.4, columnspacing=1.4)

out = Path(__file__).with_suffix(".png")
fig.savefig(out, dpi=110, facecolor=BG)
print(out)
