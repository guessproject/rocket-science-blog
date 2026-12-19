"""Generate the SVG illustrations for the vis-viva / Hohmann transfer article.
Usage: python3 scripts/hohmann-illustrations.py src/assets/hohmann"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'   # validated categorical slots (dark surface)
FONT = 'font-family="Inter, system-ui, sans-serif"'
MU = 398600.4418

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
def arrow(x1, y1, x2, y2, col, mk, w=2):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" marker-end="url(#{mk})"/>'
def earth(cx, cy, r=14, lab=True):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1e3a5f" stroke="{ACC}"/>' + (text(cx, cy + r + 15, 'Earth', 11, ACC) if lab else '')

# ---------- 1. Vis-viva: speed along an ellipse ----------
W, H = 640, 450
b = text(W/2, 28, 'Fast when close, slow when far', 14, FG, weight='600')
e, A = 0.6, 200                      # eccentricity, semi-major axis in px
fx, fy = 250, 222                    # focus (Earth)
cx = fx + A*e                        # ellipse centre: periapsis on the left
Bm = A*math.sqrt(1-e*e)
ell = [(cx + A*math.cos(t), fy + Bm*math.sin(t)) for t in np.linspace(0, 2*math.pi, 240)]
b += f'<polygon points="{pts(ell)}" fill="none" stroke="{FG}" stroke-width="2"/>'
b += earth(fx, fy, 12, False) + text(fx, fy + 28, 'Earth', 11, ACC)
# velocity vectors: v^2 = 2/r - 1/a (units: a=1, mu=1)
for nu_deg in [180, 120, 60, 0, -60, -120]:
    nu = math.radians(nu_deg)
    r = A*(1-e*e)/(1+e*math.cos(nu))
    # periapsis at the left: angle measured from the -x axis
    px, py = fx - r*math.cos(nu), fy - r*math.sin(nu)
    v = math.sqrt(2/(r/A) - 1)
    # tangent direction (counter-clockwise motion on screen = decreasing nu in this mapping)
    dx = -(-r*math.sin(nu)) ; dy = -(r*math.cos(nu))
    drdnu = A*(1-e*e)*e*math.sin(nu)/(1+e*math.cos(nu))**2
    tx = -(drdnu*math.cos(nu) - r*math.sin(nu)); ty = -(drdnu*math.sin(nu) + r*math.cos(nu))
    n = math.hypot(tx, ty); tx, ty = -tx/n, -ty/n
    L = 30*v
    b += arrow(px, py, px + L*tx, py + L*ty, S2, 'a2', 2.5) + f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{FG}"/>'
pp = (fx - A*(1-e), fy); ap = (fx + A*(1+e), fy)
b += text(pp[0] - 10, pp[1] + 4, 'periapsis', 12, FG, 'end') + text(pp[0] - 10, pp[1] + 19, 'fastest', 11, S2, 'end')
b += text(ap[0] + 10, ap[1] + 4, 'apoapsis', 12, FG, 'start') + text(ap[0] + 10, ap[1] + 19, 'slowest', 11, S2, 'start')
b += text(W/2 - 20, H - 22, 'v² = μ (2/r − 1/a)', 14, FG, 'end', '600') + text(W/2 + 20, H - 22, 'arrow length ∝ speed', 12, MUTED, 'start')
svg('vis-viva.svg', W, H, b, 'An elliptical orbit with velocity arrows: the arrow is longest at periapsis, close to the Earth, and shortest at apoapsis, far from it, as the vis-viva equation predicts')

# ---------- 2. Hohmann transfer geometry ----------
W, H = 640, 460
b = text(W/2, 28, 'The Hohmann transfer: two burns, half an ellipse', 14, FG, weight='600')
ox, oy = 360, 250
R1, R2 = 70, 190
b += f'<circle cx="{ox}" cy="{oy}" r="{R1}" fill="none" stroke="{S1}" stroke-width="2"/>'
b += f'<circle cx="{ox}" cy="{oy}" r="{R2}" fill="none" stroke="{S3}" stroke-width="2"/>'
a = (R1 + R2)/2; c = a - R1; bm = math.sqrt(R1*R2)
# periapsis on the right (x = ox + R1), apoapsis on the left (x = ox - R2); centre at ox - c
half = [(ox - c + a*math.cos(t), oy - bm*math.sin(t)) for t in np.linspace(0, math.pi, 120)]
other = [(ox - c + a*math.cos(t), oy - bm*math.sin(t)) for t in np.linspace(math.pi, 2*math.pi, 120)]
b += f'<polyline points="{pts(other)}" fill="none" stroke="{S2}" stroke-width="1.5" stroke-dasharray="5 5" opacity="0.5"/>'
b += f'<polyline points="{pts(half)}" fill="none" stroke="{S2}" stroke-width="2.5"/>'
b += earth(ox, oy, 14, False)
# burn 1 at periapsis (right), motion counter-clockwise => upward
px, py = ox + R1, oy
b += arrow(px, py, px, py - 50, RED, 'aR', 3) + f'<circle cx="{px}" cy="{py}" r="5" fill="{FG}"/>'
b += text(px + 10, py - 30, 'Δv₁', 15, RED, 'start', '600') + text(px + 10, py - 14, 'prograde burn', 11, MUTED, 'start')
qx, qy = ox - R2, oy
b += arrow(qx, qy, qx, qy + 42, RED, 'aR', 3) + f'<circle cx="{qx}" cy="{qy}" r="5" fill="{FG}"/>'
b += text(qx - 10, qy + 30, 'Δv₂', 15, RED, 'end', '600') + text(qx - 10, qy + 46, 'circularise', 11, MUTED, 'end')
# labels
b += f'<line x1="{ox}" y1="{oy}" x2="{ox - R1*0.766:.1f}" y2="{oy + R1*0.643:.1f}" stroke="{MUTED}" stroke-dasharray="3 3"/>' + text(ox - 0.5*R1*0.766 - 12, oy + 0.5*R1*0.643 + 12, 'r₁', 13, S1, weight='600')
b += f'<line x1="{ox}" y1="{oy}" x2="{ox + R2*math.cos(-0.9):.1f}" y2="{oy - R2*math.sin(-0.9):.1f}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
b += text(ox + 0.55*R2*math.cos(-0.9) + 12, oy - 0.55*R2*math.sin(-0.9), 'r₂', 13, S3, 'start', '600')
b += text(ox - c, oy - bm - 12, 'transfer ellipse, a = (r₁ + r₂)/2', 12, S2)
# legend
lx, ly = 28, 70
for i, (col, lab) in enumerate([(S1, 'initial orbit'), (S2, 'transfer orbit'), (S3, 'final orbit')]):
    b += f'<line x1="{lx}" y1="{ly + 20*i}" x2="{lx + 22}" y2="{ly + 20*i}" stroke="{col}" stroke-width="2.5"/>' + text(lx + 30, ly + 20*i + 4, lab, 12, FG, 'start')
b += text(W/2, H - 18, 'Coast time = half the period of the transfer ellipse', 12, MUTED)
svg('hohmann.svg', W, H, b, 'Hohmann transfer: an inner circular orbit, an outer circular orbit and half an ellipse tangent to both; the first burn is at the periapsis on the inner orbit, the second at the apoapsis on the outer orbit')

# ---------- 2b. Bi-elliptic transfer geometry ----------
W, H = 640, 512
RBL = 'r<tspan font-size="9" dy="3">b</tspan><tspan dy="-3"></tspan>'  # r_b with a subscript
b = text(W/2, 28, 'The bi-elliptic transfer: overshoot, then fall back', 14, FG, weight='600')
ox, oy = 340, 232
R1, R2, RB = 42, 120, 262
b += f'<circle cx="{ox}" cy="{oy}" r="{R1}" fill="none" stroke="{S1}" stroke-width="2"/>'
b += f'<circle cx="{ox}" cy="{oy}" r="{R2}" fill="none" stroke="{S3}" stroke-width="2"/>'
def half_ellipse(rp, ra, upper):
    a = (rp + ra)/2; c = a - rp; bm = math.sqrt(rp*ra)
    ts = np.linspace(0, math.pi, 140) if upper else np.linspace(math.pi, 2*math.pi, 140)
    return [(ox - c + a*math.cos(t), oy - bm*math.sin(t)) for t in ts]
# Hohmann, for comparison (faint)
b += f'<polyline points="{pts(half_ellipse(R1, R2, True))}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 5" opacity="0.7"/>'
hx, hy = half_ellipse(R1, R2, True)[70]
b += text(hx, hy + 16, 'Hohmann', 11, MUTED)
# first transfer ellipse: r1 -> rb (upper half), second: rb -> r2 (lower half)
b += f'<polyline points="{pts(half_ellipse(R1, RB, True))}" fill="none" stroke="{S2}" stroke-width="2.5"/>'
b += f'<polyline points="{pts(half_ellipse(R2, RB, False))}" fill="none" stroke="{SUN}" stroke-width="2.5"/>'
b += earth(ox, oy, 12, False)
# radius r_b along the apse line
b += f'<line x1="{ox}" y1="{oy}" x2="{ox - RB}" y2="{oy}" stroke="{MUTED}" stroke-dasharray="3 3" opacity="0.7"/>'
b += text(ox - (RB + R2)/2 - 4, oy - 7, RBL, 13, FG, 'middle', '600', True)
b += text(ox + R1*0.15, oy + R1 + 15, 'r₁', 13, S1, 'middle', '600')
b += text(ox + R2*0.62 - 8, oy - R2*0.62 + 4, 'r₂', 13, S3, 'middle', '600')
# burns (motion is counter-clockwise on screen)
for (x, y, dy, lab, dx, anc) in [(ox + R1, oy, -40, 'Δv₁', 8, 'start'), (ox - RB, oy, 32, 'Δv₂', 10, 'start'), (ox + R2, oy, 36, 'Δv₃', 10, 'start')]:
    b += arrow(x, y, x, y + dy, RED, 'aR', 3) + f'<circle cx="{x}" cy="{y}" r="5" fill="{FG}"/>'
    b += text(x + dx, y + (dy*0.7 if dy < 0 else dy - 4), lab, 15, RED, anc, '600')
# legend: orbits on one row, burns on the next
x0 = 34
for col, lab, w in [(S1, 'initial orbit', 118), (S2, '1st ellipse', 112), (SUN, '2nd ellipse', 112), (S3, 'final orbit', 112)]:
    b += f'<line x1="{x0}" y1="56" x2="{x0 + 20}" y2="56" stroke="{col}" stroke-width="2.5"/>' + text(x0 + 27, 60, lab, 12, FG, 'start'); x0 += w
b += f'<line x1="{x0}" y1="56" x2="{x0 + 20}" y2="56" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 5"/>' + text(x0 + 27, 60, 'Hohmann', 12, FG, 'start')
yb = H - 74
for k, (lab, d) in enumerate([('Δv₁', 'prograde at r₁: climb beyond the target, out to ' + RBL), ('Δv₂', 'prograde at ' + RBL + ': where the spacecraft is slow, a small push raises the periapsis to r₂'), ('Δv₃', 'retrograde at r₂: brake to circularise')]):
    b += text(34, yb + 18*k, lab, 12, RED, 'start', '600') + text(70, yb + 18*k, d, 11.5, FG, 'start')
b += text(W/2, H - 14, 'Drawn with r₂/r₁ ≈ 2.9, below the ratio where bi-elliptic pays off; the trip also lasts much longer than Hohmann.', 11, MUTED)
svg('bielliptic.svg', W, H, b, 'Bi-elliptic transfer: from the inner circular orbit a first half-ellipse climbs beyond the target to an intermediate radius r_b, a small burn there raises the periapsis, and a second half-ellipse falls back to the target orbit, where a braking burn circularises; a dashed Hohmann ellipse is shown for comparison')

# ---------- 3. Hohmann vs bi-elliptic: total delta-v vs radius ratio ----------
def hoh(R):
    return math.sqrt(2*R/(1+R)) - 1 + math.sqrt(1/R) * (1 - math.sqrt(2/(1+R)))
def bie(R, Rb):
    d1 = math.sqrt(2*Rb/(1+Rb)) - 1
    d2 = math.sqrt(2/Rb) * (math.sqrt(R/(R+Rb)) - math.sqrt(1/(1+Rb)))
    d3 = math.sqrt(2*Rb/(R*(R+Rb))) - math.sqrt(1/R)
    return d1 + d2 + d3
def bie_inf(R): return (math.sqrt(2) - 1) * (1 + 1/math.sqrt(R))
W, H = 640, 400
L, R_, T, B_ = 70, 40, 50, 56
pw, ph = W - L - R_, H - T - B_
xmax, ylo, yhi = 40, 0.30, 0.60
X = lambda r: L + pw * (r - 1) / (xmax - 1)
Y = lambda v: T + ph * (1 - (v - ylo) / (yhi - ylo))
b = text(W/2, 26, 'Total Δv to go from radius r₁ to r₂ (in units of the initial speed)', 14, FG, weight='600')
for v in [0.3, 0.4, 0.5, 0.6]:
    b += f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="{GRID}"/>' + text(L - 8, Y(v) + 4, f'{v:.1f}', 11, MUTED, 'end')
for r in [1, 5, 10, 15, 20, 25, 30, 35, 40]: b += text(X(r), T + ph + 18, f'{r}', 11, MUTED)
b += text(L + pw/2, H - 14, 'radius ratio r₂ / r₁', 12, FG)
b += f'<text x="20" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 20 {T + ph/2})">Δv / v₁</text>'
for rr in [11.94, 15.58]:
    b += f'<line x1="{X(rr):.1f}" y1="{T}" x2="{X(rr):.1f}" y2="{T+ph}" stroke="{SUN}" stroke-dasharray="4 4" opacity="0.8"/>'
b += text(X(11.94) - 4, T + 12, '11.94', 11, SUN, 'end') + text(X(15.58) + 4, T + 12, '15.58', 11, SUN, 'start')
rs = np.linspace(1.0001, xmax, 400)
curves = [(S1, 'Hohmann', [hoh(r) for r in rs]),
          (S2, 'bi-elliptic, r_b = 60 r₁', [bie(r, 60) if r < 60 else np.nan for r in rs]),
          (S3, 'bi-elliptic, r_b → ∞', [bie_inf(r) for r in rs])]
for col, lab, ys in curves:
    p = [(X(r), Y(v)) for r, v in zip(rs, ys) if ylo <= v <= yhi]
    b += f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="2"/>'
# direct labels at the right end
b += text(X(40) - 4, Y(hoh(40)) - 8, 'Hohmann', 12, FG, 'end')
b += text(X(40) - 4, Y(bie(40, 60)) + 16, 'bi-elliptic, r_b = 60 r₁', 12, FG, 'end')
b += text(X(40) - 4, Y(bie_inf(40)) + 16, 'bi-elliptic, r_b → ∞ (limit)', 12, FG, 'end')
for col, x, y in [(S1, 40, hoh(40)), (S2, 40, bie(40, 60)), (S3, 40, bie_inf(40))]:
    b += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{col}"/>'
b += text(X(6.3), Y(0.33), 'Hohmann always wins below 11.94', 11, MUTED) + text(X(28), Y(0.33), 'bi-elliptic can win above 15.58', 11, MUTED)
svg('hohmann-vs-bielliptic.svg', W, H, b, 'Line chart of total delta-v divided by initial circular speed versus radius ratio from 1 to 40: Hohmann peaks near ratio 15.6 and then decreases; bi-elliptic transfers become cheaper than Hohmann above a ratio of 11.94 in the limit of an infinitely far intermediate point')

# ---------- 4. LEO to GEO with a split plane change ----------
r1, r2, di = 7000.0, 42164.17, math.radians(28.5)
a = (r1 + r2) / 2
vc1, vp = math.sqrt(MU/r1), math.sqrt(MU*(2/r1 - 1/a))
va, vc2 = math.sqrt(MU*(2/r2 - 1/a)), math.sqrt(MU/r2)
def tot(d1):
    return math.sqrt(vc1**2 + vp**2 - 2*vc1*vp*math.cos(d1)) + math.sqrt(va**2 + vc2**2 - 2*va*vc2*math.cos(di - d1))
W, H = 640, 380
L, R_, T, B_ = 70, 40, 50, 56
pw, ph = W - L - R_, H - T - B_
xmax, ylo, yhi = 8, 4.10, 4.40
X = lambda d: L + pw * d / xmax
Y = lambda v: T + ph * (1 - (v - ylo) / (yhi - ylo))
b = text(W/2, 26, 'LEO → GEO, 28.5° plane change: how much to tilt at the first burn?', 14, FG, weight='600')
for v in [4.10, 4.20, 4.30, 4.40]:
    b += f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="{GRID}"/>' + text(L - 8, Y(v) + 4, f'{v:.2f}', 11, MUTED, 'end')
for d in range(0, 9): b += text(X(d), T + ph + 18, f'{d}°', 11, MUTED)
b += text(L + pw/2, H - 14, 'plane change done at the first burn, Δi₁', 12, FG)
b += f'<text x="20" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 20 {T + ph/2})">total Δv (km/s)</text>'
ds = np.linspace(0, xmax, 300)
p = [(X(d), Y(tot(math.radians(d)))) for d in ds]
b += f'<polyline points="{pts(p)}" fill="none" stroke="{S1}" stroke-width="2"/>'
dd = np.linspace(0, 28.5, 28501); vv = [tot(math.radians(d)) for d in dd]; k = int(np.argmin(vv))
b += f'<circle cx="{X(dd[k]):.1f}" cy="{Y(vv[k]):.1f}" r="5" fill="{S1}" stroke="#121a33" stroke-width="2"/>'
b += text(X(dd[k]), Y(vv[k]) - 14, f'optimum: {dd[k]:.1f}° first, {vv[k]:.2f} km/s', 12, FG)
b += f'<circle cx="{X(0):.1f}" cy="{Y(tot(0)):.1f}" r="5" fill="{S1}" stroke="#121a33" stroke-width="2"/>'
b += text(X(0) + 10, Y(tot(0)) - 10, f'all at apogee: {tot(0):.2f} km/s', 12, FG, 'start')
svg('plane-change-split.svg', W, H, b, f'Line chart of total delta-v for a LEO to GEO transfer with a 28.5 degree plane change, versus the part of the plane change done at the first burn; the minimum, {vv[k]:.2f} km/s, is at about {dd[k]:.1f} degrees, against {tot(0):.2f} km/s doing it all at apogee')
print('ok', dd[k], vv[k], tot(0))
