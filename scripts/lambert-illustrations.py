"""Generate the SVG illustrations for the Lambert / porkchop article.
Usage: python3 scripts/lambert-illustrations.py src/assets/lambert /path/to/Rocket-Science-Fundamentals

The orbits and Lambert solutions come from the companion repository (astrodynamics.py, lambert.py,
porkchop.py: JPL mean elements and Gooding's Lambert solver), exactly as in notebook
Astrodynamics/08-Interplanetary_Mission_Design.ipynb.
"""
import math, os, sys
import numpy as np
import contourpy

OUT, REPO = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, REPO)
import astrodynamics as ad   # noqa: E402
import lambert               # noqa: E402
from porkchop import porkchop_data   # noqa: E402

FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
MARS = '#e0795a'
FONT = 'font-family="Inter, system-ui, sans-serif"'
MU_SUN = ad.planet_mu('Sun')
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{defs()}\n{body}\n</svg>\n')


def defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aR', RED), ('aS', SUN), ('a1', S1), ('a2', S2), ('a3', S3), ('aMa', MARS)]:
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
def dot(p, r, col, extra=''):
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{col}"{extra}/>'


def date_label(jd, with_year=True):
    d = ad.datetime_from_jd(jd)
    return f'{d.day} {MONTHS[d.month - 1]}' + (f' {d.year}' if with_year else '')


# ---------- 1. A real Lambert transfer: Earth 11 Nov 2026 to Mars 28 Jun 2027 (the notebook's example) ----------
jd1, jd2 = ad.jd_from_date_string('11-11-2026'), ad.jd_from_date_string('28-06-2027')
tof = (jd2 - jd1)*86400
r1, v1 = ad.planet_state_vector('Earth', jd1)
r2, v2 = ad.planet_state_vector('Mars', jd2)
v1t, v2t = (x[0] for x in lambert.solve(MU_SUN, r1, r2, tof, 'prograde'))
psi = math.degrees(lambert.get_transfer_angle('prograde', r1, r2)[1])
vinf1, vinf2 = np.linalg.norm(v1t - v1), np.linalg.norm(v2t - v2)
Xe, Ye, _ = ad.propagate_two_body(np.concatenate((r1, v1)), ad.orbital_period(ad.planet_orbit_radius('Earth'), MU_SUN), 400, MU_SUN)
rm0, vm0 = ad.planet_state_vector('Mars', jd1)
Xm, Ym, _ = ad.propagate_two_body(np.concatenate((rm0, vm0)), ad.orbital_period(ad.planet_orbit_radius('Mars'), MU_SUN), 600, MU_SUN)
Xt, Yt, _ = ad.propagate_two_body(np.concatenate((r1, v1t)), tof, 300, MU_SUN)

W, H = 660, 560
cx, cy = 300, 292
K = 205/2.5e8                               # px per km
P = lambda x, y: (cx + K*x, cy - K*y)       # ecliptic X right, Y up
b = text(W/2, 28, "Lambert's problem: two positions, one time of flight, one orbit", 14, FG, weight='600')
b += f'<polyline points="{pts([P(x, y) for x, y in zip(Xe, Ye)])}" fill="none" stroke="{S1}" stroke-width="1.6" opacity="0.8"/>'
b += f'<polyline points="{pts([P(x, y) for x, y in zip(Xm, Ym)])}" fill="none" stroke="{MARS}" stroke-width="1.6" opacity="0.8"/>'
b += f'<polyline points="{pts([P(x, y) for x, y in zip(Xt, Yt)])}" fill="none" stroke="{S2}" stroke-width="2.8"/>'
b += dot((cx, cy), 12, SUN) + text(cx, cy + 28, 'Sun', 11, SUN)
p1, p2 = P(r1[0], r1[1]), P(r2[0], r2[1])
b += line((cx, cy), p1, MUTED, 1, ' stroke-dasharray="3 3"') + line((cx, cy), p2, MUTED, 1, ' stroke-dasharray="3 3"')
# transfer angle
a1, a2 = math.atan2(r1[1], r1[0]), math.atan2(r2[1], r2[0])
if a2 < a1: a2 += 2*math.pi
arc = [(cx + 54*math.cos(t), cy - 54*math.sin(t)) for t in np.linspace(a1 + 0.03, a2 - 0.03, 50)]
b += f'<polyline points="{pts(arc)}" fill="none" stroke="{SUN}" stroke-width="2" marker-end="url(#aS)"/>'
am = (a1 + a2)/2
b += text(cx + 74*math.cos(am), cy - 74*math.sin(am) + 5, f'ψ = {psi:.0f}°', 13, SUN, 'middle', '600')
b += text(cx + 0.5*K*r1[0] - 6, cy - 0.5*K*r1[1] + 18, 'r₁', 13, FG, 'middle', '600', True)
b += text(cx + 0.55*K*r2[0] + 12, cy - 0.55*K*r2[1] + 4, 'r₂', 13, FG, 'start', '600', True)
# planets and velocity arrows (directions only)
def vec_arrow(p, v, col, mk, L=46):
    u = v/np.linalg.norm(v)
    return arrow(p, (p[0] + L*u[0], p[1] - L*u[1]), col, mk, 2.4)
