"""Generate the SVG illustrations for the estimation and observation articles.
Usage: python3 scripts/estimation-illustrations.py src/assets/estimation

Companion notebooks: Observation_and_Estimation/01-10. Simulations use fixed random seeds,
so the numbers quoted in the articles are reproducible. Data files are in scripts/data/.
"""
import math, os, sys
import numpy as np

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




def fmt(v, d=1): return f'{v:.{d}f}'.replace('-', '−')
def dot(x, y, col, r=3, extra=''): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"{extra}/>'
def box(x, y, w, h, col, title, sub=''):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#1a2446" stroke="{col}" stroke-width="1.6"/>'
    s += text(x + w/2, y + (h/2 + 5 if not sub else h/2 - 3), title, 13, FG, weight='600')
    if sub: s += text(x + w/2, y + h/2 + 15, sub, 11, MUTED)
    return s
def arrow(p, q, col=MUTED, w=1.6, m='aM', extra=''):
    return line(p, q, col, w, f' marker-end="url(#{m})"{extra}')
def band(ax, xs, lo, hi, col, op=0.22):
    p = [ax.P(x, v) for x, v in zip(xs, hi)] + [ax.P(x, v) for x, v in zip(xs[::-1], lo[::-1])]
    return f'<polygon points="{pts(p)}" fill="{col}" fill-opacity="{op}" stroke="none"/>'
def gauss(x, m, s): return np.exp(-0.5*((x - m)/s)**2)/(s*math.sqrt(2*math.pi))
def ncdf(x): return 0.5*(1 + math.erf(x/math.sqrt(2)))
def legend(x, y, items, size=11.5):
    s = ''
    for k, (lab, col, kind) in enumerate(items):
        yy = y + 18*k
        if kind == 'dot': s += dot(x + 9, yy - 4, col, 3.5)
        elif kind == 'dash': s += line((x, yy - 4), (x + 18, yy - 4), col, 2.2, ' stroke-dasharray="5 3"')
        elif kind == 'band': s += f'<rect x="{x}" y="{yy - 10}" width="18" height="11" fill="{col}" fill-opacity="0.3"/>'
        else: s += line((x, yy - 4), (x + 18, yy - 4), col, 2.6)
        s += text(x + 26, yy, lab, size, FG, 'start')
    return s


# =====================================================================================
# 01 The estimation problem
# =====================================================================================
W, H = 720, 420
b = text(W/2, 28, 'Forward problem and inverse problem', 14, FG, weight='600')
b += text(30, 64, 'FORWARD: parameters known, predict the measurements', 11.5, S1, 'start', '700')
b += box(30, 80, 150, 58, S1, 'parameters p', 'inputs u')
b += box(250, 80, 170, 58, S1, 'models f and h', 'dynamics, measurement')
b += box(500, 80, 190, 58, S1, 'measurements y', 'prediction + noise e')
b += arrow((180, 109), (246, 109), S1, m='a1') + arrow((420, 109), (496, 109), S1, m='a1')
b += text(458, 158, '+ random error e', 11, MUTED)
b += text(30, 210, 'INVERSE (estimation): measurements known, find the parameters', 11.5, S2, 'start', '700')
b += box(30, 230, 150, 58, S2, 'measurements y', 'real, noisy')
b += box(250, 230, 170, 58, S2, 'residuals', 'y − predicted y')
b += box(500, 230, 190, 58, S2, 'optimiser', 'minimise a cost J')
b += box(250, 330, 170, 58, S2, 'models fₘ and hₘ', 'predict y from p̂')
b += arrow((180, 259), (246, 259), S2, m='a2') + arrow((420, 259), (496, 259), S2, m='a2')
b += f'<path d="M595,288 L595,359 L424,359" fill="none" stroke="{S2}" stroke-width="1.6" marker-end="url(#a2)"/>'
b += text(600, 330, 'new estimate p̂', 11.5, FG, 'start')
b += arrow((335, 330), (335, 292), S2, m='a2')
b += text(345, 314, 'predicted y', 11, MUTED, 'start')
b += text(W/2, H - 12, 'Linear models need one pass; nonlinear ones go round the loop until the cost stops decreasing.', 11, MUTED)
svg('forward-inverse.svg', W, H, b, 'Two block diagrams. Forward problem: known parameters go through the dynamics and measurement models to give predicted measurements, plus random error. Inverse problem: real measurements are compared with model predictions to form residuals, an optimiser minimises a cost and produces a new parameter estimate, which goes back into the model, in a loop')

# --- observability: a speedometer cannot tell where the ball started ---
W, H = 720, 360
g = 9.81
t = np.linspace(0, 2, 100)
L = Axes(70, 60, 270, 220, (0, 2), (0, 60))
R = Axes(420, 60, 270, 220, (0, 2), (-15, 15))
b = text(W/2, 28, 'Same measurements, different states: not observable', 14, FG, weight='600')
b += L.frame([0, 0.5, 1, 1.5, 2], [0, 20, 40, 60], xfmt=lambda v: f'{v:g}', xlabel='time (s)', ylabel='height (m)')
b += R.frame([0, 0.5, 1, 1.5, 2], [-15, -5, 5, 15], xfmt=lambda v: f'{v:g}', yfmt=lambda v: fmt(v, 0), xlabel='time (s)', ylabel='velocity (m/s)')
for h0, col in [(50, S1), (30, S2)]:
    b += poly([L.P(tt, h0 + 10*tt - 0.5*g*tt**2) for tt in t], col, 2.6)
    b += text(L.X(1.0), L.Y(h0 + 5.1) + 18, f'starts at {h0} m', 11.5, col, 'middle', '600')
b += poly([R.P(tt, 10 - g*tt) for tt in t], S1, 4.5) + poly([R.P(tt, 10 - g*tt) for tt in t], S2, 2, ' stroke-dasharray="7 5"')
b += text(R.X(1.0), R.Y(8), 'both balls: identical velocity', 11.5, FG, 'start', '600')
b += text(L.x0 + L.w/2, 52, 'what happens', 12, FG, weight='600') + text(R.x0 + R.w/2, 52, 'what a speedometer sees', 12, FG, weight='600')
b += text(W/2, H - 12, 'Two balls thrown up at 10 m/s from different heights. Velocity data alone can never reveal the starting height.', 11, MUTED)
svg('observability.svg', W, H, b, 'Left: height against time of two balls thrown upward at 10 metres per second from 50 and 30 metres; the curves are parallel. Right: their velocities against time, which are the same line. A sensor that measures only velocity cannot tell the two apart, so the starting height is not observable')


