"""Generate the SVG illustrations for the three-body problem article.
Usage: python3 scripts/three-body-illustrations.py src/assets/three-body /path/to/Rocket-Science-Fundamentals

Circular restricted three-body problem, Earth-Moon mass parameter of the companion notebook
(Astrodynamics/11-Three-Body_Problem.ipynb); libration points and orbits from its astrodynamics.py.
"""
import math, os, sys
import numpy as np
import contourpy

OUT, REPO = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, REPO)
import astrodynamics as ad   # noqa: E402

FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
MOON = '#c9ced8'
FONT = 'font-family="Inter, system-ui, sans-serif"'
MU = 0.012150584673413888
LP = ad.libration_points(MU).set_index('Point')


def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{body}\n</svg>\n')


def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'


def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def line(p, q, col, w=1, extra=''):
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{extra}/>'


def two_u(x, y):
    r1 = np.sqrt((x + MU)**2 + y**2); r2 = np.sqrt((x - 1 + MU)**2 + y**2)
    return 2*(1 - MU)/r1 + 2*MU/r2 + x**2 + y**2


C_L = {k: float(two_u(LP.loc[k, 'x'], LP.loc[k, 'y'])) for k in ['L1', 'L2', 'L3', 'L4', 'L5']}
print({k: round(v, 4) for k, v in C_L.items()})


def bodies(P, scale_e=9, scale_m=5, labels=True):
    e, m = P(-MU, 0), P(1 - MU, 0)
    s = f'<circle cx="{e[0]:.1f}" cy="{e[1]:.1f}" r="{scale_e}" fill="{S1}"/><circle cx="{m[0]:.1f}" cy="{m[1]:.1f}" r="{scale_m}" fill="{MOON}"/>'
    if labels:
        s += text(e[0], e[1] + scale_e + 15, 'Earth', 11, ACC) + text(m[0], m[1] + scale_m + 15, 'Moon', 11, MOON)
    return s


# ---------- 1. The five Lagrange points of the Earth-Moon system ----------
W, H = 660, 560
cx, cy, K = 300, 290, 205
P = lambda x, y: (cx + K*x, cy - K*y)
b = text(W/2, 28, 'Five places where gravity and the turning frame balance', 14, FG, weight='600')
moon_orbit = [P((1 - MU)*math.cos(t) - MU*0, (1 - MU)*math.sin(t)) for t in np.linspace(0, 2*math.pi, 240)]
b += f'<polygon points="{pts([P(-MU + math.cos(t), math.sin(t)) for t in np.linspace(0, 2*math.pi, 240)])}" fill="none" stroke="{GRID}" stroke-width="1.2" stroke-dasharray="4 4"/>'
b += text(P(-MU + math.cos(math.radians(225)), math.sin(math.radians(225)))[0] - 8, P(0, math.sin(math.radians(225)))[1] + 10, "Moon's orbit", 11, MUTED, 'end')
e, m = P(-MU, 0), P(1 - MU, 0)
l4, l5 = P(LP.loc['L4', 'x'], LP.loc['L4', 'y']), P(LP.loc['L5', 'x'], LP.loc['L5', 'y'])
for q in (l4, l5):
    b += f'<polygon points="{pts([e, m, q])}" fill="none" stroke="{SUN}" stroke-opacity="0.45" stroke-dasharray="3 3"/>'
b += line((P(-1.25, 0)[0], cy), (P(1.3, 0)[0], cy), GRID)
b += bodies(P, 11, 6)
cols = {'L1': S2, 'L2': S2, 'L3': S2, 'L4': SUN, 'L5': SUN}
offs = {'L1': (0, -14), 'L2': (0, -14), 'L3': (0, -14), 'L4': (0, -14), 'L5': (0, 24)}
for k in ['L1', 'L2', 'L3', 'L4', 'L5']:
    q = P(LP.loc[k, 'x'], LP.loc[k, 'y'])
    b += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="6" fill="none" stroke="{cols[k]}" stroke-width="2.4"/>'
    b += text(q[0] + offs[k][0], q[1] + offs[k][1], k, 14, cols[k], 'middle', '700')
