"""Generate the SVG illustrations for the dynamical systems articles.
Usage: python3 scripts/dynamics-illustrations.py src/assets/dynamics

Companion notebooks: Dynamic_Systems/01 (numerical methods), 02 (state and STM),
03 (stability), 04 (the two-body problem as a nonlinear system).
"""
import math, os, sys
import numpy as np
from scipy.integrate import solve_ivp

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
VIO = '#c4b5fd'
FONT = 'font-family="Inter, system-ui, sans-serif"'
SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
MU = 398600.4418


def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="#121a33"/>\n{defs()}\n{body}\n</svg>\n')


def defs():
    out = '<defs>'
    for name, col in [('aF', FG), ('aM', MUTED), ('aR', RED), ('aS', SUN), ('a1', S1), ('a2', S2), ('a3', S3), ('aV', VIO)]:
        out += f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
    return out + '</defs>'


def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'


def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def line(p, q, col, w=1, extra=''):
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{extra}/>'
def poly(p, col, w=2, extra=''):
    return f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="{w}"{extra}/>'


class Axes:
    """A rectangular plot area with linear or log10 axes."""
    def __init__(self, x0, y0, w, h, xr, yr, xlog=False, ylog=False):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr, self.xlog, self.ylog = x0, y0, w, h, xr, yr, xlog, ylog
    def X(self, v):
        a, b = self.xr
        if self.xlog: v, a, b = math.log10(v), math.log10(a), math.log10(b)
        return self.x0 + self.w*(v - a)/(b - a)
    def Y(self, v):
        a, b = self.yr
        if self.ylog: v, a, b = math.log10(max(v, 1e-300)), math.log10(a), math.log10(b)
        return self.y0 + self.h*(1 - (v - a)/(b - a))
    def P(self, x, y): return self.X(x), self.Y(y)
    def frame(self, xticks, yticks, xfmt=str, yfmt=str, xlabel='', ylabel=''):
        s = ''
        for v in yticks:
            s += line((self.x0, self.Y(v)), (self.x0 + self.w, self.Y(v)), GRID) + text(self.x0 - 7, self.Y(v) + 4, yfmt(v), 10.5, MUTED, 'end')
        for v in xticks:
            s += line((self.X(v), self.y0 + self.h), (self.X(v), self.y0 + self.h + 4), MUTED) + text(self.X(v), self.y0 + self.h + 17, xfmt(v), 10.5, MUTED)
        if xlabel: s += text(self.x0 + self.w/2, self.y0 + self.h + 36, xlabel, 11.5, FG)
        if ylabel:
            cx, cy = self.x0 - 46, self.y0 + self.h/2
            s += f'<text x="{cx}" y="{cy}" fill="{FG}" font-size="11.5" text-anchor="middle" transform="rotate(-90 {cx} {cy})">{ylabel}</text>'
        return s
    def clip(self, cid):
        return f'<clipPath id="{cid}"><rect x="{self.x0}" y="{self.y0}" width="{self.w}" height="{self.h}"/></clipPath>'


def th(v): return f'{v:,.0f}'.replace(',', ' ')


def pow10(v): return '10' + str(int(round(math.log10(v)))).translate(SUP)


# =====================================================================================
# 01 Numerical methods
# =====================================================================================
f = lambda x: x**3 - 2*x - 5
df = lambda x: 3*x**2 - 2
ROOT = 2.0945514815423265
def bisection(a, b, n=40):
    out = []
    for _ in range(n):
        c = (a + b)/2; out.append(abs(c - ROOT))
        if f(a)*f(c) < 0: b = c
        else: a = c
    return out
def secant(x0, x1, n=12):
    out = []
    for _ in range(n):
        x2 = x1 - f(x1)*(x1 - x0)/(f(x1) - f(x0)); out.append(abs(x2 - ROOT)); x0, x1 = x1, x2
        if out[-1] < 1e-15: break
    return out
def newton(x0, n=10):
    out = []; x = x0
    for _ in range(n):
        x = x - f(x)/df(x); out.append(abs(x - ROOT))
        if out[-1] < 1e-15: break
    return out
eb, es, en = bisection(2, 4), secant(2, 3), newton(2)
W, H = 640, 420
ax = Axes(86, 64, 520, 270, (0, 30), (1e-16, 10), ylog=True)
b = text(W/2, 28, 'Error after each iteration, f(x) = x³ − 2x − 5', 14, FG, weight='600')
b += ax.frame(range(0, 31, 5), [10.0**k for k in range(-16, 2, 3)], yfmt=pow10, xlabel='iteration', ylabel='distance from the root')
b += ax.clip('rc') + '<g clip-path="url(#rc)">'
for errs, col in [(eb, S1), (es, S3), (en, S2)]:
    p = [ax.P(k + 1, max(e, 1e-16)) for k, e in enumerate(errs)]
    b += poly(p, col, 2.2) + ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{col}"/>' for x, y in p)
b += '</g>'
b += text(ax.X(12), ax.Y(eb[11]) - 22, 'bisection: halves the interval each time', 11.5, S1, 'start', '600')
b += text(ax.X(len(es) + 1) + 6, ax.Y(1e-13), f'secant: {len(es)} steps', 11.5, S3, 'start', '600')
b += text(ax.X(len(en) + 1) - 2, ax.Y(1e-15) - 8, f'Newton: {len(en)} steps', 11.5, S2, 'end', '600')
b += text(W/2, H - 14, 'Bisection on [2, 4], secant from 2 and 3, Newton from 2. Root: x* = 2.0945514815.', 11, MUTED)
svg('root-finding.svg', W, H, b, f'Log-scale plot of the error of three root-finding methods on x cubed minus 2x minus 5: bisection shrinks the error by half each step and needs about 50 steps for full precision, the secant method converges in {len(es)} steps and Newton in {len(en)}')
print('newton steps', len(en), 'secant', len(es), [f'{e:.1e}' for e in en])

# --- Newton's method, geometric picture: follow the tangent down to the axis ---
W, H = 640, 430
ax = Axes(70, 60, 530, 290, (1.6, 3.2), (-6, 20))
b = text(W/2, 28, 'Newton’s method: follow the tangent to the axis', 14, FG, weight='600')
b += ax.frame([1.6, 2.0, 2.4, 2.8, 3.2], [-5, 0, 5, 10, 15, 20], xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:g}', xlabel='x', ylabel='f(x)')
b += line(ax.P(1.6, 0), ax.P(3.2, 0), MUTED, 1.2)
b += ax.clip('nc') + '<g clip-path="url(#nc)">'
xs = np.linspace(1.6, 3.2, 200)
b += poly([ax.P(x, f(x)) for x in xs], S1, 2.6)
xk = [3.0]
for _ in range(3): xk.append(xk[-1] - f(xk[-1])/df(xk[-1]))
for k in range(2):
    x0, x1 = xk[k], xk[k + 1]
    # tangent line, extended a little beyond both ends
    xa, xb = x1 - 0.12, x0 + 0.08
    t = lambda x: f(x0) + df(x0)*(x - x0)
    b += line(ax.P(xa, t(xa)), ax.P(xb, t(xb)), SUN, 1.6, ' stroke-dasharray="6 4"' if k else '')
    b += line(ax.P(x0, 0), ax.P(x0, f(x0)), MUTED, 1, ' stroke-dasharray="2 3"')
    b += line(ax.P(x1, 0), ax.P(x1, f(x1)), MUTED, 1, ' stroke-dasharray="2 3"')