b += vec_arrow(p1, v1, S1, 'a1', 40) + vec_arrow(p1, v1t, S2, 'a2', 56) + dot(p1, 7, S1)
b += vec_arrow(p2, v2, MARS, 'aMa', 52) + vec_arrow(p2, v2t, S2, 'a2', 40) + dot(p2, 7, MARS)
b += text(p1[0] + 12, p1[1] + 22, f'P₁  Earth, {date_label(jd1)}', 12, FG, 'start', '600')
b += text(p2[0] + 16, p2[1] + 4, f'P₂  Mars, {date_label(jd2)}', 12, FG, 'start', '600')
b += text(cx - 150, cy - 190, f'transfer arc: {tof/86400:.0f} days', 12, S2, 'middle', '600')
# legend for the arrows
ly = H - 98
for k, (col, lab) in enumerate([(S1, 'Earth\'s velocity at launch'), (S2, 'spacecraft on the transfer arc'), (MARS, 'Mars\' velocity at arrival')]):
    b += line((30, ly + 18*k - 4), (52, ly + 18*k - 4), col, 2.5) + text(60, ly + 18*k, lab, 11, FG, 'start')
b += text(W - 30, ly, f'v∞ at departure: {vinf1:.2f} km/s', 11, FG, 'end') + text(W - 30, ly + 18, f'v∞ at arrival: {vinf2:.2f} km/s', 11, FG, 'end')
b += text(W - 30, ly + 36, 'the difference between the two arrows', 11, MUTED, 'end') + text(W - 30, ly + 51, 'at each end, as vectors', 11, MUTED, 'end')
b += text(W/2, H - 14, 'Real planet positions (JPL mean elements), seen from above the ecliptic. Arrows show directions only.', 11, MUTED)
svg('lambert-transfer.svg', W, H, b, f'Lambert transfer from Earth on 11 November 2026 to Mars on 28 June 2027 seen from above the ecliptic: the transfer arc sweeps {psi:.0f} degrees around the Sun in {tof/86400:.0f} days; arrows show the planets\' velocities and the spacecraft velocity at each end')
print('transfer', round(tof/86400), round(psi, 1), round(vinf1, 3), round(vinf2, 3))

# ---------- 2. Porkchop plot of the 2026 Earth-to-Mars window ----------
jd_dep = np.arange(ad.jd_from_date_string('01-08-2026'), ad.jd_from_date_string('15-01-2027') + 0.1, 1.0)
jd_arr = np.arange(ad.jd_from_date_string('01-03-2027'), ad.jd_from_date_string('01-04-2028') + 0.1, 2.0)
tofd, c3, dv = porkchop_data('Earth', 'Mars', jd_dep, jd_arr)
R1 = [ad.planet_state_vector('Earth', j)[0] for j in jd_dep]
R2 = [ad.planet_state_vector('Mars', j)[0] for j in jd_arr]
psig = np.array([[math.degrees(lambert.get_transfer_angle('prograde', R1[i], R2[k])[1]) for i in range(len(jd_dep))] for k in range(len(jd_arr))])
best = {}
for name, mask in [('I', psig < 180), ('II', psig > 180)]:
    m = np.where(mask, dv, np.inf); k, i = np.unravel_index(np.argmin(m), m.shape)
    best[name] = (jd_dep[i], jd_arr[k], dv[k, i], c3[k, i], tofd[k, i], psig[k, i])
    print(name, date_label(jd_dep[i]), date_label(jd_arr[k]), round(dv[k, i], 2), round(c3[k, i], 2), tofd[k, i], round(psig[k, i], 1))

W, H = 680, 620
L, R_, T, B_ = 92, 28, 104, 74
pw, ph = W - L - R_, H - T - B_
x0, x1 = jd_dep[0], jd_dep[-1]
y0, y1 = jd_arr[0], jd_arr[-1]
X = lambda jd: L + pw*(jd - x0)/(x1 - x0)
Y = lambda jd: T + ph*(1 - (jd - y0)/(y1 - y0))
b = text(W/2, 28, 'Porkchop plot, Earth to Mars 2026: every launch and arrival date at a glance', 14, FG, weight='600')
# colour bands
bands = [5.5, 6, 6.5, 7, 8, 9, 10, 12]
cols = ['#f0f9ff', '#bae6fd', '#7dd3fc', '#38bdf8', '#0ea5e9', '#0369a1', '#1e3a8a']
gen = contourpy.contour_generator(jd_dep, jd_arr, dv, fill_type=contourpy.FillType.OuterOffset, line_type=contourpy.LineType.Separate)
b += f'<clipPath id="plot"><rect x="{L}" y="{T}" width="{pw}" height="{ph}"/></clipPath><g clip-path="url(#plot)">'
for lo, hi, col in zip(bands[:-1], bands[1:], cols):
    polys, offs = gen.filled(lo, hi)
    d = ''
    for pp, oo in zip(polys, offs):
        for s, e in zip(oo[:-1], oo[1:]):
            ring = pp[s:e]
            d += 'M' + ' L'.join(f'{X(px):.1f},{Y(py):.1f}' for px, py in ring) + ' Z '
    if d:
        b += f'<path d="{d}" fill="{col}" fill-rule="evenodd" stroke="none"/>'