b += text(P(LP.loc['L1', 'x'], 0)[0] - 4, cy + 36, f'{LP.loc["L1", "x"]:.3f}', 10, MUTED)
b += text(P(LP.loc['L2', 'x'], 0)[0] + 6, cy + 22, f'{LP.loc["L2", "x"]:.3f}', 10, MUTED, 'start')
b += text(P(LP.loc['L3', 'x'], 0)[0], cy + 22, f'{LP.loc["L3", "x"]:.3f}', 10, MUTED)
b += text(l4[0] - 14, l4[1] + 4, 'equilateral triangle', 10.5, SUN, 'end') + text(l4[0] - 14, l4[1] + 18, 'with Earth and Moon', 10.5, SUN, 'end')
b += text(W - 24, 420, 'Rotating frame: Earth and Moon stand still,', 11, FG, 'end') + text(W - 24, 436, 'the frame turns once per lunar month.', 11, FG, 'end')
b += text(W - 24, 460, 'L1, L2, L3: unstable (saddles)', 11, S2, 'end', '600') + text(W - 24, 476, 'L4, L5: stable for Earth–Moon', 11, SUN, 'end', '600')
b += text(W/2, H - 14, f'Units: Earth–Moon distance = 1, μ = {MU:.5f}. The Moon\'s size is exaggerated; the points are to scale.', 11, MUTED)
svg('lagrange-points.svg', W, H, b, 'The five Lagrange points of the Earth-Moon system in the rotating frame: L1 between Earth and Moon, L2 beyond the Moon, L3 on the far side of the Earth, and L4 and L5 at the corners of equilateral triangles with Earth and Moon')

# ---------- 2. Zero-velocity curves for four values of the Jacobi constant ----------
xs = np.linspace(-1.6, 1.6, 641); ys = np.linspace(-1.35, 1.35, 541)
Xg, Yg = np.meshgrid(xs, ys)
Ug = two_u(Xg, Yg)
gen = contourpy.contour_generator(xs, ys, Ug, fill_type=contourpy.FillType.OuterOffset)
W, H = 700, 680
b = text(W/2, 28, 'The higher the energy, the more of space the spacecraft can reach', 14, FG, weight='600')
panels = [(3.20, f'C = 3.20, above C(L1) = {C_L["L1"]:.3f}', 'Earth and Moon realms are separate'),
          (3.18, f'C = 3.18, between L1 and L2', 'a neck opens at L1'),
          (3.10, f'C = 3.10, between L2 and L3', 'a second neck opens at L2: escape'),
          (3.00, f'C = 3.00, between L3 and L4', 'open at L3 too; only islands near L4, L5 remain')]
pw_, ph_ = 312, 282
orig = [(30, 56), (358, 56), (30, 352), (358, 352)]
for (C, title, note), (ox, oy) in zip(panels, orig):
    kx = 72
    PX = lambda x: ox + pw_/2 + x*kx
    PY = lambda y: oy + 28 + (ph_ - 52)/2 - y*kx
    polys, offs = gen.filled(0.0, C)
    d = ''
    for pp, oo in zip(polys, offs):
        for s0, e0 in zip(oo[:-1], oo[1:]):
            ring = pp[s0:e0]
            d += 'M' + ' L'.join(f'{PX(px):.1f},{PY(py):.1f}' for px, py in ring) + ' Z '
    b += f'<clipPath id="c{int(C*100)}"><rect x="{ox}" y="{oy}" width="{pw_}" height="{ph_}" rx="8"/></clipPath>'
    b += f'<g clip-path="url(#c{int(C*100)})"><path d="{d}" fill="{RED}" fill-opacity="0.22" fill-rule="evenodd" stroke="{RED}" stroke-opacity="0.6" stroke-width="1"/></g>'
    b += f'<rect x="{ox}" y="{oy}" width="{pw_}" height="{ph_}" rx="8" fill="none" stroke="{GRID}"/>'
    b += bodies(lambda x, y: (PX(x), PY(y)), 4.5, 3, False)
    for k in ['L1', 'L2', 'L3', 'L4', 'L5']:
        q = (PX(LP.loc[k, 'x']), PY(LP.loc[k, 'y']))
        b += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="2.2" fill="{FG}"/>'
    b += text(ox + 10, oy + 18, title, 11.5, FG, 'start', '600')
    b += text(ox + 10, oy + ph_ - 10, note, 11, MUTED, 'start')