b += '</g>'
for k, x in enumerate(xk[:3]):
    px, py = ax.P(x, f(x))
    b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{SUN}"/>'
    b += f'<circle cx="{px:.1f}" cy="{ax.Y(0):.1f}" r="3" fill="{FG}"/>'
    b += text(px + (0 if k < 2 else -10), ax.Y(0) + 20, f'x{"₀₁₂"[k]}', 13, FG, 'middle', '600')
rx = ax.X(ROOT)
b += f'<circle cx="{rx:.1f}" cy="{ax.Y(0):.1f}" r="4.5" fill="none" stroke="{S3}" stroke-width="2"/>'
b += text(rx - 16, ax.Y(0) - 12, 'x*', 13, S3, 'middle', '600')
px, py = ax.P(xk[0], f(xk[0]))
b += text(px - 10, py - 4, f'(x₀, f(x₀))', 11.5, SUN, 'end')
b += text(ax.X(2.66), ax.Y(5.0), 'tangent at x₀', 11.5, SUN, 'start', '600')
b += text(ax.X(2.03), ax.Y(-3.0), 'tangent at x₁', 11.5, SUN, 'end', '600')
b += text(ax.X(1.66), ax.Y(16.5), 'f(x) = x³ − 2x − 5', 12.5, S1, 'start', '600')
b += text(ax.X(1.66), ax.Y(13.6), 'x₁ = x₀ − f(x₀) / f′(x₀)', 12, FG, 'start')
b += text(W/2, H - 14, f'From x₀ = 3: x₁ = {xk[1]:.3f}, x₂ = {xk[2]:.3f}, x₃ = {xk[3]:.4f}; the root is x* = 2.0946.', 11, MUTED)
svg('newton-tangents.svg', W, H, b, f'Geometric picture of Newton\'s method on f(x) = x cubed minus 2x minus 5: from x0 = 3 the tangent to the curve crosses the axis at x1 = {xk[1]:.2f}, the next tangent gives x2 = {xk[2]:.3f}, and the iterates close in on the root at 2.0946')
print('newton tangents', xk)

# --- Bisection, geometric picture: keep the half where the sign changes ---
W, H = 640, 534
ax = Axes(70, 60, 530, 230, (1.9, 3.1), (-4, 18))
b = text(W/2, 28, 'Bisection: keep the half where f changes sign', 14, FG, weight='600')
b += ax.frame([2.0, 2.2, 2.4, 2.6, 2.8, 3.0], [0, 5, 10, 15], xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:g}', xlabel='', ylabel='f(x)')
b += line(ax.P(1.9, 0), ax.P(3.1, 0), MUTED, 1.2)
b += ax.clip('bc') + '<g clip-path="url(#bc)">'
b += poly([ax.P(x, f(x)) for x in np.linspace(1.9, 3.1, 200)], S1, 2.6)
b += '</g>'
lo, hi = 2.0, 3.0
ivs = [(lo, hi)]
for _ in range(5):
    m = (lo + hi)/2
    if f(lo)*f(m) < 0: hi = m
    else: lo = m
    ivs.append((lo, hi))
for x in (2.0, 3.0):
    px, py = ax.P(x, f(x)); col = RED if f(x) < 0 else S3
    b += line((px, ax.Y(0)), (px, py), MUTED, 1, ' stroke-dasharray="2 3"') + f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{col}"/>'
b += text(ax.X(2.11), ax.Y(-3.0), 'f(2) = −1 &lt; 0', 11.5, RED, 'start', '600')
b += text(ax.X(3.0) - 10, ax.Y(f(3.0)) + 4, 'f(3) = 16 &gt; 0', 11.5, S3, 'end', '600')
b += text(ax.X(1.92), ax.Y(15.5), 'f(x) = x³ − 2x − 5', 12.5, S1, 'start', '600')
# interval strip
y0 = ax.y0 + ax.h + 50
b += text(ax.x0 - 10, y0 - 10, 'step', 11, MUTED, 'end')
for k, (a, c) in enumerate(ivs):
    y = y0 + 28*k
    b += text(ax.x0 - 10, y + 4, str(k), 11.5, MUTED, 'end')
    b += line((ax.X(a), y), (ax.X(c), y), SUN, 5, ' stroke-linecap="round"')
    if k < len(ivs) - 1:
        m = (a + c)/2; mx = ax.X(m)
        col = RED if f(m) < 0 else S3
        b += f'<circle cx="{mx:.1f}" cy="{y:.1f}" r="4" fill="{col}" stroke="#121a33" stroke-width="1.5"/>'
    if k < 3: b += text(ax.X(c) + 10, y + 4, f'[{a:g}, {c:g}]', 11, FG, 'start')
for v in (ROOT,):
    b += line((ax.X(v), ax.Y(0)), (ax.X(v), y0 + 28*(len(ivs) - 1) + 10), S3, 1, ' stroke-dasharray="4 4"')
b += f'<circle cx="{ax.X(ROOT):.1f}" cy="{ax.Y(0):.1f}" r="4.5" fill="none" stroke="{S3}" stroke-width="2"/>'
b += text(ax.X(ROOT) - 8, ax.Y(0) - 10, 'x*', 13, S3, 'end', '600')
b += text(W/2, H - 34, 'Each bar is the interval still known to contain the root; the dot is its midpoint,', 11, MUTED)
b += text(W/2, H - 16, f'red where f &lt; 0 and green where f &gt; 0. After 5 steps the root is pinned to [{ivs[-1][0]:g}, {ivs[-1][1]:g}].', 11, MUTED)
svg('bisection-steps.svg', W, H, b, f'Geometric picture of bisection on f(x) = x cubed minus 2x minus 5, starting from the interval 2 to 3 where f changes sign: each step tests the midpoint and keeps the half that still brackets the root, so the interval halves every time, down to {ivs[-1][0]:g} to {ivs[-1][1]:g} after five steps')
print('bisection', ivs)

