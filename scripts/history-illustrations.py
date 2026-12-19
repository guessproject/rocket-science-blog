import math, sys, os
OUT = sys.argv[1]
BG = '#0b1020'; FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRN='#86efac'
FONT = 'font-family="system-ui, sans-serif"'

def svg(name, w, h, body, label):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">\n<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{body}\n</svg>\n'
    open(os.path.join(OUT, name), 'w').write(s)

def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400'):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{t}</text>'

def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)

# 1. Timeline
events = [(150, 'c. 150', 'Ptolemy', 'Almagest'), (1543, '1543', 'Copernicus', 'De revolutionibus'),
          (1610, '1610', 'Galileo', 'Sidereus Nuncius'), (1609, '1609–1619', 'Kepler', 'Three laws'),
          (1687, '1687', 'Newton', 'Principia'), (1957, '1957', 'Sputnik 1', 'First satellite')]
# place evenly (time is not to scale, the gap is huge)
order = [events[0], events[1], events[3], events[2], events[4], events[5]]
W, H = 760, 170
b = f'<line x1="40" y1="80" x2="720" y2="80" stroke="{MUTED}" stroke-width="2"/>'
for i, (yr, ylab, who, what) in enumerate(order):
    x = 70 + i * 124
    col = SUN if who.startswith('Sputnik') else ACC
    b += f'<circle cx="{x}" cy="80" r="7" fill="{col}"/>'
    b += text(x, 55, ylab, 13, FG, weight='600')
    b += text(x, 108, who, 14, FG, weight='600')
    b += text(x, 127, what, 12)
b += f'<line x1="120" y1="72" x2="128" y2="88" stroke="{MUTED}" stroke-width="2"/><line x1="126" y1="72" x2="134" y2="88" stroke="{MUTED}" stroke-width="2"/>'
b += text(380, 158, 'Not to scale: almost 1 400 years separate Ptolemy and Copernicus', 11)
svg('timeline.svg', W, H, b, 'Timeline from Ptolemy to Sputnik')

# 2. Ptolemy: deferent + epicycle + resulting loop path
W, H = 520, 420
cx, cy = 260, 215
R, r = 130, 30
b = ''
b += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{MUTED}" stroke-dasharray="5 4"/>'
# planet path: deferent angle t, epicycle angle k*t (relative), loops
path = []
for i in range(0, 1441):
    t = i / 1440 * 2 * math.pi
    x = cx + R * math.cos(t) + r * math.cos(7 * t)
    y = cy - R * math.sin(t) - r * math.sin(7 * t)
    path.append((x, y))
b += f'<polyline points="{pts(path)}" fill="none" stroke="{RED}" stroke-width="1.6" opacity=".85"/>'
t0 = math.radians(35)
ex, ey = cx + R * math.cos(t0), cy - R * math.sin(t0)
b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{r}" fill="none" stroke="{ACC}" stroke-width="2"/>'
b += f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{MUTED}" stroke-width="1"/>'
px, py = ex + r * math.cos(7 * t0), ey - r * math.sin(7 * t0)
b += f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="{ACC}" stroke-width="1"/>'
b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{RED}"/>'
b += f'<circle cx="{cx}" cy="{cy}" r="16" fill="#1e3a5f" stroke="{ACC}" stroke-width="2"/>'
b += text(cx, cy + 36, 'Earth', 13, FG)
b += text(ex + 36, ey - 30, 'epicycle', 13, ACC, 'start')
b += text(cx - R + 8, cy + R + 22, 'deferent', 13, MUTED, 'start')
b += text(px - 10, py + 18, 'planet', 12, RED, 'start')
b += text(cx, 26, 'Ptolemy: circles on circles around a still Earth', 14, FG, weight='600')
b += text(cx, H - 12, 'Red: the path the planet traces. Each small loop is a retrograde motion.', 11)
svg('ptolemy.svg', W, H, b, 'Ptolemaic model: planet on an epicycle carried by a deferent around the Earth, tracing loops')