b += f'<rect x="30" y="{H - 34}" width="14" height="10" fill="{RED}" fill-opacity="0.4"/>' + text(50, H - 25, 'forbidden region: 2U &lt; C, the spacecraft would need negative kinetic energy', 11, FG, 'start')
b += text(W/2, H - 8, 'Earth–Moon system, rotating frame. Dots: the five Lagrange points. Lower C means higher energy.', 10.5, MUTED)
svg('zero-velocity.svg', W, H, b, 'Four maps of the forbidden regions of the Earth-Moon system for Jacobi constants 3.20, 3.18, 3.10 and 3.00: as the constant decreases a neck opens at L1 between Earth and Moon, then at L2 towards the outside, then at L3, until only islands around L4 and L5 remain forbidden')

# ---------- 3. A periodic orbit around Earth and Moon (the notebook's example) ----------
x0 = [-0.7691829735789064, 0, 0, 0, -0.25320891547065794, 0]
tau = 10.242032389423851
X, Y, Z = ad.propagate_cr3bp(x0, tau, 3000, MU)
C0 = float(two_u(x0[0], 0) - x0[4]**2)
W, H = 660, 470
cx, cy, K = 300, 230, 210
P = lambda x, y: (cx + K*x, cy - K*y)
b = text(W/2, 28, 'In the rotating frame, some orbits close on themselves', 14, FG, weight='600')
b += line((P(-1.2, 0)[0], cy), (P(1.3, 0)[0], cy), GRID)
polys, offs = gen.filled(0.0, C0)
d = ''
for pp, oo in zip(polys, offs):
    for s0, e0 in zip(oo[:-1], oo[1:]):
        d += 'M' + ' L'.join(f'{P(px, py)[0]:.1f},{P(px, py)[1]:.1f}' for px, py in pp[s0:e0]) + ' Z '
b += f'<clipPath id="orbclip"><rect x="10" y="44" width="{W - 20}" height="{H - 100}"/></clipPath>'
b += f'<g clip-path="url(#orbclip)"><path d="{d}" fill="{RED}" fill-opacity="0.12" fill-rule="evenodd" stroke="{RED}" stroke-opacity="0.35"/></g>'
b += f'<polyline points="{pts([P(x, y) for x, y in zip(X, Y)])}" fill="none" stroke="{S3}" stroke-width="2.4"/>'
b += bodies(P, 10, 5)
for k in ['L1', 'L2', 'L3']:
    q = P(LP.loc[k, 'x'], 0)
    b += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="3" fill="{FG}"/>' + text(q[0], q[1] - 9, k, 10.5, FG)
s0 = P(X[0], Y[0])
b += f'<circle cx="{s0[0]:.1f}" cy="{s0[1]:.1f}" r="5" fill="{SUN}"/>' + text(s0[0] - 8, s0[1] + 20, 'start', 11, SUN, 'end')
t_star = math.sqrt(390877.4158212686**3/(6.67408e-20*(5.972364886393727e24 + 7.34603167111482e22)))/86400
b += text(W - 24, 70, f'period: {tau:.2f} time units', 11.5, FG, 'end', '600') + text(W - 24, 86, f'≈ {tau*t_star:.0f} days', 11.5, FG, 'end')
b += text(W - 24, 108, f'Jacobi constant C = {C0:.3f}', 11.5, FG, 'end')
b += text(W - 24, 124, 'red: region it can never enter', 11, RED, 'end')
b += text(W/2, H - 32, f'Initial state from the notebook: x₀ = {x0[0]:.4f}, ẏ₀ = {x0[4]:.4f}, everything else zero.', 11, MUTED)
b += text(W/2, H - 14, 'It swings round the Earth, loops around the Moon and returns to its start.', 11, MUTED)
svg('periodic-orbit.svg', W, H, b, f'A periodic orbit of the Earth-Moon circular restricted three-body problem in the rotating frame, from the notebook\'s example: it loops around the Earth and around the far side of the Moon and closes after {tau:.2f} time units, about {tau*t_star:.0f} days')
print('C0', C0, 'days', tau*t_star, 't*', t_star)
