"""Generate the SVG illustrations for the lunar orbits article.
Usage: python3 scripts/lunar-illustrations.py src/assets/lunar

Data: normalised zonal coefficients of the Moon as listed in the companion notebook
(Astrodynamics/09-Lunar_Orbits.ipynb) and of the Earth from EGM2008; mean lunar orbit
inclination 5.145 deg to the ecliptic, obliquity 23.439 deg, node regression 18.61 years.
"""
import math, os, sys
import numpy as np

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
MOON = '#c9ced8'
SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
FONT = 'font-family="Inter, system-ui, sans-serif"'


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


# ---------- 1. Zonal harmonics: the Moon has no dominant J2 ----------
MOON_C = [-9.0933087157900000E-05, -3.2035914003000000E-06, 3.1973095717200000E-06, -2.1570382068200000E-07,
          3.7657806186600000E-06, 5.6222117872800000E-06, 2.3464996801200000E-06, -3.5550338295600000E-06,
          -9.3114073326600000E-07]
EARTH_C = [-4.841651437908150e-04, 9.571612070934730e-07, 5.399658666389910e-07, 6.867029137366810e-08,
           -1.499557711945390e-07, 9.050451070355730e-08, 4.946972282596540e-08, 2.803238409003200e-08,
           5.333793502867330e-08]
W, H = 660, 420
L, R_, T, B_ = 74, 24, 70, 62
pw, ph = W - L - R_, H - T - B_
lo, hi = -8, -3
Y = lambda v: T + ph*(1 - (math.log10(abs(v)) - lo)/(hi - lo))
b = text(W/2, 28, 'Earth is dominated by its J₂ term; the Moon is not', 14, FG, weight='600')
for e in range(lo, hi + 1):
    b += line((L, Y(10**e)), (L + pw, Y(10**e)), GRID) + text(L - 8, Y(10**e) + 4, '10' + str(e).translate(SUP), 11, MUTED, 'end')
gw = pw/9
for k in range(9):
    x0 = L + k*gw
    for j, (vals, col) in enumerate([(EARTH_C, S1), (MOON_C, MOON)]):
        v = vals[k]; y = Y(v)
        bx = x0 + gw*0.16 + j*gw*0.34
        b += f'<rect x="{bx:.1f}" y="{y:.1f}" width="{gw*0.32:.1f}" height="{T + ph - y:.1f}" fill="{col}" fill-opacity="{0.95 if j else 0.9}"/>'
    b += text(x0 + gw/2, T + ph + 18, f'{k + 2}', 12, FG)
b += text(L + pw/2, H - 16, 'degree of the zonal term (normalised coefficients, absolute values, log scale)', 11.5, MUTED)
for j, (lab, col) in enumerate([('Earth (EGM2008)', S1), ('Moon', MOON)]):
    b += f'<rect x="{L + pw - 150}" y="{T + 4 + 20*j}" width="14" height="12" fill="{col}"/>' + text(L + pw - 130, T + 15 + 20*j, lab, 12, FG, 'start')
r_e = abs(EARTH_C[0]/EARTH_C[1]); r_m = abs(MOON_C[0]/MOON_C[5])
b += text(L + 2.3*gw, T + 18, f'Earth: l = 2 is {r_e:.0f} times l = 3', 11.5, S1, 'start', '600')
b += text(L + 2.3*gw, T + 36, f'Moon: l = 2 is only {r_m:.0f} times l = 7', 11.5, MOON, 'start', '600')
svg('zonals.svg', W, H, b, 'Bar chart of the normalised zonal gravity coefficients of degree 2 to 10, on a log scale: for the Earth the degree-2 term is about 500 times larger than the others, for the Moon only about 16 to 28 times, and degrees 6 and 7 are larger than 3 and 4')

# ---------- 2. Inclination of the Moon's orbit to Earth's equator, 2000-2040 ----------
EPS, IM = math.radians(23.439), math.radians(5.145)
years = np.linspace(2000, 2040, 801)
days = (years - 2000.0)*365.25 - 0.5                     # days since J2000 (approx.)
node = np.radians(125.04452 - 0.0529538083*days)         # mean longitude of the ascending node on the ecliptic
inc = np.degrees(np.arccos(np.cos(EPS)*np.cos(IM) - np.sin(EPS)*np.sin(IM)*np.cos(node)))
W, H = 660, 360
L, R_, T, B_ = 60, 24, 64, 56
pw, ph = W - L - R_, H - T - B_
X = lambda yv: L + pw*(yv - 2000)/40
Yi = lambda v: T + ph*(1 - (v - 16)/(31 - 16))
b = text(W/2, 28, 'The Moon\'s orbit swings between 18.3° and 28.6° from Earth\'s equator every 18.6 years', 14, FG, weight='600')
for v in [18, 20, 22, 24, 26, 28, 30]:
    b += line((L, Yi(v)), (L + pw, Yi(v)), GRID) + text(L - 8, Yi(v) + 4, f'{v}°', 11, MUTED, 'end')
for yv in range(2000, 2041, 5):
    b += text(X(yv), T + ph + 18, f'{yv}', 11, MUTED)