# =====================================================================================
# 02 Statistics and the normal distribution
# =====================================================================================
W, H = 680, 400
ax = Axes(60, 60, 580, 260, (14, 22), (0, 0.45))
b = text(W/2, 28, 'A thermometer with σ = 1 °C reading a room at 18 °C', 14, FG, weight='600')
b += ax.frame(range(14, 23), [0, 0.1, 0.2, 0.3, 0.4], xfmt=lambda v: f'{v}', yfmt=lambda v: f'{v:.1f}', xlabel='reading (°C)', ylabel='probability density')
xs = np.linspace(14, 22, 400)
for n, col, op in [(3, S1, 0.16), (2, S1, 0.22), (1, S1, 0.32)]:
    m = (xs >= 18 - n) & (xs <= 18 + n)
    xx = xs[m]
    p = [ax.P(xx[0], 0)] + [ax.P(x, gauss(x, 18, 1)) for x in xx] + [ax.P(xx[-1], 0)]
    b += f'<polygon points="{pts(p)}" fill="{col}" fill-opacity="{op}"/>'
b += poly([ax.P(x, gauss(x, 18, 1)) for x in xs], FG, 2.4)
for n, pc, yv in [(1, 68.27, 0.20), (2, 95.45, 0.09), (3, 99.73, 0.03)]:
    b += line(ax.P(18 - n, yv), ax.P(18 + n, yv), FG, 1, ' marker-start="url(#aF)" marker-end="url(#aF)"')
    b += f'<rect x="{ax.X(18) - 52:.1f}" y="{ax.Y(yv) - 9:.1f}" width="104" height="18" rx="4" fill="#121a33"/>'
    b += text(ax.X(18), ax.Y(yv) + 4, f'±{n}σ: {pc}%', 11.5, FG, weight='600')
b += text(ax.X(18), ax.Y(0.415), 'μ = 18', 12, SUN, weight='600')
b += text(W/2, H - 14, 'About two readings in three fall within 1 °C of the truth, 1 in 22 is off by more than 2 °C, 1 in 370 by more than 3 °C.', 11, MUTED)
svg('normal-sigma.svg', W, H, b, 'Bell curve of a normal distribution with mean 18 and standard deviation 1, with shaded bands: 68.27 percent of readings fall within one sigma, 95.45 percent within two sigma and 99.73 percent within three sigma')

# --- central limit theorem: sum of dice ---
W, H = 720, 330
b = text(W/2, 28, 'The central limit theorem: add up random things and a bell appears', 14, FG, weight='600')
def dice_pmf(n):
    p = np.ones(6)/6; out = p.copy()
    for _ in range(n - 1): out = np.convolve(out, p)
    return np.arange(n, 6*n + 1), out
for k, n in enumerate([1, 2, 10]):
    vals, pmf = dice_pmf(n)
    ax = Axes(40 + k*230, 70, 190, 180, (vals[0] - 0.5, vals[-1] + 0.5), (0, pmf.max()*1.15))
    b += text(ax.x0 + ax.w/2, 58, f'{n} {"die" if n == 1 else "dice"}', 12.5, FG, weight='600')
    bw = ax.w/len(vals)
    for v, p in zip(vals, pmf):
        b += f'<rect x="{ax.X(v) - bw*0.42:.1f}" y="{ax.Y(p):.1f}" width="{bw*0.84:.1f}" height="{ax.Y(0) - ax.Y(p):.1f}" fill="{S1}"/>'
    if n == 10:
        m, s = 3.5*n, math.sqrt(n*35/12)
        xs = np.linspace(vals[0], vals[-1], 200)
        b += poly([ax.P(x, gauss(x, m, s)) for x in xs], S2, 2.2)
    b += line((ax.x0, ax.Y(0)), (ax.x0 + ax.w, ax.Y(0)), MUTED)
    tk = [vals[0], vals[-1]] if n > 1 else list(vals)
    for v in tk: b += text(ax.X(v), ax.Y(0) + 16, str(v), 10.5, MUTED)
    b += text(ax.x0 + ax.w/2, ax.Y(0) + 34, 'total', 11, FG)
b += text(W/2, H - 14, 'Probability of each total. One die is flat; two make a triangle; ten already match a normal curve (orange).', 11, MUTED)
svg('central-limit.svg', W, H, b, 'Three bar charts of the probability of the total when rolling one, two and ten dice: one die gives a flat distribution, two a triangle peaking at 7, ten a bell shape that matches a normal curve')

# --- data fusion of two rulers ---
m1, s1, m2, s2 = 110, 5, 120, 12
mf = (m1*s2**2 + m2*s1**2)/(s1**2 + s2**2); sf = math.sqrt(s1**2*s2**2/(s1**2 + s2**2))
W, H = 680, 380
ax = Axes(60, 60, 580, 240, (80, 160), (0, 0.095))
b = text(W/2, 28, 'Fusing two measurements of the same length', 14, FG, weight='600')
b += ax.frame(range(80, 161, 10), [0, 0.02, 0.04, 0.06, 0.08], yfmt=lambda v: f'{v:.2f}', xlabel='length (cm)', ylabel='probability density')
xs = np.linspace(80, 160, 400)
for m, s, col, lab in [(m1, s1, S1, f'steel ruler: {m1} ± {s1} cm'), (m2, s2, S2, f'tape: {m2} ± {s2} cm'), (mf, sf, S3, f'fused: {mf:.1f} ± {sf:.1f} cm')]:
    b += poly([ax.P(x, gauss(x, m, s)) for x in xs], col, 2.6)
b += legend(ax.X(128), ax.Y(0.085), [(f'steel ruler: {m1} ± {s1} cm', S1, 'line'), (f'tape measure: {m2} ± {s2} cm', S2, 'line'), (f'both together: {mf:.1f} ± {sf:.2f} cm', S3, 'line')])
b += text(W/2, H - 14, 'The product of two bells is a narrower bell, pulled towards the more precise instrument.', 11, MUTED)
svg('data-fusion.svg', W, H, b, f'Three normal curves: the steel ruler reading 110 plus or minus 5 centimetres, the tape measure reading 120 plus or minus 12, and their fusion at {mf:.1f} plus or minus {sf:.2f}, which is narrower than either and close to the steel ruler')
print('fusion', mf, sf)