# 3. Copernicus: heliocentric system
W, H = 520, 440
cx, cy = 260, 230
planets = [('Mercury', 30, '#c4b5a5'), ('Venus', 52, '#fde68a'), ('Earth', 76, ACC), ('Mars', 104, RED), ('Jupiter', 150, '#fdba74'), ('Saturn', 190, '#fcd34d')]
b = ''
angles = [20, 140, 250, 330, 200, 60]
for (n, rr, c), a in zip(planets, angles):
    b += f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{MUTED}" stroke-width="1" opacity=".7"/>'
    x, y = cx + rr * math.cos(math.radians(a)), cy - rr * math.sin(math.radians(a))
    b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5 if n not in ("Jupiter","Saturn") else 8}" fill="{c}"/>'
    b += text(x + 10, y - 8, n, 12, FG, 'start')
    if n == 'Earth':
        mx, my = x + 12 * math.cos(1), y - 12 * math.sin(1)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="{MUTED}" stroke-width=".7"/><circle cx="{mx:.1f}" cy="{my:.1f}" r="2.5" fill="{FG}"/>'
b += f'<circle cx="{cx}" cy="{cy}" r="14" fill="{SUN}"/>'
b += text(cx, cy + 32, 'Sun', 13, SUN)
b += text(cx, 24, 'Copernicus (1543): the Sun at the centre, the Earth one planet among others', 14, FG, weight='600')
b += text(cx, H - 10, 'Orbit sizes not to scale. Copernicus kept circular orbits, so he still needed some small epicycles.', 11)
svg('copernicus.svg', W, H, b, 'Copernican heliocentric system with six planets on circles around the Sun')

# 4. Retrograde motion explained heliocentrically
W, H = 560, 400
sx, sy = 170, 200
rE, rM = 70, 120
b = ''
b += f'<circle cx="{sx}" cy="{sy}" r="{rE}" fill="none" stroke="{ACC}" stroke-dasharray="4 4" opacity=".7"/>'
b += f'<circle cx="{sx}" cy="{sy}" r="{rM}" fill="none" stroke="{RED}" stroke-dasharray="4 4" opacity=".7"/>'
b += f'<circle cx="{sx}" cy="{sy}" r="10" fill="{SUN}"/>'
skyX = 480
proj = []
nE = 7
TE, TM = 1.0, 1.88
for k in range(nE):
    t = (k - 3) * 0.06
    aE = 2 * math.pi * t / TE
    aM = 2 * math.pi * t / TM
    ex, ey = sx + rE * math.cos(aE), sy - rE * math.sin(aE)
    mx, my = sx + rM * math.cos(aM), sy - rM * math.sin(aM)
    ang = math.atan2(-(my - ey), mx - ex)  # apparent direction of Mars
    proj.append(sy - 900 * math.tan(ang))
    L = 1.6
    b += f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{ex + L*(mx-ex):.1f}" y2="{ey + L*(my-ey):.1f}" stroke="{MUTED}" stroke-width=".8" opacity=".6"/>'
    b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{ACC}"/>' + text(ex - 9, ey + 4, str(k + 1), 10, ACC, 'end')
    b += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="4" fill="{RED}"/>' + text(mx + 8, my + 4, str(k + 1), 10, RED, 'start')
b += f'<rect x="{skyX-55}" y="55" width="110" height="300" rx="8" fill="#0b1020" stroke="{MUTED}" stroke-width=".6"/>'
for (stx, sty) in [(440,80),(500,120),(455,200),(515,260),(445,320),(505,340),(470,150)]:
    b += f'<circle cx="{stx}" cy="{sty}" r="1.2" fill="{FG}" opacity=".7"/>'