# --- Secant method: the line through the last two guesses ---
W, H = 640, 430
ax = Axes(70, 60, 530, 290, (1.6, 3.2), (-6, 20))
b = text(W/2, 28, 'Secant method: the line through the last two points', 14, FG, weight='600')
b += ax.frame([1.6, 2.0, 2.4, 2.8, 3.2], [-5, 0, 5, 10, 15, 20], xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:g}', xlabel='x', ylabel='f(x)')
b += line(ax.P(1.6, 0), ax.P(3.2, 0), MUTED, 1.2)
b += ax.clip('sc') + '<g clip-path="url(#sc)">'
b += poly([ax.P(x, f(x)) for x in np.linspace(1.6, 3.2, 200)], S1, 2.6)
xs_ = [3.0, 2.5]
for _ in range(3): x0, x1 = xs_[-2], xs_[-1]; xs_.append(x1 - f(x1)*(x1 - x0)/(f(x1) - f(x0)))
for k in range(2):
    x0, x1, x2 = xs_[k], xs_[k + 1], xs_[k + 2]
    sl = (f(x1) - f(x0))/(x1 - x0)
    xa, xb = x2 - 0.12, x0 + 0.06
    g = lambda x: f(x1) + sl*(x - x1)
    b += line(ax.P(xa, g(xa)), ax.P(xb, g(xb)), S3, 1.6, ' stroke-dasharray="6 4"' if k else '')
for x in xs_[:4]:
    b += line(ax.P(x, 0), ax.P(x, f(x)), MUTED, 1, ' stroke-dasharray="2 3"')
b += '</g>'
for k, x in enumerate(xs_[:4]):
    px, py = ax.P(x, f(x))
    b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{S3}"/>'
    b += f'<circle cx="{px:.1f}" cy="{ax.Y(0):.1f}" r="3" fill="{FG}"/>'
    b += text(px + (8 if k == 3 else 0), ax.Y(0) + 20, f'x{"₀₁₂₃"[k]}', 13, FG, 'middle', '600')
b += f'<circle cx="{ax.X(ROOT):.1f}" cy="{ax.Y(0):.1f}" r="4.5" fill="none" stroke="{S2}" stroke-width="2"/>'
b += text(ax.X(ROOT) - 14, ax.Y(0) - 12, 'x*', 13, S2, 'middle', '600')
b += text(ax.X(2.70), ax.Y(5.0), 'line through x₀ and x₁', 11.5, S3, 'start', '600')
b += text(ax.X(2.04), ax.Y(3.6), 'line through x₁ and x₂', 11.5, S3, 'end', '600')
b += text(ax.X(1.66), ax.Y(16.5), 'f(x) = x³ − 2x − 5', 12.5, S1, 'start', '600')
b += text(ax.X(1.66), ax.Y(13.6), 'no derivative: the slope comes from two points', 12, FG, 'start')
b += text(W/2, H - 14, f'From x₀ = 3 and x₁ = 2.5: x₂ = {xs_[2]:.3f}, x₃ = {xs_[3]:.3f}, x₄ = {xs_[4]:.4f}; the root is x* = 2.0946.', 11, MUTED)
svg('secant-steps.svg', W, H, b, f'Geometric picture of the secant method on f(x) = x cubed minus 2x minus 5: the line through the points at x0 = 3 and x1 = 2.5 crosses the axis at x2 = {xs_[2]:.3f}, the line through x1 and x2 gives x3 = {xs_[3]:.3f}, closing in on the root at 2.0946')
print('secant', xs_)

# --- Orbit-design root finding: Newton on a(dV) = a_target, good and bad starts ---
R0, V0 = 6900.0, 7.6
sma = lambda dv: 1/(2/R0 - (V0 + dv)**2/MU)
dsma = lambda dv: sma(dv)**2*2*(V0 + dv)/MU
AT = 42164.0
DVS = math.sqrt(2*MU/R0) - V0            # parabolic: a -> infinity
def newton_dv(x, n):
    out = [x]
    for _ in range(n): x = x - (sma(x) - AT)/dsma(x); out.append(x)
    return out
good, bad = newton_dv(2.3, 10), newton_dv(0.5, 3)
W, H = 660, 450
ax = Axes(80, 60, 540, 300, (0, 4.5), (-40, 100))
K = 1e-3
b = text(W/2, 28, 'Which burn puts the apogee at geostationary height?', 14, FG, weight='600')
b += ax.frame([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5], [-40, -20, 0, 20, 40, 60, 80, 100], xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}', xlabel='ΔV (km/s)', ylabel='semi-major axis a (thousand km)')
b += ax.clip('oc') + '<g clip-path="url(#oc)">'
b += f'<rect x="{ax.X(DVS):.1f}" y="{ax.y0}" width="{ax.x0 + ax.w - ax.X(DVS):.1f}" height="{ax.h}" fill="{RED}" fill-opacity="0.07"/>'
b += line(ax.P(0, 0), ax.P(4.5, 0), MUTED, 1)
b += line(ax.P(0, AT*K), ax.P(4.5, AT*K), SUN, 1.2, ' stroke-dasharray="6 4"')
b += line(ax.P(DVS, -40), ax.P(DVS, 100), RED, 1.2, ' stroke-dasharray="3 3"')
xa = np.linspace(0, DVS - 1e-4, 400); xb = np.linspace(DVS + 1e-4, 4.5, 200)
clipy = lambda y: max(min(y, 140), -80)
b += poly([ax.P(x, clipy(sma(x)*K)) for x in xa], S1, 2.6) + poly([ax.P(x, clipy(sma(x)*K)) for x in xb], S1, 2.6)
# bad start: one tangent, flying off to the right
x0 = bad[0]; t = lambda x: (sma(x0) + dsma(x0)*(x - x0))*K
b += line(ax.P(x0, t(x0)), ax.P(4.5, t(4.5)), RED, 1.8, ' marker-end="url(#aR)"')
# good start: tangent steps
for k in range(6):
    x0, x1 = good[k], good[k + 1]
    t = lambda x: (sma(x0) + dsma(x0)*(x - x0))*K
    b += line(ax.P(x0, sma(x0)*K), ax.P(x1, AT*K), S3, 1.8)
    b += line(ax.P(x1, AT*K), ax.P(x1, sma(x1)*K), MUTED, 1, ' stroke-dasharray="2 3"')
b += '</g>'
px, py = ax.P(bad[0], sma(bad[0])*K)
b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{RED}"/>'
b += text(px + 4, py + 24, 'start at 0.5 km/s', 11.5, RED, 'start', '600')
b += text(ax.X(4.45), ax.Y(10), f'next guess {bad[1]:.1f} km/s,', 11.5, RED, 'end', '600')
b += text(ax.X(4.45), ax.Y(10) + 15, f'then {bad[2]:.0f} km/s…', 11.5, RED, 'end', '600')
for k in range(7):
    if sma(good[k])*K > 100: continue
    px, py = ax.P(good[k], sma(good[k])*K)
    b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{S3}"/>'