# --- covariance: correlated vs uncorrelated ---
hw = np.genfromtxt(os.path.join(os.path.dirname(__file__), 'data', 'HeightWeight.csv'), delimiter=',', skip_header=1)
hgt, wgt = hw[:, 0], hw[:, 1]
rho_hw = np.corrcoef(hgt, wgt)[0, 1]
rng = np.random.default_rng(7)
gx, gy = rng.normal(0, 2, 1000), rng.normal(0, 1, 1000)
rho_g = np.corrcoef(gx, gy)[0, 1]
W, H = 720, 370
L = Axes(70, 60, 270, 230, (50, 190), (0, 70))
R = Axes(420, 60, 270, 230, (-7, 7), (-7, 7))
b = text(W/2, 28, 'Covariance: do two quantities move together?', 14, FG, weight='600')
b += L.frame(range(50, 191, 35), range(0, 71, 10), xlabel='height (cm)', ylabel='weight (kg)')
b += R.frame(range(-6, 7, 3), range(-6, 7, 3), yfmt=lambda v: fmt(v, 0), xfmt=lambda v: fmt(v, 0), xlabel='east error (m)', ylabel='north error (m)')
b += ''.join(dot(*L.P(x, y), S1, 2.4, ' fill-opacity="0.7"') for x, y in zip(hgt, wgt))
b += ''.join(dot(*R.P(x, y), S2, 1.8, ' fill-opacity="0.55"') for x, y in zip(gx, gy))
# 1-sigma ellipse of the GPS cloud
th_ = np.linspace(0, 2*math.pi, 100)
b += poly([R.P(2*2*math.cos(a), 2*1*math.sin(a)) for a in th_], FG, 1.6, ' stroke-dasharray="5 4"')
b += text(L.x0 + L.w/2, 52, f'{len(hgt)} people: ρ = {rho_hw:.2f}', 12, S1, weight='600')
b += text(R.x0 + R.w/2, 52, f'1000 GPS fixes: ρ = {rho_g:.2f}', 12, S2, weight='600')
b += text(R.X(0), R.Y(-5.6), '2σ ellipse: σ = 2 m east, 1 m north', 10.5, FG)
b += text(W/2, H - 14, 'Left: taller people weigh more, strong positive correlation. Right: east and north errors are independent.', 11, MUTED)
svg('covariance.svg', W, H, b, f'Two scatter plots. Left: weight against height of {len(hgt)} people, rising together with correlation coefficient {rho_hw:.2f}. Right: 1000 simulated GPS position errors, spread 2 metres east and 1 metre north with no tilt, correlation coefficient {rho_g:.2f}')
print('rho hw', rho_hw, 'sd', hgt.std(ddof=1), wgt.std(ddof=1), 'rho gps', rho_g)


# =====================================================================================
# 03 Stochastic processes
# =====================================================================================
rng = np.random.default_rng(23)
N, T = 2000, 40.0
dt = T/N
tt = np.arange(N + 1)*dt
q = rng.standard_normal(N + 1)
white = q.copy()
walk = np.concatenate([[0], np.cumsum(q[1:]*math.sqrt(dt))])
def gm(tau, sigma=1.0):
    x = np.zeros(N + 1); x[0] = sigma*q[0]; a = math.exp(-dt/tau); c = math.sqrt(1 - a*a)
    for k in range(N): x[k + 1] = x[k]*a + sigma*c*q[k + 1]
    return x
gm1 = gm(1.0)
W, H = 720, 560
b = text(W/2, 28, 'Three random processes driven by the same random numbers', 14, FG, weight='600')
panels = [(white, S1, 'White noise: every sample independent', (-4, 4)),
          (gm1, S3, 'Gauss–Markov, τ = 1 s: remembers its recent past, then forgets', (-4, 4)),
          (walk, S2, 'Random walk (Brownian motion): the errors pile up', (-10, 10))]
for k, (x, col, lab, yr) in enumerate(panels):
    ax = Axes(70, 66 + k*158, 610, 110, (0, 40), yr)
    b += text(ax.x0, ax.y0 - 8, lab, 12, col, 'start', '600')
    b += ax.frame(range(0, 41, 10) if k == 2 else [], [yr[0], 0, yr[1]], yfmt=lambda v: fmt(v, 0), xlabel='time (s)' if k == 2 else '')
    b += poly([ax.P(a, v) for a, v in zip(tt, x)], col, 0.8 if k == 0 else 1.6)
b += text(W/2, H - 12, f'Unit standard deviation; {N} steps of {dt:g} s. The Gauss–Markov process stays bounded, the random walk does not.', 11, MUTED)
svg('random-processes.svg', W, H, b, 'Three time series generated from the same random numbers: white noise jumps independently around zero; a Gauss-Markov process with a one-second time constant wanders smoothly but stays near zero; a random walk drifts away and keeps the errors it accumulates')

# --- Gauss-Markov: effect of the time constant ---
W, H = 720, 330
ax = Axes(70, 70, 610, 190, (0, 40), (-3.2, 3.2))
b = text(W/2, 28, 'The time constant τ sets how long the process remembers', 14, FG, weight='600')
b += ax.frame(range(0, 41, 10), [-3, 0, 3], yfmt=lambda v: fmt(v, 0), xlabel='time (s)')
for tau, col in [(0.05, S1), (1.0, S3), (20.0, S2)]:
    b += poly([ax.P(a, v) for a, v in zip(tt, gm(tau))], col, 1.0 if tau < 0.1 else 2)
for k, (lab, col) in enumerate([('τ = 0.05 s: almost white noise', S1), ('τ = 1 s', S3), ('τ = 20 s: almost a constant bias', S2)]):
    b += legend([70, 320, 420][k], 52, [(lab, col, 'line')])
b += text(W/2, H - 12, 'All three have σ = 1. Small τ forgets instantly; large τ behaves like a slowly changing offset.', 11, MUTED)
svg('gauss-markov-tau.svg', W, H, b, 'Three Gauss-Markov processes with the same standard deviation and time constants of 0.05, 1 and 20 seconds: the first looks like white noise, the second wanders smoothly, the third drifts slowly like a near-constant bias')

# --- precision vs accuracy ---
W, H = 720, 300
b = text(W/2, 28, 'Precision and accuracy are different things', 14, FG, weight='600')
rng = np.random.default_rng(4)
cases = [('accurate and precise', 0, 0, 0.12, S3), ('precise, not accurate', 0.42, 0.3, 0.12, S2), ('accurate, not precise', 0, 0, 0.42, S1), ('neither', -0.35, 0.35, 0.4, RED)]
for k, (lab, bx, by, s, col) in enumerate(cases):
    cx, cy, Rr = 95 + k*177, 150, 70
    for rr, op in [(1, 0.08), (0.66, 0.12), (0.33, 0.2)]:
        b += f'<circle cx="{cx}" cy="{cy}" r="{Rr*rr:.1f}" fill="{FG}" fill-opacity="{op}" stroke="{MUTED}" stroke-width="1"/>'
    b += dot(cx, cy, SUN, 3)
    p = rng.normal(0, s, (12, 2)) + [bx, by]
    b += ''.join(dot(cx + Rr*x, cy - Rr*y, col, 4.2, ' stroke="#121a33" stroke-width="1"') for x, y in p)
    b += text(cx, cy + Rr + 26, lab, 12, col, weight='600')
