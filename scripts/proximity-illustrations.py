"""Generate the SVG illustrations for the proximity operations (HCW) article.
Usage: python3 scripts/proximity-illustrations.py src/assets/proximity

Relative motion from the closed-form solution of the Hill-Clohessy-Wiltshire equations
(x radial, y in-track, z cross-track), for a target on a circular orbit 306 km up, as in
the companion notebook Astrodynamics/10-Proximity_Operations.ipynb.
"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
FONT = 'font-family="Inter, system-ui, sans-serif"'
MU, RE, ALT = 398600.4418, 6378.137, 306.0
N = math.sqrt(MU/(RE + ALT)**3)                 # rad/s
T_ORB = 2*math.pi/N


def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{defs()}\n{body}\n</svg>\n')


def defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aR', RED), ('aS', SUN), ('a1', S1), ('a2', S2), ('a3', S3)]:
        out += f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
    return out + '</defs>'


def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'


def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def line(p, q, col, w=1, extra=''):
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{extra}/>'
def arrow(p, q, col, mk, w=2):
    return line(p, q, col, w, f' marker-end="url(#{mk})"')


def hcw(state, t):
    """Closed-form HCW solution; state = [x, y, z, vx, vy, vz] in m and m/s."""
    x0, y0, z0, vx, vy, vz = state
    c, s, nt = np.cos(N*t), np.sin(N*t), N*t
    x = (4 - 3*c)*x0 + s/N*vx + 2*(1 - c)/N*vy
    y = 6*(s - nt)*x0 + y0 - 2*(1 - c)/N*vx + (4*s - 3*nt)/N*vy
    z = c*z0 + s/N*vz
    return x, y, z


# ---------- 1. The RIC (Hill) frame ----------
W, H = 640, 420
b = text(W/2, 28, 'The Hill frame rides along with the target', 14, FG, weight='600')
ex, ey, R = 160, 330, 58
b += f'<circle cx="{ex}" cy="{ey}" r="{R}" fill="#1e3a5f" stroke="{ACC}"/>' + text(ex, ey + 4, 'Earth', 12, ACC)
orb = 232
arc = [(ex + orb*math.cos(t), ey - orb*math.sin(t)) for t in np.linspace(math.radians(-6), math.radians(80), 160)]
b += f'<polyline points="{pts(arc)}" fill="none" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="5 4"/>'
b += text(ex + orb*math.cos(math.radians(-4)) + 10, ey - orb*math.sin(math.radians(-4)) + 4, 'target orbit', 11, MUTED, 'start')
th = math.radians(42)
tx, ty = ex + orb*math.cos(th), ey - orb*math.sin(th)
ur = (math.cos(th), -math.sin(th)); ut = (-math.sin(th), -math.cos(th))
L1 = 80
b += line((ex, ey), (tx, ty), MUTED, 1, ' stroke-dasharray="3 3"')
b += arrow((tx, ty), (tx + L1*ur[0], ty + L1*ur[1]), RED, 'aR', 2.6) + text(tx + (L1 + 16)*ur[0], ty + (L1 + 16)*ur[1] + 4, 'x  radial', 12, RED, 'start', '600')
b += arrow((tx, ty), (tx + L1*ut[0], ty + L1*ut[1]), S3, 'a3', 2.6) + text(tx + L1*ut[0], ty + L1*ut[1] - 14, 'y  in-track (velocity)', 12, S3, 'middle', '600')
b += f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="13" fill="none" stroke="{S1}" stroke-width="2.4"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="3" fill="{S1}"/>'
b += text(tx + 20, ty + 8, 'z  cross-track (out of the page)', 12, S1, 'start', '600')
b += f'<rect x="{tx - 6:.1f}" y="{ty - 6:.1f}" width="12" height="12" fill="{FG}" transform="rotate({-math.degrees(th):.1f} {tx:.1f} {ty:.1f})" opacity="0.9"/>'
b += text(tx - 20, ty + 24, 'target', 11, FG, 'end')
cx_, cy_ = tx - 26*ur[0] - 62*ut[0], ty - 26*ur[1] - 62*ut[1]
b += f'<circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="5" fill="{SUN}"/>' + text(cx_ + 10, cy_ + 4, 'chaser at (x, y, z)', 11, SUN, 'start')
b += text(W - 28, 300, 'The frame turns once per orbit,', 11.5, FG, 'end') + text(W - 28, 316, 'so x always points up', 11.5, FG, 'end') + text(W - 28, 332, 'and y always points forward.', 11.5, FG, 'end')
b += text(W/2, H - 14, 'Also called RIC or LVLH. Valid for a circular target orbit and separations much smaller than the orbit radius.', 11, MUTED)
svg('ric-frame.svg', W, H, b, 'The Hill frame centred on the target: x points radially away from the Earth, y along the target velocity and z out of the orbital plane; the frame turns with the target once per orbit')

# ---------- 2. Four in-plane cases ----------
W, H = 700, 700
b = text(W/2, 28, 'Where the chaser goes: four starting conditions, two orbits each', 14, FG, weight='600')
cases = [
    ('a', 'Start 50 m below, same speed', [-50, 0, 0, 0, 0, 0], 2, 'drifts ahead in half-loops', S2),
    ('b', 'Push forward by 0.1 m/s', [0, 0, 0, 0, 0.1, 0], 2, 'climbs, then falls behind', RED),
    ('c', 'Push upward by 0.02 m/s', [0, 0, 0, 0.02, 0, 0], 2, 'closed 2:1 ellipse, behind the target', S3),
    ('d', f'50 m above, ẏ₀ = −2n x₀ = −{2*N*50:.3f} m/s', [50, 0, 0, 0, -2*N*50, 0], 2, 'closed 2:1 ellipse around the target', S1),
]
pw_, ph_ = 300, 250
orig = [(46, 78), (370, 78), (46, 400), (370, 400)]
for (tag, title, st, revs, note, col), (ox, oy) in zip(cases, orig):
    t = np.linspace(0, revs*T_ORB, 600)
    x, y, _ = hcw(st, t)
    ymin, ymax = min(y.min(), 0), max(y.max(), 0); xmin, xmax = min(x.min(), 0), max(x.max(), 0)
    if tag in 'cd':                                   # equal scales, so the 2:1 shape shows
        span = max((ymax - ymin)/pw_, (xmax - xmin)/(ph_ - 60))*1.15
        sy = sx = 1/span
    else:
        sy = pw_*0.86/(ymax - ymin); sx = (ph_ - 70)/(xmax - xmin)
    cy0 = (ymin + ymax)/2; cx0 = (xmin + xmax)/2
    PX = lambda yy: ox + pw_/2 + (yy - cy0)*sy
    PY = lambda xx: oy + 34 + (ph_ - 60)/2 - (xx - cx0)*sx
    b += f'<rect x="{ox}" y="{oy}" width="{pw_}" height="{ph_}" rx="8" fill="none" stroke="{GRID}"/>'
    b += text(ox + 12, oy + 20, f'({tag}) {title}', 12, FG, 'start', '600')
    b += line((ox + 10, PY(0)), (ox + pw_ - 10, PY(0)), GRID, 1) + line((PX(0), oy + 30), (PX(0), oy + ph_ - 28), GRID, 1)
    path = [(PX(yy), PY(xx)) for xx, yy in zip(x, y)]
    b += f'<polyline points="{pts(path)}" fill="none" stroke="{col}" stroke-width="2.2"/>'
    k = len(path)//6
    b += arrow(path[k - 4], path[k], col, {S1: 'a1', S2: 'a2', S3: 'a3', RED: 'aR'}[col], 2.2)
    b += f'<rect x="{PX(0) - 5:.1f}" y="{PY(0) - 5:.1f}" width="10" height="10" fill="{FG}"/>'
    b += f'<circle cx="{path[0][0]:.1f}" cy="{path[0][1]:.1f}" r="4" fill="{SUN}"/>'
    b += text(ox + 12, oy + ph_ - 12, note, 11, MUTED, 'start')
    # scale hints
    b += text(ox + pw_ - 10, oy + ph_ - 12, f'y: {ymax - ymin:,.0f} m wide'.replace(',', ' '), 10, MUTED, 'end')
    if tag == 'd':
        b += text(PX(0) + 8, PY(50) - 8, 'radial amplitude 50 m', 10.5, FG, 'start') + text(PX(100) - 6, PY(0) - 8, 'in-track 100 m', 10.5, FG, 'end')
b += f'<rect x="{46}" y="{H - 44}" width="10" height="10" fill="{FG}"/>' + text(62, H - 35, 'target', 11, FG, 'start')
b += f'<circle cx="{126}" cy="{H - 39}" r="4" fill="{SUN}"/>' + text(136, H - 35, 'chaser at start', 11, FG, 'start')
b += text(250, H - 35, 'in-track y to the right (target\'s direction of motion), radial x up', 11, MUTED, 'start')
b += text(W/2, H - 14, 'Target 306 km up, one orbit = 90.6 min. Panels (a) and (b) are stretched vertically; (c) and (d) are to scale.', 11, MUTED)
svg('hcw-cases.svg', W, H, b, 'Four relative paths from the HCW equations, two orbits each: starting 50 m below drifts ahead in half loops; a forward push of 0.1 m/s climbs and falls behind in loops; an upward push of 0.02 m/s gives a closed ellipse behind the target; starting 50 m above with the critical in-track rate gives a closed 2 to 1 ellipse centred on the target')
print('n', N, 'T min', T_ORB/60, 'crit', -2*N*50, 'straight', -1.5*N*50)
x, y, _ = hcw([-50, 0, 0, 0, 0, 0], T_ORB); print('case a drift per orbit', y)
x, y, _ = hcw([0, 0, 0, 0, 0.1, 0], T_ORB); print('case b after one orbit', y)
x, y, _ = hcw([50, 0, 0, 0, -0.118, 0], T_ORB); print('2% off critical, drift per orbit', y)