b += line((L, Yi(23.439)), (L + pw, Yi(23.439)), SUN, 1, ' stroke-dasharray="4 4"') + text(X(2021.8), Yi(23.439) + 16, 'obliquity 23.4°', 11, SUN, 'start')
b += f'<polyline points="{pts([(X(a), Yi(c)) for a, c in zip(years, inc)])}" fill="none" stroke="{MOON}" stroke-width="2.4"/>'
imax = int(np.argmax(inc[400:])) + 400; imin = int(np.argmin(inc[400:])) + 400
for i_, lab, dy in [(imax, f'{inc[imax]:.1f}° in {years[imax]:.0f}', -10), (imin, f'{inc[imin]:.1f}° in {years[imin]:.0f}', 20)]:
    b += f'<circle cx="{X(years[i_]):.1f}" cy="{Yi(inc[i_]):.1f}" r="4" fill="{MOON}"/>' + text(X(years[i_]), Yi(inc[i_]) + dy, lab, 11, FG, 'middle', '600')
b += text(W/2, H - 14, 'Tilted 5.1° to the ecliptic, the lunar orbit adds to or subtracts from the 23.4° obliquity as its node circles the ecliptic.', 11, MUTED)
svg('moon-inclination.svg', W, H, b, f'Line chart of the inclination of the Moon\'s orbit to Earth\'s equator from 2000 to 2040: it oscillates between about 18.3 and 28.6 degrees with an 18.6-year period, with a maximum in {years[imax]:.0f} and a minimum in {years[imin]:.0f}')
print('inclination max', round(inc[imax], 2), round(years[imax], 2), 'min', round(inc[imin], 2), round(years[imin], 2))

# ---------- 3. Elliptical lunar frozen orbits: e and i ----------
W, H = 660, 400
L, R_, T, B_ = 64, 24, 64, 60
pw, ph = W - L - R_, H - T - B_
Xi = lambda v: L + pw*v/180
Ye = lambda v: T + ph*(1 - v)
b = text(W/2, 28, 'Frozen by the Earth: one eccentricity for each inclination', 14, FG, weight='600')
for v in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
    b += line((L, Ye(v)), (L + pw, Ye(v)), GRID) + text(L - 8, Ye(v) + 4, f'{v:.1f}', 11, MUTED, 'end')
for v in range(0, 181, 30):
    b += text(Xi(v), T + ph + 18, f'{v}°', 11, MUTED)
i_lo = math.degrees(math.acos(math.sqrt(3/5))); i_hi = 180 - i_lo
for a0, a1 in [(0, i_lo), (i_hi, 180)]:
    b += f'<rect x="{Xi(a0):.1f}" y="{T}" width="{Xi(a1) - Xi(a0):.1f}" height="{ph}" fill="{RED}" fill-opacity="0.08"/>'
b += text((Xi(0) + Xi(i_lo))/2, T + 26, 'no frozen', 11, RED) + text((Xi(0) + Xi(i_lo))/2, T + 40, 'solution', 11, RED)
b += text((Xi(i_hi) + Xi(180))/2, T + 26, 'no frozen', 11, RED) + text((Xi(i_hi) + Xi(180))/2, T + 40, 'solution', 11, RED)
ii = np.linspace(i_lo, i_hi, 300)
ee = np.sqrt(np.clip(1 - 5/3*np.cos(np.radians(ii))**2, 0, 1))
b += f'<polyline points="{pts([(Xi(a), Ye(c)) for a, c in zip(ii, ee)])}" fill="none" stroke="{S3}" stroke-width="2.6"/>'
for v, anc, dx in [(i_lo, 'start', 6), (i_hi, 'end', -6)]:
    b += line((Xi(v), T), (Xi(v), T + ph), RED, 1, ' stroke-dasharray="4 4"') + text(Xi(v) + dx, T + ph - 8, f'{v:.1f}°', 11, RED, anc, '600')
b += text(Xi(90), T - 8, 'polar: e → 1', 11, FG)
ex_i = 60; ex_e = math.sqrt(1 - 5/3*math.cos(math.radians(ex_i))**2)
b += f'<circle cx="{Xi(ex_i):.1f}" cy="{Ye(ex_e):.1f}" r="4.5" fill="{SUN}"/>' + text(Xi(ex_i) - 8, Ye(ex_e) + 4, f'i = 60°: e = {ex_e:.2f}', 11, SUN, 'end', '600')
b += text(Xi(90), Ye(0.36), 'e² + (5/3) cos² i = 1,   ω = 90° or 270°', 13, S3, 'middle', '600')
b += text(L + pw/2, H - 30, 'inclination i', 12, FG)
b += f'<text x="20" y="{T + ph/2}" fill="{FG}" font-size="12" text-anchor="middle" transform="rotate(-90 20 {T + ph/2})">eccentricity e</text>'
b += text(W/2, H - 12, 'Earth\'s pull only, averaged over an orbit, with the Earth on a circle around the Moon.', 11, MUTED)
svg('frozen.svg', W, H, b, 'Curve of the eccentricity of an elliptical lunar frozen orbit versus inclination: e squared plus five thirds cos squared i equals one, with argument of periselene 90 or 270 degrees; frozen solutions exist only between 39.2 and 140.8 degrees, and e tends to 1 for polar orbits')
print('limits', round(i_lo, 2), round(i_hi, 2), 'ratios', round(r_e), round(r_m))