b += text(W/2, H - 14, 'Precision is the spread (σ); accuracy is how far the centre of the shots is from the bull’s-eye (the bias).', 11, MUTED)
svg('precision-accuracy.svg', W, H, b, 'Four targets with twelve shots each: tight and centred (accurate and precise), tight but off-centre (precise, not accurate), scattered around the centre (accurate, not precise), scattered and off-centre (neither)')


# =====================================================================================
# 04 / 06 Least squares
# =====================================================================================
Hl = np.column_stack([np.ones_like(hgt), hgt])
xl = np.linalg.solve(Hl.T @ Hl, Hl.T @ wgt)
Hq = np.column_stack([np.ones_like(hgt), hgt, hgt**2])
xq = np.linalg.solve(Hq.T @ Hq, Hq.T @ wgt)
Jl = np.mean((Hl @ xl - wgt)**2)/2; Jq = np.mean((Hq @ xq - wgt)**2)/2
print('LS linear', xl, Jl, 'quad', xq, Jq, 'rms', math.sqrt(2*Jl), math.sqrt(2*Jq))
W, H = 680, 420
ax = Axes(70, 60, 570, 270, (50, 190), (-5, 70))
b = text(W/2, 28, 'Fitting weight against height by least squares', 14, FG, weight='600')
b += ax.frame(range(50, 191, 20), range(0, 71, 10), xlabel='height (cm)', ylabel='weight (kg)')
b += ax.clip('lsc') + '<g clip-path="url(#lsc)">'
sel = [7, 40, 120, 200, 252]
for i in sel:
    b += line(ax.P(hgt[i], wgt[i]), ax.P(hgt[i], xl[0] + xl[1]*hgt[i]), RED, 1.4)
b += ''.join(dot(*ax.P(x, y), S1, 2.4, ' fill-opacity="0.65"') for x, y in zip(hgt, wgt))
hs = np.linspace(50, 190, 200)
b += poly([ax.P(h, xl[0] + xl[1]*h) for h in hs], SUN, 2.4)
b += poly([ax.P(h, xq[0] + xq[1]*h + xq[2]*h*h) for h in hs], S3, 2.4)
b += '</g>'
b += legend(ax.X(56), ax.Y(66), [('measurements (257 people)', S1, 'dot'), (f'straight line: w = {xl[1]:.3f} h − {-xl[0]:.1f}', SUN, 'line'), ('parabola: w = x₁ + x₂h + x₃h²', S3, 'line'), ('some residuals', RED, 'line')])
b += text(W/2, H - 30, f'RMS residual: {math.sqrt(2*Jl):.2f} kg for the line, {math.sqrt(2*Jq):.2f} kg for the parabola. Same normal equation, one more column in H.', 11, MUTED)
b += text(W/2, H - 12, 'Least squares chooses the curve that makes the sum of the squared red segments as small as possible.', 11, MUTED)
svg('least-squares-fit.svg', W, H, b, f'Scatter of weight against height for 257 people with two least squares fits: a straight line with slope {xl[1]:.3f} kilograms per centimetre and a parabola that follows the curved data better; a few residuals are drawn as vertical red segments')

# --- the train: radar ranges and the fitted line ---
tr = np.genfromtxt(os.path.join(os.path.dirname(__file__), 'data', 'radarTrain.csv'), delimiter=',', skip_header=1)
ttr, ytr = tr[:, 0], tr[:, 1]
Ht = np.column_stack([np.ones_like(ttr), ttr])
xt = np.linalg.solve(Ht.T @ Ht, Ht.T @ ytr)
res = ytr - Ht @ xt
s_hat = math.sqrt(res @ res/(len(ttr) - 2))
Pt = s_hat**2*np.linalg.inv(Ht.T @ Ht)
print('train', xt, 'sigma', s_hat, 'P sd', np.sqrt(np.diag(Pt)), 'rho', Pt[0, 1]/math.sqrt(Pt[0, 0]*Pt[1, 1]))
Ht8 = np.column_stack([np.ones_like(ttr), ttr - 8])
xt8 = np.linalg.solve(Ht8.T @ Ht8, Ht8.T @ ytr); P8 = s_hat**2*np.linalg.inv(Ht8.T @ Ht8)
print('train t=8', xt8, np.sqrt(np.diag(P8)), P8[0, 1])
TRAIN = (xt, s_hat, Pt)

# --- sensor fusion: two trackers, weighted least squares ---
rng = np.random.default_rng(11)
x0t, v0t, Tint = 300.0, 4.0, 60.0
def track(n, s):
    t = np.sort(rng.uniform(0, Tint, n)); return t, x0t + v0t*t + rng.normal(0, s, n), np.full(n, s)
tA, yA, sA = track(100, 1.0); tB, yB, sB = track(100, 5.0)
def wls(t, y, s):
    Hm = np.column_stack([np.ones_like(t), t]); Wm = np.diag(1/s**2)
    P = np.linalg.inv(Hm.T @ Wm @ Hm); return P @ Hm.T @ Wm @ y, P
fits = [('tracker A (σ = 1 m)', *wls(tA, yA, sA), S1), ('tracker B (σ = 5 m)', *wls(tB, yB, sB), S2),
        ('A + B, weighted', *wls(np.r_[tA, tB], np.r_[yA, yB], np.r_[sA, sB]), S3),
        ('A + B, unweighted', None, None, RED)]
tAB, yAB = np.r_[tA, tB], np.r_[yA, yB]
Hm = np.column_stack([np.ones_like(tAB), tAB]); xu = np.linalg.solve(Hm.T @ Hm, Hm.T @ yAB)
# true covariance of the unweighted estimate with mixed noise
M = np.linalg.inv(Hm.T @ Hm) @ Hm.T; Pu = M @ np.diag(np.r_[sA, sB]**2) @ M.T
fits[3] = ('A + B, unweighted', xu, Pu, RED)
for f in fits: print('fusion', f[0], f[1], np.sqrt(np.diag(f[2])))
W, H = 720, 390
L = Axes(190, 70, 210, 210, (298.5, 301.5), (-0.5, 3.5))
R = Axes(470, 70, 210, 210, (3.94, 4.06), (-0.5, 3.5))
b = text(W/2, 28, 'Two radars on the same train: weighted least squares', 14, FG, weight='600')
b += L.frame([299, 300, 301], [], xlabel='initial position x₀ (m)') + R.frame([3.95, 4.0, 4.05], [], xfmt=lambda v: f'{v:g}', xlabel='velocity v (m/s)')
for ax, tv in [(L, x0t), (R, v0t)]:
    b += line(ax.P(tv, -0.5), ax.P(tv, 3.5), SUN, 1.2, ' stroke-dasharray="4 4"')
