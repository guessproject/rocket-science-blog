"""Generate the SVG illustrations for the orbital manoeuvres article.
Usage: python3 scripts/maneuver-illustrations.py src/assets/maneuvers"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRN = '#86efac'; VIO = '#c4b5fd'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'   # validated categorical slots (dark surface)
FONT = 'font-family="Inter, system-ui, sans-serif"'
g0 = 9.80665

def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{defs()}\n{body}\n</svg>\n')

def defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aA', ACC), ('aR', RED), ('aS', SUN), ('aG', GRN), ('aV', VIO), ('a1', S1), ('a2', S2), ('a3', S3)]:
        out += f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
    return out + '</defs>'

def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'

def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def arrow(x1, y1, x2, y2, col, mk, w=2, dash=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" marker-end="url(#{mk})"{dash}/>'

# ---------- 1. Rocket equation: propellant fraction vs delta-v ----------
W, H = 640, 400
L, R_, T, B_ = 70, 150, 50, 56
pw, ph = W - L - R_, H - T - B_
X = lambda v: L + pw * v / 10
Y = lambda f: T + ph * (1 - f)
b = text(W/2, 26, 'How much of the spacecraft must be propellant?', 14, FG, weight='600')
for f in [0, .25, .5, .75, 1]:
    b += f'<line x1="{L}" y1="{Y(f):.1f}" x2="{L+pw}" y2="{Y(f):.1f}" stroke="{GRID}"/>' + text(L - 8, Y(f) + 4, f'{int(f*100)}%', 11, MUTED, 'end')
for v in range(0, 11, 2): b += text(X(v), T + ph + 18, f'{v}', 11, MUTED)
b += text(L + pw/2, H - 14, 'Δv (km/s)', 12, FG)
b += f'<text x="18" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 18 {T + ph/2})">propellant mass / initial mass</text>'
b += f'<line x1="{X(4.26):.1f}" y1="{T}" x2="{X(4.26):.1f}" y2="{T+ph}" stroke="{SUN}" stroke-dasharray="5 4"/>' + text(X(4.26) + 6, T + 12, 'LEO → GEO ≈ 4.3 km/s', 11, FG, 'start')
for col, lab, isp in [(S1, 'chemical, Isp 300 s', 300), (S2, 'hydrogen/oxygen, Isp 450 s', 450), (S3, 'electric, Isp 3 000 s', 3000)]:
    ve = isp * g0 / 1000
    p = [(X(v), Y(1 - math.exp(-v/ve))) for v in np.linspace(0, 10, 201)]
    b += f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="2"/>'
    fe = 1 - math.exp(-10/ve)
    b += f'<circle cx="{X(10):.1f}" cy="{Y(fe):.1f}" r="3" fill="{col}"/>'
    lines = lab.split(', ')
    dy = {300: -14, 450: 12, 3000: 0}[isp]
    b += text(X(10) + 8, Y(fe) + dy, lines[0], 11, FG, 'start') + text(X(10) + 8, Y(fe) + dy + 13, lines[1], 10, MUTED, 'start')
svg('rocket-equation.svg', W, H, b, 'Line chart of the propellant fraction needed versus delta-v for engines with specific impulse 300, 450 and 3000 seconds')

# ---------- 2. Local orbital frame and thrust angles ----------
W, H = 600, 380
b = text(W/2, 26, 'The local frame used to point a burn', 14, FG, weight='600')
cx, cy, R = 170, 230, 120
b += f'<circle cx="{cx}" cy="{cy}" r="16" fill="#1e3a5f" stroke="{ACC}"/>' + text(cx, cy + 34, 'Earth', 11, ACC)
arc = [(cx + R*math.cos(t), cy - R*math.sin(t)) for t in np.linspace(-0.3, 2.0, 80)]
b += f'<polyline points="{pts(arc)}" fill="none" stroke="{FG}" stroke-width="2"/>'
t0 = math.radians(45)
sx, sy = cx + R*math.cos(t0), cy - R*math.sin(t0)
b += f'<line x1="{cx}" y1="{cy}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
rx, ry = math.cos(t0), -math.sin(t0)
txx, tyy = -math.sin(t0), -math.cos(t0)
b += arrow(sx, sy, sx + 70*rx, sy + 70*ry, S2, 'a2') + text(sx + 82*rx + 4, sy + 82*ry, 'R  radial', 12, FG, 'start')
b += arrow(sx, sy, sx + 70*txx, sy + 70*tyy, S1, 'a1') + text(sx + 76*txx - 4, sy + 76*tyy - 8, 'C  along-track', 12, FG, 'end')
b += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="9" fill="none" stroke="{S3}" stroke-width="2"/><circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.5" fill="{S3}"/>'
b += text(sx - 16, sy + 28, 'N  normal (out of the page)', 12, FG, 'end')
b += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5" fill="{RED}"/>'
# right panel: thrust angles
ox, oy = 470, 230
b += text(ox, 92, 'Thrust direction', 12, FG, weight='600')
b += arrow(ox, oy, ox + 90, oy, S1, 'a1') + text(ox + 96, oy + 4, 'C', 12, FG, 'start')
b += arrow(ox, oy, ox, oy - 90, S2, 'a2') + text(ox, oy - 98, 'R', 12, FG)
al = math.radians(35)
b += arrow(ox, oy, ox + 80*math.cos(al), oy - 80*math.sin(al), RED, 'aR', 2.5) + text(ox + 86*math.cos(al) + 4, oy - 86*math.sin(al) - 4, 'thrust', 11, RED, 'start')
ap = [(ox + 40*math.cos(t), oy - 40*math.sin(t)) for t in np.linspace(0, al, 20)]
b += f'<polyline points="{pts(ap)}" fill="none" stroke="{FG}"/>' + text(ox + 50, oy - 10, 'α', 14, FG, italic=True)
b += text(ox, oy + 36, 'α: in the orbit plane,', 11, FG) + text(ox, oy + 51, 'from along-track towards radial', 11, MUTED)
b += text(ox, oy + 74, 'β: out of the plane,', 11, FG) + text(ox, oy + 89, 'towards the normal N', 11, MUTED)
svg('frame.svg', W, H, b, 'Local orbital frame: radial, along-track and normal directions at the spacecraft, and the in-plane thrust angle alpha')

# ---------- 3. In-plane burns ----------
W, H = 640, 360
b = text(W/2, 26, 'Burn forward to go higher on the other side', 14, FG, weight='600')
def panel(cx, cy, r0, sign, title):
    out = f'<circle cx="{cx}" cy="{cy}" r="{r0}" fill="none" stroke="{MUTED}" stroke-dasharray="4 4"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="12" fill="#1e3a5f" stroke="{ACC}"/>'
    # burn at the right-hand point; new ellipse has periapsis (raise) or apoapsis (lower) there
    if sign > 0:
        rp, ra = r0, r0*1.7
    else:
        rp, ra = r0*0.62, r0
    a = (rp + ra)/2; e = (ra - rp)/(ra + rp); c = a*e; bb = a*math.sqrt(1 - e*e)
    if sign > 0:
        ecx = cx - c   # periapsis at right (cx + r0)
    else:
        ecx = cx + c   # apoapsis at right
    out += f'<ellipse cx="{ecx:.1f}" cy="{cy}" rx="{a:.1f}" ry="{bb:.1f}" fill="none" stroke="{S2}" stroke-width="2"/>'
    bx, by = cx + r0, cy
    out += f'<circle cx="{bx}" cy="{by}" r="5" fill="{RED}"/>'
    out += arrow(bx, by, bx, by - 42*sign, RED, 'aR', 2.5)
    out += text(bx + 8, by - 20*sign + 4, 'burn' if sign > 0 else 'burn', 11, RED, 'start')
    opp = ecx - a if sign > 0 else ecx + a - 2*a
    out += text(opp - 6, cy + 4, 'higher here' if sign > 0 else 'lower here', 11, FG, 'end')
    out += text(cx, cy + (r0*1.15 if sign > 0 else r0) + 34, title, 12, FG, weight='600')
    return out
b += panel(200, 175, 70, 1, 'Prograde burn')
b += panel(470, 175, 95, -1, 'Retrograde burn')
b += f'<line x1="200" y1="{H-30}" x2="222" y2="{H-30}" stroke="{MUTED}" stroke-dasharray="4 4"/>' + text(228, H-26, 'before', 11, FG, 'start')
b += f'<line x1="300" y1="{H-30}" x2="322" y2="{H-30}" stroke="{S2}" stroke-width="2"/>' + text(328, H-26, 'after', 11, FG, 'start')
svg('inplane.svg', W, H, b, 'Two circular orbits: a prograde burn raises the opposite side of the orbit, a retrograde burn lowers it')

# ---------- 4. Oberth effect ----------
W, H = 640, 330
b = text(W/2, 26, 'Same 100 m/s burn, very different energy gain', 14, FG, weight='600')
rows = [('at rest', 0.0), ('Moon orbit around Earth (1.0 km/s)', 1.02), ('GEO (3.1 km/s)', 3.07), ('ISS (7.7 km/s)', 7.66), ('GTO perigee (10.2 km/s)', 10.15)]
L, maxE = 250, 1.1
for k, (lab, v) in enumerate(rows):
    E = v*0.1 + 0.005
    y = 62 + k*44
    w = (W - L - 90) * E / maxE
    b += text(L - 10, y + 17, lab, 12, FG, 'end')
    b += f'<rect x="{L}" y="{y + 4}" width="{max(w, 2):.1f}" height="20" rx="4" fill="{S1}"/>'
    b += text(L + max(w, 2) + 8, y + 19, f'{E:.3f} MJ/kg', 11, FG, 'start')
b += text(W/2, H - 34, 'Kinetic energy gained per kilogram: ΔE = v Δv + Δv²/2', 12, FG)
b += text(W/2, H - 16, 'The faster you already go, the more energy the same burn adds: burn where you are fastest.', 11, MUTED)
svg('oberth.svg', W, H, b, 'Bar chart of kinetic energy gained by a 100 metres per second burn at different starting speeds, from 0.005 to about 1 megajoule per kilogram')

# ---------- 5. Plane change vector triangle ----------
W, H = 600, 340
b = text(W/2, 26, 'Turning the velocity is expensive', 14, FG, weight='600')
ox, oy = 120, 250
d = math.radians(32); Lv = 300
ix, iy = ox + Lv, oy
fx, fy = ox + Lv*math.cos(d), oy - Lv*math.sin(d)
b += arrow(ox, oy, ix, iy, S1, 'a1', 2.5) + text((ox + ix)/2, oy + 20, 'velocity before, v', 12, FG)
b += arrow(ox, oy, fx, fy, S3, 'a3', 2.5) + text((ox + fx)/2 - 10, (oy + fy)/2 - 12, 'velocity after, v', 12, FG, 'end')
b += arrow(ix, iy, fx, fy, RED, 'aR', 2.5) + text((ix + fx)/2 + 12, (iy + fy)/2, 'Δv = 2 v sin(δ/2)', 13, RED, 'start', '600')
ap = [(ox + 60*math.cos(t), oy - 60*math.sin(t)) for t in np.linspace(0, d, 20)]
b += f'<polyline points="{pts(ap)}" fill="none" stroke="{FG}"/>' + text(ox + 72, oy - 12, 'δ', 14, FG, italic=True)
b += text(W/2, H - 34, 'Rotating the orbit plane by δ without changing speed. 1° at ISS speed costs 134 m/s;', 11, FG)
b += text(W/2, H - 18, '28.5° costs 3.8 km/s in low orbit but only 1.5 km/s at geostationary altitude.', 11, FG)
svg('plane-change.svg', W, H, b, 'Vector triangle of a plane change: two velocity vectors of equal length separated by angle delta, and the delta-v vector joining their tips')

# ---------- 6. Where to burn for i or RAAN ----------
az, el = math.radians(35), math.radians(22)
RIGHT = np.array([-math.sin(az), math.cos(az), 0]); UP = np.array([-math.sin(el)*math.cos(az), -math.sin(el)*math.sin(az), math.cos(el)])
S, OX, OY = 150, 300, 220
P = lambda v: (OX + S*float(RIGHT @ np.asarray(v)), OY - S*float(UP @ np.asarray(v)))
def R1(t): return np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
def R3(t): return np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
Q = R3(math.radians(30)) @ R1(math.radians(45))
op = lambda u, r=1.0: Q @ np.array([r*math.cos(u), r*math.sin(u), 0])
W, H = 600, 420
b = text(W/2, 26, 'Where to burn to change only i, or only Ω', 14, FG, weight='600')
eq = [P((1.45*math.cos(t), 1.45*math.sin(t), 0)) for t in np.linspace(0, 2*math.pi, 200)]
b += f'<polygon points="{pts(eq)}" fill="{ACC}" fill-opacity=".07" stroke="{ACC}" stroke-opacity=".5"/>' + text(*P((1.5*math.cos(4.1), 1.5*math.sin(4.1), 0)), 'equator', 11, ACC)
segs = []
for k in range(0, 361):
    u = math.radians(k); segs.append((P(op(u)), op(u)[2] >= 0))
for k in range(360):
    (p1, a1), (p2, a2) = segs[k], segs[k+1]
    b += f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{FG}" stroke-width="2"' + ('' if a1 else ' stroke-dasharray="4 4" opacity=".6"') + '/>'
ex, ey = P((0,0,0))
b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="11" fill="#1e3a5f" stroke="{ACC}"/>'
for u, col, lab in [(0, S3, 'ascending node'), (math.pi, S3, 'descending node'), (math.pi/2, S2, 'northernmost point'), (3*math.pi/2, S2, 'southernmost point')]:
    x, y = P(op(u))
    b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}"/>'
    off = {0: (14, 4, 'start'), math.pi: (-14, 4, 'end'), math.pi/2: (12, -10, 'start'), 3*math.pi/2: (-12, 18, 'end')}[u]
    b += text(x + off[0], y + off[1], lab, 11, FG, off[2])
b += f'<circle cx="40" cy="{H-50}" r="6" fill="{S3}"/>' + text(54, H-46, 'At the nodes, a normal burn changes only the inclination i', 11, FG, 'start')
b += f'<circle cx="40" cy="{H-26}" r="6" fill="{S2}"/>' + text(54, H-22, 'At the highest and lowest latitudes, it changes only the RAAN Ω', 11, FG, 'start')
svg('where-to-burn.svg', W, H, b, 'Inclined orbit over the equatorial plane with the two nodes and the northernmost and southernmost points marked as burn locations')
print('ok')