sky = [(skyX - 36 + 12 * k, yy) for k, yy in enumerate(proj)]
b += f'<polyline points="{pts(sky)}" fill="none" stroke="{RED}" stroke-width="1.2" opacity=".6"/>'
for k, yy in enumerate(proj):
    b += f'<circle cx="{skyX - 36 + 12*k}" cy="{yy:.1f}" r="3.5" fill="{RED}"/>' + text(skyX - 36 + 12*k + (8 if k in (2,3,4) else -6), yy + (4 if k in (2,3,4) else -6), str(k + 1), 10, RED, 'start' if k in (2,3,4) else 'end')
b += text(skyX, 30, 'Mars seen from Earth', 11, FG) + text(skyX, 44, 'against the stars', 11, FG) + text(skyX, 372, 'backwards from 3 to 5', 10, RED)
b += text(sx - rE + 26, sy + 4, 'Earth', 11, ACC) + text(sx - rM + 22, sy + 4, 'Mars', 11, RED)
b += text(W / 2, H - 12, 'Earth (inner, faster) overtakes Mars: for a while Mars seems to move backwards in the sky.', 11)
svg('retrograde.svg', W, H, b, 'Heliocentric explanation of retrograde motion: lines of sight from Earth to Mars projected on the sky')

# 5. Galileo: Jupiter's moons (nightly sketches) + Venus phases
W, H = 560, 380
b = text(W/2, 26, 'Galileo (1610): what the telescope showed', 14, FG, weight='600')
b += text(140, 56, 'Jupiter and its four moons, night after night', 12, FG)
import random
random.seed(4)
periods = [1.77, 3.55, 7.15, 16.69]; amps = [22, 35, 56, 98]; ph = [0.3, 1.8, 4.0, 2.2]
for n in range(6):
    y = 84 + n * 30
    b += text(18, y + 4, f'night {n+1}', 10, MUTED, 'start')
    b += f'<circle cx="150" cy="{y}" r="7" fill="#fdba74"/>'
    for P, A, p0 in zip(periods, amps, ph):
        x = 150 + A * 0.95 * math.cos(2 * math.pi * n / P + p0)
        b += f'<circle cx="{x:.1f}" cy="{y}" r="2.6" fill="{FG}"/>'
b += text(140, 280, 'Moons that orbit Jupiter, not the Earth:', 11) + text(140, 295, 'not everything circles us.', 11)
# Venus phases
b += text(420, 56, 'The phases of Venus', 12, FG)
phases = [(0.15, 34), (0.35, 26), (0.55, 18), (0.8, 13), (0.97, 10)]
y0 = 80
for i, (f, rad) in enumerate(phases):
    cxv, cyv = 420, y0 + i * 46 + (0 if i == 0 else 10)
    if i == 0: cyv = 110
    else: cyv = 110 + sum(phases[j][1] + phases[j+1][1] + 8 for j in range(i))
    # lit fraction f: lit on right side. terminator ellipse with rx = rad*|1-2f|
    rx = rad * abs(1 - 2 * f)
    sweep = 1 if f > 0.5 else 0
    d = f'M {cxv} {cyv-rad} A {rad} {rad} 0 0 1 {cxv} {cyv+rad} A {rx:.1f} {rad} 0 0 {sweep} {cxv} {cyv-rad} Z'
    b += f'<circle cx="{cxv}" cy="{cyv}" r="{rad}" fill="#1f2937"/>'
    b += f'<path d="{d}" fill="#fde68a"/>'
b += text(495, 118, 'crescent:', 10, MUTED, 'start') + text(495, 131, 'large, close', 10, MUTED, 'start')
b += text(495, 312, 'nearly full:', 10, MUTED, 'start') + text(495, 325, 'small, far', 10, MUTED, 'start')
b += text(W/2, H - 10, 'A full cycle of phases with changing size only works if Venus goes around the Sun.', 11)
svg('galileo.svg', W, H, b, "Galileo's observations: Jupiter's four moons changing position each night, and the phases of Venus")