b += text(L.X(x0t), L.y0 - 8, 'truth', 11, SUN) + text(R.X(v0t), R.y0 - 8, 'truth', 11, SUN)
for k, (lab, xe, P, col) in enumerate(fits):
    yv = 3 - k
    b += text(L.x0 - 14, L.Y(yv) + 4, lab, 12, col, 'end', '600')
    for ax, i in [(L, 0), (R, 1)]:
        s = math.sqrt(P[i, i]); a, c = ax.X(xe[i] - s), ax.X(xe[i] + s)
        b += line((a, ax.Y(yv)), (c, ax.Y(yv)), col, 2.2) + line((a, ax.Y(yv) - 5), (a, ax.Y(yv) + 5), col, 2) + line((c, ax.Y(yv) - 5), (c, ax.Y(yv) + 5), col, 2)
        b += dot(ax.X(xe[i]), ax.Y(yv), col, 4.5)
b += text(W/2, H - 30, '100 measurements from each radar over 60 s; bars are ±1σ. Weighting each measurement by 1/σ² gives the best result;', 11, MUTED)
b += text(W/2, H - 12, 'mixing them with equal weights is worse than using the good radar alone.', 11, MUTED)
svg('sensor-fusion.svg', W, H, b, 'Estimates of a train\'s initial position and velocity, with one-sigma error bars, from a precise radar alone, an imprecise radar alone, both combined with weights, and both combined without weights. The weighted combination has the smallest bars; the unweighted one is worse than the precise radar alone')


def ellipse(ax, c, P, k=1.0, n=120):
    w, V = np.linalg.eigh(P)
    out = []
    for a in np.linspace(0, 2*math.pi, n):
        v = c + k*(V @ (np.sqrt(w)*np.array([math.cos(a), math.sin(a)])))
        out.append(ax.P(v[0], v[1]))
    return out


# =====================================================================================
# 07 Nonlinear least squares: a falling body tracked by range
# =====================================================================================
rng = np.random.default_rng(5)
g = 9.8; nM = 61; sig = 0.5
tm = np.linspace(0, 3, nM)
X0, Y0 = 30.0, 110.0
rho = np.hypot(X0, Y0 - 0.5*g*tm**2) + rng.normal(0, sig, nM)
def model(x): return np.hypot(x[0], x[1] - 0.5*g*tm**2)
xc = np.array([20.0, 100.0]); path = [xc.copy()]; costs = [np.mean((rho - model(xc))**2)/2]; Ps = []
for it in range(8):
    r = model(xc); Hn = np.column_stack([xc[0]/r, (xc[1] - 0.5*g*tm**2)/r])
    P = np.linalg.inv(Hn.T @ Hn/sig**2)
    dx = P @ Hn.T @ (rho - r)/sig**2
    xc = xc + dx; path.append(xc.copy()); costs.append(np.mean((rho - model(xc))**2)/2); Ps.append(P)
    if np.linalg.norm(dx) < 1e-6: break
r = model(xc); Hn = np.column_stack([xc[0]/r, (xc[1] - 0.5*g*tm**2)/r]); Pf = np.linalg.inv(Hn.T @ Hn/sig**2)
print('NLLS path', [list(np.round(p, 3)) for p in path])
print('NLLS cost', costs)
print('NLLS final sd', np.sqrt(np.diag(Pf)), 'rho', Pf[0, 1]/math.sqrt(Pf[0, 0]*Pf[1, 1]))
W, H = 720, 430
L = Axes(70, 60, 200, 270, (-5, 45), (0, 120))
R = Axes(370, 60, 310, 270, (16, 36), (98, 112))
b = text(W/2, 28, 'Nonlinear least squares: guess, linearise, correct, repeat', 14, FG, weight='600')
b += L.frame([0, 20, 40], range(0, 121, 20), xlabel='x (m)', ylabel='y (m)')
b += R.frame(range(16, 37, 4), range(98, 113, 2), xlabel='estimated x₀ (m)', ylabel='estimated y₀ (m)')
yb = Y0 - 0.5*g*tm**2
for i in range(0, nM, 12):
    b += line(L.P(0, 0), L.P(X0, yb[i]), S3, 1, ' stroke-opacity="0.7"')
b += ''.join(dot(*L.P(X0, y), S1, 2.6) for y in yb[::3])
b += dot(*L.P(0, 0), SUN, 6) + text(L.X(1.5), L.Y(0) - 10, 'sensor', 11, SUN, 'start', '600')
b += text(L.X(X0) + 2, L.Y(Y0) - 10, 'falls from (30, 110)', 11, S1, 'middle', '600')
b += text(L.X(8), L.Y(50), 'range ρ', 11, S3, 'start', '600')
b += poly(ellipse(R, path[-1], Pf, 3), S3, 1.6) 
b += poly([R.P(*p) for p in path], SUN, 1.6, ' stroke-dasharray="5 4"')
for k, p in enumerate(path[:4]):
    px, py = R.P(*p)
    b += dot(px, py, SUN if k else RED, 4.5)
    lab = 'first guess' if k == 0 else f'iteration {k}'
    if k < 2: b += text(px + 8, py + (-8 if k == 1 else -8), lab, 11.5, FG, 'start')
    if k == 2: b += text(px + 8, py + 18, 'iterations 2–5', 11.5, FG, 'start')
b += f'<path d="M{R.X(X0) - 6:.1f},{R.Y(Y0) - 6:.1f} l12,12 m0,-12 l-12,12" stroke="{FG}" stroke-width="2"/>'
b += text(R.X(X0) + 10, R.Y(Y0) - 6, 'truth', 11.5, FG, 'start')
b += text(R.X(path[-1][0] - 3*math.sqrt(Pf[0, 0])) - 4, R.Y(path[-1][1]) + 30, '3σ ellipse', 11.5, S3, 'end', '600')
b += text(W/2, H - 30, f'{nM} range measurements (σ = {sig} m) over 3 s. Each step solves a linear least squares problem for the correction.', 11, MUTED)
b += text(W/2, H - 12, 'The ellipse is wide in x₀: seen from the sensor, a sideways shift barely changes the range.', 11, MUTED)
svg('nonlinear-ls.svg', W, H, b, 'Left: a body falling vertically from x = 30, y = 110 metres, observed by a range sensor at the origin. Right: the estimate of the starting point moving from the first guess (20, 100) to near the truth in a few iterations, ending inside a three-sigma uncertainty ellipse that is much wider in x than in y')


