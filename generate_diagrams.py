"""Generate crisp dark-OLED vector SVGs and retina PNG diagrams for all geometry/theory tickets."""
import math
import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
SVG_DIR = os.path.join(ROOT, "FreeWatch", "diagrams")
PNG_DIR = os.path.join(ROOT, "WatchApp", "WatchTicketsWatch", "Diagrams")
os.makedirs(SVG_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

BG = "#09090d"
WHITE = "#f2f2f7"
MUTED = "#6e7382"
CYAN = "#38bdf8"
ORANGE = "#fb923c"
GREEN = "#30d158"
PURPLE = "#c084fc"
PLANE = "#1f2937"

HALO = [pe.withStroke(linewidth=3.2, foreground=BG)]


class Fig:
    def __init__(self, key, title="", w=4.4, h=3.2):
        self.key = key
        self.fig, self.ax = plt.subplots(figsize=(w, h), dpi=100)
        self.fig.patch.set_facecolor(BG)
        self.ax.set_facecolor(BG)
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.axis("off")
        self.xs, self.ys = [], []
        self.title = title

    def _reg(self, pts):
        for p in pts:
            self.xs.append(p[0])
            self.ys.append(p[1])

    def seg(self, p, q, color=WHITE, lw=2.0, ls="-", alpha=1.0, z=3):
        self._reg([p, q])
        self.ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=lw, ls=ls,
                     alpha=alpha, solid_capstyle="round", zorder=z)

    def arrow(self, p, q, color=CYAN, lw=2.1, z=4):
        self._reg([p, q])
        self.ax.annotate(
            "", xy=q, xytext=p,
            arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.5",
                            color=color, lw=lw, shrinkA=0, shrinkB=0),
            zorder=z,
        )

    def poly(self, pts, fill=PLANE, alpha=0.25, edge=None, lw=1.2, ls="-", z=1):
        self._reg(pts)
        p = patches.Polygon(pts, closed=True, facecolor=fill, alpha=alpha,
                            edgecolor=edge if edge else "none", lw=lw, ls=ls, zorder=z)
        self.ax.add_patch(p)

    def dot(self, p, color=WHITE, s=26, z=5):
        self._reg([p])
        self.ax.scatter([p[0]], [p[1]], color=color, s=s, zorder=z, edgecolors=BG, linewidths=0.7)

    def label(self, p, text, dx=0, dy=0, color=WHITE, size=10.5, ha="center", va="center", weight="bold", z=6):
        self._reg([(p[0] + dx, p[1] + dy)])
        self.ax.text(p[0] + dx, p[1] + dy, text, color=color, fontsize=size,
                     fontweight=weight, ha=ha, va=va, path_effects=HALO, zorder=z,
                     family="DejaVu Sans")

    def right_angle(self, v, p1, p2, size=0.24, color=ORANGE, lw=1.35):
        v = np.array(v, float)
        u1 = np.array(p1, float) - v
        u2 = np.array(p2, float) - v
        n1, n2 = np.linalg.norm(u1), np.linalg.norm(u2)
        if n1 < 1e-6 or n2 < 1e-6:
            return
        u1 = u1 / n1 * size
        u2 = u2 / n2 * size
        a, b, c = v + u1, v + u1 + u2, v + u2
        self.seg(a, b, color=color, lw=lw, z=4)
        self.seg(b, c, color=color, lw=lw, z=4)

    def angle_arc(self, v, p1, p2, r=0.45, color=ORANGE, label_text=None, lrad=0.72, size=9.2):
        v = np.array(v, float)
        a1 = math.degrees(math.atan2(p1[1] - v[1], p1[0] - v[0]))
        a2 = math.degrees(math.atan2(p2[1] - v[1], p2[0] - v[0]))
        diff = (a2 - a1) % 360
        if diff > 180:
            a1, a2 = a2, a1
            diff = 360 - diff
        arc = patches.Arc(v, 2 * r, 2 * r, angle=0, theta1=a1, theta2=a1 + diff,
                          color=color, lw=1.6, zorder=4)
        self.ax.add_patch(arc)
        if label_text:
            mid = math.radians(a1 + diff / 2)
            self.label((v[0] + lrad * math.cos(mid), v[1] + lrad * math.sin(mid)),
                       label_text, color=color, size=size)

    def ellipse(self, c, rx, ry, t0=0, t1=360, color=WHITE, lw=2.0, ls="-", n=140, fill=None, alpha=0.0):
        ts = np.linspace(math.radians(t0), math.radians(t1), n)
        xs = c[0] + rx * np.cos(ts)
        ys = c[1] + ry * np.sin(ts)
        self._reg(list(zip(xs, ys)))
        if fill and t1 - t0 >= 359:
            self.ax.fill(xs, ys, color=fill, alpha=alpha, zorder=1)
        self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=3)

    def save(self):
        pad_x = max(0.35, (max(self.xs) - min(self.xs)) * 0.14) if self.xs else 0.5
        pad_y = max(0.35, (max(self.ys) - min(self.ys)) * 0.14) if self.ys else 0.5
        self.ax.set_xlim(min(self.xs) - pad_x, max(self.xs) + pad_x)
        self.ax.set_ylim(min(self.ys) - pad_y, max(self.ys) + pad_y)
        if self.title:
            self.ax.set_title(self.title, color="#a8b0c2", fontsize=9.5, pad=4, family="DejaVu Sans", fontweight="bold")
        self.fig.tight_layout(pad=0.18)
        svg_path = os.path.join(SVG_DIR, f"{self.key}.svg")
        png_path = os.path.join(PNG_DIR, f"{self.key}.png")
        self.fig.savefig(svg_path, format="svg", facecolor=BG, bbox_inches="tight", pad_inches=0.06)
        self.fig.savefig(png_path, format="png", dpi=105, facecolor=BG, bbox_inches="tight", pad_inches=0.06)
        plt.close(self.fig)


def mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---------- Reusable 3D-projected primitives ----------

def draw_box(f, a=2.4, b=1.1, h=1.7, dx=0.85, dy=0.55, labels=("A", "B", "C", "D"),
             top_labels=("A₁", "B₁", "C₁", "D₁"), dim_labels=None):
    A = (0, 0)
    B = (a, 0)
    C = (a + dx, dy)
    D = (dx, dy)
    A1, B1, C1, D1 = (A[0], h), (B[0], h), (C[0], h + dy), (D[0], h + dy)
    f.poly([A, B, C, D], fill=CYAN, alpha=0.07)
    # hidden
    f.seg(A, D, MUTED, 1.3, "--")
    f.seg(D, C, MUTED, 1.3, "--")
    f.seg(D, D1, MUTED, 1.3, "--")
    # visible
    for p, q in ((A, B), (B, C), (A1, B1), (B1, C1), (C1, D1), (D1, A1), (A, A1), (B, B1), (C, C1)):
        f.seg(p, q, WHITE, 1.9)
    if labels:
        f.label(A, labels[0], -0.22, -0.18, size=9.5)
        f.label(B, labels[1], 0.22, -0.18, size=9.5)
        f.label(C, labels[2], 0.24, 0.0, size=9.5)
        f.label(D, labels[3], -0.2, 0.14, color=MUTED, size=9.0)
    if top_labels:
        f.label(A1, top_labels[0], -0.24, 0.14, size=9.2)
        f.label(B1, top_labels[1], 0.18, -0.18, size=9.2)
        f.label(C1, top_labels[2], 0.25, 0.12, size=9.2)
        f.label(D1, top_labels[3], -0.18, 0.2, size=9.2)
    if dim_labels:
        if "a" in dim_labels: f.label(mid(A, B), dim_labels["a"], 0, -0.26, color=CYAN, size=9.2)
        if "b" in dim_labels: f.label(mid(B, C), dim_labels["b"], 0.28, -0.12, color=CYAN, size=9.2)
        if "c" in dim_labels: f.label(mid(C, C1), dim_labels["c"], 0.26, 0, color=ORANGE, size=9.2)
    return A, B, C, D, A1, B1, C1, D1