# 6. Kepler: ellipse + equal areas
W, H = 540, 400
a, e = 170, 0.6
bb = a * math.sqrt(1 - e * e)
cx, cy = 270, 200
fx = cx + a * e  # Sun at right focus
def kep(M):
    E = M
    for _ in range(50): E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x = a * (math.cos(E) - e); y = bb * math.sin(E)
    return fx + x, cy - y
b = text(W/2, 26, 'Kepler: ellipses, with the Sun at one focus', 14, FG, weight='600')
for (M0, M1, col) in [(-0.35, 0.35, SUN), (math.pi - 0.35, math.pi + 0.35, ACC)]:
    p = [(fx, cy)] + [kep(M0 + (M1 - M0) * i / 60) for i in range(61)]
    b += f'<polygon points="{pts(p)}" fill="{col}" opacity=".35" stroke="{col}" stroke-width="1"/>'
b += f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{bb:.1f}" fill="none" stroke="{FG}" stroke-width="2"/>'
b += f'<circle cx="{fx}" cy="{cy}" r="10" fill="{SUN}"/>' + text(fx, cy + 28, 'Sun', 12, SUN)
b += f'<circle cx="{cx - a*e}" cy="{cy}" r="3" fill="{MUTED}"/>' + text(cx - a*e, cy + 18, 'empty focus', 10)
b += text(fx + 10, cy - bb + 10, 'fast near the Sun', 11, SUN, 'start')
b += text(cx - a + 10, cy - bb - 6, 'slow far away', 11, ACC, 'start')
b += text(W/2, H - 28, 'The two shaded areas are equal: the planet sweeps them in the same time (second law).', 11)
b += text(W/2, H - 12, 'Third law: the square of the period is proportional to the cube of the orbit size.', 11)
svg('kepler.svg', W, H, b, "Kepler's first and second laws: elliptical orbit with the Sun at a focus and equal areas swept in equal times")

# 7. Newton: apple and Moon
W, H = 600, 300
ex, ey, Re = 90, 170, 40
mx = 520
b = text(W/2, 26, "Newton: the same force pulls the apple and the Moon", 14, FG, weight='600')
b += f'<circle cx="{ex}" cy="{ey}" r="{Re}" fill="#1e3a5f" stroke="{ACC}" stroke-width="2"/>' + text(ex, ey + Re + 20, 'Earth', 12, ACC)
b += f'<line x1="{ex}" y1="{ey-Re}" x2="{ex}" y2="{ey-Re-22}" stroke="#a16207" stroke-width="3"/><circle cx="{ex}" cy="{ey-Re-30}" r="11" fill="#22c55e" opacity=".8"/><circle cx="{ex+10}" cy="{ey-Re-22}" r="4" fill="{RED}"/>'
b += f'<line x1="{ex+10}" y1="{ey-Re-16}" x2="{ex+10}" y2="{ey-Re-4}" stroke="{RED}" stroke-width="1.5" marker-end="url(#ar)"/>'
b += '<defs><marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#f87171"/></marker></defs>'
b += text(ex + 18, ey - Re - 40, 'falls 4.9 m', 11, RED, 'start') + text(ex + 18, ey - Re - 27, 'in the first second', 11, RED, 'start')
# Moon arc
R = mx - ex
arc = [(ex + R * math.cos(t), ey - R * math.sin(t)) for t in [i/100*0.5 - 0.25 for i in range(101)]]
b += f'<polyline points="{pts(arc)}" fill="none" stroke="{MUTED}" stroke-dasharray="4 4"/>'
b += f'<line x1="{mx}" y1="{ey}" x2="{mx}" y2="{ey-90}" stroke="{FG}" stroke-width="1.2" opacity=".6"/>' + text(mx + 6, ey - 94, 'straight line', 10, MUTED, 'start') + text(mx + 6, ey - 81, '(no gravity)', 10, MUTED, 'start')
b += f'<circle cx="{mx}" cy="{ey}" r="12" fill="#d1d5db"/>' + text(mx, ey + 30, 'Moon', 12, FG)
b += f'<line x1="{ex+Re+6}" y1="{ey+60}" x2="{mx-6}" y2="{ey+60}" stroke="{MUTED}" marker-start="url(#ar2)" marker-end="url(#ar2)"/>'
b += '<defs><marker id="ar2" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#9aa4bf"/></marker></defs>'
b += text((ex + mx) / 2, ey + 54, 'about 60 Earth radii', 11)
b += text(mx - 20, ey - 30, 'falls 1.4 mm', 11, SUN, 'end') + text(mx - 20, ey - 17, 'per second', 11, SUN, 'end')
b += text(W/2, H - 12, '60 times further away, 60 × 60 = 3 600 times weaker: gravity falls off with the square of distance.', 11)
svg('newton.svg', W, H, b, "Newton's Moon test: an apple falls 4.9 m in one second while the Moon, 60 Earth radii away, falls 1.4 mm")
print('done')

