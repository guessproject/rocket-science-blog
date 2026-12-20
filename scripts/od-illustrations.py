"""Generate the SVG illustrations for the orbit determination articles.
Usage: python3 scripts/od-illustrations.py src/assets/od

Companion notebooks: Orbit_Determination/01-07. Simulations use fixed random seeds,
so the numbers quoted in the articles are reproducible (run with --numbers to print them).
Space weather data: scripts/data/f107.csv.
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
        elif kind == 'thin': s += line((x, yy - 4), (x + 18, yy - 4), col, 1.2)
        elif kind == 'band': s += f'<rect x="{x}" y="{yy - 10}" width="18" height="11" fill="{col}" fill-opacity="0.3"/>'
        else: s += line((x, yy - 4), (x + 18, yy - 4), col, 2.6)
        s += text(x + 26, yy, lab, size, FG, 'start')
    return s


NUMBERS = '--numbers' in sys.argv
def report(*a):
    if NUMBERS: print(*a)


# =====================================================================================
# Shared orbit tools (km, s). Two-body dynamics with the state transition matrix.
# =====================================================================================
RE = 6378.137; WE = 7.2921150e-5; CL = 299792.458


def coe2rv(a, e, i, raan, argp, nu):
    p = a*(1 - e*e); r = p/(1 + e*math.cos(nu))
    rp = np.array([r*math.cos(nu), r*math.sin(nu), 0.0])
    vp = math.sqrt(MU/p)*np.array([-math.sin(nu), e + math.cos(nu), 0.0])
    cO, sO, ci, si, cw, sw = math.cos(raan), math.sin(raan), math.cos(i), math.sin(i), math.cos(argp), math.sin(argp)
    R = np.array([[cO*cw - sO*sw*ci, -cO*sw - sO*cw*ci, sO*si],
                  [sO*cw + cO*sw*ci, -sO*sw + cO*cw*ci, -cO*si],
                  [sw*si, cw*si, ci]])
    return np.concatenate([R @ rp, R @ vp])


def deriv(y):
    """Two-body state and STM derivative; y = [r, v, Phi(36)]."""
    r = y[:3]; v = y[3:6]; rn = np.linalg.norm(r)
    a = -MU*r/rn**3
    G = MU/rn**5*(3*np.outer(r, r) - rn*rn*np.eye(3))
    A = np.zeros((6, 6)); A[:3, 3:] = np.eye(3); A[3:, :3] = G
    Phi = y[6:].reshape(6, 6)
    return np.concatenate([v, a, (A @ Phi).ravel()])


def propagate(x0, t, dt=10.0):
    """RK4 from t=0 to the sorted times t (multiples of dt). Returns states (n,6) and STMs (n,6,6)."""
    y = np.concatenate([x0, np.eye(6).ravel()]); tc = 0.0
    X, P = [], []
    for tk in t:
        while tc < tk - 1e-9:
            h = min(dt, tk - tc)
            k1 = deriv(y); k2 = deriv(y + h/2*k1); k3 = deriv(y + h/2*k2); k4 = deriv(y + h*k3)
            y = y + h/6*(k1 + 2*k2 + 2*k3 + k4); tc += h
        X.append(y[:6].copy()); P.append(y[6:].reshape(6, 6).copy())
    return np.array(X), np.array(P)


def station(lat, lon, t):
    th = math.radians(lon) + WE*t; cl = math.cos(math.radians(lat)); sl = math.sin(math.radians(lat))
    r = RE*np.array([cl*math.cos(th), cl*math.sin(th), sl])
    v = WE*np.array([-r[1], r[0], 0.0])
    return r, v


def elevation(rs, rho):
    return math.degrees(math.asin(np.dot(rs/np.linalg.norm(rs), rho/np.linalg.norm(rho))))


def ric(x):
    """Rotation from inertial to radial / in-track / cross-track."""
    r, v = x[:3], x[3:]
    R = r/np.linalg.norm(r); C = np.cross(r, v); C /= np.linalg.norm(C); I = np.cross(C, R)
    return np.array([R, I, C])


# Truth orbit: 700 km altitude, inclination 51.6 deg; two stations (California, Sicily).
X_TRUE = coe2rv(RE + 700.0, 0.001, math.radians(51.6), math.radians(40.0), math.radians(30.0), math.radians(10.0))
STATIONS = [('California', 35.0, -120.0), ('Sicily', 37.5, 14.0)]
SIG_RHO, SIG_RR = 5e-3, 5e-6          # 5 m and 5 mm/s, in km and km/s
ARC = 86400.0; DT_MEAS = 20.0; EL_MIN = 10.0


def measure(X, t):
    """Range and range-rate (and their partials w.r.t. the state) for visible station-satellite pairs."""
    out = []
    for k, tk in enumerate(t):
        for si, (_, lat, lon) in enumerate(STATIONS):
            rs, vs = station(lat, lon, tk)
            d = X[k, :3] - rs; dv = X[k, 3:] - vs
            if elevation(rs, d) < EL_MIN: continue
            rho = np.linalg.norm(d); u = d/rho; rr = np.dot(d, dv)/rho
            Hr = np.concatenate([u, np.zeros(3)])
            Hrr = np.concatenate([(dv - rr*u)/rho, u])
            out.append((k, si, rho, rr, Hr, Hrr))
    return out


t_meas = np.arange(0.0, ARC + 1, DT_MEAS)
Xt, _ = propagate(X_TRUE, t_meas)
truth_obs = measure(Xt, t_meas)
rng = np.random.default_rng(23)
OBS = [(k, si, rho + SIG_RHO*rng.standard_normal(), rr + SIG_RR*rng.standard_normal()) for k, si, rho, rr, _, _ in truth_obs]

x_est = X_TRUE + np.array([2.0, -1.0, 1.5, 1e-3, -2e-3, 0.5e-3])   # 2.7 km and 2.3 m/s off
x_init = x_est.copy()
history = []
W = np.diag([1/SIG_RHO**2, 1/SIG_RR**2])
for it in range(8):
    Xe, Phis = propagate(x_est, t_meas)
    pred = {(k, si): (rho, rr, Hr, Hrr) for k, si, rho, rr, Hr, Hrr in measure(Xe, t_meas)}
    N = np.zeros((6, 6)); b = np.zeros(6); res = []
    for k, si, yr, yrr in OBS:
        if (k, si) not in pred: continue   # not visible from the current estimate
        rho, rr, Hr, Hrr = pred[(k, si)]
        H = np.vstack([Hr, Hrr]) @ Phis[k]
        dy = np.array([yr - rho, yrr - rr])
        N += H.T @ W @ H; b += H.T @ W @ dy
        res.append((t_meas[k], si, dy[0], dy[1]))
    res = np.array(res)
    rms_r = math.sqrt(np.mean(res[:, 2]**2)); rms_rr = math.sqrt(np.mean(res[:, 3]**2))
    wrms = math.sqrt(np.mean((res[:, 2]/SIG_RHO)**2 + (res[:, 3]/SIG_RR)**2)/2)
    history.append((it, rms_r*1e3, rms_rr*1e6, wrms, res))
    dx = np.linalg.solve(N, b)
    report(f'iter {it}: n={len(res)} rms range {rms_r*1e3:.1f} m, rms rr {rms_rr*1e6:.2f} mm/s, weighted rms {wrms:.2f}, |dr| {np.linalg.norm(dx[:3])*1e3:.2f} m |dv| {np.linalg.norm(dx[3:])*1e6:.2f} mm/s')
    x_est = x_est + dx
    if np.linalg.norm(dx[:3]) < 1e-6 and it > 1: break
P0 = np.linalg.inv(N)
err = x_est - X_TRUE
Rm = ric(X_TRUE)
report('final error RIC (m):', Rm @ err[:3]*1e3, ' vel (mm/s):', Rm @ err[3:]*1e6)
Pr = Rm @ P0[:3, :3] @ Rm.T
report('sigma RIC at epoch (m):', np.sqrt(np.diag(Pr))*1e3, ' vel sigma (mm/s):', np.sqrt(np.diag(Rm @ P0[3:, 3:] @ Rm.T))*1e6)
passes = {}
for k, si, *_ in OBS:
    passes.setdefault(si, []).append(t_meas[k])
npass = sum(1 + int(np.sum(np.diff(v) > 300)) for v in passes.values())
report('passes:', npass, ' measurements:', len(OBS))

# Covariance mapped forward with the STM, P(t) = Phi P0 Phi^T, in radial/in-track/cross-track.
t_cov = np.arange(0.0, 5*86400 + 1, 120.0)
Xc, Phc = propagate(x_est, t_cov, dt=20.0)
sig_ric = []
for k in range(len(t_cov)):
    Pk = Phc[k] @ P0 @ Phc[k].T; Rk = ric(Xc[k])
    sig_ric.append(np.sqrt(np.diag(Rk @ Pk[:3, :3] @ Rk.T))*1e3)
sig_ric = np.array(sig_ric)
for d in (0, 1, 2, 3, 5):
    k = int(d*86400/120)
    report(f'sigma RIC after {d} d (m):', np.round(sig_ric[k], 2))


def nice(v):
    """Round a value up to a nice axis limit."""
    e = 10**math.floor(math.log10(v)); m = v/e
    for c in (1, 2, 2.5, 5, 10):
        if m <= c: return c*e


# Figure: what a residual is (schematic). Left: geometry at one instant; right: one pass, measured vs predicted.
W_, H_ = 720, 430
b = text(W_/2, 28, 'What is a residual? Measured minus predicted', 15, FG, weight='600')
# Left panel: the station, the true and the estimated orbit arcs, and the two ranges.
st = (70, 340)
b += line((30, 352), (330, 352), MUTED, 1) + text(330, 368, 'Earth surface', 10.5, MUTED, 'end')
b += f'<path d="M 30,150 Q 190,40 340,120" fill="none" stroke="{FG}" stroke-width="1.6" stroke-dasharray="5 4" stroke-opacity="0.7"/>'
b += f'<path d="M 30,215 Q 190,115 340,190" fill="none" stroke="{S2}" stroke-width="2"/>'
b += text(110, 72, 'true orbit (unknown)', 11, FG, 'start') + text(338, 212, 'estimated orbit', 11, S2, 'end')
def qb(p0, c, p2, u): return ((1-u)**2*p0[0] + 2*u*(1-u)*c[0] + u*u*p2[0], (1-u)**2*p0[1] + 2*u*(1-u)*c[1] + u*u*p2[1])
tru = qb((30, 150), (190, 40), (340, 120), 0.6); est = qb((30, 215), (190, 115), (340, 190), 0.66)
b += dot(*st, FG, 5) + text(st[0] - 10, st[1] + 4, 'station', 11, MUTED, 'end')
b += line(st, tru, S1, 2) + dot(*tru, S1, 5)
b += line(st, est, S2, 2, ' stroke-dasharray="6 4"') + dot(*est, S2, 5)
dpred = math.hypot(est[0] - st[0], est[1] - st[1]); dtrue = math.hypot(tru[0] - st[0], tru[1] - st[1])
ut = ((tru[0] - st[0])/dtrue, (tru[1] - st[1])/dtrue); a_e = math.atan2(est[1] - st[1], est[0] - st[0]); a_t = math.atan2(ut[1], ut[0])
arc = [(st[0] + dpred*math.cos(a), st[1] + dpred*math.sin(a)) for a in np.linspace(a_e, a_t, 20)]
b += poly(arc, S2, 1.2, ' stroke-dasharray="2 3"')
pm = (st[0] + dpred*ut[0], st[1] + dpred*ut[1])
b += line(pm, tru, ACC, 5, ' stroke-linecap="round"')
b += text((pm[0] + tru[0])/2 - 10, (pm[1] + tru[1])/2 + 4, 'r', 14, ACC, 'end', '700', italic=True)
b += text(100, 190, 'measured', 11.5, S1, 'start') + text(100, 205, 'range  y', 11.5, S1, 'start', italic=True)
b += text(200, 268, 'predicted range', 11.5, S2, 'start') + text(200, 283, 'h(x̂)', 11.5, S2, 'start', italic=True)
b += text(180, 405, 'residual  r = y − h(x̂)', 13, ACC, weight='600')
# Right panel: one pass, measurements (dots) and prediction (curve), residuals as segments.
ax = Axes(430, 70, 260, 230, (0, 10), (0, 10))
b += ax.frame([], [], xlabel='Time during one pass', ylabel='Range')
tt = np.linspace(0.6, 9.4, 12); rng_ = np.random.default_rng(3)
def tr(t): return 3.2 + 0.075*(t - 5)**2*1.6
def pr(t): return tr(t) - 0.9 - 0.12*(t - 5)
ys = tr(tt) + 0.18*rng_.standard_normal(len(tt))
tc = np.linspace(0.3, 9.7, 100)
b += poly([ax.P(a, pr(a)) for a in tc], S2, 2)
for a, y in zip(tt, ys):
    b += line(ax.P(a, y), ax.P(a, pr(a)), ACC, 1.8) + dot(*ax.P(a, y), S1, 4)
b += legend(440, 365, [('measurements y', S1, 'dot'), ('prediction h(x̂)', S2, 'line'), ('residuals', ACC, 'line')], 11)
b += text(560, 58, 'One pass: a residual at every measurement', 12, FG, weight='600')
svg('residual-concept.svg', W_, H_, b, 'Left: a station measures the range to the satellite on its true, unknown orbit, while the current estimate of the orbit predicts a different range; the residual is the measured minus the predicted value. Right: over one pass, measurements are dots and the prediction is a curve; the residuals are the vertical gaps between them, all of the same sign and following a trend, the signature of an orbit that needs correcting')

# Figure: residuals at the first, second and last iteration.
W_, H_ = 720, 560
b = text(W_/2, 28, 'Batch least squares: range residuals, iteration by iteration', 15, FG, weight='600')
panels = [(history[0], 1e-3, 'km', 'Iteration 0: the initial guess'), (history[1], 1.0, 'm', 'Iteration 1'), (history[-1], 1.0, 'm', f'Iteration {history[-1][0]}: converged')]
for j, ((it, rr, rrr, wr, res), sc, unit, title) in enumerate(panels):
    y = res[:, 2]*1e3*sc
    lim = nice(np.max(np.abs(y))*1.05)
    ax = Axes(90, 62 + 160*j, 600, 110, (0, 24), (-lim, lim))
    b += ax.frame(range(0, 25, 3) if j == 2 else [], [-lim, 0, lim], yfmt=lambda v: fmt(v, 0 if lim >= 5 else 1), xlabel='Hours since epoch' if j == 2 else '', ylabel=f'Residual [{unit}]')
    for (tt, si, dr, _), yy in zip(res, y):
        b += dot(*ax.P(tt/3600, yy), S1 if si == 0 else S2, 2.2)
    b += text(ax.x0 + 6, ax.y0 - 8, title, 12, FG, 'start', '600')
    b += text(ax.x0 + ax.w, ax.y0 - 8, f'RMS {rr/1e3:.1f} km' if j == 0 else f'RMS {rr:.1f} m', 12, ACC, 'end')
b += legend(90, 556, [('California station', S1, 'dot')]) + legend(250, 556, [('Sicily station', S2, 'dot')])
svg('batch-od-residuals.svg', W_, H_ + 14, b, 'Range residuals of a batch least squares orbit fit after successive iterations. With the initial guess, 2.7 km off, residuals reach tens of kilometres and follow clear patterns; after one correction they are a few hundred metres; at convergence they are scattered noise of about 5 metres RMS')

# Figure: position uncertainty mapped forward with the STM.
W_, H_ = 720, 380
ax = Axes(90, 50, 590, 250, (0, 5), (0, nice(sig_ric.max()*1.1)))
b = text(W_/2, 28, 'Position uncertainty (1σ) after the fit, mapped forward with the STM', 15, FG, weight='600')
b += f'<rect x="{ax.X(0):.1f}" y="{ax.y0}" width="{ax.X(1) - ax.X(0):.1f}" height="{ax.h}" fill="{S1}" fill-opacity="0.08"/>'
b += text(ax.X(0.5), ax.y0 + 16, 'measurement arc', 11, MUTED)
b += text(ax.X(3), ax.y0 + 16, 'prediction', 11, MUTED)
b += ax.frame(range(6), np.linspace(0, ax.yr[1], 6), yfmt=lambda v: fmt(v, 1), xlabel='Days since epoch', ylabel='1σ [m]')
td = t_cov/86400
for c, col in zip(range(3), (S2, S1, S3)):
    b += poly([ax.P(a, v) for a, v in zip(td, sig_ric[:, c])], col, 1.4)
b += legend(110, 100, [('in-track', S1, 'line'), ('cross-track', S3, 'line'), ('radial', S2, 'line')])
svg('batch-od-covariance.svg', W_, H_, b, 'One-sigma position uncertainty of the fitted orbit in the radial, in-track and cross-track directions over five days. It stays below half a metre during the one-day measurement arc; afterwards the in-track uncertainty grows steadily while radial and cross-track stay small and oscillate')


# =====================================================================================
# 03 Force model
# =====================================================================================
# Exponential atmosphere (Vallado, Fundamentals of Astrodynamics, table 8-4): base altitude [km], density [kg/m^3], scale height [km].
ATMO = [(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473), (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149),
        (150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628),
        (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515), (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
        (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05), (1000, 3.019e-15, 268.00)]


def density(h):
    base = [row for row in ATMO if row[0] <= h][-1]
    return base[1]*math.exp(-(h - base[0])/base[2])


J2 = 1.08263e-3; C22 = 2.44e-6
MU_M = 4902.8; MU_S = 1.32712440018e11; D_M = 384400.0; AU = 1.495978707e8
AM = 0.01; CD = 2.2; CR = 1.3; P_SUN = 4.56e-6   # area-to-mass [m^2/kg], solar pressure at 1 AU [N/m^2]
alt = np.logspace(math.log10(200), math.log10(40000), 300)
r_ = RE + alt
g0 = MU/r_**2*1e3                                   # m/s^2
acc = {
    'Earth, point mass': (g0, FG, 'line'),
    'Earth oblateness J₂': (1.5*J2*(RE/r_)**2*g0, S1, 'line'),
    'J₂₂ (equator not round)': (3*C22*(RE/r_)**2*g0, S1, 'dash'),
    'degree-18 harmonics (est.)': ((19)*math.sqrt(37)*1e-5/18**2*(RE/r_)**18*g0, MUTED, 'thin'),
    'Moon': (2*MU_M*r_/D_M**3*1e3, VIO, 'line'),
    'Sun': (2*MU_S*r_/AU**3*1e3, SUN, 'line'),
    'solar radiation pressure': (np.full_like(r_, P_SUN*CR*AM), S2, 'line'),
}
h_drag = alt[alt <= 1500]
acc_drag = np.array([0.5*CD*AM*density(h)*(MU/(RE + h))*1e6 for h in h_drag])
for h in (400, 700, 36000):
    k = np.argmin(abs(alt - h))
    report(f'accelerations at {h} km:', {n: f'{v[0][k]:.1e}' for n, v in acc.items()}, 'drag', f'{acc_drag[np.argmin(abs(h_drag - h))]:.1e}' if h < 1500 else '')

W_, H_ = 720, 470
ax = Axes(90, 50, 400, 360, (200, 40000), (1e-12, 1e2), xlog=True, ylog=True)
b = text(W_/2, 28, 'How big is each force? Acceleration against altitude', 15, FG, weight='600')
for h, lab in ((420, 'ISS'), (20200, 'GPS'), (35786, 'GEO')):
    b += line((ax.X(h), ax.y0), (ax.X(h), ax.y0 + ax.h), MUTED, 1, ' stroke-dasharray="3 4"') + text(ax.X(h), ax.y0 - 6, lab, 10.5, MUTED)
b += ax.frame([200, 1000, 10000, 40000], [10.0**k for k in range(-12, 3, 2)], xfmt=lambda v: th(v), yfmt=pow10, xlabel='Altitude [km] (log scale)', ylabel='Acceleration [m/s²]')
b += f'<g clip-path="url(#cf)">' + ax.clip('cf')
items = []
for name, (v, col, kind) in acc.items():
    extra = ' stroke-dasharray="6 4"' if kind == 'dash' else ''
    b += poly([ax.P(a, y) for a, y in zip(alt, v)], col, 1.3 if kind == 'thin' else 2.2, extra + (' stroke-opacity="0.7"' if kind == 'thin' else ''))
    items.append((name, col, kind if kind != 'line' else 'line'))
b += poly([ax.P(a, y) for a, y in zip(h_drag, acc_drag)], S3, 2.2) + '</g>'
items.insert(6, ('atmospheric drag', S3, 'line'))
b += legend(508, 70, items, 11)
b += text(508, 240, 'Satellite with A/m = 0.01 m²/kg,', 10.5, MUTED, 'start') + text(508, 255, 'C_D = 2.2, C_R = 1.3; drag from a', 10.5, MUTED, 'start') + text(508, 270, 'reference atmosphere.', 10.5, MUTED, 'start')
svg('force-magnitudes.svg', W_, H_, b, 'Accelerations acting on a satellite from 200 to 40 000 km altitude on logarithmic scales. Earth point-mass gravity dominates everywhere; oblateness J2 is about a thousand times smaller; drag is the largest non-gravitational force up to about 600 kilometres, overtakes the Sun and the Moon below about 400, and fades away above 1000; Sun and Moon grow with altitude and at GEO are comparable to J2; solar radiation pressure is constant at about ten to the minus seven')

# Figure: third-body tidal acceleration around an orbit.
W_, H_ = 720, 400
cx, cy, R0 = 250, 205, 140
b = text(W_/2, 28, 'The pull of a third body, as felt in orbit around the Earth', 15, FG, weight='600')
b += f'<circle cx="{cx}" cy="{cy}" r="{R0}" fill="none" stroke="{GRID}" stroke-width="1.5"/>'
b += f'<circle cx="{cx}" cy="{cy}" r="34" fill="#1d4ed8"/>' + text(cx, cy + 5, 'Earth', 12, FG)
for k in range(16):
    a = 2*math.pi*k/16; u = np.array([math.cos(a), math.sin(a)])
    t = 3*np.dot(u, [1, 0])*np.array([1, 0]) - u     # tidal term 3(s.r)s - r, direction of the Sun = +x
    p = (cx + R0*u[0], cy - R0*u[1]); q = (p[0] + 34*t[0], p[1] - 34*t[1])
    b += dot(*p, FG, 3) + arrow(p, q, S2, 2, 'a2')
b += arrow((490, cy), (580, cy), SUN, 2, 'aS') + text(535, cy - 12, 'to the Sun', 12, SUN)
b += f'<circle cx="650" cy="{cy}" r="26" fill="{SUN}" fill-opacity="0.9"/>'
b += text(560, 300, 'Along the Earth–Sun line: pulled away', 11.5, FG) + text(560, 318, 'from the Earth, on both sides.', 11.5, FG)
b += text(560, 345, 'Across it: pushed back towards the Earth.', 11.5, FG)
b += text(560, 100, 'a = Gm (s − r)/|s − r|³ − Gm s/s³', 12, ACC, italic=True)
svg('third-body.svg', W_, H_, b, 'Arrows around a circular orbit show the perturbing acceleration of a distant third body to the right. Where the satellite is on the Earth-Sun line, on the near or far side, the arrows point away from the Earth; where it is at right angles to that line, they point back towards the Earth')

# Figure: F10.7 solar flux.
rows = [l.strip().split(',') for l in open(os.path.join(os.path.dirname(__file__), 'data', 'f107.csv')) if l[0].isdigit()]
def yearfrac(d):
    y, m, dd = map(int, d.split('-')); return y + (m - 1)/12 + (dd - 1)/365.25
obs = [(yearfrac(r[0]), float(r[2]), float(r[3])) for r in rows if r[1] == 'obs']
pred = [(yearfrac(r[0]), float(r[3])) for r in rows if r[1] == 'pred']
W_, H_ = 720, 340
ax = Axes(80, 50, 600, 220, (2021, 2036), (50, 350))
b = text(W_/2, 28, 'Solar flux F10.7: one solar cycle observed, the next one predicted', 15, FG, weight='600')
b += ax.frame(range(2021, 2037, 3), [50, 100, 150, 200, 250, 300, 350], xlabel='Year', ylabel='F10.7 [sfu]')
b += f'<g clip-path="url(#cs)">' + ax.clip('cs')
b += poly([ax.P(a, v) for a, v, _ in obs], S1, 0.8, ' stroke-opacity="0.55"')
b += poly([ax.P(a, v) for a, _, v in obs if v > 0], S1, 2.4)
b += poly([ax.P(a, v) for a, v in pred], S2, 2.2, ' stroke-dasharray="6 4"') + '</g>'
b += legend(440, 80, [('daily observed', S1, 'thin'), ('81-day average', S1, 'line'), ('predicted (monthly)', S2, 'dash')])
peak = max(obs, key=lambda r: r[1])
report('F10.7 max daily', peak, ' min obs', min(v for _, v, _ in obs))
svg('f107.svg', W_, H_, b, 'Daily F10.7 solar flux from 2021 to 2026 with its 81-day average, rising from about 75 to peaks above 200 around 2024, then the predicted monthly values declining to a minimum near 2030 and rising again for the next cycle')


# =====================================================================================
# 04 Measurement model
# =====================================================================================
# Figure: what one range and one pair of angles say about a position (schematic, exaggerated widths).
W_, H_ = 720, 405
b = text(W_/2, 28, 'Range, angles, and both together', 15, FG, weight='600')
for j, title in enumerate(['Range only', 'Angles only', 'Range + angles']):
    ox = 20 + 230*j; st = (ox + 50, 330); sat = (ox + 150, 140)
    b += text(ox + 100, 64, title, 13, FG, weight='600')
    d = math.hypot(sat[0] - st[0], sat[1] - st[1]); ang = math.atan2(sat[1] - st[1], sat[0] - st[0])
    if j in (0, 2):   # ring of radius d +- band
        for rr, op in ((d, 1),):
            a0, a1 = ang - 0.3, ang + 0.3
            outer = [(st[0] + (d + 9)*math.cos(a), st[1] + (d + 9)*math.sin(a)) for a in np.linspace(a0, a1, 40)]
            inner = [(st[0] + (d - 9)*math.cos(a), st[1] + (d - 9)*math.sin(a)) for a in np.linspace(a1, a0, 40)]
            b += f'<polygon points="{pts(outer + inner)}" fill="{S1}" fill-opacity="0.35"/>'
    if j in (1, 2):   # wedge
        w = 0.035
        p1 = (st[0] + 250*math.cos(ang - w), st[1] + 250*math.sin(ang - w)); p2 = (st[0] + 250*math.cos(ang + w), st[1] + 250*math.sin(ang + w))
        b += f'<polygon points="{pts([st, p1, p2])}" fill="{S2}" fill-opacity="0.35"/>'
    if j == 2:
        b += f'<ellipse cx="{sat[0]}" cy="{sat[1]}" rx="9" ry="{d*0.035:.1f}" transform="rotate({math.degrees(ang):.1f} {sat[0]} {sat[1]})" fill="{S3}" fill-opacity="0.85"/>'
    b += dot(*st, FG, 5) + text(st[0], st[1] + 20, 'station', 11, MUTED)
    b += dot(*sat, FG, 3.2)
for j, (l1, l2) in enumerate([('a thin shell:', 'distance known, direction not'), ('a thin cone:', 'direction known, distance not'), ('a small region:', 'the position is fixed')]):
    b += text(130 + 230*j, 372, l1, 11.5, FG) + text(130 + 230*j, 388, l2, 11.5, MUTED)
svg('range-vs-angles.svg', W_, H_, b, 'Three sketches of what a ground station learns. A range measurement places the satellite on a thin spherical shell; a pair of angles places it in a thin cone along the line of sight; together they confine it to a small region where shell and cone intersect')

# Figure: GEO satellite seen from Sicily, angle changes caused by 1 km offsets.
r_geo = (MU*(2*math.pi/86164.0905)**-2)**(1/3)
lat_s, lon_s = 37.5, 14.0
th0 = math.radians(lon_s)
x_geo = np.array([r_geo*math.cos(th0), r_geo*math.sin(th0), 0.0, -math.sqrt(MU/r_geo)*math.sin(th0), math.sqrt(MU/r_geo)*math.cos(th0), 0.0])
t_geo = np.arange(0.0, 2*86400 + 1, 600.0)
Rg = ric(x_geo)


def radec(X):
    out = []
    for k, tk in enumerate(t_geo):
        rs, _ = station(lat_s, lon_s, tk); d = X[k, :3] - rs
        out.append((math.atan2(d[1], d[0]), math.asin(d[2]/np.linalg.norm(d))))
    return np.unwrap(np.array(out), axis=0)


X0, _ = propagate(x_geo, t_geo, 60.0); ad0 = radec(X0)
ASEC = 180/math.pi*3600
shifts = {}
for c, name in enumerate(['radial', 'in-track', 'cross-track']):
    dx = np.zeros(6); dx[:3] = Rg[c]*1.0
    X1, _ = propagate(x_geo + dx, t_geo, 60.0)
    shifts[name] = (radec(X1) - ad0)*ASEC
    shifts[name][:, 0] *= math.cos(ad0[0, 1])   # RA difference projected on the sky
    report(f'GEO 1 km {name}: max |dRA| {np.max(abs(shifts[name][:, 0])):.1f}", max |dDec| {np.max(abs(shifts[name][:, 1])):.1f}", at t=0 {shifts[name][0]}')
report('GEO topocentric range [km]', np.linalg.norm(X0[0, :3] - station(lat_s, lon_s, 0)[0]))
W_, H_ = 720, 470
b = text(W_/2, 28, 'A geostationary satellite seen from Sicily: what a 1 km offset does to the angles', 15, FG, weight='600')
hrs = t_geo/3600
for j, (comp, lab) in enumerate([(0, 'Right ascension change [arcsec]'), (1, 'Declination change [arcsec]')]):
    lim = nice(max(np.max(abs(v[:, comp])) for v in shifts.values())*1.05)
    ax = Axes(90, 56 + 200*j, 590, 150, (0, 48), (-lim, lim))
    b += ax.frame(range(0, 49, 6) if j == 1 else [], np.linspace(-lim, lim, 5), yfmt=lambda v: fmt(v, 0), xlabel='Hours' if j == 1 else '', ylabel=lab.split(' [')[0].replace('Right ascension', 'RA').replace('Declination', 'Dec') + ' ["]')
    for name, col in (('radial', S2), ('in-track', S1), ('cross-track', S3)):
        b += poly([ax.P(a, v) for a, v in zip(hrs, shifts[name][:, comp])], col, 2)
b += legend(110, 74, [('1 km radial', S2, 'line'), ('1 km in-track', S1, 'line'), ('1 km cross-track', S3, 'line')], 11)
svg('geo-angles.svg', W_, H_, b, 'Changes in right ascension and declination of a geostationary satellite seen from Sicily over two days, after moving its initial position by one kilometre. An in-track offset shifts right ascension by a few arcseconds; a cross-track offset makes declination oscillate once a day; a radial offset at first barely shows but then makes right ascension drift by tens of arcseconds per day, because it changes the orbital period')


# =====================================================================================
# 06 Optical and radar sensors
# =====================================================================================
# A pass of the 700 km satellite over the Sicily station: range, range-rate, elevation.
t_pass = np.arange(0.0, ARC + 1, 10.0)
Xp, _ = propagate(X_TRUE, t_pass)
rows_p = []
for k, tk in enumerate(t_pass):
    rs, vs = station(37.5, 14.0, tk); d = Xp[k, :3] - rs; dv = Xp[k, 3:] - vs
    rows_p.append((tk, np.linalg.norm(d), np.dot(d, dv)/np.linalg.norm(d), elevation(rs, d)))
rows_p = np.array(rows_p)
vis = rows_p[:, 3] > 0
# longest pass
segs = np.split(np.arange(len(t_pass))[vis], np.where(np.diff(np.arange(len(t_pass))[vis]) > 1)[0] + 1)
best = max(segs, key=lambda s: rows_p[s, 3].max())
pp = rows_p[best]; tmin = (pp[:, 0] - pp[0, 0])/60
report(f'pass: duration {tmin[-1]:.1f} min, max el {pp[:,3].max():.1f}, min range {pp[:,1].min():.0f} km, range-rate {pp[:,2].min():.2f}..{pp[:,2].max():.2f} km/s')
W_, H_ = 720, 500
b = text(W_/2, 28, 'One pass of a 700 km satellite over a radar in Sicily', 15, FG, weight='600')
spec = [(1, 'Range [km]', S1, (0, nice(pp[:, 1].max()))), (2, 'Range-rate [km/s]', S2, (-8, 8)), (3, 'Elevation [°]', S3, (0, 90))]
for j, (c, lab, col, yr) in enumerate(spec):
    ax = Axes(90, 52 + 140*j, 590, 100, (0, math.ceil(tmin[-1])), yr)
    yt = np.linspace(yr[0], yr[1], 3)
    b += ax.frame(range(0, int(math.ceil(tmin[-1])) + 1, 2) if j == 2 else [], yt, yfmt=lambda v: fmt(v, 0), xlabel='Minutes since rise' if j == 2 else '', ylabel=lab)
    if j == 1: b += line(ax.P(0, 0), ax.P(ax.xr[1], 0), MUTED, 1, ' stroke-dasharray="3 3"')
    b += poly([ax.P(a, v) for a, v in zip(tmin, pp[:, c])], col, 2.4)
kc = int(np.argmin(pp[:, 1]))
for j in range(3):
    x = 90 + 590*tmin[kc]/math.ceil(tmin[-1])
    b += line((x, 52 + 140*j), (x, 152 + 140*j), FG, 1, ' stroke-dasharray="2 4" stroke-opacity="0.6"')
b += text(90 + 590*tmin[kc]/math.ceil(tmin[-1]) + 6, 64, 'closest approach', 11, FG, 'start')
svg('radar-pass.svg', W_, H_, b, f'Range, range-rate and elevation of a satellite in a 700 kilometre orbit during a {tmin[-1]:.0f}-minute pass over a station in Sicily. Range falls from over 3000 km to a minimum at closest approach and rises again; range-rate goes from about minus 6 to plus 6 km/s, crossing zero exactly at closest approach, where elevation peaks')

# Light-time iteration for a visible geometry (the pass above, at mid-pass and at rise).
for k in (best[0] + 3, best[kc]):
    tr = t_pass[k]; rs, _ = station(37.5, 14.0, tr)
    def sat_at(t):
        X, _ = propagate(X_TRUE, [t], 1.0); return X[0, :3]
    # interpolate quickly with a short local propagation from the nearest grid state
    def sat_local(t):
        k0 = int(t//10); x = Xp[k0]; X, _ = propagate(x, [t - t_pass[k0]], 0.05); return X[0, :3]
    rho0 = np.linalg.norm(sat_local(tr) - rs); tau = rho0/CL; hist = []
    for it in range(5):
        rho = np.linalg.norm(sat_local(tr - tau) - rs); hist.append((it + 1, rho/CL, rho)); tau = rho/CL
    report(f'light time at t={tr:.0f} s el {rows_p[k,3]:.1f}: instantaneous {rho0:.6f} km, corrected {rho:.6f} km, diff {1e3*(rho - rho0):.2f} m, tau {tau*1e3:.4f} ms, iterations', [(i, f'{t:.12f}') for i, t, _ in hist])


# =====================================================================================
# 05 Stochastic models and process noise (a toy, scalar version of the ballistic coefficient example)
# =====================================================================================
rng = np.random.default_rng(5)
SPIN = 1.5                                       # hours: period of the attitude-driven oscillation
def bc_true(t): return 20 + 15*np.sin(2*np.pi*t/SPIN)   # correction to the declared ballistic coefficient [%]
dt5 = 2/60; t5 = np.arange(0, 24 + 1e-9, dt5); T_END = 12.0; SIG_Z = 8.0
z5 = bc_true(t5) + SIG_Z*rng.standard_normal(len(t5))


def run_filter(kind):
    if kind == 'gm':     tau, sw = 3.0, 40.0
    elif kind == 'vas':  tau, sw = 0.75, 30.0
    if kind == 'rw':
        x = np.array([0.0]); P = np.array([[40.0**2]]); Hm = np.array([[1.0]])
    elif kind == 'gm':
        x = np.array([0.0]); P = np.array([[sw**2]]); Hm = np.array([[1.0]])
    else:
        x = np.array([0.0, 0.0]); P = np.diag([sw**2, 30.0**2]); Hm = np.array([[1.0, 0.0]])
    est = []
    for k, tk in enumerate(t5):
        if k > 0:
            if kind == 'rw':
                F = np.eye(1); Q = np.array([[15.0**2*dt5]])
            else:
                ph = math.exp(math.log(0.5)/tau*dt5)
                if kind == 'gm': F = np.array([[ph]]); Q = np.array([[(1 - ph**2)*sw**2]])
                else: F = np.array([[ph, 1 - ph], [0, 1]]); Q = np.diag([(1 - ph**2)*sw**2, 0.0])
            x = F @ x; P = F @ P @ F.T + Q
        if tk <= T_END:
            S = Hm @ P @ Hm.T + SIG_Z**2; K = P @ Hm.T/S
            x = x + (K*(z5[k] - Hm @ x)).ravel(); P = (np.eye(len(x)) - K @ Hm) @ P
        est.append((x[0], math.sqrt(P[0, 0]), x[-1] if kind == 'vas' else np.nan, math.sqrt(P[-1, -1]) if kind == 'vas' else np.nan))
    return np.array(est)


runs = {k: run_filter(k) for k in ('gm', 'vas', 'rw')}
for k, e in runs.items():
    i12 = int(T_END/dt5); i24 = len(t5) - 1
    m = (t5 > 3) & (t5 <= T_END)
    report(f'{k}: rms err (3-12 h) {np.sqrt(np.mean((e[m, 0] - bc_true(t5[m]))**2)):.1f}%, at 12 h x={e[i12,0]:.1f} s={e[i12,1]:.1f}, at 24 h x={e[i24,0]:.1f} s={e[i24,1]:.1f}, mean est {e[i12,2]:.1f}+-{e[i12,3]:.1f}')
W_, H_ = 720, 580
b = text(W_/2, 28, 'Three stochastic models, one varying drag parameter, a gap in the data', 15, FG, weight='600')
titles = {'gm': 'Gauss–Markov (known mean, half-life 3 h)', 'vas': 'Vasicek (estimated mean, half-life 45 min)', 'rw': 'Random walk'}
for j, (k, col) in enumerate((('gm', S1), ('vas', S3), ('rw', S2))):
    e = runs[k]; ax = Axes(90, 62 + 165*j, 590, 120, (0, 24), (-60, 100) if k != 'rw' else (-60, 180))
    b += f'<rect x="{ax.X(T_END):.1f}" y="{ax.y0}" width="{ax.X(24) - ax.X(T_END):.1f}" height="{ax.h}" fill="{FG}" fill-opacity="0.05"/>'
    if j == 0: b += text(ax.X(18), ax.y0 + 14, 'no measurements', 11, MUTED)
    yt = [-50, 0, 50, 100] if k != 'rw' else [-50, 0, 50, 100, 150]
    b += ax.frame(range(0, 25, 3) if j == 2 else [], yt, yfmt=lambda v: fmt(v, 0), xlabel='Hours' if j == 2 else '', ylabel='Correction [%]')
    b += f'<g clip-path="url(#c5{k})">' + ax.clip(f'c5{k}')
    b += band(ax, t5, e[:, 0] - e[:, 1], e[:, 0] + e[:, 1], col, 0.25)
    b += poly([ax.P(a, v) for a, v in zip(t5[t5 <= T_END], bc_true(t5[t5 <= T_END]))], MUTED, 1.2, ' stroke-dasharray="3 3"')
    b += poly([ax.P(a, v) for a, v in zip(t5, e[:, 0])], col, 1.8)
    if k == 'vas': b += poly([ax.P(a, v) for a, v in zip(t5, e[:, 2])], VIO, 2, ' stroke-dasharray="6 4"')
    b += line(ax.P(0, 0), ax.P(24, 0), FG, 0.8, ' stroke-opacity="0.5"') + '</g>'
    b += text(ax.x0 + 4, ax.y0 - 7, titles[k], 12, FG, 'start', '600')
b += legend(400, 566, [('truth', MUTED, 'dash')]) + legend(480, 566, [('estimate ±1σ', S1, 'band')]) + legend(600, 566, [('estimated mean', VIO, 'dash')])
svg('stochastic-models.svg', W_, H_ + 10, b, 'A drag correction that oscillates around plus 20 percent is estimated for 12 hours with three stochastic models, then measurements stop. Gauss-Markov follows the oscillation and in the gap decays to zero, the declared mean, with an uncertainty that levels off. Vasicek also learns the mean, about 20 percent, and decays towards it. The random walk holds its last value while its uncertainty grows without limit')

# Figure: constant fit versus piecewise-constant fits.
m = t5 <= T_END; tt, zz = t5[m], z5[m]
W_, H_ = 720, 345
ax = Axes(90, 50, 590, 220, (0, 12), (-20, 60))
b = text(W_/2, 28, 'Least squares with a constant model: one fit, or one per interval', 15, FG, weight='600')
b += ax.frame(range(0, 13, 2), [-20, 0, 20, 40, 60], yfmt=lambda v: fmt(v, 0), xlabel='Hours', ylabel='Correction [%]')
b += ''.join(dot(*ax.P(a, v), MUTED, 1.6, ' fill-opacity="0.6"') for a, v in zip(tt, zz))
b += poly([ax.P(a, v) for a, v in zip(tt, bc_true(tt))], FG, 1.2, ' stroke-dasharray="3 3"')
c_all = zz.mean(); b += line(ax.P(0, c_all), ax.P(12, c_all), S1, 2.6)
edges = np.arange(0, 12 + 1e-9, 0.75); pw = []
for a0, a1 in zip(edges[:-1], edges[1:]):
    sel = (tt >= a0) & (tt < a1); v = zz[sel].mean(); pw.append((a0, a1, v))
    b += line(ax.P(a0, v), ax.P(a1, v), S2, 2.6)
rms_c = np.sqrt(np.mean((c_all - bc_true(tt))**2))
rms_p = np.sqrt(np.mean([(v - bc_true(a))**2 for a in tt for a0, a1, v in pw if a0 <= a < a1]))
report(f'constant fit {c_all:.1f}%, rms vs truth {rms_c:.1f}; piecewise rms {rms_p:.1f}')
b += legend(100, 330, [('one constant for 12 h', S1, 'line')]) + legend(300, 330, [('one constant every 45 min', S2, 'line')]) + legend(530, 330, [('truth', FG, 'dash')])
svg('piecewise-least-squares.svg', W_, H_, b, 'Noisy measurements of a drag correction oscillating between 5 and 35 percent. A single least squares constant gives the average, about 20 percent, and misses the oscillation; constants fitted every 45 minutes follow it roughly as a staircase')


# =====================================================================================
# 07 GPS: what a pseudorange is (schematic)
# =====================================================================================
def sat_icon(x, y, col=FG):
    return f'<rect x="{x - 7:.1f}" y="{y - 5:.1f}" width="14" height="10" rx="2" fill="{col}"/>' + line((x - 13, y), (x + 13, y), col, 2)
def clock(x, y, col, hands=(0.0, 0.75), r=11):
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1a2446" stroke="{col}" stroke-width="1.6"/>'
    for f, L in zip(hands, (0.75, 0.5)):
        a = 2*math.pi*f - math.pi/2
        s += line((x, y), (x + L*r*math.cos(a), y + L*r*math.sin(a)), col, 1.6, ' stroke-linecap="round"')
    return s


W_, H_ = 720, 440
b = text(W_/2, 28, 'What is a pseudorange? A travel time, read on two clocks that disagree', 15, FG, weight='600')
# Left panel: one satellite, one receiver, the signal and the two clocks; below, the pseudorange split in two.
b += text(180, 62, 'One satellite: what the receiver measures', 12.5, FG, weight='600')
sp, rp = (70, 115), (280, 265)
b += line((190, 280), (340, 280), MUTED, 1) + text(340, 296, 'ground', 10.5, MUTED, 'end')
d = math.hypot(rp[0] - sp[0], rp[1] - sp[1]); ux, uy = (rp[0] - sp[0])/d, (rp[1] - sp[1])/d; nx, ny = -uy, ux
wave = [(sp[0] + ux*s + nx*5*math.sin(s/6), sp[1] + uy*s + ny*5*math.sin(s/6)) for s in np.linspace(18, d - 9, 160)]
b += poly(wave, ACC, 1.6)
b += text(196, 180, 'signal at', 11, ACC, 'start') + text(196, 194, 'speed c', 11, ACC, 'start', italic=True)
b += sat_icon(*sp) + dot(*rp, FG, 5)
b += clock(118, 92, S1) + text(136, 89, 'atomic clock', 11, S1, 'start') + text(136, 103, 'sends at t₁', 11, FG, 'start')
b += clock(222, 262, S2, (0.12, 0.8)) + text(204, 259, 'quartz clock', 11, S2, 'end') + text(204, 273, 'receives at t₂', 11, FG, 'end')
b += text(rp[0] + 10, rp[1] - 8, 'receiver', 11, MUTED, 'start')
# The bar: true range (blue) plus clock error (orange) = pseudorange
x0, x1, x2, yb = 40, 250, 320, 345
b += line((x0, yb), (x1, yb), S1, 9) + line((x1, yb), (x2, yb), S2, 9)
b += text((x0 + x1)/2, yb - 13, 'true range  ‖s − u‖', 11.5, S1) + text((x1 + x2)/2, yb - 13, 'c·t<tspan baseline-shift="sub" font-size="8">u</tspan>', 11.5, S2, italic=True)
b += f'<path d="M {x0},{yb + 12} v 6 H {x2} v -6" fill="none" stroke="{ACC}" stroke-width="1.4"/>'
b += text((x0 + x2)/2, yb + 34, 'pseudorange  ρ̃ = c (t₂ − t₁)', 12.5, ACC, weight='600')
b += text((x0 + x2)/2, yb + 54, 'receiver clock off by t<tspan baseline-shift="sub" font-size="8">u</tspan>: 1 ms ≈ 300 km', 11, MUTED)
# Right panel: several satellites, the same clock error on every pseudorange.
b += text(540, 62, 'Every satellite: the same extra c·t<tspan baseline-shift="sub" font-size="8">u</tspan>', 12.5, FG, weight='600')
rx, ry = 545, 290; off = 52
b += f'<path d="M 380,{ry + 18} Q {rx},{ry - 22} 710,{ry + 18}" fill="none" stroke="{MUTED}" stroke-width="1"/>'
b += text(706, ry + 34, 'Earth', 10.5, MUTED, 'end')
for k, (sx, sy) in enumerate([(415, 112), (520, 98), (668, 125)]):
    dd = math.hypot(rx - sx, ry - sy); ux, uy = (rx - sx)/dd, (ry - sy)/dd
    b += line((sx, sy), (rx, ry), S1, 2)
    ex, ey = rx + off*ux, ry + off*uy
    b += line((rx, ry), (ex, ey), S2, 4.5, ' stroke-linecap="round"')
    a0 = math.atan2(uy, ux); R = dd + off
    arc = [(sx + R*math.cos(a), sy + R*math.sin(a)) for a in np.linspace(a0 - 0.13, a0 + 0.13, 30)]
    b += poly(arc, S2, 1.2, ' stroke-dasharray="4 3"')
    b += sat_icon(sx, sy) + text(sx, sy - 13, f'satellite {k + 1}', 10.5, MUTED)
b += dot(rx, ry, FG, 5) + text(rx + 10, ry - 4, 'receiver  u', 11, FG, 'start')
b += legend(395, 372, [('true ranges ‖sᵢ − u‖', S1, 'line'), ('the same c·t<tspan baseline-shift="sub" font-size="8">u</tspan> added to each', S2, 'line'), ('where each pseudorange puts the receiver', S2, 'dash')], 11)
b += text(540, 432, 'Unknowns: x, y, z and t<tspan baseline-shift="sub" font-size="8">u</tspan>, so at least four satellites', 11.5, ACC)
svg('gps-pseudorange.svg', W_, H_, b, 'Left: a GPS satellite with an atomic clock sends a signal at time t1; the receiver, with a cheaper quartz clock, receives it at t2. Multiplying the travel time by the speed of light gives the pseudorange, which is the true distance plus c times the receiver clock offset. Right: three satellites and one receiver; every pseudorange is longer than the true range by the same amount, so the pseudorange circles all miss the receiver by the same distance. The clock offset is a fourth unknown alongside the three coordinates, so at least four satellites are needed')

# =====================================================================================
# 07 GPS: dilution of precision, in a vertical plane (unknowns: east, up, receiver clock)
# =====================================================================================
def dop(elev_deg):
    G = np.array([[-math.cos(math.radians(e)), -math.sin(math.radians(e)), 1.0] for e in elev_deg])
    C = np.linalg.inv(G.T @ G)
    return C, math.sqrt(C[0, 0]), math.sqrt(C[1, 1]), math.sqrt(C[2, 2]), math.sqrt(np.trace(C))


GOOD = [15, 55, 125, 165]; BAD = [70, 80, 95, 105]
W_, H_ = 720, 405
b = text(W_/2, 28, 'Dilution of precision: same receiver, same errors, different geometry', 15, FG, weight='600')
for j, (els, title) in enumerate(((GOOD, 'Satellites spread across the sky'), (BAD, 'Satellites bunched overhead'))):
    C, hd, vd, td, gd = dop(els)
    report(f'DOP {title}: horizontal {hd:.2f}, vertical {vd:.2f}, time {td:.2f}, geometric {gd:.2f}')
    ox = 30 + 340*j; rx, ry = ox + 160, 245
    b += text(ox + 160, 62, title, 13, FG, weight='600')
    b += line((ox + 10, ry), (ox + 310, ry), MUTED, 1) + text(ox + 310, ry + 16, 'horizon', 10.5, MUTED, 'end')
    for e in els:
        u = (math.cos(math.radians(e)), -math.sin(math.radians(e)))
        sx, sy = rx + 140*u[0], ry + 140*u[1]
        b += line((rx, ry), (sx, sy), MUTED, 1, ' stroke-dasharray="3 4"')
        nx, ny = -u[1], u[0]   # strip across the line of sight, at the receiver
        L = 45; wd = 5
        p = [(rx + L*nx + wd*u[0], ry + L*ny + wd*u[1]), (rx - L*nx + wd*u[0], ry - L*ny + wd*u[1]), (rx - L*nx - wd*u[0], ry - L*ny - wd*u[1]), (rx + L*nx - wd*u[0], ry + L*ny - wd*u[1])]
        b += f'<polygon points="{pts(p)}" fill="{S1}" fill-opacity="0.16"/>'
        b += f'<rect x="{sx - 7:.1f}" y="{sy - 5:.1f}" width="14" height="10" rx="2" fill="{FG}"/>' + line((sx - 13, sy), (sx + 13, sy), FG, 2)
    # 1-sigma ellipse of the east-up position error, scaled by the strip half-width
    vals, vecs = np.linalg.eigh(C[:2, :2]); k = 4
    ang = math.degrees(math.atan2(-vecs[1, 1], vecs[0, 1]))
    b += f'<ellipse cx="{rx}" cy="{ry}" rx="{k*math.sqrt(vals[1]):.1f}" ry="{k*math.sqrt(vals[0]):.1f}" transform="rotate({ang:.1f} {rx} {ry})" fill="{S2}" fill-opacity="0.55" stroke="{S2}" stroke-width="1.5"/>'
    b += dot(rx, ry, FG, 3)
    b += text(ox + 160, 385, f'horizontal DOP {hd:.1f}   ·   vertical DOP {vd:.1f}', 12, ACC)
svg('gps-dop.svg', W_, H_, b, 'Two sketches of a GPS receiver with four satellites, drawn in a vertical plane. With satellites spread from horizon to horizon the error ellipse of the position is small. With the four satellites bunched overhead the same range errors produce an ellipse stretched vertically, more than ten times taller, because height and receiver clock error become hard to tell apart: a large dilution of precision')

# Navigation solution: four pseudoranges, Newton iterations on position and clock (3D, ECEF, km).
rng = np.random.default_rng(7)
user = np.array([RE*math.cos(math.radians(37.5))*math.cos(math.radians(14)), RE*math.cos(math.radians(37.5))*math.sin(math.radians(14)), RE*math.sin(math.radians(37.5))])
up = user/np.linalg.norm(user); east = np.cross([0, 0, 1], up); east /= np.linalg.norm(east); north = np.cross(up, east)
sats = []
for az, el in ((30, 70), (120, 25), (220, 40), (320, 30), (180, 15)):
    a, e = math.radians(az), math.radians(el)
    los = math.cos(e)*math.sin(a)*east + math.cos(e)*math.cos(a)*north + math.sin(e)*up
    # distance along the line of sight to the GPS orbit radius (26 560 km)
    bq = 2*np.dot(user, los); cq = np.dot(user, user) - 26560.0**2
    sats.append(user + (-bq + math.sqrt(bq*bq - 4*cq))/2*los)
sats = np.array(sats); clock = 1e-3*CL     # receiver clock off by 1 ms -> about 300 km
pr = np.linalg.norm(sats - user, axis=1) + clock + 0.003*rng.standard_normal(len(sats))
xg = np.zeros(4)
for it in range(7):
    d = np.linalg.norm(sats - xg[:3], axis=1)
    G = np.hstack([-(sats - xg[:3])/d[:, None], np.ones((len(sats), 1))])
    dx = np.linalg.lstsq(G, pr - (d + xg[3]), rcond=None)[0]; xg += dx
    report(f'nav iter {it + 1}: position error {np.linalg.norm(xg[:3] - user)*1e3:.1f} m, clock {xg[3]/CL*1e3:.6f} ms, |dx| {np.linalg.norm(dx[:3]):.4f} km')
    if np.linalg.norm(dx) < 1e-9: break


# =====================================================================================
# 01 The orbit determination problem: diagrams
# =====================================================================================
W_, H_ = 720, 380
b = text(W_/2, 28, 'Orbit determination: measurements and models in, best orbit out', 15, FG, weight='600')
b += box(250, 52, 220, 54, ACC, 'Measurements y', 'range, Doppler, angles, GPS')
b += box(20, 150, 210, 70, S1, 'Force model', 'ẋ = f(x, t) + w')
b += text(125, 238, 'gravity, drag, Sun and Moon…', 11, MUTED) + text(125, 254, '+ process noise for what is missing', 11, MUTED)
b += box(490, 150, 210, 70, S2, 'Sensor model', 'y = h(x, t) + ε')
b += text(595, 238, 'measurement model h', 11, MUTED) + text(595, 254, '+ bias model for the errors ε', 11, MUTED)
b += box(260, 150, 200, 70, S3, 'Estimator', 'least squares or Kalman')
b += box(240, 290, 240, 60, FG, 'Estimated state x̂', 'with its covariance P')
b += arrow((360, 106), (360, 148), ACC, 1.8, 'aF') + arrow((230, 185), (258, 185), S1, 1.8, 'a1') + arrow((490, 185), (462, 185), S2, 1.8, 'a2') + arrow((360, 220), (360, 288), S3, 1.8, 'a3')
svg('od-process.svg', W_, H_, b, 'Block diagram of orbit determination: measurements enter an estimator, least squares or a Kalman filter, which also uses a force model, the equations of motion plus process noise, and a sensor model, a measurement model plus a bias model; the output is the estimated state with its covariance')

W_, H_ = 720, 330
b = text(W_/2, 28, 'Three families of orbit determination methods', 15, FG, weight='600')
cols = [('Initial OD', S1, ['measurements', 'station positions'], ['a first position', 'and velocity'], 'Gauss, Laplace, Gibbs…'),
        ('Batch least squares', S3, ['measurements', 'station positions', 'a starting orbit'], ['a refined orbit', 'its covariance'], 'all data at once, iterated'),
        ('Sequential (Kalman)', S2, ['measurements', 'station positions', 'a starting orbit', 'its covariance'], ['orbit and covariance', 'updated at every', 'measurement'], 'one measurement at a time')]
for j, (title, col, ins, outs, note) in enumerate(cols):
    x = 30 + 235*j
    b += box(x, 56, 190, 50, col, title)
    b += text(x + 95, 128, 'needs', 11, MUTED, weight='600') + ''.join(text(x + 95, 146 + 16*i, t, 11.5, FG) for i, t in enumerate(ins))
    b += text(x + 95, 228, 'gives', 11, MUTED, weight='600') + ''.join(text(x + 95, 246 + 16*i, t, 11.5, ACC) for i, t in enumerate(outs))
    b += text(x + 95, 312, note, 11, MUTED, italic=True)
    if j < 2: b += arrow((x + 192, 81), (x + 233, 81), MUTED, 1.6)
svg('od-methods.svg', W_, H_, b, 'Three method families side by side. Initial orbit determination needs only measurements and station positions and gives a first position and velocity. Batch least squares also needs a starting orbit and gives a refined orbit with its covariance. Sequential processing also needs the starting covariance and updates orbit and covariance at every measurement')