# =====================================================================================
# 08 / 09 Kalman filter
# =====================================================================================
W, H = 720, 300
b = text(W/2, 28, 'The Kalman filter loop', 14, FG, weight='600')
b += box(40, 110, 170, 70, MUTED, 'initial guess', 'x₀ and P₀')
b += box(270, 70, 180, 70, S1, 'PREDICT', 'x = Φx,  P = ΦPΦᵀ + Q')
b += box(270, 170, 180, 70, S2, 'UPDATE', 'K, then x and P')
b += box(510, 170, 170, 70, S3, 'new measurement', 'y, with noise R')
b += box(510, 70, 170, 70, SUN, 'best estimate', 'x and P now')
b += arrow((210, 140), (266, 112))
b += f'<path d="M330,140 L330,166" stroke="{S1}" stroke-width="1.8" marker-end="url(#a1)"/>'
b += f'<path d="M390,170 L390,144" stroke="{S2}" stroke-width="1.8" marker-end="url(#a2)"/>'
b += text(322, 157, 'step to next time', 10.5, MUTED, 'end') + text(398, 157, 'repeat', 10.5, MUTED, 'start')
b += arrow((510, 205), (454, 205), S3, m='a3') + arrow((450, 190), (506, 116), S2, m='a2')
b += text(W/2, H - 34, 'Predict moves the estimate forward with the model and lets its uncertainty grow;', 11, MUTED)
b += text(W/2, H - 16, 'update blends in the measurement and shrinks the uncertainty. Then the cycle repeats.', 11, MUTED)
svg('kalman-loop.svg', W, H, b, 'Diagram of the Kalman filter cycle: from an initial guess, a predict step propagates the state and covariance with the model, an update step blends in each new measurement using the Kalman gain, producing the best current estimate, and the loop repeats')

# --- static temperature ---
rng = np.random.default_rng(3)
nK = 50; Ttrue = 30.0; sm = 1.0
yk = Ttrue + rng.normal(0, sm, nK)
x, p = 34.0, 9.0
est, sd, gain = [], [], []
for y in yk:
    K = p/(p + sm**2); x = x + K*(y - x); p = (1 - K)*p
    est.append(x); sd.append(math.sqrt(p)); gain.append(K)
est, sd, gain = map(np.array, (est, sd, gain))
print('KF temp final', est[-1], sd[-1], 'mean', yk.mean(), 'gains', gain[:5], gain[-1])
W, H = 720, 545
ax = Axes(70, 60, 610, 250, (0, 51), (26, 35))
b = text(W/2, 28, 'Estimating a constant temperature, one reading at a time', 14, FG, weight='600')
b += ax.frame(range(0, 51, 10), range(26, 36, 2), xlabel='', ylabel='temperature (°C)')
n = np.arange(1, nK + 1)
b += band(ax, n, est - sd, est + sd, S1, 0.25)
b += line(ax.P(0, Ttrue), ax.P(51, Ttrue), SUN, 1.4, ' stroke-dasharray="6 4"')
b += ''.join(dot(*ax.P(k, y), RED, 3) for k, y in zip(n, yk))
b += poly([ax.P(0, 34)] + [ax.P(k, v) for k, v in zip(n, est)], S1, 2.4)
b += dot(*ax.P(0, 34), S1, 4.5) + text(ax.X(0.8), ax.Y(34) - 6, 'guess: 34 ± 3 °C', 11.5, S1, 'start', '600')
b += legend(ax.X(30), ax.Y(34.6), [('readings (σ = 1 °C)', RED, 'dot'), ('estimate', S1, 'line'), ('estimate ± 1σ', S1, 'band'), ('true value, 30 °C', SUN, 'dash')])
A2 = Axes(70, 350, 610, 110, (0, 51), (0, 1))
b += A2.frame(range(0, 51, 10), [0, 0.5, 1], yfmt=lambda v: f'{v:g}', xlabel='measurement number', ylabel='')
b += poly([A2.P(k, v) for k, v in zip(n, gain)], VIO, 2.2) + poly([A2.P(k, v) for k, v in zip(n, sd)], S3, 2.2, ' stroke-dasharray="5 3"')
b += text(A2.X(6), A2.Y(0.75), f'Kalman gain K: {gain[0]:.2f} at first, {gain[-1]:.3f} at the end', 11.5, VIO, 'start', '600')
b += text(A2.X(20), A2.Y(0.32), f'σ of the estimate (°C): {sd[-1]:.2f} after 50 readings', 11.5, S3, 'start', '600')
b += text(W/2, H - 12, 'Early readings move the estimate a lot; later ones only nudge it, because the filter already knows the answer well.', 11, MUTED)
svg('kalman-temperature.svg', W, H, b, f'Top: fifty noisy temperature readings scattered around 30 degrees, and the Kalman filter estimate starting from a guess of 34 and settling near 30 with a shrinking uncertainty band. Bottom: the Kalman gain falls from {gain[0]:.2f} to {gain[-1]:.3f} and the standard deviation of the estimate falls to {sd[-1]:.2f} degrees')

# --- process noise: a temperature that rises ---
rng = np.random.default_rng(8)
nL, dtL, sL = 60, 5.0, 0.3
tL = np.arange(nL)*dtL
truthL = 50 + 0.1*tL
yL = truthL + rng.normal(0, sL, nL)
def kf1(q):
    x, p, out, sdv = 45.0, 4.0, [], []
    for y in yL:
        K = p/(p + sL**2); x = x + K*(y - x); p = (1 - K)*p
        out.append(x); sdv.append(math.sqrt(p)); p = p + q
    return np.array(out), np.array(sdv)
W, H = 720, 400
ax = Axes(70, 60, 610, 260, (0, 300), (44, 82))
b = text(W/2, 28, 'Process noise: telling the filter its model is not perfect', 14, FG, weight='600')
b += ax.frame(range(0, 301, 50), range(45, 81, 5), xlabel='time (s)', ylabel='temperature (°C)')
b += ''.join(dot(*ax.P(t, y), RED, 2.6) for t, y in zip(tL, yL))
b += line(ax.P(0, 50), ax.P(300, 80), SUN, 1.4, ' stroke-dasharray="6 4"')
lagd = {}
for q, col, lab in [(0.0, S2, 'Q = 0: trusts the constant model'), (0.01, S1, 'Q = 0.01 °C²'), (0.25, S3, 'Q = 0.25 °C²')]:
    e, s_ = kf1(q); lagd[q] = (truthL - e)[-10:].mean()
    b += poly([ax.P(t, v) for t, v in zip(tL, e)], col, 2.2)