px, py = ax.P(good[0], sma(good[0])*K)
b += text(px - 8, py + 4, 'start at 2.3 km/s', 11.5, S3, 'end', '600')
b += f'<circle cx="{ax.X(good[-1]):.1f}" cy="{ax.Y(AT*K):.1f}" r="7" fill="none" stroke="{FG}" stroke-width="1.5"/>'
b += text(ax.X(good[-1]) - 10, ax.Y(AT*K) - 30, f'solution: ΔV = {good[-1]:.4f} km/s', 12, S3, 'end', '600')
b += text(ax.X(0.08), ax.Y(AT*K) - 8, 'target: a = 42 164 km', 11.5, SUN, 'start', '600')
b += text(ax.X(DVS) + 8, ax.Y(92), 'escape:', 11.5, RED, 'start', '600')
b += text(ax.X(DVS) + 8, ax.Y(92) + 15, 'a → ∞ at', 11.5, RED, 'start')
b += text(ax.X(DVS) + 8, ax.Y(92) + 30, f'{DVS:.2f} km/s', 11.5, RED, 'start')
b += text(ax.X(3.85), ax.Y(-28), 'hyperbola, a &lt; 0', 11.5, MUTED, 'middle')
b += text(W/2, H - 14, 'Circular orbit at r₀ = 6 900 km with V₀ = 7.6 km/s, prograde burn ΔV. Newton solves a(ΔV) − 42 164 km = 0.', 11, MUTED)
svg('orbit-root.svg', W, H, b, f'Semi-major axis after a prograde burn as a function of the burn size, for a circular orbit at 6900 km. Newton started at 2.3 km/s follows the tangents to the solution {good[-1]:.4f} km/s that puts the apogee at geostationary height; started at 0.5 km/s, the first tangent overshoots past the escape singularity at {DVS:.2f} km/s to {bad[1]:.1f} km/s')
print('orbit root', good, bad, DVS)

# --- Euler vs RK4 on a circular orbit ---
R0 = 7000.0; V0 = math.sqrt(MU/R0); T0 = 2*math.pi*math.sqrt(R0**3/MU)
def fo(t, s):
    r = math.hypot(s[0], s[1]); return np.array([s[2], s[3], -MU*s[0]/r**3, -MU*s[1]/r**3])
def euler(h, tf):
    s = np.array([R0, 0, 0, V0]); out = [s.copy()]
    for _ in range(int(round(tf/h))):
        s = s + h*fo(0, s); out.append(s.copy())
    return np.array(out)
def rk4(h, tf):
    s = np.array([R0, 0, 0, V0]); out = [s.copy()]
    for _ in range(int(round(tf/h))):
        k1 = fo(0, s); k2 = fo(0, s + h/2*k1); k3 = fo(0, s + h/2*k2); k4 = fo(0, s + h*k3)
        s = s + h/6*(k1 + 2*k2 + 2*k3 + k4); out.append(s.copy())
    return np.array(out)
hs = [T0/n for n in [50, 100, 200, 400, 800, 1600, 3200]]
err_e, err_r = [], []
for h in hs:
    ee = euler(h, T0)[-1]; rr = rk4(h, T0)[-1]
    err_e.append(math.hypot(ee[0] - R0, ee[1])); err_r.append(math.hypot(rr[0] - R0, rr[1]))
W, H = 700, 400
b = text(W/2, 28, 'Euler drifts outwards; RK4 stays on the orbit', 14, FG, weight='600')
# left: trajectories, 3 orbits, step 60 s
hh = 60.0
te, tr = euler(hh, 3*T0), rk4(hh, 3*T0)
cx, cy, K = 170, 210, 125/max(np.hypot(te[:, 0], te[:, 1]))
P = lambda x, y: (cx + K*x, cy - K*y)
b += f'<circle cx="{cx}" cy="{cy}" r="{6378*K:.1f}" fill="#1e3a5f" stroke="{ACC}"/>'
b += poly([P(x, y) for x, y in te[:, :2]], S2, 1.8) + poly([P(x, y) for x, y in tr[:, :2]], S3, 2.4)
b += text(cx, 64, f'three orbits, step {hh:.0f} s', 11.5, FG)
b += text(cx, H - 48, f'Euler: {th(math.hypot(*te[-1, :2]) - R0)} km higher after 3 orbits', 11, S2) + text(cx, H - 32, f'RK4: {abs(math.hypot(*tr[-1, :2]) - R0)*1000:.1f} m off', 11, S3)
# right: error vs step
ax = Axes(410, 64, 250, 250, (hs[-1]*0.8, hs[0]*1.25), (1e-6, 1e5), xlog=True, ylog=True)
b += ax.frame([2, 5, 10, 20, 50, 100], [10.0**k for k in range(-6, 6, 2)], xfmt=lambda v: f'{v:g}', yfmt=pow10, xlabel='step size (s)', ylabel='position error after one orbit (km)')
b += ax.clip('ec') + '<g clip-path="url(#ec)">'
for errs, col in [(err_e, S2), (err_r, S3)]:
    p = [ax.P(h, e) for h, e in zip(hs, errs)]
    b += poly(p, col, 2.2) + ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{col}"/>' for x, y in p)
b += '</g>'
b += text(ax.X(hs[2]) + 6, ax.Y(err_e[2]) - 10, 'Euler: error grows like the step', 11, S2, 'start', '600')
b += text(ax.X(hs[3]), ax.Y(err_r[3]) + 22, 'RK4: like the step⁴', 11, S3, 'middle', '600')
b += text(W/2, H - 12, f'Circular orbit at r = {th(R0)} km (period {T0/60:.1f} min). Halving the step cuts the RK4 error 16 times.', 11, MUTED)
svg('euler-rk4.svg', W, H, b, 'Left: three circular orbits integrated with a 60-second step, Euler spirals outwards while RK4 stays on the circle. Right: log-log plot of the position error after one orbit versus step size, Euler error proportional to the step, RK4 to the fourth power of the step')
print('euler err 60s 3 orbits km', math.hypot(*te[-1, :2]) - R0, 'rk4 m', (math.hypot(*tr[-1, :2]) - R0)*1000)
print('slopes', np.polyfit(np.log10(hs), np.log10(err_e), 1)[0], np.polyfit(np.log10(hs), np.log10(err_r), 1)[0])

# --- RK45 adaptive steps on a Molniya-like ellipse ---
a_m, e_m = 26600.0, 0.74
rp = a_m*(1 - e_m); vp = math.sqrt(MU*(2/rp - 1/a_m)); Tm = 2*math.pi*math.sqrt(a_m**3/MU)
sol = solve_ivp(fo, (0, Tm), [rp, 0, 0, vp], method='RK45', rtol=1e-9, atol=1e-6)
steps = np.diff(sol.t)
rmid = np.hypot(sol.y[0][:-1], sol.y[1][:-1])
peri_step = float(np.median(steps[5:][rmid[5:] < 1.3*rp]))      # skip the start-up steps
apo_step = float(np.median(steps[rmid > 0.95*a_m*(1 + e_m)]))
W, H = 660, 400
b = text(W/2, 28, f'A variable-step integrator spends its {len(sol.t) - 1} steps where the orbit is fast', 14, FG, weight='600')
cx, cy, K = 380, 210, 265/(a_m*(1 + e_m))
P = lambda x, y: (cx + K*x, cy - K*y)
dense = solve_ivp(fo, (0, Tm), [rp, 0, 0, vp], method='DOP853', rtol=1e-10, atol=1e-8, t_eval=np.linspace(0, Tm, 400))
b += poly([P(x, y) for x, y in zip(dense.y[0], dense.y[1])], GRID, 2)
b += f'<circle cx="{cx}" cy="{cy}" r="{max(6378*K, 4):.1f}" fill="#1e3a5f" stroke="{ACC}"/>'
for x, y in zip(sol.y[0], sol.y[1]):
    q = P(x, y); b += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="2.6" fill="{SUN}"/>'