def draw_sq_pyramid(f, show_apothem=False, labels=True, dims=None):
    A, B, C, D = (0, 0), (2.7, 0), (3.5, 0.95), (0.8, 0.95)
    O = mid(A, C)
    S = (O[0], 2.95)
    f.poly([A, B, C, D], fill=CYAN, alpha=0.08)
    f.seg(A, D, MUTED, 1.3, "--")
    f.seg(D, C, MUTED, 1.3, "--")
    f.seg(S, D, MUTED, 1.3, "--")
    f.seg(A, C, MUTED, 1.2, "--")
    f.seg(B, D, MUTED, 1.2, "--")
    for p, q in ((A, B), (B, C), (S, A), (S, B), (S, C)):
        f.seg(p, q, WHITE, 2.0)
    f.seg(S, O, CYAN, 2.0, "--")
    f.right_angle(O, S, C, size=0.22, color=ORANGE)
    f.dot(O, CYAN, 20)
    if show_apothem:
        H = mid(B, C)
        f.seg(O, H, ORANGE, 1.7, "--")
        f.seg(S, H, ORANGE, 2.1)
        f.right_angle(O, S, H, size=0.2, color=ORANGE)
        f.dot(H, ORANGE, 20)
        f.label(H, "H", 0.22, -0.04, color=ORANGE, size=9.5)
    if labels:
        f.label(A, "A", -0.22, -0.14, size=9.8)
        f.label(B, "B", 0.14, -0.22, size=9.8)
        f.label(C, "C", 0.24, 0.04, size=9.8)
        f.label(D, "D", -0.18, 0.16, color=MUTED, size=9.2)
        f.label(O, "O", -0.18, -0.18, color=CYAN, size=9.5)
        f.label(S, "S", 0, 0.24, size=10.2)
    if dims:
        for k, (p, q, txt, dx, dy, col) in dims.items():
            f.label(mid(p, q), txt, dx, dy, color=col, size=9.0)
    return A, B, C, D, O, S


def draw_cylinder(f, rx=1.25, ry=0.38, h=2.4, dims=None, axial=False):
    c0, c1 = (0, 0), (0, h)
    # bottom ellipse
    f.ellipse(c0, rx, ry, 0, 180, color=MUTED, lw=1.3, ls="--")
    f.ellipse(c0, rx, ry, 180, 360, color=WHITE, lw=2.0)
    # top ellipse
    f.ellipse(c1, rx, ry, 0, 360, color=WHITE, lw=2.0, fill=CYAN, alpha=0.09)
    # sides
    f.seg((-rx, 0), (-rx, h), WHITE, 2.0)
    f.seg((rx, 0), (rx, h), WHITE, 2.0)
    # axis
    f.seg(c0, c1, CYAN, 1.5, "--")
    f.dot(c0, CYAN, 18); f.dot(c1, CYAN, 18)
    if axial:
        f.poly([(-rx, 0), (rx, 0), (rx, h), (-rx, h)], fill=ORANGE, alpha=0.14, edge=ORANGE, lw=1.5)
        f.seg((-rx, 0), (rx, h), GREEN, 2.2)
        f.right_angle((rx, 0), (-rx, 0), (rx, h), size=0.26, color=ORANGE)
    else:
        f.seg(c0, (rx, 0), ORANGE, 1.8)
    if dims:
        for txt, pos, col in dims:
            f.label(pos, txt, color=col, size=9.4)
    return c0, c1, rx, ry, h


def draw_cone(f, rx=1.35, ry=0.38, h=2.55, show_angle=None, dims=None):
    O = (0, 0)
    S = (0, h)
    L, R = (-rx, 0), (rx, 0)
    f.ellipse(O, rx, ry, 0, 180, color=MUTED, lw=1.3, ls="--")
    f.ellipse(O, rx, ry, 180, 360, color=WHITE, lw=2.0)
    f.poly([L, O, R], fill=CYAN, alpha=0.08)
    f.seg(S, L, WHITE, 2.0)
    f.seg(S, R, WHITE, 2.0)
    f.seg(S, O, CYAN, 1.9, "--")
    f.seg(O, R, ORANGE, 1.9)
    f.right_angle(O, S, R, size=0.24, color=ORANGE)
    f.dot(O, CYAN, 18); f.dot(S, WHITE, 20)
    if show_angle:
        f.angle_arc(R, O, S, r=0.52, color=GREEN, label_text=show_angle, lrad=0.82, size=9.0)
    if dims:
        for txt, pos, col in dims:
            f.label(pos, txt, color=col, size=9.2)
    return O, S, L, R


def draw_sphere(f, R=1.35, section=False, big_circle=True, label_r="R", extra=None):
    O = (0, 0)
    f.ellipse(O, R, R, 0, 360, color=WHITE, lw=2.0, fill=CYAN, alpha=0.08)
    if big_circle:
        f.ellipse(O, R, R * 0.3, 0, 180, color=MUTED, lw=1.2, ls="--")
        f.ellipse(O, R, R * 0.3, 180, 360, color=CYAN, lw=1.5, fill=CYAN, alpha=0.14 if not section else 0.0)
    if section:
        d = R * 0.48
        r = math.sqrt(R * R - d * d)
        f.ellipse((0, d), r, r * 0.28, 0, 360, color=ORANGE, lw=1.8, fill=ORANGE, alpha=0.16)
        f.seg(O, (0, d), GREEN, 1.8)
        f.seg((0, d), (r, d), ORANGE, 1.8)
        f.seg(O, (r, d), CYAN, 1.8)
        f.right_angle((0, d), O, (r, d), size=0.18, color=ORANGE)
        f.label((-0.18, d / 2), "d", color=GREEN, size=9.2)
        f.label((r / 2, d + 0.18), "r", color=ORANGE, size=9.2)
        f.label((r * 0.56, d * 0.34), "R", color=CYAN, size=9.2)
    else:
        f.seg(O, (R, 0), ORANGE, 2.0)
        f.label((R / 2, 0.2), label_r, color=ORANGE, size=9.8)
    f.dot(O, WHITE, 22)
    f.label(O, "O", -0.2, -0.18, size=9.4)
    if extra:
        extra(f, O, R)


def draw_hex_prism(f, a_txt="a", h_txt="h"):
    r_x, r_y, h = 1.45, 0.52, 2.15
    angles = [math.radians(k * 60) for k in range(6)]
    bot = [(r_x * math.cos(t), r_y * math.sin(t)) for t in angles]
    top = [(p[0], p[1] + h) for p in bot]
    f.poly(top, fill=CYAN, alpha=0.09)
    # back edges dashed: 0-1, 1-2, 2-3 and verticals 1, 2
    for i in (0, 1, 2):
        f.seg(bot[i], bot[i + 1], MUTED, 1.25, "--")
    for i in (1, 2):
        f.seg(bot[i], top[i], MUTED, 1.25, "--")
    for i in (3, 4, 5):
        f.seg(bot[i], bot[(i + 1) % 6], WHITE, 1.9)
    for i in (0, 3, 4, 5):
        f.seg(bot[i], top[i], WHITE, 1.9)
    for i in range(6):
        f.seg(top[i], top[(i + 1) % 6], WHITE, 1.9)
    f.label(mid(bot[4], bot[5]), a_txt, 0, -0.24, color=CYAN, size=9.5)
    f.label(mid(bot[0], top[0]), h_txt, 0.26, 0, color=ORANGE, size=9.5)


def draw_rhombic_prism(f, d1="6", d2="8", a_txt="5", h_txt="10"):
    A, B, C, D = (0, 0), (1.35, -0.62), (2.7, 0), (1.35, 0.62)
    h = 2.1
    A1, B1, C1, D1 = [(p[0], p[1] + h) for p in (A, B, C, D)]
    f.poly([A, B, C, D], fill=CYAN, alpha=0.09)
    f.seg(A, D, MUTED, 1.3, "--"); f.seg(D, C, MUTED, 1.3, "--"); f.seg(D, D1, MUTED, 1.3, "--")
    f.seg(A, C, ORANGE, 1.4, "--"); f.seg(B, D, GREEN, 1.4, "--")
    for p, q in ((A, B), (B, C), (A, A1), (B, B1), (C, C1), (A1, B1), (B1, C1), (C1, D1), (D1, A1)):
        f.seg(p, q, WHITE, 1.9)
    f.label(mid(A, C), f"d₁={d1}", -0.45, 0.14, color=ORANGE, size=8.6)
    f.label(mid(B, D), f"d₂={d2}", 0.34, 0.24, color=GREEN, size=8.6)
    f.label(mid(B, C), a_txt, 0.22, -0.18, color=CYAN, size=9.0)
    f.label(mid(C, C1), f"h={h_txt}", 0.36, 0, color=ORANGE, size=9.0)


def draw_tri_prism(f, legs=("6", "8"), hyp="10", h_txt="10"):
    A, B, C = (0, 0), (2.3, 0), (0.85, 0.95)
    h = 2.05
    A1, B1, C1 = [(p[0], p[1] + h) for p in (A, B, C)]
    f.poly([A, B, C], fill=CYAN, alpha=0.09)
    f.seg(A, C, MUTED, 1.3, "--"); f.seg(C, B, MUTED, 1.3, "--"); f.seg(C, C1, MUTED, 1.3, "--")
    for p, q in ((A, B), (A, A1), (B, B1), (A1, B1), (B1, C1), (C1, A1)):
        f.seg(p, q, WHITE, 1.9)
    f.right_angle(C1, A1, B1, size=0.22, color=ORANGE)
    f.label(mid(A1, C1), legs[0], -0.22, 0.14, color=CYAN, size=9.0)
    f.label(mid(B1, C1), legs[1], 0.22, 0.14, color=CYAN, size=9.0)
    f.label(mid(A, B), hyp, 0, -0.22, color=GREEN, size=9.2)
    f.label(mid(B, B1), h_txt if "=" in h_txt or h_txt == "h" else f"h={h_txt}", 0.35, 0, color=ORANGE, size=9.0)