b += legend(ax.X(8), ax.Y(80), [('readings: true value rises 0.1 °C/s', RED, 'dot'), ('true value', SUN, 'dash'), (f'Q = 0: lags {lagd[0.0]:.1f} °C behind by the end, and growing', S2, 'line'), (f'Q = 0.01 °C²: constant lag of {lagd[0.01]:.1f} °C', S1, 'line'), (f'Q = 0.25 °C²: lag {lagd[0.25]:.2f} °C', S3, 'line')])
b += text(W/2, H - 30, 'The filter’s model says “the temperature is constant”. Without process noise, its gain shrinks to zero', 11, MUTED)
b += text(W/2, H - 12, 'and it stops listening to the readings. A little Q keeps the gain open.', 11, MUTED)
svg('kalman-process-noise.svg', W, H, b, f'A temperature rising steadily from 50 to 80 degrees, measured every 5 seconds, tracked by three Kalman filters whose model assumes a constant temperature: with no process noise the estimate falls further and further behind, ending {lagd[0.0]:.1f} degrees low; with small process noise it follows with a constant lag; with larger process noise it follows closely')
print('lag', lagd)

# --- free fall with a Kalman filter (notebook 09) ---
rng = np.random.default_rng(9)
gF = 9.81; x0F, v0F = 110.0, 15.0; sF = 1.0; nF = 40; dtF = 0.1; sdF = 0.05
tF = np.arange(1, nF + 1)*dtF
truthF = x0F + v0F*tF - 0.5*gF*tF**2; vtruth = v0F - gF*tF
yF = truthF + rng.normal(0, sF, nF)
Phi = np.array([[1, dtF], [0, 1]]); Gu = -gF*np.array([dtF**2/2, dtF])
Q = sdF*np.array([[dtF**3/3, dtF**2/2], [dtF**2/2, dtF]]); Hk = np.array([[1.0, 0.0]])
xs_ = np.array([120.0, 10.0]); P = np.diag([25.0, 16.0])
ef, sf_ = [], []
for y in yF:
    xs_ = Phi @ xs_ + Gu; P = Phi @ P @ Phi.T + Q
    S = Hk @ P @ Hk.T + sF**2; K = P @ Hk.T/S
    xs_ = xs_ + (K*(y - Hk @ xs_)).ravel(); P = P - K @ Hk @ P
    ef.append(xs_.copy()); sf_.append(np.sqrt(np.diag(P)))
ef, sf_ = np.array(ef), np.array(sf_)
print('free fall final', ef[-1], 'truth', truthF[-1], vtruth[-1], 'sd', sf_[-1])
W, H = 720, 495
A1 = Axes(80, 66, 600, 140, (0, 4), (-8, 8))
A2 = Axes(80, 266, 600, 140, (0, 4), (-15, 15))
b = text(W/2, 28, 'Tracking a falling ball: errors stay inside the filter’s own 3σ bounds', 14, FG, weight='600')
b += text(A1.x0, A1.y0 - 10, 'position error (m)', 12, S1, 'start', '600')
b += A1.frame([], [-8, 0, 8], yfmt=lambda v: fmt(v, 0))
b += band(A1, tF, -3*sf_[:, 0], 3*sf_[:, 0], S3, 0.2) + poly([A1.P(t, e) for t, e in zip(tF, ef[:, 0] - truthF)], S1, 2) + ''.join(dot(*A1.P(t, e), S1, 2.6) for t, e in zip(tF, ef[:, 0] - truthF))
b += ''.join(dot(*A1.P(t, e), RED, 2, ' fill-opacity="0.8"') for t, e in zip(tF, yF - truthF))
b += text(A2.x0, A2.y0 - 10, 'velocity error (m/s)', 12, S2, 'start', '600')
b += A2.frame([0, 1, 2, 3, 4], [-15, 0, 15], xfmt=lambda v: f'{v:g}', yfmt=lambda v: fmt(v, 0), xlabel='time (s)')
b += band(A2, tF, -3*sf_[:, 1], 3*sf_[:, 1], S3, 0.2) + poly([A2.P(t, e) for t, e in zip(tF, ef[:, 1] - vtruth)], S2, 2) + ''.join(dot(*A2.P(t, e), S2, 2.6) for t, e in zip(tF, ef[:, 1] - vtruth))
b += legend(A1.X(2.4), A1.Y(7.0) + 4, [('filter error', S1, 'line'), ('raw measurement error', RED, 'dot'), ('±3σ from the filter’s P', S3, 'band')])
b += text(W/2, H - 30, f'Guess 120 m and 10 m/s (truth 110 m and 15 m/s); a radar measures position only, σ = 1 m, ten times a second.', 11, MUTED)
b += text(W/2, H - 12, f'Velocity is never measured, yet after 4 s it is known to ±{sf_[-1, 1]:.1f} m/s (1σ): the model links it to the positions.', 11, MUTED)
svg('kalman-free-fall.svg', W, H, b, f'Two panels for a Kalman filter tracking a falling ball from position measurements: position error and velocity error over four seconds, both shrinking and staying inside the shaded three-sigma bounds computed by the filter; the filter position error is smaller than the raw measurement error')


# =====================================================================================
# 10 Extended Kalman filter: a ship tracked by range and bearing
# =====================================================================================
rng = np.random.default_rng(10)
nS = 101; tS = np.linspace(0, 50, nS); dS = tS[1] - tS[0]
xS = 2900 - 14*(tS + dS); yS = 1500 - 10*(tS + dS)   # as in the notebook, first sample one step in
sR, sB = 1.0, 0.06
rTrue = np.hypot(xS, yS); bTrue = np.degrees(np.arctan2(xS, yS))
rM = rTrue + rng.normal(0, sR, nS); bM = bTrue + rng.normal(0, sB, nS)
Rm = np.diag([sR**2, sB**2])
A4 = np.array([[1, 0, dS, 0], [0, 1, 0, dS], [0, 0, 1, 0], [0, 0, 0, 1]])
Q4 = 1.0*np.array([[dS**3/3, 0, dS**2/2, 0], [0, dS**3/3, 0, dS**2/2], [dS**2/2, 0, dS, 0], [0, dS**2/2, 0, dS]])
P0 = np.diag([20**2, 40**2, 15**2, 15**2])
mx = rM*np.sin(np.radians(bM)); my = rM*np.cos(np.radians(bM))
xe = np.array([mx[1], my[1], (mx[1] - mx[0])/dS, (my[1] - my[0])/dS]); P = P0.copy()
E, SD = [None, None], [None, None]
for j in range(2, nS):
    xp = A4 @ xe; Pp = A4 @ P @ A4.T + Q4
    px, py = xp[0], xp[1]; r2 = px*px + py*py; r = math.sqrt(r2)
    Hj = np.array([[px/r, py/r, 0, 0], [math.degrees(py/r2), math.degrees(-px/r2), 0, 0]])
    S = Hj @ Pp @ Hj.T + Rm; K = Pp @ Hj.T @ np.linalg.inv(S)
    res = np.array([rM[j] - r, bM[j] - math.degrees(math.atan2(px, py))]); res[1] = (res[1] + 180) % 360 - 180
    xe = xp + K @ res; P = Pp - K @ Hj @ Pp
    E.append(xe.copy()); SD.append(np.sqrt(np.diag(P)))