b += text(P(rp, 0)[0] + 10, cy + 4, 'perigee: steps of', 11, FG, 'start') + text(P(rp, 0)[0] + 10, cy + 18, f'about {peri_step:.0f} s', 11, SUN, 'start', '600')
b += text(P(-a_m*(1 + e_m), 0)[0] - 8, cy - 14, 'apogee: steps of', 11, FG, 'end') + text(P(-a_m*(1 + e_m), 0)[0] - 8, cy, f'about {apo_step/60:.0f} min', 11, SUN, 'end', '600')
b += text(W/2, H - 30, f'RK45 (Dormand–Prince), relative tolerance 10⁻⁹, one orbit: a = {th(a_m)} km, e = {e_m}, period {Tm/3600:.1f} h.', 11, MUTED)
b += text(W/2, H - 13, 'Each dot is one accepted step.', 11, MUTED)
svg('rk45-steps.svg', W, H, b, f'One orbit of a Molniya-like ellipse integrated with an adaptive RK45 integrator: the accepted steps, shown as dots, crowd together near perigee, where steps last about {peri_step:.0f} seconds, and spread out near apogee, where they last about {apo_step/60:.0f} minutes')
print('rk45 steps', len(sol.t) - 1, peri_step, apo_step)

# =====================================================================================
# 02 Pendulum: linear vs nonlinear, and the STM
# =====================================================================================
GL = 1.0                                         # g/l = 1 (s^-2): period 2 pi for small swings
def pend(t, s): return [s[1], -GL*math.sin(s[0])]
def pend_lin(t, s): return [s[1], -GL*s[0]]
W, H = 700, 360
b = text(W/2, 28, 'The linear pendulum is a good model for small swings only', 14, FG, weight='600')
tt = np.linspace(0, 20, 800)
for k, (th0, ox) in enumerate([(10, 70), (120, 390)]):
    ax = Axes(ox, 70, 270, 200, (0, 20), (-th0*1.25, th0*1.25))
    nl = solve_ivp(pend, (0, 20), [math.radians(th0), 0], t_eval=tt, rtol=1e-10, atol=1e-12)
    li = solve_ivp(pend_lin, (0, 20), [math.radians(th0), 0], t_eval=tt, rtol=1e-10, atol=1e-12)
    yt = [-th0, 0, th0]
    b += ax.frame([0, 5, 10, 15, 20], yt, yfmt=lambda v: f'{v:g}°', xlabel='time (with g/l = 1)', ylabel='angle θ' if k == 0 else '')
    b += poly([ax.P(t, math.degrees(v)) for t, v in zip(tt, li.y[0])], S1, 2, ' stroke-dasharray="6 4"')
    b += poly([ax.P(t, math.degrees(v)) for t, v in zip(tt, nl.y[0])], S2, 2.2)
    b += text(ax.x0 + 6, ax.y0 - 10, f'released from {th0}°', 12, FG, 'start', '600')
b += f'<line x1="70" y1="{H - 34}" x2="92" y2="{H - 34}" stroke="{S2}" stroke-width="2.5"/>' + text(98, H - 30, 'nonlinear: θ̈ = −(g/l) sin θ', 11, FG, 'start')
b += f'<line x1="300" y1="{H - 34}" x2="322" y2="{H - 34}" stroke="{S1}" stroke-width="2.5" stroke-dasharray="6 4"/>' + text(328, H - 30, 'linearised: θ̈ = −(g/l) θ', 11, FG, 'start')
b += text(W/2, H - 10, 'At 10° the two curves overlap; at 120° the real pendulum swings much more slowly.', 11, MUTED)
svg('pendulum.svg', W, H, b, 'Angle of a pendulum versus time, nonlinear model and linearised model: released from 10 degrees the two curves overlap, released from 120 degrees the nonlinear pendulum has a much longer period than the linear one')

# --- STM prediction vs truth for the pendulum ---
def pend_stm(t, s):
    th, om = s[0], s[1]; Phi = s[2:].reshape(2, 2)
    A = np.array([[0, 1], [-GL*math.cos(th), 0]])
    return np.concatenate(([om, -GL*math.sin(th)], (A @ Phi).ravel()))
th0 = math.radians(60)
nom = solve_ivp(pend_stm, (0, 20), [th0, 0, 1, 0, 0, 1], t_eval=tt, rtol=1e-11, atol=1e-12)
W, H = 660, 380
ax = Axes(86, 64, 520, 236, (0, 20), (-25, 25))
b = text(W/2, 28, 'The STM predicts small deviations well, and large ones badly', 14, FG, weight='600')
b += ax.frame([0, 5, 10, 15, 20], [-20, -10, 0, 10, 20], yfmt=lambda v: f'{v:g}°', xlabel='time (with g/l = 1)', ylabel='deviation from the nominal swing')
b += ax.clip('pc') + '<g clip-path="url(#pc)">'
for d, col in [(2, S3), (10, S2)]:
    true = solve_ivp(pend, (0, 20), [th0 + math.radians(d), 0], t_eval=tt, rtol=1e-11, atol=1e-12)
    dev = np.degrees(true.y[0] - nom.y[0])
    pred = np.degrees(nom.y[2]*math.radians(d))
    b += poly([ax.P(t, v) for t, v in zip(tt, dev)], col, 2.2) + poly([ax.P(t, v) for t, v in zip(tt, pred)], col, 1.6, ' stroke-dasharray="5 4"')
    print('pendulum dev', d, 'max true', np.abs(dev).max(), 'max pred', np.abs(pred).max())
b += '</g>'
b += text(ax.X(0.4), ax.Y(22), 'δθ₀ = 10°: prediction drifts off', 11, S2, 'start', '600')
b += text(ax.X(0.4), ax.Y(-21), 'δθ₀ = 2°: prediction and truth almost coincide', 11, S3, 'start', '600')
b += text(W/2, H - 30, 'Nominal swing released from 60°. Solid: true deviation of a perturbed pendulum; dashed: Φ(t, 0) δx₀.', 11, MUTED)
b += text(W/2, H - 13, 'Both the deviation and its error grow with time, because the swing period depends on the amplitude.', 11, MUTED)
svg('pendulum-stm.svg', W, H, b, 'Deviation of a perturbed pendulum from a nominal swing released at 60 degrees, true value versus the prediction of the state transition matrix: for a 2-degree perturbation the two curves almost coincide, for a 10-degree perturbation the prediction drifts away from the truth')

