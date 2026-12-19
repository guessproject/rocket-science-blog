"""Generate the SVG illustrations for the orbital elements article.
Usage: python3 scripts/elements-illustrations.py src/assets/elements"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRN = '#86efac'; VIO = '#c4b5fd'
FONT = 'font-family="Inter, system-ui, sans-serif"'

def svg(name, w, h, body, label):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
         f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{body}\n</svg>\n')
    open(os.path.join(OUT, name), 'w').write(s)

def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'

def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)

def arrow_defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aA', ACC), ('aR', RED), ('aS', SUN), ('aG', GRN), ('aV', VIO)]:
        out += f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
    return out + '</defs>'

# ---------- 1. Size and shape: a and e ----------
W, H = 600, 350
b = arrow_defs() + text(W/2, 26, 'Size and shape: same semi-major axis a, different eccentricity e', 14, FG, weight='600')
cx, cy, a = 300, 175, 120
cols = [ACC, GRN, SUN, RED]
for e, col in zip([0, 0.4, 0.7, 0.9], cols):
    bb = a * math.sqrt(1 - e*e)
    # all ellipses share the right focus (the Earth), so shift centres
    ccx = cx - a*e + 0
    b += f'<ellipse cx="{ccx:.1f}" cy="{cy}" rx="{a}" ry="{bb:.1f}" fill="none" stroke="{col}" stroke-width="2"/>'
    b += text(ccx - a - 6, cy - 4 - (0 if e == 0 else 0), '', 1)
for k, (e, col) in enumerate(zip([0, 0.4, 0.7, 0.9], cols)):
    b += f'<line x1="470" y1="{70 + k*24}" x2="492" y2="{70 + k*24}" stroke="{col}" stroke-width="3"/>' + text(500, 75 + k*24, f'e = {e}', 12, FG, 'start')
b += f'<circle cx="{cx}" cy="{cy}" r="7" fill="#38bdf8"/>' + text(cx + 10, cy + 30, 'Earth', 11, ACC, 'start')
# periapsis / apoapsis for e=0.7
e = 0.7; ccx = cx - a*e
b += f'<circle cx="{ccx + a:.1f}" cy="{cy}" r="4" fill="{SUN}"/>' + text(ccx + a + 8, cy - 8, 'periapsis', 11, SUN, 'start')
b += f'<circle cx="{ccx - a:.1f}" cy="{cy}" r="4" fill="{SUN}"/>' + text(ccx - a - 6, cy - 8, 'apoapsis', 11, SUN, 'end')
b += f'<line x1="{ccx - a:.1f}" y1="{cy + 120}" x2="{ccx:.1f}" y2="{cy + 120}" stroke="{FG}" stroke-width="1.2" marker-start="url(#aF)" marker-end="url(#aF)"/>'
b += text(ccx - a/2, cy + 114, 'a', 13, FG, italic=True)
b += text(W/2, H - 12, 'a sets the size (and the period); e sets how stretched the ellipse is. Periapsis r = a(1 − e), apoapsis r = a(1 + e).', 11)
svg('shape.svg', W, H, b, 'Four orbits with the same semi-major axis and eccentricity 0, 0.4, 0.7 and 0.9, all with the Earth at one focus')

# ---------- 2. Orientation in 3D: i, RAAN, omega, theta ----------
az, el = math.radians(35), math.radians(22)
RIGHT = np.array([-math.sin(az), math.cos(az), 0])
UP = np.array([-math.sin(el)*math.cos(az), -math.sin(el)*math.sin(az), math.cos(el)])
S, OX, OY = 175, 360, 255
def P(v):
    v = np.asarray(v, float)
    return OX + S*float(RIGHT @ v), OY - S*float(UP @ v)
def R1(t): return np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
def R3(t): return np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
ea, ee, ei, eO, ew, eth = 1.05, 0.4, math.radians(40), math.radians(50), math.radians(60), math.radians(75)
Q = R3(eO) @ R1(ei)
def orbit_pt(u):  # u = argument of latitude measured from the ascending node
    th = u - ew
    r = ea*(1-ee*ee)/(1+ee*math.cos(th))
    return Q @ np.array([r*math.cos(u), r*math.sin(u), 0])
def plane_pt(r, u): return Q @ np.array([r*math.cos(u), r*math.sin(u), 0])
def eq_pt(r, l): return np.array([r*math.cos(l), r*math.sin(l), 0])

W, H = 700, 560
b = arrow_defs() + text(W/2, 26, 'Orientation: three angles place the orbit in space', 14, FG, weight='600')
# equatorial plane
eqR = 1.55
eq = [P(eq_pt(eqR, t/180*math.pi)) for t in range(361)]
b += f'<polygon points="{pts(eq)}" fill="{ACC}" fill-opacity=".07" stroke="{ACC}" stroke-opacity=".5"/>'
b += text(*P(eq_pt(eqR*1.02, math.radians(250))), 'equatorial plane', 11, ACC)
# orbit plane (faint)
op = [P(plane_pt(1.5, t/180*math.pi)) for t in range(361)]
b += f'<polygon points="{pts(op)}" fill="{VIO}" fill-opacity=".06" stroke="{VIO}" stroke-opacity=".35"/>'
b += text(*P(plane_pt(1.45, math.radians(120))), 'orbit plane', 11, VIO)
# axes
for v, lab in [((1.8,0,0), 'X  (towards the vernal equinox)'), ((0,1.8,0), 'Y'), ((0,0,1.25), 'Z  (north)')]:
    x1, y1 = P((0,0,0)); x2, y2 = P(v)
    b += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{FG}" stroke-width="1.2" marker-end="url(#aF)"/>'
    b += text(x2 + (10 if lab=='Y' else 0), y2 + (14 if lab.startswith('X') else -6), lab, 11, FG, 'start' if lab=='Y' else 'middle')
# Earth
ex, ey = P((0,0,0))
b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="10" fill="#1e3a5f" stroke="{ACC}" stroke-width="1.5"/>'
# node line
n1, n2 = P(plane_pt(1.55, 0)), P(plane_pt(1.55, math.pi))
b += f'<line x1="{n1[0]:.1f}" y1="{n1[1]:.1f}" x2="{n2[0]:.1f}" y2="{n2[1]:.1f}" stroke="{MUTED}" stroke-dasharray="6 4"/>'
b += text(n2[0] - 4, n2[1] + 16, 'line of nodes', 11, MUTED)
# orbit: solid above equator, dashed below
seg, segs = [], []
prev_above = None
for k in range(721):
    u = k/720*2*math.pi
    p3 = orbit_pt(u); above = p3[2] >= 0
    if prev_above is not None and above != prev_above:
        segs.append((prev_above, seg)); seg = [seg[-1]]
    seg.append(P(p3)); prev_above = above
segs.append((prev_above, seg))
for above, s in segs:
    b += f'<polyline points="{pts(s)}" fill="none" stroke="{FG}" stroke-width="2.2"' + ('' if above else ' stroke-dasharray="5 4" opacity=".6"') + '/>'
# ascending node
N3 = orbit_pt(0); N = P(N3)
b += f'<circle cx="{N[0]:.1f}" cy="{N[1]:.1f}" r="5" fill="{GRN}"/>' + text(N[0] + 10, N[1] + 16, 'ascending node', 11, GRN, 'start')
# periapsis
Pe3 = orbit_pt(ew); Pe = P(Pe3)
b += f'<circle cx="{Pe[0]:.1f}" cy="{Pe[1]:.1f}" r="5" fill="{SUN}"/>' + text(Pe[0] + 8, Pe[1] - 8, 'periapsis', 11, SUN, 'start')
# satellite
Sa3 = orbit_pt(ew + eth); Sa = P(Sa3)
b += f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{Sa[0]:.1f}" y2="{Sa[1]:.1f}" stroke="{RED}" stroke-width="1"/>'
b += f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{Pe[0]:.1f}" y2="{Pe[1]:.1f}" stroke="{SUN}" stroke-width="1"/>'
b += f'<circle cx="{Sa[0]:.1f}" cy="{Sa[1]:.1f}" r="7" fill="{RED}"/>' + text(Sa[0] + 10, Sa[1] - 6, 'satellite', 11, RED, 'start')
# angle arcs
def arc(points3, col, lab, lab3, anchor='middle'):
    s = f'<polyline points="{pts([P(p) for p in points3])}" fill="none" stroke="{col}" stroke-width="2.2" marker-end="url(#a{dict([(SUN,"S"),(RED,"R"),(GRN,"G"),(VIO,"V"),(ACC,"A")])[col]})"/>'
    lx, ly = P(lab3)
    return s + text(lx, ly, lab, 15, col, anchor, '600', italic=True)
b += arc([eq_pt(0.55, t) for t in np.linspace(0, eO, 30)], GRN, 'Ω', eq_pt(0.68, eO/2) + np.array([0,0,0]))
b += arc([plane_pt(0.5, t) for t in np.linspace(0.02, ew, 30)], SUN, 'ω', plane_pt(0.62, ew/2))
b += arc([plane_pt(0.34, t) for t in np.linspace(ew + 0.02, ew + eth, 30)], RED, 'θ', plane_pt(0.46, ew + eth*0.6))
# inclination at the ascending node
d_eq = R3(eO) @ np.array([0, 1, 0]); d_or = Q @ np.array([0, 1, 0])
ipts = [N3 + 0.38*(math.cos(t)*d_eq + math.sin(t)*np.array([0,0,1])) for t in np.linspace(0, ei, 20)]
b += arc(ipts, VIO, 'i', N3 + 0.5*(math.cos(ei/2)*d_eq + math.sin(ei/2)*np.array([0,0,1])))
b += f'<line x1="{N[0]:.1f}" y1="{N[1]:.1f}" x2="{P(N3 + 0.55*d_eq)[0]:.1f}" y2="{P(N3 + 0.55*d_eq)[1]:.1f}" stroke="{ACC}" stroke-width="1" opacity=".7"/>'
# legend
leg = [(VIO, 'i', 'inclination: tilt of the orbit plane'), (GRN, 'Ω', 'RAAN: where the orbit crosses the equator going north'),
       (SUN, 'ω', 'argument of periapsis: where the ellipse points'), (RED, 'θ', 'true anomaly: where the satellite is now')]
for k, (c, s_, d) in enumerate(leg):
    b += text(24, H - 78 + k*18, s_, 13, c, 'start', '600', True) + text(42, H - 78 + k*18, d, 11, FG, 'start')
svg('orientation.svg', W, H, b, 'Three-dimensional view of an orbit with the equatorial plane, the line of nodes and the angles i, RAAN, argument of periapsis and true anomaly')

# ---------- 2b. Reference frames: inertial (ECI) vs Earth-fixed (ECEF) ----------
# Same projection as the orientation figure. Gold = inertial, red = Earth-fixed.
VIEW = np.cross(RIGHT, UP)  # unit vector towards the viewer
S, OX, OY = 128, 212, 262
TG = math.radians(40)       # Greenwich sidereal angle shown in the figure
RE3 = 0.42                  # Earth radius in figure units
def vis(v): return float(np.asarray(v) @ VIEW) >= 0
def curve(points3, col, width, front_only=True, extra=''):
    out, seg = '', []
    for v in points3:
        if not front_only or vis(v):
            seg.append(P(v))
        elif seg:
            out += f'<polyline points="{pts(seg)}" fill="none" stroke="{col}" stroke-width="{width}"{extra}/>'; seg = []
    if seg:
        out += f'<polyline points="{pts(seg)}" fill="none" stroke="{col}" stroke-width="{width}"{extra}/>'
    return out
def axis3(d, length, col, mk, width=1.6):
    d = np.asarray(d, float)
    a0, a1 = P(RE3*d), P(length*d)
    return f'<line x1="{a0[0]:.1f}" y1="{a0[1]:.1f}" x2="{a1[0]:.1f}" y2="{a1[1]:.1f}" stroke="{col}" stroke-width="{width}" marker-end="url(#{mk})"/>'

W, H = 700, 470
b = arrow_defs() + text(W/2, 26, 'Two Earth-centred frames: one fixed to the stars, one turning with the Earth', 14, FG, weight='600')
eqR = 1.55
eq = [P(eq_pt(eqR, t/180*math.pi)) for t in range(361)]
b += f'<polygon points="{pts(eq)}" fill="{ACC}" fill-opacity=".07" stroke="{ACC}" stroke-opacity=".45"/>'
b += text(*P(eq_pt(eqR*0.86, math.radians(110))), 'equatorial plane', 11, ACC)
xI, yI = np.array([1., 0, 0]), np.array([0., 1, 0])
xF, yF = np.array([math.cos(TG), math.sin(TG), 0]), np.array([-math.sin(TG), math.cos(TG), 0])
z = np.array([0., 0, 1])
back = [(d, L, c, m) for d, L, c, m in [(xI, 2.0, SUN, 'aS'), (yI, 1.75, SUN, 'aS'), (xF, 1.75, RED, 'aR'), (yF, 1.35, RED, 'aR')] if not vis(RE3*d)]
front = [(d, L, c, m) for d, L, c, m in [(xI, 2.0, SUN, 'aS'), (yI, 1.75, SUN, 'aS'), (xF, 1.75, RED, 'aR'), (yF, 1.35, RED, 'aR')] if vis(RE3*d)]
for d, L, c, m in back:
    b += axis3(d, L, c, m)
# Earth: disc, equator, meridians fixed to the Earth, Greenwich meridian in red
ex, ey = P((0, 0, 0))
b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{S*RE3:.1f}" fill="#1e3a5f" stroke="{ACC}" stroke-width="1.2"/>'
mer = lambda lon: [RE3*np.array([math.cos(t)*math.cos(lon), math.cos(t)*math.sin(lon), math.sin(t)]) for t in np.linspace(-math.pi/2, math.pi/2, 60)]
for k in range(1, 6):
    b += curve(mer(TG + k*math.pi/3), ACC, 0.7, extra=' opacity=".45"')
b += curve([RE3*eq_pt(1, t) for t in np.linspace(0, 2*math.pi, 120)], ACC, 1, extra=' opacity=".8"')
b += curve(mer(TG), RED, 2.4)
for d, L, c, m in front:
    b += axis3(d, L, c, m)
b += axis3(z, 1.3, FG, 'aF')
# theta_G between the two X axes
tg = [eq_pt(1.3, t) for t in np.linspace(0.03, TG - 0.03, 30)]
b += f'<polyline points="{pts([P(v) for v in tg])}" fill="none" stroke="{RED}" stroke-width="2" marker-end="url(#aR)"/>'
lx, ly = P(eq_pt(1.5, TG/2))
b += text(lx, ly + 6, 'θ<tspan font-size="10" dy="3">G</tspan>', 15, RED, 'middle', '600', True)
# Earth rotation about Z
zc = np.array([0, 0, 0.95])
rot = [P(zc + 0.17*np.array([math.cos(t), math.sin(t), 0])) for t in np.linspace(math.radians(-60), math.radians(240), 40)]
b += f'<polyline points="{pts(rot)}" fill="none" stroke="{GRN}" stroke-width="1.8" marker-end="url(#aG)"/>'
rx, ry = P(zc + np.array([0, 0.2, 0]))
b += text(rx + 8, ry - 2, 'ω<tspan font-size="9" dy="3">E</tspan><tspan dy="-3">: one turn per sidereal day</tspan>', 11, GRN, 'start')
# axis labels
zx, zy = P(1.3*z); b += text(zx, zy - 8, 'Z  (north pole, shared)', 11, FG)
for v, lab, col, dx, dy, anc in [(2.0*xI, 'X  vernal equinox ♈', SUN, -4, 18, 'middle'), (1.75*yI, 'Y', SUN, 10, 4, 'start'),
                                  (1.75*xF, 'x  Greenwich', RED, 8, 14, 'start'), (1.35*yF, 'y', RED, 10, 4, 'start')]:
    qx, qy = P(v); b += text(qx + dx, qy + dy, lab, 11, col, anc, '600')
# comparison on the right
X0 = 452
def block(y, col, title, lines):
    out = f'<rect x="{X0 - 14}" y="{y - 18}" width="3" height="{20 + 17*len(lines)}" fill="{col}"/>' + text(X0, y, title, 13, col, 'start', '600')
    for k, ln in enumerate(lines):
        out += text(X0, y + 20 + 17*k, ln, 11, FG, 'start')
    return out
b += block(84, SUN, 'Inertial frame (ECI, J2000)', ['X towards the vernal equinox, Z north', 'axes fixed with respect to the stars', 'Newton\'s laws hold as written', 'a, e, i, Ω, ω are constant here', '(two-body problem): only θ moves'])
b += block(226, RED, 'Earth-fixed frame (ECEF)', ['x through the Greenwich meridian, z north', 'turns with the Earth, 23 h 56 min a turn', 'adds Coriolis and centrifugal terms', 'latitude, longitude, ground stations,', 'ground tracks, gravity field'])
b += text(X0, 372, 'From one to the other, a rotation about Z:', 11, MUTED, 'start')
b += text(X0, 394, 'r<tspan font-size="9" dy="3">ECEF</tspan><tspan dy="-3"> = R</tspan><tspan font-size="9" dy="3">3</tspan><tspan dy="-3">(θ</tspan><tspan font-size="9" dy="3">G</tspan><tspan dy="-3">) r</tspan><tspan font-size="9" dy="3">ECI</tspan>', 13, FG, 'start', '600')
b += text(X0, 414, 'θ<tspan font-size="9" dy="3">G</tspan><tspan dy="-3"> grows by 360° every sidereal day</tspan>', 11, MUTED, 'start')
b += text(W/2, H - 14, 'Shown at a Greenwich sidereal angle of 40°. The gold axes stay put while the Earth and the red axes turn underneath.', 11)
svg('frames.svg', W, H, b, 'The Earth with two sets of axes sharing the north-pole Z axis: the inertial X axis towards the vernal equinox and the Earth-fixed x axis through the Greenwich meridian, separated by the Greenwich sidereal angle')

# ---------- 3. Anomalies: true, eccentric, mean ----------
W, H = 680, 430
b = arrow_defs() + text(W/2, 26, 'Three ways to measure the position along the orbit', 14, FG, weight='600')
a, e = 160, 0.6
bb = a*math.sqrt(1-e*e)
cx, cy = 260, 220
fx = cx + a*e
b += f'<circle cx="{cx}" cy="{cy}" r="{a}" fill="none" stroke="{MUTED}" stroke-dasharray="4 4"/>'
b += text(cx - a*0.72, cy - a*0.78, 'auxiliary circle', 11, MUTED)
b += f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{bb:.1f}" fill="none" stroke="{FG}" stroke-width="2"/>'
b += f'<line x1="{cx - a - 10}" y1="{cy}" x2="{cx + a + 10}" y2="{cy}" stroke="{MUTED}" stroke-width=".8"/>'
E = math.radians(70)
sx, sy = cx + a*math.cos(E), cy - bb*math.sin(E)
qx, qy = cx + a*math.cos(E), cy - a*math.sin(E)
th = 2*math.atan(math.sqrt((1+e)/(1-e))*math.tan(E/2))
b += f'<line x1="{sx:.1f}" y1="{cy}" x2="{qx:.1f}" y2="{qy:.1f}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
b += f'<line x1="{cx}" y1="{cy}" x2="{qx:.1f}" y2="{qy:.1f}" stroke="{ACC}" stroke-width="1.5"/>'
b += f'<line x1="{fx:.1f}" y1="{cy}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{RED}" stroke-width="1.5"/>'
# arcs
ea_pts = [(cx + 34*math.cos(t), cy - 34*math.sin(t)) for t in np.linspace(0, E, 30)]
b += f'<polyline points="{pts(ea_pts)}" fill="none" stroke="{ACC}" stroke-width="2"/>' + text(cx + 44*math.cos(E/2) + 4, cy - 44*math.sin(E/2) + 4, 'E', 15, ACC, 'middle', '600', True)
th_pts = [(fx + 26*math.cos(t), cy - 26*math.sin(t)) for t in np.linspace(0, th, 30)]
b += f'<polyline points="{pts(th_pts)}" fill="none" stroke="{RED}" stroke-width="2"/>' + text(fx + 36*math.cos(th/2) + 4, cy - 36*math.sin(th/2), 'θ', 15, RED, 'middle', '600', True)
b += f'<circle cx="{cx}" cy="{cy}" r="3" fill="{MUTED}"/>' + text(cx, cy + 16, 'centre', 10)
b += f'<circle cx="{fx:.1f}" cy="{cy}" r="8" fill="#38bdf8"/>' + text(fx, cy + 24, 'Earth', 11, ACC)
b += f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="4" fill="{ACC}"/>'
b += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="6" fill="{RED}"/>' + text(sx + 10, sy + 4, 'satellite', 11, RED, 'start')
b += text(470, 120, 'θ  true anomaly', 12, RED, 'start') + text(470, 136, 'the real angle', 10, MUTED, 'start')
b += text(470, 166, 'E  eccentric anomaly', 12, ACC, 'start') + text(470, 182, 'a geometric helper', 10, MUTED, 'start')
b += text(470, 212, 'M  mean anomaly', 12, SUN, 'start') + text(470, 228, 'grows uniformly in time', 10, MUTED, 'start')
b += text(W/2, H - 12, 'Kepler\'s equation links them: M = E − e sin E', 12, SUN)
svg('anomalies.svg', W, H, b, 'Construction of the eccentric anomaly with the auxiliary circle, compared with the true anomaly measured from the Earth')

# ---------- 4. Gallery of real orbits, to scale ----------
W, H = 660, 520
b = arrow_defs() + text(W/2, 26, 'Four real orbits, drawn to scale', 14, FG, weight='600')
RE = 6378.0
sc = 175/42164
cx, cy = 330, 260
gaz, gel = math.radians(30), math.radians(18)
GR = np.array([-math.sin(gaz), math.cos(gaz), 0]); GU = np.array([-math.sin(gel)*math.cos(gaz), -math.sin(gel)*math.sin(gaz), math.cos(gel)])
def side(a, e, i_deg, w_deg, col, O_deg=0, dash=''):
    i, w, O = math.radians(i_deg), math.radians(w_deg), math.radians(O_deg)
    Qg = R3(O) @ R1(i) @ R3(w)
    out = []
    for k in range(361):
        th = k/360*2*math.pi
        r = a*(1-e*e)/(1+e*math.cos(th))
        v = Qg @ np.array([r*math.cos(th), r*math.sin(th), 0])
        out.append((cx + sc*float(GR @ v), cy - sc*float(GU @ v)))
    return f'<polyline points="{pts(out)}" fill="none" stroke="{col}" stroke-width="2"{dash}/>'

b += side(42164, 0, 0, 0, SUN)
b += side(26560, 0.01, 55, 0, GRN, 200)
b += side(26600, 0.74, 63.4, 270, RED, 120)
b += side(6795, 0.0005, 51.6, 0, ACC, 90)
b += f'<circle cx="{cx}" cy="{cy}" r="{RE*sc:.1f}" fill="#1e3a5f" stroke="{ACC}" stroke-width="1" fill-opacity=".85"/>' + side(6795, 0.0005, 51.6, 0, ACC, 90)
leg = [(ACC, 'ISS', 'a 6 795 km · e 0.0005 · i 51.6° · 93 min'),
       (GRN, 'GPS', 'a 26 560 km · e 0.01 · i 55° · 12 h'),
       (RED, 'Molniya', 'a 26 600 km · e 0.74 · i 63.4° · ω 270° · 12 h'),
       (SUN, 'GEO', 'a 42 164 km · e 0 · i 0° · 23 h 56 min')]
for k, (c, n, d) in enumerate(leg):
    y = H - 84 + k*18
    b += f'<line x1="24" y1="{y - 4}" x2="42" y2="{y - 4}" stroke="{c}" stroke-width="3"/>' + text(50, y, n, 12, c, 'start', '600') + text(118, y, d, 11, FG, 'start')
svg('gallery.svg', W, H, b, 'ISS, GPS, Molniya and geostationary orbits drawn to scale around the Earth')
print('ok')
