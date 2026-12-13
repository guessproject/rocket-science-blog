"""Generate the SVG illustrations for the non-spherical Earth / J2 article.
Usage: python3 scripts/j2-illustrations.py src/assets/j2"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'   # validated categorical slots (dark surface)
FONT = 'font-family="Inter, system-ui, sans-serif"'
mu, Re, J2 = 398600.4418, 6378.137, 1.08263e-3

def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{body}\n</svg>\n')

def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'

def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)

# ---------- 1. Sphere, ellipsoid, latitudes (flattening exaggerated) ----------
W, H = 600, 390
b = text(W/2, 26, 'Sphere vs ellipsoid (flattening exaggerated 30 times)', 14, FG, weight='600')
cx, cy, A = 210, 190, 125
f = 30 / 298.257
B = A * (1 - f)
b += f'<circle cx="{cx}" cy="{cy}" r="{A}" fill="none" stroke="{MUTED}" stroke-dasharray="5 4"/>'
b += f'<ellipse cx="{cx}" cy="{cy}" rx="{A}" ry="{B:.1f}" fill="#1e3a5f" fill-opacity=".6" stroke="{ACC}" stroke-width="2"/>'
b += f'<line x1="{cx}" y1="{cy}" x2="{cx + A}" y2="{cy}" stroke="{FG}" stroke-width="1.2"/>' + text(cx + A/2, cy + 16, 'a  equatorial radius', 11, FG)
b += f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - B:.1f}" stroke="{FG}" stroke-width="1.2"/>' + text(cx - 6, cy - B/2, 'b', 12, FG, 'end', italic=True)
# point on ellipsoid, geocentric vs geodetic latitude
t = math.radians(50)
px, py = A*math.cos(t), B*math.sin(t)
X, Y = cx + px, cy - py
b += f'<line x1="{cx}" y1="{cy}" x2="{X:.1f}" y2="{Y:.1f}" stroke="{S1}" stroke-width="2"/>'
nx, ny = px / A**2, py / B**2; nn = math.hypot(nx, ny); nx, ny = nx/nn, ny/nn
# normal line back to the polar axis... extend to the equatorial axis crossing
s = py / ny
b += f'<line x1="{X + 30*nx:.1f}" y1="{Y - 30*ny:.1f}" x2="{X - s*nx:.1f}" y2="{cy}" stroke="{S2}" stroke-width="2"/>'
b += f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="4" fill="{FG}"/>'
b += text(380, 150, 'geocentric latitude', 12, S1, 'start', '600') + text(380, 166, 'angle of the line from the centre', 11, FG, 'start')
b += text(380, 200, 'geodetic latitude', 12, S2, 'start', '600') + text(380, 216, 'angle of the local vertical', 11, FG, 'start')
b += text(380, 232, '(used on maps and by GPS)', 11, FG, 'start')
b += text(W/2, H - 30, 'Real Earth (WGS 84): a = 6 378.137 km, b = 6 356.752 km, a 21 km difference.', 11, FG)
b += text(W/2, H - 14, 'Dashed: a sphere of radius a.', 11, MUTED)
svg('ellipsoid.svg', W, H, b, 'A sphere and an oblate ellipsoid with equatorial radius a and polar radius b, showing geocentric and geodetic latitude')

# ---------- 2. Zonal, sectorial, tesseral harmonics on a sphere ----------
def legendre(l, m, x):
    # unnormalised associated Legendre P_lm(x), recursion
    pmm = 1.0
    if m > 0:
        somx2 = math.sqrt(max(0.0, 1 - x*x)); fact = 1.0
        for _ in range(m):
            pmm *= -fact * somx2; fact += 2
    if l == m: return pmm
    pmmp1 = x * (2*m + 1) * pmm
    if l == m + 1: return pmmp1
    for ll in range(m + 2, l + 1):
        pll = (x*(2*ll - 1)*pmmp1 - (ll + m - 1)*pmm) / (ll - m)
        pmm, pmmp1 = pmmp1, pll
    return pmmp1

def globe(cx, cy, R, l, m, title, sub):
    tilt = math.radians(20)
    out = f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#0b1020"/>'
    dlat, dlon = 6, 6
    for la in range(-90, 90, dlat):
        for lo in range(-180, 180, dlon):
            latc, lonc = math.radians(la + dlat/2), math.radians(lo + dlon/2)
            v = legendre(l, m, math.sin(latc)) * math.cos(m*lonc)
            col = S2 if v > 0 else S1
            poly = []; vis = True
            for (a_, o_) in [(la, lo), (la, lo + dlon), (la + dlat, lo + dlon), (la + dlat, lo)]:
                a_, o_ = math.radians(a_), math.radians(o_)
                x, y, z = math.cos(a_)*math.sin(o_), math.sin(a_), math.cos(a_)*math.cos(o_)
                y2 = y*math.cos(tilt) - z*math.sin(tilt); z2 = y*math.sin(tilt) + z*math.cos(tilt)
                if z2 < -0.02: vis = False
                poly.append((cx + R*x, cy - R*y2))
            if vis:
                out += f'<polygon points="{pts(poly)}" fill="{col}" fill-opacity=".85" stroke="#121a33" stroke-width=".3"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{FG}" stroke-width="1"/>'
    out += text(cx, cy + R + 24, title, 13, FG, weight='600') + text(cx, cy + R + 41, sub, 11, MUTED)
    return out

W, H = 640, 300
b = text(W/2, 26, 'Three families of gravity harmonics', 14, FG, weight='600')
b += globe(115, 135, 80, 4, 0, 'Zonal (m = 0)', 'bands of latitude')
b += globe(320, 135, 80, 4, 4, 'Sectorial (l = m)', 'slices of longitude')
b += globe(525, 135, 80, 6, 3, 'Tesseral', 'a checkerboard')
b += f'<rect x="200" y="{H-30}" width="12" height="12" rx="2" fill="{S2}"/>' + text(218, H-20, 'potential above average', 11, FG, 'start')
b += f'<rect x="380" y="{H-30}" width="12" height="12" rx="2" fill="{S1}"/>' + text(398, H-20, 'potential below average', 11, FG, 'start')
svg('harmonics.svg', W, H, b, 'Three spheres coloured by zonal, sectorial and tesseral spherical harmonics')

# ---------- line chart helper ----------
def chart(name, title, ylabel, ydom, yticks, series, hline=None, vlines=(), note='', label=''):
    W, H = 640, 380
    L, R_, T, B_ = 70, 140, 50, 56
    pw, ph = W - L - R_, H - T - B_
    X = lambda i: L + pw * i / 180
    Y = lambda v: T + ph * (ydom[1] - v) / (ydom[1] - ydom[0])
    b = text(W/2, 26, title, 14, FG, weight='600')
    for yt in yticks:
        b += f'<line x1="{L}" y1="{Y(yt):.1f}" x2="{L+pw}" y2="{Y(yt):.1f}" stroke="{GRID}" stroke-width="1"/>' + text(L - 8, Y(yt) + 4, f'{yt:g}', 11, MUTED, 'end')
    b += f'<line x1="{L}" y1="{Y(0):.1f}" x2="{L+pw}" y2="{Y(0):.1f}" stroke="{MUTED}" stroke-width="1"/>'
    for xt in range(0, 181, 30):
        b += text(X(xt), T + ph + 18, f'{xt}°', 11, MUTED)
    b += text(L + pw/2, H - 14, 'inclination i', 12, FG)
    b += f'<text x="18" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 18 {T + ph/2})">{ylabel}</text>'
    for xv, lab in vlines:
        b += f'<line x1="{X(xv):.1f}" y1="{T}" x2="{X(xv):.1f}" y2="{T+ph}" stroke="{MUTED}" stroke-dasharray="3 4"/>' + text(X(xv), T - 6, lab, 11, FG)
    if hline:
        v, lab = hline
        b += f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="{SUN}" stroke-width="1.5" stroke-dasharray="6 4"/>' + text(L + pw + 8, Y(v) + 4, lab, 11, FG, 'start')
    for col, lab, f in series:
        p = [(X(i), Y(max(ydom[0], min(ydom[1], f(i))))) for i in np.linspace(0, 180, 361)]
        b += f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>'
        ye = f(180) if name.startswith('nodal') else f(0)
        xe = X(180) + 8 if name.startswith('nodal') else X(0)
        if name.startswith('nodal'):
            b += f'<circle cx="{X(180):.1f}" cy="{Y(ye):.1f}" r="3" fill="{col}"/>' + text(xe, Y(ye) + 4, lab, 11, FG, 'start')
    if note: b += text(W/2, H - 34 + 0, '', 1)
    svg(name, W, H, b, label)

def node_rate(h, i):
    a = Re + h; n = math.sqrt(mu/a**3)
    return math.degrees(-1.5*J2*(Re/a)**2*n*math.cos(math.radians(i))) * 86400
def apse_rate(h, i):
    a = Re + h; n = math.sqrt(mu/a**3)
    return math.degrees(1.5*J2*(Re/a)**2*n*(2 - 2.5*math.sin(math.radians(i))**2)) * 86400

alts = [(S1, '400 km', 400), (S2, '800 km', 800), (S3, '1 500 km', 1500)]
chart('nodal.svg', 'Nodal regression: how fast the orbit plane turns', 'dΩ/dt  (degrees per day)', (-8, 8), [-8, -4, 0, 4, 8],
      [(c, l, (lambda i, h=h: node_rate(h, i))) for c, l, h in alts], hline=(0.9856, 'Sun-synchronous'),
      label='Line chart of nodal regression rate versus inclination for circular orbits at 400, 800 and 1500 km; the Sun-synchronous rate of +0.99 degrees per day is marked')

# apsidal chart: labels at the left end
W, H = 640, 380
def apse_chart():
    L, R_, T, B_ = 70, 40, 50, 56
    pw, ph = W - L - R_, H - T - B_
    ydom = (-10, 18)
    X = lambda i: L + pw * i / 180
    Y = lambda v: T + ph * (ydom[1] - v) / (ydom[1] - ydom[0])
    b = text(W/2, 26, 'Apsidal rotation: how fast the ellipse turns in its plane', 14, FG, weight='600')
    for yt in [-10, -5, 0, 5, 10, 15]:
        b += f'<line x1="{L}" y1="{Y(yt):.1f}" x2="{L+pw}" y2="{Y(yt):.1f}" stroke="{GRID}"/>' + text(L - 8, Y(yt) + 4, f'{yt}', 11, MUTED, 'end')
    b += f'<line x1="{L}" y1="{Y(0):.1f}" x2="{L+pw}" y2="{Y(0):.1f}" stroke="{MUTED}"/>'
    for xt in range(0, 181, 30): b += text(X(xt), T + ph + 18, f'{xt}°', 11, MUTED)
    b += text(L + pw/2, H - 14, 'inclination i', 12, FG)
    b += f'<text x="18" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 18 {T + ph/2})">dω/dt  (degrees per day)</text>'
    for xv in (63.43, 116.57):
        b += f'<line x1="{X(xv):.1f}" y1="{T}" x2="{X(xv):.1f}" y2="{T+ph}" stroke="{SUN}" stroke-dasharray="5 4"/>' + text(X(xv), T - 6, f'{xv}°', 11, FG)
    b += text(X(90), T + 16, 'critical inclinations: the ellipse stays put', 11, FG)
    for col, lab, h in alts:
        p = [(X(i), Y(apse_rate(h, i))) for i in np.linspace(0, 180, 361)]
        b += f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="2"/>'
    # direct labels near i = 20°
    for k, (col, lab, h) in enumerate(alts):
        yv = apse_rate(h, 20)
        b += f'<circle cx="{X(20):.1f}" cy="{Y(yv):.1f}" r="3" fill="{col}"/>' + text(X(20) + 8, Y(yv) - 6, lab, 11, FG, 'start')
    svg('apsidal.svg', W, H, b, 'Line chart of apsidal rotation rate versus inclination at 400, 800 and 1500 km; it crosses zero at 63.43 and 116.57 degrees')
apse_chart()

# ---------- 5. Sun-synchronous orbit around the year ----------
W, H = 620, 540
b = text(W/2, 26, 'A Sun-synchronous orbit keeps the same angle to the Sun all year', 14, FG, weight='600')
cx, cy, Ro = 310, 262, 135
b += f'<circle cx="{cx}" cy="{cy}" r="{Ro}" fill="none" stroke="{MUTED}" stroke-dasharray="3 5"/>'
b += f'<circle cx="{cx}" cy="{cy}" r="20" fill="{SUN}"/>' + text(cx, cy + 38, 'Sun', 11, SUN)
fixed = None
for k, lab in enumerate(['March', 'June', 'September', 'December']):
    ang = math.radians(-90 + 90*k)
    ex, ey = cx + Ro*math.cos(ang), cy - Ro*math.sin(ang)
    dsun = math.atan2(-(cy - ey), cx - ex)
    pa = dsun + math.radians(60)
    if fixed is None: fixed = pa
    L = 34
    for a_, col, w_, dash in [(fixed, S1, 2, ' stroke-dasharray="4 3"'), (pa, S2, 3, '')]:
        b += f'<line x1="{ex - L*math.cos(a_):.1f}" y1="{ey + L*math.sin(a_):.1f}" x2="{ex + L*math.cos(a_):.1f}" y2="{ey - L*math.sin(a_):.1f}" stroke="{col}" stroke-width="{w_}" stroke-linecap="round"{dash}/>'
    b += f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{ex + 22*math.cos(dsun):.1f}" y2="{ey - 22*math.sin(dsun):.1f}" stroke="{SUN}" stroke-width="1" opacity=".7"/>'
    b += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="9" fill="#1e3a5f" stroke="{ACC}"/>'
    off = 56
    b += text(ex + off*math.cos(ang), ey - off*math.sin(ang) + 4, lab, 11, FG)
b += f'<line x1="30" y1="{H-46}" x2="54" y2="{H-46}" stroke="{S2}" stroke-width="3"/>' + text(62, H-42, 'Sun-synchronous plane: J2 turns it about 0.99° a day, so its angle to the Sun never changes', 11, FG, 'start')
b += f'<line x1="30" y1="{H-24}" x2="54" y2="{H-24}" stroke="{S1}" stroke-width="2" stroke-dasharray="4 3"/>' + text(62, H-20, 'Plane fixed in space: its angle to the Sun drifts through the seasons', 11, FG, 'start')
b += text(W/2, 48, 'Top view, orbit planes seen edge-on (not to scale)', 11, MUTED)
svg('sso.svg', W, H, b, 'Top view of the Earth around the Sun in four seasons; a Sun-synchronous orbit plane rotates to keep the same angle to the Sun while a plane fixed in space does not')
print('ok')