# --- Damped spring: the system, x(t), and the same motion as a path in the state plane ---
KM, NM = 4.0, 0.5                         # k/m and nu/m
def spring(t, s): return [s[1], -KM*s[0] - NM*s[1]]
T = np.linspace(0, 12, 1200)
sol = solve_ivp(spring, (0, 12), [1.0, 0.0], t_eval=T, rtol=1e-10, atol=1e-12)
X, V = sol.y
W, H = 760, 400
b = text(W/2, 28, 'A damped spring: one motion, two ways of looking at it', 14, FG, weight='600')
# panel 1: schematic
wx, gy = 30, 150
b += line((wx, 70), (wx, 250), FG, 2)
for yy in range(76, 250, 12): b += line((wx, yy), (wx - 9, yy + 9), MUTED, 1)
b += line((wx, gy + 100), (230, gy + 100), MUTED, 1)          # floor
mx0 = 150
# spring (upper)
zz = [(wx, gy + 20), (wx + 14, gy + 20)]
n = 8; L = mx0 - wx - 28
for j in range(n): zz.append((wx + 14 + L*(j + 0.5)/n, gy + 20 + (10 if j % 2 == 0 else -10)))
zz += [(mx0 - 14, gy + 20), (mx0, gy + 20)]
b += poly(zz, S1, 2)
b += text((wx + mx0)/2, gy + 2, 'k', 13, S1, 'middle', '600', italic=True)
# damper (lower)
dy = gy + 62
b += line((wx, dy), (wx + 38, dy), S2, 2) + f'<path d="M{wx+38},{dy-11} L{wx+70},{dy-11} M{wx+38},{dy+11} L{wx+70},{dy+11} M{wx+38},{dy-11} L{wx+38},{dy+11}" stroke="{S2}" stroke-width="2" fill="none"/>'
b += line((wx + 56, dy - 8), (wx + 56, dy + 8), S2, 3) + line((wx + 56, dy), (mx0, dy), S2, 2)
b += text(wx + 54, dy + 30, 'ν', 14, S2, 'middle', '600', italic=True)
b += f'<rect x="{mx0}" y="{gy}" width="60" height="100" rx="6" fill="#1b2547" stroke="{FG}" stroke-width="1.5"/>' + text(mx0 + 30, gy + 56, 'm', 16, FG, 'middle', '600', italic=True)
b += line((mx0 + 30, gy - 30), (mx0 + 30, gy - 6), MUTED, 1, ' stroke-dasharray="3 3"')
b += line((mx0 + 30, gy - 18), (mx0 + 78, gy - 18), FG, 1.5, ' marker-end="url(#aF)"') + text(mx0 + 84, gy - 14, 'x', 13, FG, 'start', '600', italic=True)
b += text(125, 300, 'm ẍ = −k x − ν ẋ', 13, FG)
b += text(125, 322, 'state: x₁ = x, x₂ = ẋ', 12, MUTED)
# panel 2: x(t)
a2 = Axes(285, 70, 210, 230, (0, 12), (-1.1, 1.1))
b += a2.frame([0, 4, 8, 12], [-1, 0, 1], xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}', xlabel='time t', ylabel='')
b += text(a2.x0 + a2.w/2, a2.y0 - 12, 'position x₁ against time', 12, FG, 'middle', '600')
b += line(a2.P(0, 0), a2.P(12, 0), MUTED, 1)
env = np.exp(-NM*T/2)
b += poly([a2.P(t, e) for t, e in zip(T[::10], env[::10])], MUTED, 1, ' stroke-dasharray="3 4"') + poly([a2.P(t, -e) for t, e in zip(T[::10], env[::10])], MUTED, 1, ' stroke-dasharray="3 4"')
b += poly([a2.P(t, x) for t, x in zip(T[::4], X[::4])], S1, 2.2)
# panel 3: phase plane
a3 = Axes(545, 70, 190, 230, (-1.1, 1.1), (-2.1, 2.1))
b += a3.frame([-1, 0, 1], [-2, -1, 0, 1, 2], xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}', xlabel='position x₁', ylabel='')
b += text(a3.x0 + a3.w/2, a3.y0 - 12, 'the state plane', 12, FG, 'middle', '600')
b += line(a3.P(-1.1, 0), a3.P(1.1, 0), MUTED, 1) + line(a3.P(0, -2.1), a3.P(0, 2.1), MUTED, 1)
b += f'<text x="{a3.x0 - 30}" y="{a3.y0 + a3.h/2}" fill="{FG}" font-size="11.5" text-anchor="middle" transform="rotate(-90 {a3.x0 - 30} {a3.y0 + a3.h/2})">velocity x₂</text>'
b += poly([a3.P(x, v) for x, v in zip(X[::3], V[::3])], S3, 2.2)
# the same instant in both panels
j = int(np.searchsorted(T, 1.9))
p2 = a2.P(T[j], X[j]); p3 = a3.P(X[j], V[j])
b += f'<circle cx="{p2[0]:.1f}" cy="{p2[1]:.1f}" r="5" fill="{SUN}"/>'
b += line(a3.P(0, 0), p3, SUN, 1.6, ' marker-end="url(#aS)"') + f'<circle cx="{p3[0]:.1f}" cy="{p3[1]:.1f}" r="5" fill="{SUN}"/>'
b += text(p3[0] + 8, p3[1] - 6, 'x(t)', 12, SUN, 'start', '600')
b += text(p2[0] + 8, p2[1] + 16, f't = {T[j]:.1f}', 11, SUN, 'start')
p0 = a3.P(1, 0)
b += f'<circle cx="{p0[0]:.1f}" cy="{p0[1]:.1f}" r="4" fill="{FG}"/>' + text(p0[0] - 2, p0[1] + 16, 'start', 11, FG, 'end')
b += text(W/2, H - 34, 'Released from x = 1 at rest, with k/m = 4 and ν/m = 0.5. In the state plane every instant is a single point:', 11, MUTED)
b += text(W/2, H - 16, 'the oscillation becomes a spiral that winds into the origin, the equilibrium.', 11, MUTED)
svg('damped-spring.svg', W, H, b, 'A mass on a spring with a damper. Its position against time is an oscillation that dies away; the same motion drawn in the state plane, position against velocity, is a spiral winding into the origin, with each instant a single point, the state vector')