# 8. Newton's cannon (from the Principia's "System of the World"): trajectories computed as two-body orbits
W, H = 560, 480
cx, cy, RE = 300, 235, 78
h0 = 52                                   # mountain height, very exaggerated
b = text(W/2, 28, "Newton's cannon: the faster the shot, the further it falls", 14, FG, weight='600')
b += f'<circle cx="{cx}" cy="{cy}" r="{RE}" fill="#1e3a5f" stroke="{ACC}" stroke-width="2"/>'
b += f'<polygon points="{cx-30},{cy-RE+8} {cx+30},{cy-RE+8} {cx},{cy-RE-h0}" fill="{MUTED}"/>'
b += f'<rect x="{cx-9}" y="{cy-RE-h0-6}" width="18" height="7" rx="2" fill="{FG}"/>'
r0 = RE + h0
vc = 1.0                                  # GM = r0 * vc^2
GM = r0
def shot(f, maxt=40):
    x, y, vx, vy = 0.0, r0, f*vc, 0.0       # start on top, moving right (clockwise on screen)
    p = [(cx + x, cy - y)]; dt = 0.1
    for _ in range(int(maxt/dt)):
        def acc(x, y):
            r3 = (x*x + y*y) ** 1.5; return -GM*x/r3, -GM*y/r3
        ax, ay = acc(x, y)
        vx += ax*dt/2; vy += ay*dt/2; x += vx*dt; y += vy*dt
        ax, ay = acc(x, y); vx += ax*dt/2; vy += ay*dt/2
        p.append((cx + x, cy - y))
        if math.hypot(x, y) < RE: break
        if len(p) > 800 and math.hypot(p[-1][0]-p[0][0], p[-1][1]-p[0][1]) < 1.0: break
    return p
cols = ['#f87171', '#fb923c', SUN, GRN, '#c4b5fd']
labels = ['slow: lands nearby', 'faster: lands further', 'faster still', 'fast enough: circular orbit', 'even faster: ellipse']
for f, col in zip([0.45, 0.62, 0.8, 1.0, 1.08], cols):
    p = shot(f, 1500)
    b += f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="2.2"/>'
    if f < 1:
        b += f'<circle cx="{p[-1][0]:.1f}" cy="{p[-1][1]:.1f}" r="3.5" fill="{col}"/>'
lx, ly = 24, 62
for i, (col, lab) in enumerate(zip(cols, labels)):
    b += f'<line x1="{lx}" y1="{ly+18*i}" x2="{lx+20}" y2="{ly+18*i}" stroke="{col}" stroke-width="2.5"/>' + text(lx + 28, ly + 18*i + 4, lab, 11, FG, 'start')
b += text(W/2, H - 14, 'Mountain height exaggerated. Each path is a real two-body trajectory.', 11)
svg('cannon.svg', W, H, b, "Newton's cannon: shots fired horizontally from a mountain at increasing speed land further and further away, until the fastest goes all the way around the Earth in a circular orbit, and a faster one follows an ellipse")