# time-of-flight lines
for tf in [150, 200, 250, 300, 350, 400]:
    pa = (max(x0, y0 - tf), max(x0, y0 - tf) + tf); pb = (min(x1, y1 - tf), min(x1, y1 - tf) + tf)
    if pb[0] <= pa[0]: continue
    b += line((X(pa[0]), Y(pa[1])), (X(pb[0]), Y(pb[1])), '#121a33', 1.2, ' stroke-dasharray="5 4" opacity="0.75"')
b += '</g>'
for tf in [150, 200, 250, 300, 350, 400]:
    xe = min(x1, y1 - tf)
    if xe <= max(x0, y0 - tf): continue
    ye = xe + tf
    if ye > y1 - 3: xe, ye = y1 - tf, y1
    b += text(X(xe) - 4, Y(ye) - 5, f'{tf} d', 10, MUTED, 'end')
b += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="{GRID}"/>'
# axes: first of each month
import datetime as _dt
def month_starts(a, b_, step):
    d = ad.datetime_from_jd(a); y, m = d.year, d.month
    out = []
    while True:
        jd = ad.jd_from_gregorian(y, m, 1)
        if jd > b_: break
        if jd >= a: out.append((jd, y, m))
        m += step
        while m > 12: m -= 12; y += 1
    return out
for jd, y, m in month_starts(x0, x1, 1):
    b += line((X(jd), T + ph), (X(jd), T + ph + 5), MUTED) + text(X(jd), T + ph + 18, MONTHS[m - 1] + (f' {y}' if m in (1, 8) else ''), 10.5, MUTED)
for jd, y, m in month_starts(y0, y1, 2):
    b += line((L - 5, Y(jd)), (L, Y(jd)), MUTED) + text(L - 8, Y(jd) + 4, f'{MONTHS[m - 1]} {y}', 10.5, MUTED, 'end')
b += text(L + pw/2, H - 30, 'launch date (departure from Earth)', 12, FG)
b += f'<text x="20" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 20 {T + ph/2})">arrival date at Mars</text>'
# colour key
kx, ky = L, 50
b += text(kx, ky, 'v∞ at departure + v∞ at arrival (km/s):', 11, FG, 'start')
for k, (lo, hi, col) in enumerate(zip(bands[:-1], bands[1:], cols)):
    bx = kx + 236 + 40*k
    b += f'<rect x="{bx}" y="{ky - 11}" width="38" height="14" fill="{col}"/>' + text(bx, ky + 16, f'{lo:g}', 10, MUTED)
b += text(kx + 236 + 40*7, ky + 16, '12', 10, MUTED)
# markers
def marker(jdx, jdy, col, lab1, lab2, dx, dy, anchor):
    p = (X(jdx), Y(jdy))
    s = dot(p, 5, col, f' stroke="#121a33" stroke-width="1.5"')
    s += line(p, (p[0] + dx*0.7, p[1] + dy*0.7), col, 1)
    s += text(p[0] + dx, p[1] + dy, lab1, 11.5, FG, anchor, '600') + text(p[0] + dx, p[1] + dy + 14, lab2, 10.5, FG, anchor)
    return s
dI, aI, vI, cI, tI, _ = best['I']
dII, aII, vII, cII, tII, _ = best['II']
b += marker(dII, aII, SUN, f'Type II best: {vII:.2f} km/s', f'{date_label(dII, False)} → {date_label(aII, False)}, {tII:.0f} d', -60, -40, 'end')
b += marker(dI, aI, SUN, f'Type I best: {vI:.2f} km/s', f'{date_label(dI, False)} → {date_label(aI, False)}, {tI:.0f} d', 44, 46, 'start')
vex = vinf1 + vinf2
b += marker(jd1, jd2, RED, f'faster: {vex:.2f} km/s', f'{date_label(jd1, False)} → {date_label(jd2, False)}, {tof/86400:.0f} d', -64, 50, 'end')
b += text(L + 10, T + 20, 'Type II: ψ &gt; 180°, longer', 12, FG, 'start', '600')
rx, ry = X(ad.jd_from_date_string('08-12-2026')), Y(ad.jd_from_date_string('20-09-2027'))
b += text(rx, ry, 'ridge: ψ ≈ 180°', 11, MUTED, 'start', '600', True)
b += text(L + 10, T + ph - 14, 'Type I: ψ &lt; 180°, shorter', 12, FG, 'start', '600')
svg('porkchop.svg', W, H, b, f'Porkchop plot of Earth to Mars transfers for launches from August 2026 to January 2027: two low-cost islands, Type I below and Type II above, separated by a costly diagonal ridge where the transfer angle is 180 degrees; the cheapest is Type II, {vII:.2f} km/s, launching {date_label(dII)}')