# =====================================================================================
# 03 Stability: phase portraits and the Van der Pol limit cycle
# =====================================================================================
cases = [
    ('Stable node', np.array([[-1.0, 0], [0, -2.5]]), S3, 'λ = −1, −2.5'),
    ('Stable focus', np.array([[-0.3, 1.97], [-1.97, -0.3]]), S3, 'λ = −0.3 ± 1.97j'),
    ('Centre', np.array([[0, 2.0], [-2.0, 0]]), SUN, 'λ = ± 2j'),
    ('Saddle', np.array([[1.0, 0], [0, -2.0]]), RED, 'λ = 1, −2'),
    ('Unstable focus', np.array([[0.2, 1.5], [-1.5, 0.2]]), RED, 'λ = 0.2 ± 1.5j'),
    ('Unstable node', np.array([[1.0, 0], [0, 2.2]]), RED, 'λ = 1, 2.2'),
]
W, H = 700, 560
b = text(W/2, 28, 'The eigenvalues decide what a small disturbance does', 14, FG, weight='600')
tw, th_ = 208, 206
for k, (name, A, col, lab) in enumerate(cases):
    ox, oy = 24 + (k % 3)*(tw + 14), 52 + (k//3)*(th_ + 36)
    b += f'<rect x="{ox}" y="{oy}" width="{tw}" height="{th_}" rx="8" fill="none" stroke="{GRID}"/>'
    cxp, cyp, s = ox + tw/2, oy + 26 + (th_ - 52)/2, (th_ - 60)/2.4
    Q = lambda x, y: (cxp + s*x, cyp - s*y)
    b += f'<clipPath id="pp{k}"><rect x="{ox + 2}" y="{oy + 24}" width="{tw - 4}" height="{th_ - 50}"/></clipPath><g clip-path="url(#pp{k})">'
    b += line(Q(-1.3, 0), Q(1.3, 0), GRID) + line(Q(0, -1.1), Q(0, 1.1), GRID)
    starts = [(math.cos(a)*1.0, math.sin(a)*1.0) for a in np.linspace(0, 2*math.pi, 9)[:-1]]
    unstable = np.max(np.linalg.eigvals(A).real) > 0
    if unstable:
        starts = [(0.05*math.cos(a), 0.05*math.sin(a)) for a in np.linspace(0, 2*math.pi, 9)[:-1]]
    if name == 'Saddle':
        starts = [(sx, sy) for sx in (-0.06, -0.02, 0.02, 0.06) for sy in (-1.0, 1.0)]
    if name == 'Centre':
        starts = [(r, 0) for r in (0.3, 0.6, 0.9)]
    tmax = {'Unstable focus': 15, 'Stable focus': 7}.get(name, 6)
    if name == 'Stable focus':
        starts = starts[::2]
    for x0, y0 in starts:
        tr_ = solve_ivp(lambda t, z: A @ z, (0, tmax if name != 'Centre' else math.pi), [x0, y0], max_step=0.02, rtol=1e-8)
        pp = [(x, y) for x, y in zip(tr_.y[0], tr_.y[1]) if abs(x) < 1.6 and abs(y) < 1.4]
        if len(pp) < 3: continue
        b += poly([Q(x, y) for x, y in pp], col, 1.5, ' opacity="0.9"')
        m = len(pp)//3 if not unstable else (2*len(pp))//3
        b += line(Q(*pp[m]), Q(*pp[m + 1]), col, 1.5, f' marker-end="url(#{ {S3: "a3", SUN: "aS", RED: "aR"}[col] })"')
    b += '</g>' + f'<circle cx="{cxp}" cy="{cyp}" r="3" fill="{FG}"/>'
    b += text(ox + 10, oy + 18, name, 12, col, 'start', '600') + text(ox + tw - 10, oy + 18, '', 1)
    b += text(ox + 10, oy + th_ - 10, lab, 11, FG, 'start')
b += text(W/2, H - 34, 'Green: all real parts negative, disturbances die out. Yellow: real parts zero, they neither grow nor decay.', 11, MUTED)
b += text(W/2, H - 16, 'Red: at least one positive real part, disturbances grow. Imaginary parts make the paths spiral.', 11, MUTED)
svg('phase-portraits.svg', W, H, b, 'Six phase portraits of two-dimensional linear systems with their eigenvalues: stable node, stable focus, centre, saddle, unstable focus and unstable node; trajectories converge for negative real parts, circle for zero real parts and diverge when a real part is positive')

# --- Van der Pol limit cycle ---
def vdp(t, s, mu=1.0): return [s[1], mu*(1 - s[0]**2)*s[1] - s[0]]
W, H = 640, 440
ax = Axes(90, 60, 300, 300, (-3.2, 3.2), (-3.2, 3.2))
b = text(W/2, 28, 'Van der Pol: an unstable equilibrium inside a stable cycle', 14, FG, weight='600')
b += ax.frame([-3, -2, -1, 0, 1, 2, 3], [-3, -2, -1, 0, 1, 2, 3], xlabel='position x', ylabel='velocity v')
b += ax.clip('vc') + '<g clip-path="url(#vc)">'
for x0, v0, col in [(0.1, 0.0, S3), (3.0, 2.5, S2)]:
    sol = solve_ivp(vdp, (0, 30), [x0, v0], max_step=0.02, rtol=1e-9)
    b += poly([ax.P(x, v) for x, v in zip(sol.y[0], sol.y[1])], col, 1.6, ' opacity="0.9"')
    b += f'<circle cx="{ax.X(x0):.1f}" cy="{ax.Y(v0):.1f}" r="4" fill="{col}"/>'
cyc = solve_ivp(vdp, (60, 67), solve_ivp(vdp, (0, 60), [2, 0], rtol=1e-10).y[:, -1], max_step=0.01, rtol=1e-10)
b += poly([ax.P(x, v) for x, v in zip(cyc.y[0], cyc.y[1])], SUN, 3)
b += '</g>'
b += f'<circle cx="{ax.X(0):.1f}" cy="{ax.Y(0):.1f}" r="3.5" fill="{FG}"/>'
lx = 420
b += text(lx, 100, 'μ = 1', 12, FG, 'start', '600')
b += text(lx, 126, 'At the origin λ = 0.5 ± 0.87j:', 11, FG, 'start') + text(lx, 142, 'real part positive, unstable.', 11, FG, 'start')
b += f'<circle cx="{lx + 4}" cy="182" r="4" fill="{S3}"/>' + text(lx + 14, 186, 'starting near the origin,', 11, S3, 'start') + text(lx + 14, 201, 'it spirals out', 11, S3, 'start')
b += f'<circle cx="{lx + 4}" cy="232" r="4" fill="{S2}"/>' + text(lx + 14, 236, 'starting far away,', 11, S2, 'start') + text(lx + 14, 251, 'it spirals in', 11, S2, 'start')
b += line((lx, 286), (lx + 22, 286), SUN, 3) + text(lx + 30, 290, 'both end on the', 11, SUN, 'start') + text(lx + 30, 305, 'limit cycle', 11, SUN, 'start')
b += text(W/2, H - 14, 'ẍ − μ(1 − x²)ẋ + x = 0: negative damping near the origin, positive damping far from it.', 11, MUTED)
svg('van-der-pol.svg', W, H, b, 'Phase portrait of the Van der Pol oscillator with mu equal to 1: a trajectory starting near the unstable origin spirals outwards and one starting far away spirals inwards, and both settle on the same closed limit cycle')

# =====================================================================================
# 04 The STM of an orbit
# =====================================================================================
R0 = 7000.0; V0 = math.sqrt(MU/R0); n0 = math.sqrt(MU/R0**3); T0 = 2*math.pi/n0
def f6(t, s):
    r = s[:3]; v = s[3:6]; rn = np.linalg.norm(r)
    Phi = s[6:].reshape(6, 6)
    G = MU*(3*np.outer(r, r)/rn**5 - np.eye(3)/rn**3)
    A = np.zeros((6, 6)); A[:3, 3:] = np.eye(3); A[3:, :3] = G
    return np.concatenate((v, -MU*r/rn**3, (A @ Phi).ravel()))
def f6nom(t, s):
    r = s[:3]; rn = np.linalg.norm(r); return np.concatenate((s[3:], -MU*r/rn**3))
x0 = np.array([R0, 0, 0, 0, V0, 0])
N_ORB = 10
tt = np.linspace(0, N_ORB*T0, 2001)
nom = solve_ivp(f6, (0, tt[-1]), np.concatenate((x0, np.eye(6).ravel())), t_eval=tt, rtol=1e-12, atol=1e-12)
Phi_T = nom.y[6:, -1].reshape(6, 6)
def ric_dev(state, ref):
    """Radial and along-track deviation (km) of state from ref, in ref's RIC frame."""
    r, v = ref[:3], ref[3:6]
    ur = r/np.linalg.norm(r); uw = np.cross(r, v); uw /= np.linalg.norm(uw); ut = np.cross(uw, ur)
    d = state[:3] - r
    return d @ ur, d @ ut
W, H = 700, 400
b = text(W/2, 28, 'A 1 m/s push along-track, followed for ten orbits', 14, FG, weight='600')
dv = 1e-3
pert = solve_ivp(f6nom, (0, tt[-1]), x0 + np.array([0, 0, 0, 0, dv, 0]), t_eval=tt, rtol=1e-12, atol=1e-12)
true_r, true_t, pred_r, pred_t = [], [], [], []
for k in range(len(tt)):
    ref = nom.y[:6, k]; Phi = nom.y[6:, k].reshape(6, 6)
    a_, b_ = ric_dev(pert.y[:, k], ref); true_r.append(a_); true_t.append(b_)
    lin = ref + Phi @ np.array([0, 0, 0, 0, dv, 0])
    a_, b_ = ric_dev(lin, ref); pred_r.append(a_); pred_t.append(b_)
true_t, pred_t = np.array(true_t), np.array(pred_t)
ax = Axes(90, 64, 340, 250, (0, N_ORB), (-190, 5))
b += ax.frame(range(0, N_ORB + 1, 2), [0, -30, -60, -90, -120, -150, -180], yfmt=lambda v: f'{v:g}', xlabel='orbits', ylabel='along-track deviation (km)')
b += poly([ax.P(t/T0, v) for t, v in zip(tt, true_t)], S2, 2.6) + poly([ax.P(t/T0, v) for t, v in zip(tt, pred_t)], S3, 1.6, ' stroke-dasharray="5 4"')
b += text(ax.X(4.5), ax.Y(true_t[-1]*0.35), 'falls behind:', 11, FG, 'start') + text(ax.X(4.5), ax.Y(true_t[-1]*0.35) + 15, f'{abs(true_t[-1]):.0f} km after {N_ORB} orbits', 11, S2, 'start', '600')
print('along-track after', N_ORB, true_t[-1], pred_t[-1], 'radial max', max(map(abs, true_r)))
# right: error of the STM prediction vs size of the push
sizes = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
errs = []
for d in sizes:
    p = solve_ivp(f6nom, (0, T0), x0 + np.array([0, 0, 0, 0, d, 0]), rtol=1e-12, atol=1e-12).y[:, -1]
    lin = nom.y[:6, np.searchsorted(tt, T0)] if False else None
    ref1 = solve_ivp(f6, (0, T0), np.concatenate((x0, np.eye(6).ravel())), rtol=1e-12, atol=1e-12).y[:, -1]
    linp = ref1[:6] + ref1[6:].reshape(6, 6) @ np.array([0, 0, 0, 0, d, 0])
    errs.append(np.linalg.norm(p[:3] - linp[:3])*1000)
ax2 = Axes(520, 64, 150, 250, (6e-5, 0.15), (1e-4, 1e5), xlog=True, ylog=True)
b += ax2.frame([1e-4, 1e-3, 1e-2, 1e-1], [10.0**k for k in range(-4, 6, 2)], xfmt=lambda v: f'{v*1000:g}', yfmt=pow10, xlabel='push (m/s)', ylabel='STM error after 1 orbit (m)')
p_ = [ax2.P(d, e) for d, e in zip(sizes, errs)]
b += poly(p_, SUN, 2.2) + ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{SUN}"/>' for x, y in p_)
slope = np.polyfit(np.log10(sizes), np.log10(errs), 1)[0]
b += text(ax2.X(1.6e-3), ax2.Y(3e-2), f'slope {slope:.1f}:', 11, SUN, 'start', '600') + text(ax2.X(1.6e-3), ax2.Y(3e-2) + 15, 'error grows', 11, SUN, 'start') + text(ax2.X(1.6e-3), ax2.Y(3e-2) + 30, 'like push²', 11, SUN, 'start')
b += f'<line x1="90" y1="{H - 36}" x2="112" y2="{H - 36}" stroke="{S2}" stroke-width="2.6"/>' + text(118, H - 32, 'true deviation', 11, FG, 'start')
b += f'<line x1="220" y1="{H - 36}" x2="242" y2="{H - 36}" stroke="{S3}" stroke-width="2" stroke-dasharray="5 4"/>' + text(248, H - 32, 'Φ(t, 0) δx₀', 11, FG, 'start')
b += text(W/2, H - 12, f'Circular orbit at r = {th(R0)} km, 42 equations integrated together (6 for the orbit, 36 for the STM).', 11, MUTED)
svg('orbit-stm.svg', W, H, b, f'Left: along-track deviation of a satellite pushed forward by 1 metre per second, followed for ten orbits; it falls behind by about {abs(true_t[-1]):.0f} kilometres and the state transition matrix prediction overlaps the truth. Right: the error of the prediction after one orbit grows with the square of the push')
print('stm err slope', slope, errs)
print('Phi T rv block (s):', Phi_T[1, 4], 'kepler -3n/2a*T*da/dv', -3*n0/(2*R0)*T0*(2*R0**2*V0/MU)*R0)