E = np.array(E[2:]); SD = np.array(SD[2:]); tE = tS[2:]
ex, ey = E[:, 0] - xS[2:], E[:, 1] - yS[2:]
cross = rTrue*np.radians(sB)
print('EKF final err', ex[-1], ey[-1], 'sd', SD[-1], 'vel', E[-1, 2:], 'meas cart sd ~ cross-range', cross[0], cross[-1], 'range', rTrue[0], rTrue[-1])
print('EKF raw meas cart err rms', np.sqrt(np.mean((mx - xS)**2)), np.sqrt(np.mean((my - yS)**2)), 'filter rms (last half)', np.sqrt(np.mean(ex[50:]**2)), np.sqrt(np.mean(ey[50:]**2)))
W, H = 720, 380
ax = Axes(70, 50, 400, 290, (-200, 3200), (-200, 1800))
b = text(W/2, 28, 'A ship seen by a radar: range and bearing', 14, FG, weight='600')
b += ax.frame([0, 1000, 2000, 3000], [0, 500, 1000, 1500], xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}', xlabel='east, x (m)', ylabel='north, y (m)')
b += poly([ax.P(a, c) for a, c in zip(xS, yS)], S1, 2.4)
b += dot(*ax.P(xS[0], yS[0]), S1, 4.5) + text(ax.X(xS[0]) + 6, ax.Y(yS[0]) - 10, 'start', 11, S1, 'middle', '600')
b += dot(*ax.P(xS[-1], yS[-1]), S1, 4.5) + text(ax.X(xS[-1]) - 8, ax.Y(yS[-1]) + 4, 'after 50 s', 11, S1, 'end', '600')
k = 40; px, py = ax.P(xS[k], yS[k])
b += line(ax.P(0, 0), (px, py), S3, 1.8, ' stroke-dasharray="6 4"')
b += line(ax.P(0, 0), ax.P(0, 1700), MUTED, 1.2, ' marker-end="url(#aM)"') + text(ax.X(0) + 6, ax.Y(1700) + 4, 'N', 12, FG, 'start', '600')
arc = [ax.P(500*math.sin(a), 500*math.cos(a)) for a in np.linspace(0, math.atan2(xS[k], yS[k]), 40)]
b += poly(arc, SUN, 1.8)
b += text(ax.X(260), ax.Y(560), 'β', 15, SUN, 'middle', '700')
b += text((ax.X(0) + px)/2 + 10, (ax.Y(0) + py)/2 + 18, 'r', 15, S3, 'middle', '700')
b += dot(*ax.P(0, 0), SUN, 6) + text(ax.X(0) + 10, ax.Y(0) + 16, 'radar', 11, SUN, 'start', '600')
tx = 500
b += text(tx, 90, 'State (what we want):', 12, FG, 'start', '600') + text(tx, 110, 'x, y, ẋ, ẏ', 12.5, S1, 'start')
b += text(tx, 150, 'Measurements (what we get):', 12, FG, 'start', '600')
b += text(tx, 170, 'r = √(x² + y²)', 12.5, S3, 'start') + text(tx, 190, 'β = atan2(x, y)', 12.5, SUN, 'start')
b += text(tx, 230, 'Noise:', 12, FG, 'start', '600')
b += text(tx, 250, f'σr = {sR:g} m, σβ = {sB:g}°', 12, MUTED, 'start')
b += text(tx, 270, f'0.06° at 3 km ≈ {cross[0]:.1f} m sideways', 12, MUTED, 'start')
b += text(tx, 300, 'The link between them is', 12, FG, 'start') + text(tx, 318, 'nonlinear: an EKF is needed.', 12, FG, 'start')
svg('ekf-ship.svg', W, H, b, 'A ship moving south-west in a straight line, about 3 kilometres from a radar at the origin. The radar measures the range r, the straight-line distance, and the bearing beta, the angle from north. The state is position and velocity in x and y; range and bearing are nonlinear functions of it')

W, H = 720, 545
A1 = Axes(80, 66, 600, 120, (0, 50), (-12, 12))
A2 = Axes(80, 236, 600, 120, (0, 50), (-12, 12))
A3 = Axes(80, 406, 600, 70, (0, 50), (-20, 0))
b = text(W/2, 28, 'Extended Kalman filter: position errors and velocity estimates', 14, FG, weight='600')
for A, e, s_, lab, col in [(A1, ex, SD[:, 0], 'east position error (m)', S1), (A2, ey, SD[:, 1], 'north position error (m)', S2)]:
    b += text(A.x0, A.y0 - 10, lab, 12, col, 'start', '600') + A.frame([], [-10, 0, 10], yfmt=lambda v: fmt(v, 0))
    b += band(A, tE, -3*s_, 3*s_, S3, 0.2) + ''.join(dot(*A.P(t, v), col, 2.4) for t, v in zip(tE, e))
b += text(A3.x0, A3.y0 - 10, 'velocity estimates (m/s): truth −14 east, −10 north', 12, FG, 'start', '600')
b += A3.frame(range(0, 51, 10), [-20, -10, 0], yfmt=lambda v: fmt(v, 0), xlabel='time (s)')
b += A3.clip('vc') + '<g clip-path="url(#vc)">'
b += poly([A3.P(t, v) for t, v in zip(tE, E[:, 2])], S1, 2) + poly([A3.P(t, v) for t, v in zip(tE, E[:, 3])], S2, 2)
b += line(A3.P(0, -14), A3.P(50, -14), S1, 1, ' stroke-dasharray="4 4"') + line(A3.P(0, -10), A3.P(50, -10), S2, 1, ' stroke-dasharray="4 4"')
b += '</g>'
b += legend(A1.X(34), A1.Y(10.5) + 4, [('±3σ from the filter', S3, 'band')])
b += text(W/2, H - 12, 'The ship lies east-north-east of the radar: the north error, mostly across the line of sight, comes from the bearing noise.', 11, MUTED)
svg('ekf-errors.svg', W, H, b, 'Three panels for an extended Kalman filter tracking a ship from radar range and bearing: east and north position errors over 50 seconds, inside shaded three-sigma bounds, and velocity estimates that settle near minus 14 and minus 10 metres per second')
