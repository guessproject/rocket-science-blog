"""Generate the SVG illustrations for the interplanetary transfers article.
Usage: python3 scripts/interplanetary-illustrations.py src/assets/interplanetary

Numbers follow the companion notebook (Astrodynamics/07-Interplanetary_Transfers.ipynb):
mean circular orbits, mu_Sun = 132 712 440 018 km^3/s^2, Earth at 149.6e6 km, Mars at 227.9e6 km.
"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'   # validated categorical slots (dark surface), as in the Hohmann figures
MARS = '#e0795a'
FONT = 'font-family="Inter, system-ui, sans-serif"'

MU_SUN, MU_EARTH, MU_MARS = 132712440018.0, 398600.4418, 42828.4
R_EARTH, R_MARS = 6378.137, 3397.0
R1, R2 = 149.6e6, 227.9e6


def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{defs()}\n{body}\n</svg>\n')


def defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aR', RED), ('aS', SUN), ('aA', ACC), ('a1', S1), ('a2', S2), ('a3', S3)]:
        out += f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
    return out + '</defs>'


def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'


def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def arrow(x1, y1, x2, y2, col, mk, w=2, extra=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" marker-end="url(#{mk})"{extra}/>'
def line(p, q, col, w=1, extra=''):
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{extra}/>'
def dot(p, r, col, stroke=''):
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{col}"{stroke}/>'
def sub(main, s, size=9):  # text with a subscript, as tspans
    return f'{main}<tspan font-size="{size}" dy="3">{s}</tspan><tspan dy="-3"></tspan>'


# ---- shared numbers ---------------------------------------------------------------------
V1, V2 = math.sqrt(MU_SUN/R1), math.sqrt(MU_SUN/R2)
A_T = (R1 + R2)/2
VD, VA = V1*math.sqrt(2*R2/(R1 + R2)), V2*math.sqrt(2*R1/(R1 + R2))
DV1, DV2 = VD - V1, V2 - VA
T_TR = math.pi*math.sqrt(A_T**3/MU_SUN)
N1, N2 = math.sqrt(MU_SUN/R1**3), math.sqrt(MU_SUN/R2**3)
PHI0 = math.pi - N2*T_TR
T_SYN = 2*math.pi/abs(N2 - N1)

# ---------- 1. Earth to Mars on a Hohmann transfer, with the phase angle ----------
W, H = 640, 520
b = text(W/2, 28, 'Earth to Mars: half an ellipse, and Mars must be 44° ahead at launch', 14, FG, weight='600')
ox, oy, K = 300, 290, 200/R2          # Sun position, px per km
r1, r2 = R1*K, R2*K
P = lambda r, ang: (ox + r*math.cos(ang), oy - r*math.sin(ang))
b += f'<circle cx="{ox}" cy="{oy}" r="{r1:.1f}" fill="none" stroke="{S1}" stroke-width="1.8"/>'
b += f'<circle cx="{ox}" cy="{oy}" r="{r2:.1f}" fill="none" stroke="{MARS}" stroke-width="1.8"/>'
# transfer: departure at angle 0 (right), arrival at 180 deg (left), counter-clockwise (upper half)
a, c = (r1 + r2)/2, (r2 - r1)/2
bm = math.sqrt(r1*r2)
half = [(ox - c + a*math.cos(t), oy - bm*math.sin(t)) for t in np.linspace(0, math.pi, 160)]
b += f'<polyline points="{pts(half)}" fill="none" stroke="{S2}" stroke-width="2.5"/>'
b += dot((ox, oy), 13, SUN) + text(ox, oy + 30, 'Sun', 11, SUN)
# phase angle arc at launch
b += line((ox, oy), P(r1, 0), MUTED, 1, ' stroke-dasharray="3 3"') + line((ox, oy), P(r2, PHI0), MUTED, 1, ' stroke-dasharray="3 3"')
arc = [P(62, t) for t in np.linspace(0.02, PHI0 - 0.03, 30)]
b += f'<polyline points="{pts(arc)}" fill="none" stroke="{SUN}" stroke-width="2" marker-end="url(#aS)"/>'
lp = P(70, PHI0 + 0.32); b += text(lp[0] - 4, lp[1], f'φ₀ = {math.degrees(PHI0):.0f}°', 13, SUN, 'end', '600')
# bodies at launch and at arrival
E0, M0 = P(r1, 0), P(r2, PHI0)
Ea, Ma = P(r1, N1*T_TR), P(r2, math.pi)
b += dot(E0, 8, S1) + text(E0[0] + 12, E0[1] + 22, 'Earth at launch', 11, FG, 'start')
b += dot(M0, 7, MARS) + text(M0[0] + 10, M0[1] - 8, 'Mars at launch', 11, FG, 'start')
b += dot(Ma, 7, MARS) + text(Ma[0] - 10, Ma[1] + 22, 'Mars at arrival', 11, FG, 'end')
b += dot(Ea, 7, S1, f' fill-opacity="0.35" stroke="{S1}"') + text(Ea[0] + 2, Ea[1] + 24, 'Earth at arrival', 11, MUTED)
# Mars' motion during the flight
mv = [P(r2 + 16, t) for t in np.linspace(PHI0 + 0.04, math.pi - 0.04, 60)]
b += f'<polyline points="{pts(mv)}" fill="none" stroke="{MARS}" stroke-width="1.4" stroke-dasharray="4 4" marker-end="url(#aR)" opacity="0.8"/>'
mp = P(r2 + 34, (PHI0 + math.pi)/2); b += text(mp[0], mp[1], f'Mars moves {math.degrees(N2*T_TR):.0f}° during the trip', 11, MARS, 'middle')
# burns
b += arrow(E0[0], E0[1], E0[0], E0[1] - 46, RED, 'aR', 3)
b += text(E0[0] + 10, E0[1] - 30, f'Δv₁ = {DV1:.2f} km/s', 12, RED, 'start', '600')
b += arrow(Ma[0], Ma[1], Ma[0], Ma[1] + 42, RED, 'aR', 3)
b += text(Ma[0] + 10, Ma[1] + 46, f'Δv₂ = {DV2:.2f} km/s', 12, RED, 'start', '600')
b += text(ox - c, oy - bm - 12, f'transfer ellipse: {T_TR/86400:.0f} days', 12, S2)
b += text(W/2, H - 16, f'Circular, coplanar orbits. The same geometry comes back every synodic period, {T_SYN/86400:.0f} days (about 26 months).', 11, MUTED)
svg('hohmann-mars.svg', W, H, b, 'Hohmann transfer from Earth to Mars around the Sun: Earth and Mars circular orbits, half an ellipse from Earth at launch to Mars at arrival on the opposite side of the Sun; at launch Mars is 44 degrees ahead of Earth, and it moves 136 degrees during the 259-day trip')

# ---------- 2. Patched conics ----------
W, H = 680, 430
b = text(W/2, 28, 'Patched conics: one body at a time', 14, FG, weight='600')
sx, sy, RX, RY = 340, 352, 262, 214
A = lambda t: (sx + RX*math.cos(t), sy - RY*math.sin(t))
dA = lambda t: np.array([-RX*math.sin(t), -RY*math.cos(t)])          # screen tangent for increasing t
tE, tM = math.radians(156), math.radians(24)
EC, MC, SE, SM = A(tE), A(tM), 62, 52
def exit_t(c, rad, t0, step):
    t = t0
    while math.hypot(A(t)[0] - c[0], A(t)[1] - c[1]) < rad: t += step
    return t
tE_out = exit_t(EC, SE, tE, -0.001)          # travel goes from tE towards tM (decreasing t)
tM_in = exit_t(MC, SM, tM, 0.001)
helio = [A(t) for t in np.linspace(tE_out, tM_in, 160)]
b += f'<polyline points="{pts(helio)}" fill="none" stroke="{S2}" stroke-width="2.6"/>'
b += dot((sx, sy), 18, SUN) + text(sx, sy + 36, 'Sun', 11, SUN)
for c, col, rad in [(EC, S1, SE), (MC, MARS, SM)]:
    b += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{rad}" fill="{col}" fill-opacity="0.07" stroke="{col}" stroke-dasharray="5 4"/>' + dot(c, 8, col)
    b += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="16" fill="none" stroke="{FG}" stroke-width="1" opacity="0.6"/>'
def hyperbola_to(c, rad, q, tangent, leaving, e=1.25, rp=16):
    """Hyperbola with focus c (screen px) that crosses the circle of radius rad at q.
    Of the two senses of motion, keep the one whose velocity at q best matches `tangent`."""
    pp = rp*(1 + e)
    th_q = math.acos((pp/rad - 1)/e)          # true anomaly where r = rad
    best = None
    for sense in (1, -1):
        th_end = th_q if leaving else -th_q
        ths = np.linspace(0, th_end, 60) if leaving else np.linspace(th_end, 0, 60)
        loc = [(pp/(1 + e*math.cos(t))*math.cos(t), sense*pp/(1 + e*math.cos(t))*math.sin(t)) for t in ths]
        v = np.array([-math.sin(th_end), sense*(e + math.cos(th_end))])   # velocity direction at q, local axes (y up)
        # rotate so that the local point at r = rad lands on q
        qx, qy = q[0] - c[0], -(q[1] - c[1])
        lx, ly = loc[-1] if leaving else loc[0]
        rho = math.atan2(qy, qx) - math.atan2(ly, lx)
        R = np.array([[math.cos(rho), -math.sin(rho)], [math.sin(rho), math.cos(rho)]])
        vv = R @ v; vv = vv/np.linalg.norm(vv)
        err = 1 - float(vv @ np.array([tangent[0], -tangent[1]]))
        pts_ = [(c[0] + float((R @ np.array(p_))[0]), c[1] - float((R @ np.array(p_))[1])) for p_ in loc]
        if best is None or err < best[0]: best = (err, pts_)
    return best[1]
xE = A(tE_out); tg = -dA(tE_out); tg = tg/np.linalg.norm(tg)
dep = hyperbola_to(EC, SE, xE, tg, True)
b += f'<polyline points="{pts(dep)}" fill="none" stroke="{S3}" stroke-width="2.6"/>'
xM = A(tM_in); tg2 = -dA(tM_in); tg2 = tg2/np.linalg.norm(tg2)
arr = hyperbola_to(MC, SM, xM, tg2, False)
b += f'<polyline points="{pts(arr)}" fill="none" stroke="{S3}" stroke-width="2.6"/>'
for q in (xE, xM): b += dot(q, 4, FG)
b += text(EC[0], EC[1] + SE + 18, 'Earth sphere of influence', 11, S1) + text(EC[0], EC[1] + SE + 33, 'radius about 925 000 km', 10, MUTED)
b += text(MC[0], MC[1] + SM + 18, 'Mars sphere of influence', 11, MARS) + text(MC[0], MC[1] + SM + 33, 'radius about 577 000 km', 10, MUTED)
b += text(EC[0] - 10, EC[1] - SE - 30, '1  departure hyperbola', 12, S3, 'middle', '600') + text(EC[0] - 10, EC[1] - SE - 15, "only Earth's gravity", 11, MUTED)
b += text(sx, sy - RY - 30, '2  ellipse around the Sun', 12, S2, 'middle', '600') + text(sx, sy - RY - 15, "only the Sun's gravity", 11, MUTED)
b += text(MC[0] + 10, MC[1] - SM - 30, '3  arrival hyperbola', 12, S3, 'middle', '600') + text(MC[0] + 10, MC[1] - SM - 15, "only Mars' gravity", 11, MUTED)
b += text(sx, sy - 74, 'white dots: where the conics are patched,', 11, MUTED) + text(sx, sy - 58, 'position and velocity matched', 11, MUTED) + text(sx, sy - 36, 'thin circles: parking orbit and final orbit', 11, MUTED)
b += text(W/2, H - 12, 'Not to scale: the spheres of influence are tiny next to the planets\' orbits.', 11, MUTED)
svg('patched-conics.svg', W, H, b, 'Patched conics: a departure hyperbola inside the Earth sphere of influence, an ellipse around the Sun between the two spheres, and an arrival hyperbola inside the Mars sphere of influence, each computed with only one attracting body')

# ---------- 3. Leaving the Earth: the departure hyperbola ----------
W, H = 640, 470
v_inf = DV1
r_park = R_EARTH + 250
e_d = 1 + r_park*v_inf**2/MU_EARTH
beta = math.acos(1/e_d)
v_c = math.sqrt(MU_EARTH/r_park); v_p = math.sqrt(v_inf**2 + 2*MU_EARTH/r_park)
b = text(W/2, 28, 'Leaving the Earth: burn where the hyperbola points along Earth\'s own motion', 14, FG, weight='600')
cx, cy, ks = 230, 178, 36/r_park          # Earth centre, px per km (parking orbit drawn to scale with the Earth)
# The Sun is "up": Earth moves to the right (counter-clockwise around the Sun seen from the north)
b += arrow(60, 96, 60, 58, SUN, 'aS', 2) + text(70, 72, 'towards the Sun', 11, SUN, 'start')
b += f'<circle cx="{cx}" cy="{cy}" r="{R_EARTH*ks:.1f}" fill="#1e3a5f" stroke="{ACC}"/>'
b += f'<circle cx="{cx}" cy="{cy}" r="{r_park*ks:.1f}" fill="none" stroke="{S1}" stroke-width="1.6" stroke-dasharray="4 3"/>'
# periapsis direction: beta from -V1 (pointing left), on the far side from the Sun
p_ang = math.pi + beta                    # math angle, measured counter-clockwise from +x (right)
th_inf = math.acos(-1/e_d)
pp = r_park*(1 + e_d)
hyp = []
for th in np.linspace(0, th_inf - 0.12, 200):
    r = pp/(1 + e_d*math.cos(th))
    if r*ks > 470 or cx + r*ks*math.cos(p_ang + th) > W - 40: break
    hyp.append((cx + r*ks*math.cos(p_ang + th), cy - r*ks*math.sin(p_ang + th)))
b += f'<polyline points="{pts(hyp)}" fill="none" stroke="{S3}" stroke-width="2.6"/>'
# outgoing asymptote: passes through the hyperbola's centre, |a| e from the focus along the periapsis direction
a_h = r_park/(e_d - 1)
hc = (cx + a_h*e_d*ks*math.cos(p_ang), cy - a_h*e_d*ks*math.sin(p_ang))
ay = hc[1]                                  # the asymptote is horizontal (parallel to V1)
b += line((hc[0], ay), (W - 30, ay), MUTED, 1, ' stroke-dasharray="6 5" opacity="0.8"')
b += text(W - 34, ay - 9, 'asymptote, parallel to V₁', 11, MUTED, 'end')
# -V1 reference and beta arc
b += line((cx, cy), (cx - 160, cy), MUTED, 1, ' stroke-dasharray="3 3"')
b += text(cx - 164, cy + 4, '−V₁', 12, MUTED, 'end')
peri = (cx + r_park*ks*math.cos(p_ang), cy - r_park*ks*math.sin(p_ang))
b += line((cx, cy), peri, MUTED, 1)
barc = [(cx + 78*math.cos(t), cy - 78*math.sin(t)) for t in np.linspace(math.pi + 0.02, p_ang - 0.02, 20)]
b += f'<polyline points="{pts(barc)}" fill="none" stroke="{SUN}" stroke-width="2" marker-end="url(#aS)"/>'
bl = (cx + 90*math.cos(math.pi + beta/2), cy - 90*math.sin(math.pi + beta/2))
b += text(bl[0] - 4, bl[1] + 10, f'β = {math.degrees(beta):.1f}°', 13, SUN, 'end', '600')
# burn at periapsis (prograde = tangent, counter-clockwise)
tx, ty = -math.sin(p_ang), math.cos(p_ang)
b += dot(peri, 5, FG) + arrow(peri[0], peri[1], peri[0] + 34*tx, peri[1] - 34*ty, RED, 'aR', 3)
b += text(peri[0] - 8, peri[1] + 44, f'burn Δv = {v_p - v_c:.2f} km/s', 12, RED, 'end', '600')
# Earth's heliocentric velocity and v_inf
b += arrow(cx + 70, cy - 60, cx + 156, cy - 60, S1, 'a1', 2.5) + text(cx + 162, cy - 56, 'V₁ = 29.8 km/s  (Earth around the Sun)', 11, S1, 'start')
b += arrow(W - 130, ay + 30, W - 50, ay + 30, S3, 'a3', 2.5) + text(W - 136, ay + 34, f'leaves with v∞ = {v_inf:.2f} km/s', 11, S3, 'end')
b += text(cx, cy + 4, 'Earth', 9, ACC)
# numbers
rows = [('parking orbit', '250 km, circular', f'{v_c:.2f} km/s'), ('needed at periapsis', f'e = {e_d:.3f}', f'{v_p:.2f} km/s'), ('burn', '', f'{v_p - v_c:.2f} km/s')]
for k, (a1_, a2_, a3_) in enumerate(rows):
    y = H - 74 + 17*k
    b += text(30, y, a1_, 11, FG, 'start') + text(160, y, a2_, 11, MUTED, 'start') + text(330, y, a3_, 11, RED if k == 2 else FG, 'end', '600' if k == 2 else '400')
b += text(W - 24, H - 74, 'Night side, for a trip outwards', 11, MUTED, 'end') + text(W - 24, H - 57, 'on a prograde parking orbit', 11, MUTED, 'end')
b += text(W/2, H - 14, 'Parking orbit and Earth to scale; the hyperbola leaves the Earth with v∞ along Earth\'s velocity V₁.', 11, MUTED)
svg('departure.svg', W, H, b, f'Departure hyperbola from a 250 km circular parking orbit: the burn of {v_p - v_c:.2f} km/s happens at periapsis, {math.degrees(beta):.0f} degrees from the direction opposite to Earth\'s velocity, on the night side; the hyperbola leaves with its asymptote parallel to Earth\'s heliocentric velocity')

# ---------- 4. Arriving at Mars: aiming radius, turn angle, capture ----------
W, H = 640, 470
v_in = DV2
alt = 300
r_pm = R_MARS + alt
e_a = 1 + r_pm*v_in**2/MU_MARS
delta = 2*math.asin(1/e_a)
Delta = r_pm*math.sqrt(1 + 2*MU_MARS/(r_pm*v_in**2))
v_pm = math.sqrt(v_in**2 + 2*MU_MARS/r_pm); v_cm = math.sqrt(MU_MARS/r_pm)
b = text(W/2, 28, 'Arriving at Mars: aim, swing round, and brake or fly on', 14, FG, weight='600')
cx, cy, ks = 300, 292, 30/r_pm
th_inf = math.acos(-1/e_a)
pa = r_pm*(1 + e_a)
# perifocal points, then rotate so that the incoming velocity points along +x (screen right)
pf = []
for th in np.linspace(-th_inf + 0.02, th_inf - 0.02, 600):
    r = pa/(1 + e_a*math.cos(th))
    pf.append((r*math.cos(th), r*math.sin(th)))
vin_dir = math.atan2(e_a - 1/e_a, math.sin(th_inf))   # incoming velocity direction in perifocal axes
rot = -vin_dir
def tr(x, y):
    xr, yr = x*math.cos(rot) - y*math.sin(rot), x*math.sin(rot) + y*math.cos(rot)
    return cx + xr*ks, cy - yr*ks
path = [q for q in (tr(x, y) for x, y in pf) if 20 < q[0] < W - 20 and 46 < q[1] < H - 70]
b += f'<circle cx="{cx}" cy="{cy}" r="{R_MARS*ks:.1f}" fill="{MARS}" fill-opacity="0.35" stroke="{MARS}"/>' + text(cx, cy + 4, 'Mars', 10, FG)
b += f'<circle cx="{cx}" cy="{cy}" r="{r_pm*ks:.1f}" fill="none" stroke="{S1}" stroke-width="1.4" stroke-dasharray="3 3"/>'
b += f'<polyline points="{pts(path)}" fill="none" stroke="{S3}" stroke-width="2.6"/>'
# centre of the hyperbola, where the two asymptotes cross
a_h = r_pm/(e_a - 1)
pe = tr(r_pm, 0.0)
C = tr(a_h*e_a, 0.0)
yA = C[1]
b += line((24, yA), (C[0] + 70, yA), MUTED, 1, ' stroke-dasharray="6 5"')
ux, uy = math.cos(delta), math.sin(delta)
L_out = (C[1] - 50)/uy
b += line(C, (C[0] + L_out*ux, C[1] - L_out*uy), MUTED, 1, ' stroke-dasharray="6 5"')
# incoming
b += arrow(36, yA - 24, 116, yA - 24, S3, 'a3', 2.5) + text(36, yA - 36, f'arrives with v∞ = {v_in:.2f} km/s', 11, S3, 'start')
# aiming radius
b += line((cx, cy), (cx, yA), SUN, 1.6) + f'<line x1="{cx - 6}" y1="{yA:.1f}" x2="{cx + 6}" y2="{yA:.1f}" stroke="{SUN}" stroke-width="1.6"/>'
b += text(cx - 10, yA + 22, 'aiming radius', 12, SUN, 'end', '600') + text(cx - 10, yA + 38, f'Δ = {Delta:,.0f} km'.replace(',', ' '), 12, SUN, 'end', '600')
# turn angle at the asymptotes' crossing
dar = [(C[0] + 46*math.cos(t), C[1] - 46*math.sin(t)) for t in np.linspace(0.03, delta - 0.03, 24)]
b += f'<polyline points="{pts(dar)}" fill="none" stroke="{SUN}" stroke-width="2" marker-end="url(#aS)"/>'
dl = (C[0] + 62*math.cos(delta/2), C[1] - 62*math.sin(delta/2))
b += text(dl[0] + 2, dl[1] + 5, f'δ = {math.degrees(delta):.0f}°', 13, SUN, 'start', '600')
# outgoing (flyby)
k0 = (C[1] - 170)/uy
q0 = (C[0] + k0*ux + 22, C[1] - k0*uy)
b += arrow(q0[0], q0[1], q0[0] + 60*ux, q0[1] - 60*uy, S3, 'a3', 2.5)
b += text(q0[0] + 18, q0[1] + 6, f'flyby: leaves at {v_in:.2f} km/s,', 11, MUTED, 'start')
b += text(q0[0] + 18, q0[1] + 21, 'the same speed, turned by δ', 11, MUTED, 'start')
# capture at periapsis
pdir = np.array([pe[0] - cx, pe[1] - cy]); pdir = pdir/np.linalg.norm(pdir)
vel = np.array([pdir[1], -pdir[0]])            # screen tangent; pick the sense of motion (towards the outgoing branch)
if vel @ np.array([ux, -uy]) < 0: vel = -vel
b += dot(pe, 4, FG) + arrow(pe[0], pe[1], pe[0] - 34*vel[0], pe[1] - 34*vel[1], RED, 'aR', 3)
b += text(cx + 14, yA + 22, f'or capture: brake {v_pm - v_cm:.2f} km/s at periapsis', 12, RED, 'start', '600')
b += text(cx + 14, yA + 38, f'into a {alt} km circular orbit', 11, MUTED, 'start')
b += text(W/2, H - 30, f'Periapsis {alt} km above Mars: e = {e_a:.2f}, δ = 2 arcsin(1/e). Aim closer and the turn gets sharper.', 11, MUTED)
b += text(W/2, H - 13, 'Mars, periapsis and aiming radius to scale.', 11, MUTED)
svg('arrival.svg', W, H, b, f'Approach hyperbola at Mars: the spacecraft arrives with v infinity {v_in:.2f} km/s along an asymptote offset by the aiming radius of {Delta:,.0f} km; with periapsis at 300 km it either brakes by {v_pm - v_cm:.2f} km/s into a circular orbit or flies on, its velocity turned by {math.degrees(delta):.0f} degrees')
print('ok', round(DV1, 3), round(DV2, 3), round(T_TR/86400, 1), round(math.degrees(PHI0), 1), round(T_SYN/86400, 1),
      round(v_p - v_c, 3), round(e_d, 3), round(math.degrees(beta), 1), round(Delta), round(math.degrees(delta), 1), round(v_pm - v_cm, 3))