# ---------- Build ALL 65 diagrams ----------

def build_all():
    built = []

    def add(key, fn):
        fn()
        built.append(key)

    # ===== ТЗ (15) =====
    def tz10():
        f = Fig("tz10", "Скрещивающиеся прямые")
        f.poly([(0, 0), (3.4, 0), (4.1, 1.35), (0.7, 1.35)], fill=CYAN, alpha=0.14, edge=CYAN, lw=1.2)
        f.label((0.95, 1.15), "α", color=CYAN, size=10.5)
        f.seg((0.55, 0.45), (3.25, 0.72), WHITE, 2.2)
        f.label((3.38, 0.76), "a", color=WHITE, size=10)
        f.seg((1.8, 0.8), (1.8, -0.35), MUTED, 1.4, "--")
        f.seg((1.8, 0.8), (2.55, 2.25), ORANGE, 2.3)
        f.dot((1.8, 0.8), ORANGE, 30)
        f.label((1.58, 0.94), "M", color=ORANGE, size=9.5)
        f.label((2.72, 2.2), "b", color=ORANGE, size=10)
        f.label((2.0, -0.52), "b ∩ α = M ∉ a", color=GREEN, size=8.8)
        f.save()
    add("tz10", tz10)

    def tz11():
        f = Fig("tz11", "Углы с сонаправленными сторонами")
        O, A, B = (0.3, 0.2), (2.1, 0.2), (1.05, 1.45)
        O1, A1, B1 = (1.65, 1.1), (3.45, 1.1), (2.4, 2.35)
        f.arrow(O, A, WHITE); f.arrow(O, B, CYAN)
        f.arrow(O1, A1, WHITE); f.arrow(O1, B1, CYAN)
        f.seg(O, O1, MUTED, 1.1, "--")
        f.angle_arc(O, A, B, 0.45, ORANGE, "φ", 0.72)
        f.angle_arc(O1, A1, B1, 0.45, ORANGE, "φ", 0.72)
        f.label(O, "O", -0.18, -0.15, size=9.5); f.label(A, "A", 0.18, -0.12, size=9.5); f.label(B, "B", -0.16, 0.12, color=CYAN, size=9.5)
        f.label(O1, "O₁", -0.22, -0.12, size=9.2); f.label(A1, "A₁", 0.22, -0.12, size=9.2); f.label(B1, "B₁", -0.18, 0.14, color=CYAN, size=9.2)
        f.save()
    add("tz11", tz11)

    def tz12():
        f = Fig("tz12", "Угол между прямыми (0° ≤ φ ≤ 90°)")
        f.seg((0, 0.3), (3.2, 1.4), WHITE, 2.2)
        f.seg((0.4, 2.0), (2.8, -0.15), CYAN, 2.2)
        P = (1.42, 0.79)
        f.dot(P, ORANGE, 26)
        f.angle_arc(P, (3.2, 1.4), (0.4, 2.0), 0.52, ORANGE, "φ", 0.82)
        f.angle_arc(P, (0, 0.3), (2.8, -0.15), 0.52, ORANGE)
        f.label((3.32, 1.45), "a", color=WHITE, size=10)
        f.label((2.92, -0.18), "b", color=CYAN, size=10)
        f.label((1.65, 2.26), "φ — острый (или 90°)", color=GREEN, size=8.6)
        f.save()
    add("tz12", tz12)

    def tz13():
        f = Fig("tz13", "Тетраэдр DABC")
        A, B, C, D = (0, 0), (2.9, 0), (1.75, 1.0), (1.45, 2.55)
        f.poly([A, B, C], fill=CYAN, alpha=0.1)
        f.seg(A, C, MUTED, 1.3, "--"); f.seg(C, B, MUTED, 1.3, "--"); f.seg(D, C, MUTED, 1.3, "--")
        for p, q in ((A, B), (D, A), (D, B)):
            f.seg(p, q, WHITE, 2.1)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.22, -0.12)
        f.label(C, "C", 0.2, 0.14, color=MUTED); f.label(D, "D", 0, 0.24)
        f.label((1.45, -0.45), "4 грани · 6 рёбер · 4 вершины", color=CYAN, size=8.4)
        f.save()
    add("tz13", tz13)

    def tz14():
        f = Fig("tz14", "Параллелепипед ABCDA₁B₁C₁D₁")
        A, B, C, D, A1, B1, C1, D1 = draw_box(f, a=2.5, b=1.1, h=1.65)
        f.seg(A, C1, ORANGE, 1.8, "--")
        f.seg(B, D1, GREEN, 1.6, "--")
        f.dot(mid(A, C1), ORANGE, 22)
        f.label(mid(A, C1), "O", 0.0, 0.24, color=ORANGE, size=9.2)
        f.save()
    add("tz14", tz14)

    def tz15():
        f = Fig("tz15", "Перпендикулярность прямой и плоскости")
        f.poly([(0, 0), (3.4, 0), (4.1, 1.35), (0.7, 1.35)], fill=CYAN, alpha=0.14, edge=CYAN, lw=1.2)
        O = (2.05, 0.68)
        f.seg((0.8, 0.35), (3.3, 1.0), WHITE, 1.6)
        f.seg((1.1, 1.15), (2.95, 0.2), WHITE, 1.6)
        f.seg(O, (2.05, 2.55), ORANGE, 2.4)
        f.seg(O, (2.05, -0.35), MUTED, 1.4, "--")
        f.right_angle(O, (2.05, 2.55), (3.3, 1.0), size=0.22, color=GREEN)
        f.dot(O, ORANGE, 26)
        f.label((2.62, 2.38), "a ⊥ α", color=ORANGE, size=10)
        f.label((0.95, 1.18), "α", color=CYAN, size=10.5)
        f.save()
    add("tz15", tz15)

    def tz16():
        f = Fig("tz16", "Признак перпендикулярности (a ⊥ b, a ⊥ c)")
        f.poly([(0, 0), (3.4, 0), (4.1, 1.35), (0.7, 1.35)], fill=CYAN, alpha=0.14, edge=CYAN, lw=1.2)
        O = (2.05, 0.68)
        f.seg((0.75, 0.35), (3.35, 1.0), CYAN, 2.0)
        f.seg((1.05, 1.15), (3.05, 0.2), GREEN, 2.0)
        f.seg(O, (2.05, 2.55), ORANGE, 2.5)
        f.right_angle(O, (2.05, 2.55), (3.35, 1.0), size=0.22, color=CYAN)
        f.right_angle(O, (2.05, 2.55), (1.05, 1.15), size=0.22, color=GREEN)
        f.dot(O, WHITE, 24)
        f.label((2.28, 2.42), "a", color=ORANGE, size=10.5)
        f.label((3.48, 1.04), "b", color=CYAN, size=10)
        f.label((3.18, 0.16), "c", color=GREEN, size=10)
        f.label((0.68, 0.22), "α", color=CYAN, size=10.5)
        f.save()
    add("tz16", tz16)

    def tz18():
        f = Fig("tz18", "Сложение: △ и параллелограмм", w=4.8, h=2.5)
        # Triangle rule (left)
        p0, p1, p2 = (0, 0.2), (1.4, 0.2), (2.0, 1.4)
        f.arrow(p0, p1, CYAN); f.arrow(p1, p2, ORANGE); f.arrow(p0, p2, GREEN)
        f.label(mid(p0, p1), "a⃗", 0, -0.22, color=CYAN, size=9.6)
        f.label(mid(p1, p2), "b⃗", 0.22, -0.05, color=ORANGE, size=9.6)
        f.label(mid(p0, p2), "a⃗+b⃗", -0.35, 0.12, color=GREEN, size=8.8)
        f.label((1.0, -0.38), "Треугольник", color=MUTED, size=8.5)
        # Parallelogram rule (right)
        q0, q1, q2, q3 = (2.8, 0.2), (4.2, 0.2), (4.75, 1.35), (3.35, 1.35)
        f.seg(q1, q2, MUTED, 1.2, "--"); f.seg(q3, q2, MUTED, 1.2, "--")
        f.arrow(q0, q1, CYAN); f.arrow(q0, q3, ORANGE); f.arrow(q0, q2, GREEN)
        f.label(mid(q0, q1), "a⃗", 0, -0.22, color=CYAN, size=9.6)
        f.label(mid(q0, q3), "b⃗", -0.22, 0.08, color=ORANGE, size=9.6)
        f.label(mid(q0, q2), "a⃗+b⃗", 0.34, -0.18, color=GREEN, size=8.6)
        f.label((3.75, -0.38), "Параллелограмм", color=MUTED, size=8.5)
        f.save()
    add("tz18", tz18)

    def tz19():
        f = Fig("tz19", "Координаты в пространстве Oxyz")
        O = (0, 0)
        X, Y, Z = (-1.15, -0.78), (2.25, 0), (0, 2.05)
        f.arrow(O, X, ORANGE, 1.9); f.arrow(O, Y, CYAN, 1.9); f.arrow(O, Z, GREEN, 1.9)
        P = (1.15, 0.95)
        Px, Py, Pxy = (-0.52, -0.35), (1.67, 0), (1.15, -0.35)
        f.seg(Px, Pxy, MUTED, 1.1, "--"); f.seg(Py, Pxy, MUTED, 1.1, "--"); f.seg(Pxy, P, MUTED, 1.1, "--")
        f.arrow(O, P, WHITE, 2.2)
        f.dot(P, WHITE, 24)
        f.label(X, "x", -0.18, -0.1, color=ORANGE, size=10)
        f.label(Y, "y", 0.18, 0, color=CYAN, size=10)
        f.label(Z, "z", 0, 0.2, color=GREEN, size=10)
        f.label(O, "O", -0.18, 0.12, size=9.2)
        f.label(P, "a⃗(x;y;z)", 0.42, 0.2, color=WHITE, size=8.8)
        f.label((0.55, -0.98), "|a⃗| = √(x² + y² + z²)", color=CYAN, size=8.6)
        f.save()
    add("tz19", tz19)

    def tz22():
        f = Fig("tz22", "1 радиан ≈ 57°18′ (l = R)")
        f.ellipse((0, 0), 1.35, 1.35, 0, 360, color=WHITE, lw=1.8)
        f.seg((-1.65, 0), (1.7, 0), MUTED, 1.1)
        f.seg((0, -1.6), (0, 1.65), MUTED, 1.1)
        ang = 1.0  # 1 rad
        P = (1.35 * math.cos(ang), 1.35 * math.sin(ang))
        f.seg((0, 0), (1.35, 0), CYAN, 2.2)
        f.seg((0, 0), P, CYAN, 2.2)
        f.ellipse((0, 0), 1.35, 1.35, 0, math.degrees(ang), color=ORANGE, lw=3.0)
        f.angle_arc((0, 0), (1.35, 0), P, 0.48, GREEN, "1 рад", 0.85, size=8.6)
        f.label((0.68, -0.22), "R", color=CYAN, size=9.6)
        f.label((1.28, 0.88), "l = R", color=ORANGE, size=9.4)
        f.dot((1.35, 0), WHITE, 20); f.dot(P, ORANGE, 22)
        f.save()
    add("tz22", tz22)

    def tz25():
        f = Fig("tz25", "Знаки тригонометрических функций", w=4.8, h=2.9)
        centers = [(-1.35, 0), (1.35, 0)]
        # Left: sin α ; Right: cos α ; compact 4-quadrant diagram inside 2 circles
        titles = ["sin α (ось y)", "cos α (ось x)"]
        signs = [
            [(0.45, 0.45, "+", GREEN), (-0.45, 0.45, "+", GREEN), (-0.45, -0.45, "−", ORANGE), (0.45, -0.45, "−", ORANGE)],
            [(0.45, 0.45, "+", GREEN), (-0.45, 0.45, "−", ORANGE), (-0.45, -0.45, "−", ORANGE), (0.45, -0.45, "+", GREEN)],
        ]
        for idx, (cx, cy) in enumerate(centers):
            f.ellipse((cx, cy), 0.95, 0.95, 0, 360, color=WHITE, lw=1.7)
            f.seg((cx - 1.15, cy), (cx + 1.15, cy), MUTED, 1.2)
            f.seg((cx, cy - 1.15), (cx, cy + 1.15), MUTED, 1.2)
            for dx, dy, sg, col in signs[idx]:
                f.label((cx + dx, cy + dy), sg, color=col, size=14)
            f.label((cx, cy + 1.28), titles[idx], color=CYAN, size=9.2)
        f.label((0, -1.42), "tg, ctg:  I (+)  ·  II (−)  ·  III (+)  ·  IV (−)", color=WHITE, size=8.6)
        f.save()
    add("tz25", tz25)

    def tz34():
        f = Fig("tz34", "Прямая призма")
        draw_tri_prism(f, legs=("a", "b"), hyp="c", h_txt="h")
        f.label((1.2, -0.58), "V = Sосн·h  ·  Sбок = Pосн·h", color=CYAN, size=8.4)
        f.save()
    add("tz34", tz34)

    def tz35():
        f = Fig("tz35", "Правильная пирамида")
        draw_sq_pyramid(f, show_apothem=True, dims={
            "h": ((1.75, 0.47), (1.75, 2.95), "h", -0.22, 0, CYAN),
            "d": ((3.1, 0.47), (1.75, 2.95), "d", 0.25, 0.1, ORANGE),
        })
        f.label((1.75, -0.52), "d — апофема · V = ⅓Sосн·h", color=CYAN, size=8.4)
        f.save()
    add("tz35", tz35)

    def tz36():
        f = Fig("tz36", "Цилиндр")
        draw_cylinder(f, dims=[("R", (0.62, -0.2), ORANGE), ("h", (-0.24, 1.2), CYAN)])
        f.label((0, -0.68), "V = πR²h  ·  Sбок = 2πRh", color=CYAN, size=8.4)
        f.save()
    add("tz36", tz36)

    def tz37():
        f = Fig("tz37", "Конус")
        draw_cone(f, dims=[("R", (0.68, -0.22), ORANGE), ("h", (-0.24, 1.25), CYAN), ("l", (0.86, 1.45), WHITE)])
        f.label((0, -0.68), "l² = R² + h²  ·  V = ⅓πR²h", color=CYAN, size=8.4)
        f.save()
    add("tz37", tz37)

    def tz38():
        f = Fig("tz38", "Сфера и шар (r² = R² − d²)")
        draw_sphere(f, section=True)
        f.label((0, -1.68), "S = 4πR²  ·  V = ⁴⁄₃πR³", color=CYAN, size=8.4)
        f.save()
    add("tz38", tz38)

    # ===== ПЗ33–ПЗ43 (стереометрия) =====
    def pz33():
        f = Fig("pz33", "ПЗ33: l ∥ CD пересекает (ABC) и (ABD)")
        A, B, C, D = (0, 0.2), (2.7, 0.2), (1.75, 1.1), (1.1, 2.55)
        f.poly([A, B, C], fill=CYAN, alpha=0.12, edge=CYAN, lw=1.0)
        f.poly([A, B, D], fill=ORANGE, alpha=0.12, edge=ORANGE, lw=1.0)
        f.seg(A, C, MUTED, 1.2, "--"); f.seg(C, B, MUTED, 1.2, "--")
        f.seg(A, B, WHITE, 2.2); f.seg(A, D, WHITE, 1.8); f.seg(B, D, WHITE, 1.8)
        f.seg(C, D, GREEN, 2.3)
        f.seg((2.85, 2.4), (3.45, 0.85), GREEN, 2.0, "--")
        f.label((3.3, 1.95), "l ∥ CD", color=GREEN, size=9.2)
        f.label(A, "A", -0.22, -0.1); f.label(B, "B", 0.2, -0.18)
        f.label(C, "C", 0.22, 0.08); f.label(D, "D", -0.18, 0.18)
        f.save()
    add("pz33", pz33)

    def pz34():
        f = Fig("pz34", "ПЗ34: Трапеция ABCD, KH = 6 см")
        A, B, C, D = (0, 0), (0.8, 1.0), (2.3, 1.0), (3.1, 0)
        M = (1.5, 2.75)
        K, H = mid(M, B), mid(M, C)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.09)
        f.seg(B, C, WHITE, 1.8)
        for p, q in ((A, B), (C, D), (A, D), (M, A), (M, B), (M, C), (M, D)):
            f.seg(p, q, WHITE if p == M and q in (A, D, B, C) else WHITE, 1.7)
        f.seg(A, K, ORANGE, 1.7); f.seg(D, H, ORANGE, 1.7)
        f.seg(K, H, GREEN, 2.6)
        f.dot(K, GREEN, 24); f.dot(H, GREEN, 24)
        f.label(A, "A", -0.2, -0.14); f.label(D, "D", 0.2, -0.14)
        f.label(B, "B", -0.28, 0.02); f.label(C, "C", 0.28, 0.02)
        f.label(M, "M", 0, 0.22); f.label(K, "K", -0.26, 0.1, color=GREEN)
        f.label(H, "H", 0.26, 0.1, color=GREEN)
        f.label(mid(B, C), "12", 0, -0.25, color=CYAN, size=9.0)
        f.label(mid(K, H), "KH=6", 0, 0.22, color=GREEN, size=8.8)
        f.save()
    add("pz34", pz34)

    def pz35():
        f = Fig("pz35", "ПЗ35: △ABC ∼ △MBN (α ∥ AC)")
        f.poly([(0, 0.55), (3.4, 0.55), (3.95, 1.65), (0.55, 1.65)], fill=CYAN, alpha=0.14, edge=CYAN, lw=1.2)
        B, A, C = (1.9, 2.65), (0.7, 0.0), (3.1, 0.0)
        M, N = lerp(B, A, 0.52), lerp(B, C, 0.52)
        f.seg(B, A, WHITE, 2.0); f.seg(B, C, WHITE, 2.0); f.seg(A, C, GREEN, 2.2)
        f.seg(M, N, ORANGE, 2.5)
        f.dot(M, ORANGE, 22); f.dot(N, ORANGE, 22)
        f.label(B, "B", 0, 0.22); f.label(A, "A", -0.22, -0.12); f.label(C, "C", 0.22, -0.12)
        f.label(M, "M", -0.26, 0.06, color=ORANGE); f.label(N, "N", 0.26, 0.06, color=ORANGE)
        f.label((0.88, 1.48), "α", color=CYAN, size=10.5)
        f.save()
    add("pz35", pz35)

    def pz36():
        f = Fig("pz36", "ПЗ36: BD/DA = 2/3, DE = 5 см")
        f.poly([(0, 0), (3.4, 0), (3.9, 0.85), (0.5, 0.85)], fill=CYAN, alpha=0.12, edge=CYAN, lw=1.0)
        A, B, C = (1.9, 2.6), (0.75, 0.2), (3.05, 0.2)
        D, E = lerp(A, B, 0.6), lerp(A, C, 0.6)
        f.seg(A, B, WHITE, 2.0); f.seg(A, C, WHITE, 2.0); f.seg(B, C, GREEN, 2.3)
        f.seg(D, E, ORANGE, 2.4)
        f.dot(D, ORANGE, 22); f.dot(E, ORANGE, 22)
        f.label(A, "A", 0, 0.2); f.label(B, "B", -0.22, -0.14); f.label(C, "C", 0.22, -0.14)
        f.label(D, "D", -0.24, 0.04, color=ORANGE); f.label(E, "E", 0.24, 0.04, color=ORANGE)
        f.label(mid(A, D), "3x", -0.26, 0.08, color=CYAN, size=8.8)
        f.label(mid(D, B), "2x", -0.26, 0.02, color=CYAN, size=8.8)
        f.label(mid(D, E), "5", 0, 0.2, color=ORANGE, size=9.2)
        f.label(mid(B, C), "BC = 25/3", 0, -0.26, color=GREEN, size=8.8)
        f.save()
    add("pz36", pz36)

    def pz37():
        f = Fig("pz37", "ПЗ37: (ABC) ∥ α ⇒ BC ∥ α")
        f.poly([(0, 0), (3.5, 0), (4.1, 0.9), (0.6, 0.9)], fill=CYAN, alpha=0.14, edge=CYAN, lw=1.2)
        A, B, C = (1.1, 2.2), (2.95, 2.35), (2.15, 1.45)
        f.poly([A, B, C], fill=ORANGE, alpha=0.16, edge=ORANGE, lw=1.8)
        f.seg(B, C, GREEN, 2.4)
        f.label(A, "A", -0.2, 0.05); f.label(B, "B", 0.22, 0.05); f.label(C, "C", 0.1, -0.22)
        f.label((0.95, 0.7), "α", color=CYAN, size=10.5)
        f.label(mid(A, C), "∥α", -0.3, -0.08, color=ORANGE, size=8.5)
        f.label(mid(A, B), "∥α", 0, 0.2, color=ORANGE, size=8.5)
        f.label(mid(B, C), "BC∥α", 0.42, -0.1, color=GREEN, size=8.5)
        f.save()
    add("pz37", pz37)

    def pz38():
        f = Fig("pz38", "ПЗ38: PM : MQ = 5 : 2, QQ₁ = 15")
        f.poly([(0, 0), (3.6, 0), (4.2, 0.75), (0.6, 0.75)], fill=CYAN, alpha=0.13, edge=CYAN, lw=1.1)
        P, Q = (0.75, 0.38), (3.15, 2.25)
        M = lerp(P, Q, 5 / 7)
        Q1, M1 = (3.15, 0.38), (M[0], 0.38)
        f.seg(P, Q, WHITE, 2.2); f.seg(P, Q1, CYAN, 1.6)
        f.seg(Q, Q1, WHITE, 2.0); f.seg(M, M1, GREEN, 2.5)
        f.dot(P, WHITE, 22); f.dot(M, GREEN, 22); f.dot(Q, WHITE, 22)
        f.dot(M1, GREEN, 20); f.dot(Q1, WHITE, 20)
        f.label(P, "P", -0.22, -0.06); f.label(M, "M", -0.22, 0.18, color=GREEN); f.label(Q, "Q", 0.2, 0.14)
        f.label(M1, "M₁", 0, -0.22, color=GREEN, size=9.0); f.label(Q1, "Q₁", 0.12, -0.22, size=9.0)
        f.label(mid(P, M), "5x", -0.2, 0.2, color=CYAN, size=8.6)
        f.label(mid(M, Q), "2x", -0.18, 0.2, color=CYAN, size=8.6)
        f.label(mid(Q, Q1), "15", 0.28, 0, color=ORANGE, size=9.2)
        f.save()
    add("pz38", pz38)

    def pz39():
        f = Fig("pz39", "ПЗ39: ТТП (BD ⊥ ABC, ∠C = 90°)")
        A, B, C = (0.3, 0.15), (2.7, 0.15), (2.25, 1.2)
        D = (2.7, 2.45)
        f.poly([A, B, C], fill=CYAN, alpha=0.12)
        f.seg(A, B, WHITE, 2.0); f.seg(B, C, WHITE, 2.0); f.seg(A, C, WHITE, 2.0)
        f.seg(B, D, ORANGE, 2.3); f.seg(C, D, GREEN, 2.2); f.seg(A, D, MUTED, 1.3, "--")
        f.right_angle(C, A, B, 0.22, CYAN)
        f.right_angle(B, D, C, 0.22, ORANGE)
        f.right_angle(C, D, A, 0.22, GREEN)
        f.label(A, "A", -0.22, -0.1); f.label(B, "B", 0.22, -0.1); f.label(C, "C", -0.18, 0.18); f.label(D, "D", 0.2, 0.12, color=ORANGE)
        f.save()
    add("pz39", pz39)

    def pz40():
        f = Fig("pz40", "ПЗ40: Квадрат AB=4, OM=1 → MA=3")
        A, B, C, D = (0, 0), (2.5, 0), (3.35, 1.0), (0.85, 1.0)
        O = mid(A, C); M = (O[0], 2.15)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.1, edge=WHITE, lw=1.9)
        f.seg(A, C, MUTED, 1.2, "--"); f.seg(B, D, MUTED, 1.2, "--")
        f.seg(O, M, ORANGE, 2.3); f.seg(M, A, GREEN, 2.5)
        f.seg(O, A, CYAN, 2.0)
        f.right_angle(O, M, A, 0.22, ORANGE)
        f.dot(O, CYAN, 20); f.dot(M, ORANGE, 22)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.2, -0.14); f.label(C, "C", 0.22, 0.04); f.label(D, "D", -0.2, 0.14)
        f.label(O, "O", 0.2, -0.12, color=CYAN); f.label(M, "M", 0, 0.22, color=ORANGE)
        f.label(mid(A, B), "4", 0, -0.22, color=WHITE, size=9.2)
        f.label(mid(O, M), "1", 0.2, 0, color=ORANGE, size=9.2)
        f.label(mid(M, A), "MA=3", -0.45, 0.14, color=GREEN, size=9.0)
        f.save()
    add("pz40", pz40)

    def pz41():
        f = Fig("pz41", "ПЗ41: PQ=15, PP₁=21,5, QQ₁=33,5")
        f.poly([(0, 0), (3.6, 0), (4.1, 0.7), (0.5, 0.7)], fill=CYAN, alpha=0.13, edge=CYAN, lw=1.1)
        P1, Q1 = (0.9, 0.35), (2.9, 0.35)
        P, Q = (0.9, 1.55), (2.9, 2.6)
        K = (2.9, 1.55)
        f.seg(P1, Q1, GREEN, 2.3); f.seg(P, Q, WHITE, 2.2)
        f.seg(P, P1, ORANGE, 2.0); f.seg(Q, Q1, ORANGE, 2.0)
        f.seg(P, K, CYAN, 1.8, "--")
        f.right_angle(K, P, Q, 0.2, CYAN)
        f.right_angle(P1, P, Q1, 0.2, ORANGE)
        f.label(P, "P", -0.22, 0.05); f.label(Q, "Q", 0.2, 0.1)
        f.label(P1, "P₁", -0.22, -0.18, color=GREEN); f.label(Q1, "Q₁", 0.22, -0.18, color=GREEN)
        f.label(K, "K", 0.2, 0, color=CYAN, size=9.0)
        f.label(mid(P, Q), "15", -0.18, 0.22, color=WHITE, size=9.0)
        f.label(mid(P, P1), "21,5", -0.34, 0, color=ORANGE, size=8.5)
        f.label(mid(Q, K), "12", 0.26, 0, color=ORANGE, size=8.6)
        f.label(mid(P1, Q1), "P₁Q₁ = 9", 0, -0.28, color=GREEN, size=9.0)
        f.save()
    add("pz41", pz41)

    def pz42():
        f = Fig("pz42", "ПЗ42: Тетраэдр, BC ⊥ AD ⇒ MN ⊥ AD")
        A, B, C, D = (1.45, 2.6), (0, 0), (1.75, 0.95), (3.0, 0)
        M, N = mid(A, B), mid(A, C)
        f.seg(A, C, MUTED, 1.2, "--"); f.seg(B, C, CYAN, 1.8, "--"); f.seg(C, D, MUTED, 1.2, "--")
        f.seg(A, B, WHITE, 2.0); f.seg(B, D, WHITE, 2.0); f.seg(A, D, ORANGE, 2.3)
        f.seg(M, N, GREEN, 2.6)
        f.dot(M, GREEN, 22); f.dot(N, GREEN, 22)
        f.label(A, "A", 0, 0.2); f.label(B, "B", -0.22, -0.12); f.label(C, "C", 0.2, 0.08, color=CYAN); f.label(D, "D", 0.22, -0.12, color=ORANGE)
        f.label(M, "M", -0.25, 0.08, color=GREEN); f.label(N, "N", 0.24, 0.14, color=GREEN)
        f.label(mid(M, N), "∥BC", 0.05, -0.22, color=GREEN, size=8.6)
        f.save()
    add("pz42", pz42)

    def pz43():
        f = Fig("pz43", "ПЗ43: Квадрат a=4, OK=3 → AK=√17")
        A, B, C, D = (0, 0), (2.5, 0), (3.35, 1.0), (0.85, 1.0)
        O = mid(A, C); K = (O[0], 2.55)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.1, edge=WHITE, lw=1.9)
        f.seg(A, C, MUTED, 1.2, "--"); f.seg(B, D, MUTED, 1.2, "--")
        f.seg(O, K, ORANGE, 2.3); f.seg(K, A, GREEN, 2.5); f.seg(O, A, CYAN, 2.0)
        f.right_angle(O, K, A, 0.22, ORANGE)
        f.dot(O, CYAN, 20); f.dot(K, ORANGE, 22)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.2, -0.14); f.label(C, "C", 0.22, 0.04); f.label(D, "D", -0.2, 0.14)
        f.label(O, "O", 0.22, -0.1, color=CYAN); f.label(K, "K", 0, 0.22, color=ORANGE)
        f.label(mid(A, B), "4", 0, -0.22, size=9.2)
        f.label(mid(O, K), "3", 0.2, 0, color=ORANGE, size=9.2)
        f.label(mid(K, A), "√17", -0.35, 0.12, color=GREEN, size=9.4)
        f.save()
    add("pz43", pz43)

    # ===== Кубы, призмы, параллелепипеды =====
    def pz44():
        f = Fig("pz44", "ПЗ44: Куб a = 1, d = √3")
        A, B, C, D, A1, B1, C1, D1 = draw_box(f, 2.0, 2.0, 1.9, 0.72, 0.52, dim_labels={"a": "1", "b": "1", "c": "1"})
        f.seg(A, C1, GREEN, 2.5); f.seg(A, C, CYAN, 1.5, "--")
        f.label(mid(A, C1), "d=√3", -0.38, 0.24, color=GREEN, size=9.2)
        f.save()
    add("pz44", pz44)

    def pz45():
        f = Fig("pz45", "ПЗ45: Куб V = 8 ⇒ a = 2, S = 24")
        draw_box(f, 2.0, 2.0, 1.9, 0.72, 0.52, dim_labels={"a": "a=2", "b": "2", "c": "2"})
        f.save()
    add("pz45", pz45)

    def pz46():
        f = Fig("pz46", "ПЗ46: Параллелепипед 3 × 4 × c")
        draw_box(f, 2.4, 1.1, 1.9, 0.85, 0.55, dim_labels={"a": "3", "b": "4", "c": "c=5"})
        f.save()
    add("pz46", pz46)

    def pz47():
        f = Fig("pz47", "ПЗ47: Ромб. призма (d₁=6, d₂=8, h=10)")
        draw_rhombic_prism(f, "6", "8", "5", "10")
        f.save()
    add("pz47", pz47)

    def pz48():
        f = Fig("pz48", "ПЗ48: ∠BAD = 90° ⇒ DC ⊥ B₁C₁")
        A, B, C, D, A1, B1, C1, D1 = draw_box(f, 2.4, 1.1, 1.65, 0.85, 0.55)
        f.seg(D, C, ORANGE, 2.4); f.seg(B1, C1, GREEN, 2.4)
        f.seg(A, B, ORANGE, 2.0); f.seg(A1, D1, GREEN, 2.0)
        f.right_angle(A, B, D, 0.24, CYAN)
        f.save()
    add("pz48", pz48)

    def pz49():
        f = Fig("pz49", "ПЗ49: Пирамида SB=13, AC=24 → SO=5")
        A, B, C, D, O, S = draw_sq_pyramid(f, dims={
            "sb": ((2.7, 0), (1.75, 2.95), "13", 0.25, 0.05, WHITE),
            "so": ((1.75, 0.47), (1.75, 2.95), "SO=5", -0.45, 0.12, GREEN),
            "ob": ((1.75, 0.47), (2.7, 0), "12", 0.06, -0.22, ORANGE),
        })
        f.save()
    add("pz49", pz49)

    def pz50():
        f = Fig("pz50", "ПЗ50: Квадрат a=16, AE=12 ⊥ (ABC)")
        A, B, C, D = (0, 0), (2.4, 0), (3.25, 0.95), (0.85, 0.95)
        E = (0, 2.15)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.09, edge=WHITE, lw=1.8)
        f.poly([B, C, E], fill=GREEN, alpha=0.14)
        f.seg(A, E, ORANGE, 2.4); f.seg(E, B, GREEN, 2.3); f.seg(E, C, GREEN, 2.0)
        f.right_angle(A, E, B, 0.22, ORANGE); f.right_angle(B, E, C, 0.22, GREEN)
        f.label(A, "A", -0.22, -0.14); f.label(B, "B", 0.18, -0.2); f.label(C, "C", 0.24, 0.04); f.label(D, "D", -0.18, 0.16)
        f.label(E, "E", -0.22, 0.1, color=ORANGE)
        f.label(mid(A, E), "12", -0.28, 0, color=ORANGE, size=9.2)
        f.label(mid(A, B), "16", 0, -0.22, size=9.2)
        f.label(mid(E, B), "20", 0.24, 0.18, color=GREEN, size=9.2)
        f.save()
    add("pz50", pz50)

    def pz51():
        f = Fig("pz51", "ПЗ51: MB=6, BC=8, AB=4 → MD=2√29")
        A, B, C, D = (0, 0), (0.85, 0.95), (3.15, 0.95), (2.3, 0)
        M = (B[0], 2.55)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.09, edge=WHITE, lw=1.8)
        f.seg(B, D, CYAN, 1.8, "--"); f.seg(M, B, ORANGE, 2.4); f.seg(M, D, GREEN, 2.5)
        f.right_angle(B, M, D, 0.22, ORANGE)
        f.label(A, "A", -0.2, -0.14); f.label(B, "B", -0.24, 0.05); f.label(C, "C", 0.22, 0.05); f.label(D, "D", 0.22, -0.14)
        f.label(M, "M", -0.22, 0.1, color=ORANGE)
        f.label(mid(M, B), "6", -0.24, 0, color=ORANGE, size=9.2)
        f.label(mid(B, C), "8", 0.0, 0.2, size=9.0)
        f.label(mid(A, B), "4", -0.22, 0.12, size=9.0)
        f.label(mid(M, D), "2√29", 0.45, 0.22, color=GREEN, size=9.0)
        f.save()
    add("pz51", pz51)

    def pz52():
        f = Fig("pz52", "ПЗ52: MB ⊥ (ABC) ⇒ △AMD и △MCD прям.")
        A, B, C, D = (0, 0), (0.85, 0.95), (3.15, 0.95), (2.3, 0)
        M = (B[0], 2.55)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.09, edge=WHITE, lw=1.8)
        f.seg(M, B, ORANGE, 2.4); f.seg(M, A, GREEN, 2.1); f.seg(M, C, GREEN, 2.1); f.seg(M, D, CYAN, 1.8, "--")
        f.right_angle(A, M, D, 0.22, GREEN); f.right_angle(C, M, D, 0.22, GREEN)
        f.label(A, "A", -0.2, -0.14); f.label(B, "B", -0.24, 0.05); f.label(C, "C", 0.22, 0.05); f.label(D, "D", 0.22, -0.14)
        f.label(M, "M", -0.22, 0.1, color=ORANGE)
        f.save()
    add("pz52", pz52)

    def pz53():
        f = Fig("pz53", "ПЗ53: AB=AC=10, BC=12 (AM=6 → MK=10)")
        A, B, C = (0.5, 0.2), (2.8, 0.0), (2.5, 1.35)
        K = mid(B, C); M = (A[0], 2.25)
        f.poly([A, B, C], fill=CYAN, alpha=0.1, edge=WHITE, lw=1.9)
        f.seg(A, K, CYAN, 1.9); f.seg(A, M, ORANGE, 2.4); f.seg(M, K, GREEN, 2.5)
        f.right_angle(A, M, K, 0.22, ORANGE); f.right_angle(K, A, C, 0.2, CYAN)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.22, -0.14); f.label(C, "C", 0.22, 0.1)
        f.label(K, "K", 0.24, -0.02, color=CYAN); f.label(M, "M", -0.22, 0.1, color=ORANGE)
        f.label(mid(A, M), "AM=6*", -0.48, 0, color=ORANGE, size=8.4)
        f.label(mid(A, K), "8", 0, -0.2, color=CYAN, size=9.0)
        f.label(mid(M, K), "MK=10", 0.48, 0.22, color=GREEN, size=8.8)
        f.save()
    add("pz53", pz53)

    def pz54():
        f = Fig("pz54", "ПЗ54: Цилиндр C = 3, Sбок = 6 → h = 2")
        draw_cylinder(f, dims=[("h = 2", (-0.42, 1.2), GREEN), ("C = 3", (0, -0.58), CYAN)])
        f.save()
    add("pz54", pz54)

    def pz55():
        f = Fig("pz55", "ПЗ55: Катеты 8 и 14, AK=4 → KO=9")
        A, B, C = (0.3, 0.2), (2.8, 0.0), (1.3, 1.4)
        O = mid(B, C); K = (A[0], 2.2)
        f.poly([A, B, C], fill=CYAN, alpha=0.1, edge=WHITE, lw=1.9)
        f.seg(A, O, CYAN, 1.9); f.seg(A, K, ORANGE, 2.4); f.seg(K, O, GREEN, 2.5)
        f.right_angle(A, B, C, 0.2, WHITE); f.right_angle(A, K, O, 0.2, ORANGE)
        f.dot(O, CYAN, 22); f.dot(K, ORANGE, 22)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.22, -0.14); f.label(C, "C", -0.16, 0.18)
        f.label(O, "O", 0.24, 0.08, color=CYAN); f.label(K, "K", -0.22, 0.1, color=ORANGE)
        f.label(mid(A, B), "8", 0, -0.22, size=8.8)
        f.label(mid(A, C), "14", -0.25, 0.08, size=8.8)
        f.label(mid(A, K), "4", -0.22, 0, color=ORANGE, size=9.0)
        f.label(mid(K, O), "KO=9", 0.44, 0.18, color=GREEN, size=9.0)
        f.save()
    add("pz55", pz55)

    def pz56():
        f = Fig("pz56", "ПЗ56: Sбок = 2π, d = 1 → h = 2")
        draw_cylinder(f, dims=[("d = 1", (0, -0.58), CYAN), ("h = 2", (1.6, 1.2), GREEN)])
        f.save()
    add("pz56", pz56)

    def pz57():
        f = Fig("pz57", "ПЗ57: AB=AC=5, BC=8, AM=4 → MK=5")
        A, B, C = (0.5, 0.2), (2.8, 0.0), (2.5, 1.35)
        K = mid(B, C); M = (A[0], 2.2)
        f.poly([A, B, C], fill=CYAN, alpha=0.1, edge=WHITE, lw=1.9)
        f.seg(A, K, CYAN, 1.9); f.seg(A, M, ORANGE, 2.4); f.seg(M, K, GREEN, 2.5)
        f.right_angle(A, M, K, 0.22, ORANGE); f.right_angle(K, A, C, 0.2, CYAN)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.22, -0.14); f.label(C, "C", 0.22, 0.1)
        f.label(K, "K", 0.24, -0.02, color=CYAN); f.label(M, "M", -0.22, 0.1, color=ORANGE)
        f.label(mid(A, M), "4", -0.24, 0, color=ORANGE, size=9.2)
        f.label(mid(A, K), "3", 0, -0.2, color=CYAN, size=9.2)
        f.label(mid(M, K), "MK=5", 0.45, 0.2, color=GREEN, size=9.2)
        f.save()
    add("pz57", pz57)

    def pz58():
        f = Fig("pz58", "ПЗ58: Пирамида SO=12, BD=18 → SA=15")
        draw_sq_pyramid(f, dims={
            "so": ((1.75, 0.47), (1.75, 2.95), "12", -0.26, 0.05, CYAN),
            "ao": ((0, 0), (1.75, 0.47), "9", 0.04, -0.22, ORANGE),
            "sa": ((0, 0), (1.75, 2.95), "SA=15", -0.52, 0.14, GREEN),
        })
        f.save()
    add("pz58", pz58)

    def pz59():
        f = Fig("pz59", "ПЗ59: Конус l=2, угол 30° → V = π")
        draw_cone(f, show_angle="30°", dims=[("l=2", (0.85, 1.45), WHITE), ("h=1", (-0.32, 1.25), CYAN), ("R=√3", (0.66, -0.24), ORANGE)])
        f.save()
    add("pz59", pz59)

    def pz60():
        f = Fig("pz60", "ПЗ60: Конус R=3, h=4 → l=5, S=24π")
        draw_cone(f, dims=[("R=3", (0.68, -0.22), ORANGE), ("h=4", (-0.32, 1.25), CYAN), ("l=5", (0.9, 1.45), GREEN)])
        f.save()
    add("pz60", pz60)

    def pz61():
        f = Fig("pz61", "ПЗ61: 6-уг. призма a=5, h=10 → Sбок=300")
        draw_hex_prism(f, "a=5", "h=10")
        f.save()
    add("pz61", pz61)

    def pz62():
        f = Fig("pz62", "ПЗ62: Треуг. призма 6, 8, 10, h=10")
        draw_tri_prism(f, ("6", "8"), "10", "10")
        f.save()
    add("pz62", pz62)

    def pz63():
        f = Fig("pz63", "ПЗ63: Шары R=6 и 8 → R=10", w=4.8, h=2.5)
        draw_sphere_mini = lambda c, r, col, t: (f.ellipse(c, r, r, 0, 360, color=col, lw=1.8, fill=col, alpha=0.1), f.label(c, t, color=col, size=8.8))
        draw_sphere_mini((0, 0), 0.55, CYAN, "R=6")
        f.label((0.8, 0), "+", size=12)
        draw_sphere_mini((1.7, 0), 0.72, ORANGE, "R=8")
        f.label((2.7, 0), "=", size=12)
        draw_sphere_mini((3.9, 0), 0.92, GREEN, "R=10")
        f.save()
    add("pz63", pz63)

    def pz64():
        f = Fig("pz64", "ПЗ64: Шар V = 288π → R = 6, S = 144π")
        draw_sphere(f, section=False, label_r="R = 6")
        f.save()
    add("pz64", pz64)

    def pz65():
        f = Fig("pz65", "ПЗ65: Тетраэдр a=1, ∠AED = arccos(⅓)")
        A, B, C, D = (0, 0), (2.95, 0), (1.55, 1.15), (1.35, 2.7)
        E = mid(B, C)
        f.poly([A, E, D], fill=ORANGE, alpha=0.18)
        f.seg(A, C, MUTED, 1.2, "--"); f.seg(B, C, WHITE, 1.9); f.seg(D, C, MUTED, 1.3, "--")
        f.seg(A, B, WHITE, 2.0); f.seg(D, A, WHITE, 2.0); f.seg(D, B, WHITE, 2.0)
        f.seg(A, E, CYAN, 2.2, "--"); f.seg(D, E, ORANGE, 2.3)
        f.angle_arc(E, D, A, 0.44, GREEN, "φ", 0.72, size=9.2)
        f.dot(E, GREEN, 24)
        f.label(A, "A", -0.22, -0.12); f.label(B, "B", 0.22, -0.14); f.label(C, "C", -0.22, 0.12, color=MUTED); f.label(D, "D", 0, 0.24)
        f.label(E, "E", 0.28, -0.04, color=GREEN)
        f.label((1.4, -0.45), "AE = DE = √3/2 · AD = 1", color=CYAN, size=8.4)
        f.save()
    add("pz65", pz65)

    def pz66():
        f = Fig("pz66", "ПЗ66: Куб — угол (ABC) и (CDD₁) = 90°")
        A, B, C, D, A1, B1, C1, D1 = draw_box(f, 2.0, 2.0, 1.9, 0.72, 0.52)
        f.poly([A, B, C, D], fill=CYAN, alpha=0.18)
        f.poly([C, D, D1, C1], fill=ORANGE, alpha=0.22)
        f.right_angle(C, B, C1, 0.24, GREEN)
        f.save()
    add("pz66", pz66)

    def pz67():
        f = Fig("pz67", "ПЗ67: Ромб. призма (d₁=6, d₂=8, h=10)")
        draw_rhombic_prism(f, "6", "8", "5", "10")
        f.save()
    add("pz67", pz67)

    def pz69():
        f = Fig("pz69", "ПЗ69: Параллелепипед V = 48 → c = 4")
        draw_box(f, 2.4, 1.1, 1.8, 0.85, 0.55, dim_labels={"a": "2", "b": "6", "c": "c=4"})
        f.save()
    add("pz69", pz69)

    def pz76():
        f = Fig("pz76", "ПЗ76: 6-уг. призма a=3, h=10 → Sбок=180")
        draw_hex_prism(f, "a=3", "h=10")
        f.save()
    add("pz76", pz76)

    def pz77():
        f = Fig("pz77", "ПЗ77: Пирамида SO=4, SC=5 → AC=6")
        draw_sq_pyramid(f, dims={
            "so": ((1.75, 0.47), (1.75, 2.95), "4", -0.22, 0.06, CYAN),
            "sc": ((3.5, 0.95), (1.75, 2.95), "5", 0.22, 0.14, WHITE),
            "oc": ((1.75, 0.47), (3.5, 0.95), "OC=3", 0.02, -0.22, GREEN),
        })
        f.save()
    add("pz77", pz77)

    def pz78():
        f = Fig("pz78", "ПЗ78: SO=4, двугр. угол 45°")
        A, B, C, D, O, S = draw_sq_pyramid(f, show_apothem=True, dims={
            "so": ((1.75, 0.47), (1.75, 2.95), "4", -0.22, 0.1, CYAN),
            "sh": ((3.1, 0.47), (1.75, 2.95), "4√2", 0.36, 0.2, ORANGE),
        })
        H = mid(B, C)
        f.angle_arc(H, O, S, 0.42, GREEN, "45°", 0.88, size=8.4)
        f.label(mid(O, H), "OH=4", -0.08, -0.28, color=GREEN, size=8.2)
        f.save()
    add("pz78", pz78)

    def pz79():
        f = Fig("pz79", "ПЗ79: Sбок = 2π, h = 1 → d = 2")
        draw_cylinder(f, dims=[("d = 2", (0, -0.58), GREEN), ("h = 1", (1.6, 1.2), CYAN)])
        f.save()
    add("pz79", pz79)

    def pz80():
        f = Fig("pz80", "ПЗ80: Куб d = √3 → a = 1, V = 1")
        A, B, C, D, A1, B1, C1, D1 = draw_box(f, 2.0, 2.0, 1.9, 0.72, 0.52, dim_labels={"a": "a=1", "c": "1"})
        f.seg(A, C1, GREEN, 2.5)
        f.label(mid(A, C1), "d=√3", -0.35, 0.24, color=GREEN, size=9.2)
        f.save()
    add("pz80", pz80)

    def pz81():
        f = Fig("pz81", "ПЗ81: Шары 2, 4, 6 → R = ∛288 = 2∛36", w=4.9, h=2.4)
        for c, r, col, t in (((0, 0), 0.34, CYAN, "2"), ((1.0, 0), 0.52, ORANGE, "4"),
                             ((2.35, 0), 0.7, PURPLE, "6"), ((4.0, 0), 0.8, GREEN, "∛288")):
            f.ellipse(c, r, r, 0, 360, color=col, lw=1.8, fill=col, alpha=0.12)
            f.label(c, t, color=col, size=8.8)
        f.label((0.42, 0), "+", size=11); f.label((1.62, 0), "+", size=11); f.label((3.13, 0), "=", size=11)
        f.save()
    add("pz81", pz81)

    def pz82():
        f = Fig("pz82", "ПЗ82: Конус V = 18π, R = 3 → h = 6")
        draw_cone(f, dims=[("R = 3", (0.68, -0.22), ORANGE), ("h = 6", (-0.36, 1.25), GREEN)])
        f.save()
    add("pz82", pz82)

    def pz83():
        f = Fig("pz83", "ПЗ83: Пирамида (4, 5, 6), h = 12")
        A, B, C, S = (0, 0), (2.9, 0), (1.75, 1.05), (1.45, 2.75)
        O = (1.55, 0.36)
        f.poly([A, B, C], fill=CYAN, alpha=0.12)
        f.seg(A, C, MUTED, 1.3, "--"); f.seg(C, B, MUTED, 1.3, "--")
        f.seg(A, B, WHITE, 2.1); f.seg(S, A, WHITE, 2.0); f.seg(S, B, WHITE, 2.0); f.seg(S, C, MUTED, 1.3, "--")
        f.seg(S, O, GREEN, 2.1, "--"); f.right_angle(O, S, B, 0.2, ORANGE); f.dot(O, GREEN, 20)
        f.label(mid(A, B), "6", 0, -0.22, color=CYAN, size=9.4)
        f.label(mid(A, C), "4", -0.18, 0.16, color=CYAN, size=9.2)
        f.label(mid(B, C), "5", 0.24, 0.12, color=CYAN, size=9.2)
        f.label(mid(S, O), "h=12", -0.4, 0.05, color=GREEN, size=9.0)
        f.label(S, "S", 0, 0.22)
        f.label((1.45, -0.58), "НЕ 3-4-5!  V = 15√7 см³", color=ORANGE, size=8.4)
        f.save()
    add("pz83", pz83)

    def pz84():
        f = Fig("pz84", "ПЗ84: Конус R=6, угол 60° → h=6√3")
        draw_cone(f, show_angle="60°", dims=[("R=6", (0.68, -0.22), ORANGE), ("h=6√3", (-0.48, 1.25), GREEN)])
        f.save()
    add("pz84", pz84)

    def pz85():
        f = Fig("pz85", "ПЗ85: Шар S=132 → сечение πR² = 33")
        draw_sphere(f, section=False, big_circle=True, label_r="R")
        f.label((0, -1.68), "Sсеч = Sшара / 4 = 33", color=GREEN, size=8.8)
        f.save()
    add("pz85", pz85)

    def pz86():
        f = Fig("pz86", "ПЗ86: Шар R = 5 → S = 100π см²")
        draw_sphere(f, section=False, label_r="R = 5")
        f.save()
    add("pz86", pz86)

    def pz87():
        f = Fig("pz87", "ПЗ87: Конус h=15, R=8 → l=17")
        draw_cone(f, dims=[("R=8", (0.68, -0.22), ORANGE), ("h=15", (-0.36, 1.25), CYAN), ("l=17", (0.94, 1.45), GREEN)])
        f.save()
    add("pz87", pz87)

    def pz88():
        f = Fig("pz88", "ПЗ88: Осевое сечение d=10√2, 45°")
        draw_cylinder(f, rx=1.2, ry=0.34, h=2.4, axial=True)
        f.angle_arc((-1.2, 0), (1.2, 0), (1.2, 2.4), 0.55, GREEN, "45°", 0.9, size=8.8)
        f.label((0, -0.22), "2R = 10", color=ORANGE, size=8.8)
        f.label((1.58, 1.2), "h=10", color=CYAN, size=8.8)
        f.label((-0.18, 1.48), "10√2", color=GREEN, size=9.0)
        f.save()
    add("pz88", pz88)

    def pz89():
        f = Fig("pz89", "ПЗ89: Конус и цилиндр (Vцил = 3Vкон)")
        c0, c1, rx, ry, h = draw_cylinder(f, rx=1.25, ry=0.36, h=2.35)
        f.seg((-rx, 0), c1, GREEN, 2.2)
        f.seg((rx, 0), c1, GREEN, 2.2)
        f.poly([(-rx, 0), (rx, 0), c1], fill=GREEN, alpha=0.14)
        f.label((0, -0.64), "Vкон = 25  ⇒  Vцил = 75", color=GREEN, size=8.8)
        f.save()
    add("pz89", pz89)

    print(f"Generated {len(built)} diagrams -> {SVG_DIR} & {PNG_DIR}")
    return built


if __name__ == "__main__":
    keys = build_all()
    manifest_path = os.path.join(ROOT, "data", "diagrams_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(sorted(keys), f, ensure_ascii=False, indent=2)
    print(f"Wrote {manifest_path}")
