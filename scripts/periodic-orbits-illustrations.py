"""Generate the SVG illustrations for the periodic-orbit sections of the three-body article.
Usage: python3 scripts/periodic-orbits-illustrations.py src/assets/three-body/periodic

Everything is computed from scratch in the Earth-Moon circular restricted three-body problem
(same mass parameter and drawing style as scripts/three-body-illustrations.py): Lyapunov and
halo orbits by single shooting and continuation, Poincare maps by integrating to y = 0.
Needs numpy and scipy. The full Poincare map takes about a minute on four cores.
"""
import math, os, sys
from multiprocessing import Pool
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

OUT = sys.argv[1] if len(sys.argv) > 1 else 'src/assets/three-body/periodic'
os.makedirs(OUT, exist_ok=True)

FG = '#e6e9f2'; MUTED = '#9aa4bf'; ACC = '#7dd3fc'; SUN = '#fbbf24'; RED = '#f87171'; GRID = '#2a3558'
S1, S2, S3 = '#338ced', '#e76624', '#00a888'
MOON = '#c9ced8'; PLATE = '#121a33'
FONT = 'font-family="Inter, system-ui, sans-serif"'
MU = 0.012150584673413888
R_MOON = 1737.4/389703.0   # Moon radius in length units
R_EARTH = 6378.1/389703.0
RTOL = ATOL = 1e-12


# ------------------------------------------------------------------ dynamics
def eom(t, s):
    x, y, z, vx, vy, vz = s
    r1 = math.sqrt((x + MU)**2 + y*y + z*z); r2 = math.sqrt((x - 1 + MU)**2 + y*y + z*z)
    a1, a2 = (1 - MU)/r1**3, MU/r2**3
    return [vx, vy, vz,
            x + 2*vy - a1*(x + MU) - a2*(x - 1 + MU),
            y - 2*vx - a1*y - a2*y,
            -a1*z - a2*z]


def jac(s):
    x, y, z = s[:3]
    r1v = np.array([x + MU, y, z]); r2v = np.array([x - 1 + MU, y, z])
    r1, r2 = np.linalg.norm(r1v), np.linalg.norm(r2v)
    G = -(1 - MU)/r1**3*np.eye(3) - MU/r2**3*np.eye(3) \
        + 3*(1 - MU)/r1**5*np.outer(r1v, r1v) + 3*MU/r2**5*np.outer(r2v, r2v)
    G[0, 0] += 1; G[1, 1] += 1
    A = np.zeros((6, 6)); A[:3, 3:] = np.eye(3); A[3:, :3] = G
    A[3, 4] = 2; A[4, 3] = -2
    return A


def eom_stm(t, w):
    s = w[:6]; Phi = w[6:].reshape(6, 6)
    return np.concatenate([eom(t, s), (jac(s) @ Phi).ravel()])


def cross_y(t, s): return s[1]


def half_period(s0, stm=False, tmin=0.05, tmax=20):
    """Integrate to the next crossing of y = 0 (after tmin). Returns time, state, STM, solution."""
    sgn = 1.0 if s0[4] >= 0 else -1.0    # y first grows in the direction of vy0
    ev = lambda t, w: sgn*w[1] if t > tmin else 1.0
    ev.terminal = True
    w0 = np.concatenate([s0, np.eye(6).ravel()]) if stm else np.array(s0, float)
    sol = solve_ivp(eom_stm if stm else eom, (0, tmax), w0, method='DOP853', rtol=RTOL, atol=ATOL,
                    events=ev, dense_output=True)
    te = sol.t_events[0][0]; we = sol.y_events[0][0]
    return te, we[:6], (we[6:].reshape(6, 6) if stm else None), sol


def propagate(s0, T, n=1500):
    t = np.linspace(0, T, n)
    sol = solve_ivp(eom, (0, T), s0, method='DOP853', rtol=RTOL, atol=ATOL, t_eval=t)
    return sol.y


def jacobi(s):
    x, y, z, vx, vy, vz = s
    r1 = math.sqrt((x + MU)**2 + y*y + z*z); r2 = math.sqrt((x - 1 + MU)**2 + y*y + z*z)
    return 2*(1 - MU)/r1 + 2*MU/r2 + x*x + y*y - (vx*vx + vy*vy + vz*vz)


def collinear(guess):
    f = lambda x: x - (1 - MU)*(x + MU)/abs(x + MU)**3 - MU*(x - 1 + MU)/abs(x - 1 + MU)**3
    return brentq(f, guess[0], guess[1])


L1 = collinear((0.7, 0.95)); L2 = collinear((1.01, 1.3))


def correct_lyapunov(x0, vy0, log=None):
    """Single shooting: change vy0 until the orbit crosses y = 0 again with vx = 0."""
    for _ in range(30):
        s0 = np.array([x0, 0, 0, 0, vy0, 0])
        te, sf, Phi, sol = half_period(s0, stm=True)
        if log is not None:
            log.append((vy0, sf[3], sol))
        if abs(sf[3]) < 1e-11:
            return vy0, 2*te
        acc = eom(te, sf)
        d = Phi[3, 4] - acc[3]/sf[4]*Phi[1, 4]
        vy0 -= sf[3]/d
    raise RuntimeError('Lyapunov correction did not converge')


def correct_halo(x0, z0, vy0, fix='z'):
    """Correct the free pair (x0 or z0, and vy0) until the orbit crosses y = 0 with vx = vz = 0.
    fix='z' keeps z0 fixed and corrects x0; fix='x' keeps x0 fixed and corrects z0."""
    j = 0 if fix == 'z' else 2
    for _ in range(40):
        s0 = np.array([x0, 0, z0, 0, vy0, 0])
        te, sf, Phi, _ = half_period(s0, stm=True, tmin=0.3)
        if max(abs(sf[3]), abs(sf[5])) < 1e-11:
            return x0, z0, vy0, 2*te
        acc = eom(te, sf)
        M = np.array([[Phi[3, j], Phi[3, 4]], [Phi[5, j], Phi[5, 4]]]) \
            - np.outer([acc[3], acc[5]], [Phi[1, j], Phi[1, 4]])/sf[4]
        d, dvy = np.linalg.solve(M, [-sf[3], -sf[5]])
        if fix == 'z':
            x0 += d
        else:
            z0 += d
        vy0 += dvy
    raise RuntimeError('halo correction did not converge')


def halo_family(x0, z0, vy0, step, stop, fix='z'):
    """Natural-parameter continuation in z0 (fix='z') or x0 (fix='x'), extrapolating the other two
    variables from the last two members; halves the step when a correction fails."""
    fam = [correct_halo(x0, z0, vy0, fix)]
    p = 1 if fix == 'z' else 0          # index of the continuation parameter in (x0, z0, vy0, T)
    while abs(step) > 1e-4 and (fam[-1][p] - stop)*step < 0:
        g = list(fam[-1][:3]); g[p] += step
        if len(fam) >= 2:
            f = step/(fam[-1][p] - fam[-2][p])
            for i in range(3):
                if i != p:
                    g[i] = fam[-1][i] + f*(fam[-1][i] - fam[-2][i])
        try:
            m = correct_halo(*g, fix)
            if max(abs(m[i] - g[i]) for i in range(3)) > 0.02:   # jumped to another family
                raise RuntimeError
            fam.append(m)
        except (RuntimeError, np.linalg.LinAlgError, IndexError, ValueError):
            step /= 2
    return fam


def crossings(s0, n, direction=None, tmax=2000, tol=1e-11):
    """States at successive crossings of y = 0. Stops on impact with the Moon or the Earth."""
    ev = lambda t, s: s[1]
    if direction is not None:
        ev.direction = direction
    hit = lambda t, s: min(math.sqrt((s[0] - 1 + MU)**2 + s[1]**2 + s[2]**2) - R_MOON,
                           math.sqrt((s[0] + MU)**2 + s[1]**2 + s[2]**2) - R_EARTH)
    hit.terminal = True
    out = []; t0 = 0; s = np.array(s0, float)
    sol = solve_ivp(eom, (0, tmax), s, method='DOP853', rtol=tol, atol=tol, events=[ev, hit])
    pts = sol.y_events[0]
    return pts[:n]


# ------------------------------------------------------------------ drawing helpers
def svg(name, w, h, body, label):
    open(os.path.join(OUT, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT}>\n'
        f'<rect width="{w}" height="{h}" rx="12" fill="{PLATE}"/>\n{body}\n</svg>\n')
    print('wrote', name, os.path.getsize(os.path.join(OUT, name))//1024, 'kB')


def text(x, y, t, size=13, color=MUTED, anchor='middle', weight='400', italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}>{t}</text>'


def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def poly(p, col, w=1.5, extra=''):
    return f'<polyline points="{pts(p)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"{extra}/>'
def line(p, q, col, w=1, extra=''):
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{extra}/>'
def dot(p, r, col, extra=''):
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{col}"{extra}/>'
def arrow_head(p, ang, col, s=8):
    a, b = ang + 2.7, ang - 2.7
    return f'<polygon points="{pts([p, (p[0] + s*math.cos(a), p[1] + s*math.sin(a)), (p[0] + s*math.cos(b), p[1] + s*math.sin(b))])}" fill="{col}"/>'


def fit(points, box, pad=0):
    """Uniform scale that fits 2D points (list of (x, y) data pairs) in box = (x, y, w, h), y up."""
    a = np.array(points); (x0, y0), (x1, y1) = a.min(0), a.max(0)
    bx, by, bw, bh = box
    k = min((bw - 2*pad)/(x1 - x0), (bh - 2*pad)/(y1 - y0))
    cx, cy = bx + bw/2, by + bh/2; mx, my = (x0 + x1)/2, (y0 + y1)/2
    return lambda x, y: (cx + k*(x - mx), cy - k*(y - my))


def mix(c1, c2, f):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(u + (v - u)*f):02x}' for u, v in zip(a, b))


def ramp(f):   # blue -> green -> orange along a family
    return mix(S1, S3, f*2) if f < 0.5 else mix(S3, S2, f*2 - 1)


def axes_box(ox, oy, w, h, xr, yr, xt, yt, xl, yl, fmt='{:g}'):
    """Plot frame with ticks; returns the data -> pixel map."""
    PX = lambda x: ox + (x - xr[0])/(xr[1] - xr[0])*w
    PY = lambda y: oy + h - (y - yr[0])/(yr[1] - yr[0])*h
    b = f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" fill="none" stroke="{GRID}"/>'
    for v in xt:
        b += line((PX(v), oy), (PX(v), oy + h), GRID, 0.6, ' stroke-dasharray="2 4"') + text(PX(v), oy + h + 15, fmt.format(v), 10)
    for v in yt:
        b += line((ox, PY(v)), (ox + w, PY(v)), GRID, 0.6, ' stroke-dasharray="2 4"') + text(ox - 6, PY(v) + 3.5, fmt.format(v), 10, MUTED, 'end')
    b += text(ox + w/2, oy + h + 32, xl, 11.5, FG, italic=True)
    b += f'<text x="{ox - 38}" y="{oy + h/2}" fill="{FG}" font-size="11.5" font-style="italic" text-anchor="middle" transform="rotate(-90 {ox - 38} {oy + h/2})">{yl}</text>'
    return PX, PY, b


class View:
    """Orthographic 3D view: azimuth about z, then elevation."""
    def __init__(self, az, el, k, cx, cy, centre=(0, 0, 0)):
        a, e = math.radians(az), math.radians(el)
        self.R = np.array([[math.cos(a), math.sin(a), 0],
                           [-math.sin(a)*math.sin(e), math.cos(a)*math.sin(e), math.cos(e)],
                           [math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)]])
        self.k, self.cx, self.cy, self.c = k, cx, cy, np.array(centre)

    def __call__(self, x, y, z):
        u, v, _ = self.R @ (np.array([x, y, z]) - self.c)
        return (self.cx + self.k*u, self.cy - self.k*v)

    def many(self, X, Y, Z):
        P = self.R @ (np.vstack([X, Y, Z]) - self.c[:, None])
        return list(zip(self.cx + self.k*P[0], self.cy - self.k*P[1]))


def lyapunov_family(Lx, k, dxs):
    fam = []
    for dx in dxs:
        x = Lx - dx
        guess = k*dx if len(fam) < 2 else 2*fam[-1][1] - fam[-2][1]
        v, T = correct_lyapunov(x, guess)
        fam.append((x, v, T))
    return fam


def vy_from_C(x, C):
    q = 2*(1 - MU)/abs(x + MU) + 2*MU/abs(x - 1 + MU) + x*x - C
    return math.sqrt(q) if q > 0 else None


def map_orbit(x):
    out = crossings([x, 0, 0, 0, vy_from_C(x, C_MAP), 0], 150, direction=1, tmax=600, tol=1e-10)
    print(f'  map orbit x = {x:.4f}: {len(out)} crossings', flush=True)
    return out


C_MAP = 3.18
XM = 1 - MU
L1_COL, L2_COL = S1, S2


def moon(P, r=6, label=True, dy=16):
    m = P(XM, 0, 0) if P.__class__ is View else P(XM, 0)
    s = dot(m, r, MOON)
    return s + (text(m[0], m[1] + r + dy - 4, 'Moon', 11, MOON) if label else '')


if __name__ == '__main__':
    # ================================================================ 1. families
    print('L1, L2:', L1, L2)
    h1 = halo_family(0.8234, 0.0224, 0.1343, 0.01, 0.25)
    h2a = halo_family(1.1197, 0.01, 0.1781, 0.01, 0.07)
    te, sf, _, _ = half_period(np.array([h2a[-1][0], 0, h2a[-1][1], 0, h2a[-1][2], 0]), tmin=0.3)
    h2b = halo_family(sf[0], sf[2], sf[4], -0.01, -0.35)
    h2 = h2a + h2b[1:]
    ly1 = lyapunov_family(L1, 8.372, np.arange(0.005, 0.16, 0.005))
    print('families:', len(h1), len(h2), len(ly1))

    W, H = 700, 470
    sel1 = h1[::3]; sel2 = h2[::2]; sel3 = [m for m in ly1 if L1 - m[0] <= 0.061][1::3]
    orbs = [(propagate([x0, 0, z0, 0, vy0, 0], T, 500), L1_COL, i/len(sel1)) for i, (x0, z0, vy0, T) in enumerate(sel1)]
    orbs += [(propagate([x0, 0, z0, 0, vy0, 0], T, 500), L2_COL, i/len(sel2)) for i, (x0, z0, vy0, T) in enumerate(sel2)]
    orbs += [(propagate([x0, 0, 0, 0, vy0, 0], T, 400), S3, None) for x0, vy0, T in sel3]
    V = View(-38, 22, 1, 0, 0, centre=(0.98, 0, 0))
    allp = [q for X, _, _ in orbs for q in V.many(X[0], X[1], X[2])]
    F = fit([(u, -v) for u, v in allp], (20, 46, 660, 340))
    V.k = F(1, 0)[0] - F(0, 0)[0]; V.cx, V.cy = F(0, 0)
    b = text(W/2, 28, 'Families of periodic orbits near the Moon', 14, FG, weight='600')
    # x axis and the Lagrange points
    b += poly(V.many(np.array([0.62, 1.26]), np.zeros(2), np.zeros(2)), GRID, 1)
    b += arrow_head(V(1.26, 0, 0), math.atan2(V(1.26, 0, 0)[1] - V(1.2, 0, 0)[1], V(1.26, 0, 0)[0] - V(1.2, 0, 0)[0]), GRID, 9)
    b += text(*np.add(V(1.26, 0, 0), (8, 14)), 'x', 12, MUTED, italic=True)
    zt = V(0.98, 0, 0.12); b += line(V(0.98, 0, 0), zt, GRID) + text(zt[0], zt[1] - 6, 'z', 12, MUTED, italic=True)
    for X, col, f in orbs:
        c = col if f is None else mix(col, FG, 0.45*(1 - f))
        b += poly(V.many(X[0], X[1], X[2]), c, 0.9, ' stroke-opacity="0.85"')
    b += moon(V)
    for nm, lx in (('L1', L1), ('L2', L2)):
        q = V(lx, 0, 0); b += dot(q, 3, FG) + text(q[0], q[1] + 16, nm, 11, FG, weight='600')
    b += f'<line x1="470" y1="{H - 78}" x2="492" y2="{H - 78}" stroke="{L1_COL}" stroke-width="2"/>' + text(500, H - 74, 'L1 halo family', 11.5, FG, 'start')
    b += f'<line x1="470" y1="{H - 58}" x2="492" y2="{H - 58}" stroke="{L2_COL}" stroke-width="2"/>' + text(500, H - 54, 'L2 halo family', 11.5, FG, 'start')
    b += f'<line x1="470" y1="{H - 38}" x2="492" y2="{H - 38}" stroke="{S3}" stroke-width="2"/>' + text(500, H - 34, 'L1 Lyapunov family (planar)', 11.5, FG, 'start')
    b += text(24, H - 14, 'Earth–Moon rotating frame, the Earth far to the left. Only some members of each family are drawn.', 10.5, MUTED, 'start')
    svg('families.svg', W, H, b, 'Families of periodic orbits near the Moon in the Earth-Moon rotating frame: the L1 halo family in blue and the L2 halo family in orange, three-dimensional loops that grow out of the plane, and the planar L1 Lyapunov family in green')

    # ================================================================ 2. shooting schematics
    W, H = 700, 300
    b = text(W/2, 28, 'Two ways to aim a trajectory', 14, FG, weight='600')
    # single shooting
    b += text(175, 58, 'Single shooting', 12.5, FG, weight='600')
    x0p = (60, 240)
    b += f'<path d="M60,240 C110,130 220,120 290,200" fill="none" stroke="{S2}" stroke-width="2" stroke-dasharray="5 4"/>'
    b += f'<path d="M60,240 C90,100 210,70 300,110" fill="none" stroke="{S3}" stroke-width="2.2"/>'
    b += dot((290, 200), 6, S2) + text(290, 222, 'where the guess ends', 10.5, S2, 'end')
    b += dot((300, 110), 7, 'none', f' stroke="{FG}" stroke-width="2"') + text(296, 92, 'target', 11, FG, 'end')
    b += dot(x0p, 6, SUN) + text(60, 262, 'x(t₀)', 11, SUN)
    b += line(x0p, (78, 196), ACC, 2) + arrow_head((78, 196), math.atan2(-44, 18), ACC, 9) + text(70, 186, 'Δv', 11.5, ACC, 'end', '600')
    b += text(160, 148, 'initial guess', 10.5, S2) + text(150, 96, 'converged', 10.5, S3, 'end')
    # multiple shooting
    ox = 370
    b += text(ox + 160, 58, 'Multiple shooting', 12.5, FG, weight='600')
    nodes = [(ox + 10, 230), (ox + 100, 160), (ox + 195, 135), (ox + 290, 170)]
    ends = [(ox + 92, 150), (ox + 190, 150), (ox + 296, 185)]
    for i in range(3):
        a, e = nodes[i], ends[i]
        c1 = (a[0] + 25, a[1] - 55); c2 = (e[0] - 30, e[1] - 35)
        b += f'<path d="M{a[0]},{a[1]} C{c1[0]},{c1[1]} {c2[0]},{c2[1]} {e[0]},{e[1]}" fill="none" stroke="{S1}" stroke-width="2"/>'
        b += dot(e, 3.5, ACC)
        b += line(e, nodes[i + 1], RED, 1.4, ' stroke-dasharray="2 2"')
        b += text((a[0] + e[0])/2, min(a[1], e[1]) - 40, f'T{"₁₂₃"[i]}', 10.5, MUTED)
    for i, n in enumerate(nodes):
        b += dot(n, 5.5, S2) + text(n[0] - 4, n[1] + 22, f'x{"₁₂₃₄"[i]}', 11, S2, 'end')
    b += text(ox + 160, 262, 'red gaps: arc i must end where node i+1 starts;', 10.5, RED)
    b += text(ox + 160, 277, 'all arcs are corrected together until every gap closes', 10.5, RED)
    b += line((350, 50), (350, H - 20), GRID)
    svg('shooting.svg', W, H, b, 'Left, single shooting: an initial guess from the starting state misses the target, and a velocity change at the start gives the converged trajectory. Right, multiple shooting: the trajectory is split into arcs that start at nodes, and the gaps between the end of each arc and the next node are closed together')

    # ================================================================ 3. single shooting of an L1 Lyapunov orbit
    x0 = L1 - 0.03
    log = []
    vy_c, T_c = correct_lyapunov(x0, 0.29, log)
    W, H = 700, 430
    cx, cy, K = 200, 222, 1150
    P = lambda x, y: (cx + K*(x - x0), cy - K*y)
    b = text(W/2, 28, 'Single shooting for a Lyapunov orbit around L1', 14, FG, weight='600')
    b += line(P(0.795, 0), P(0.995, 0), GRID)
    Xc = propagate([x0, 0, 0, 0, vy_c, 0], T_c, 800)
    b += poly([P(x, y) for x, y in zip(Xc[0], Xc[1])], S3, 1, ' stroke-dasharray="3 4" stroke-opacity="0.6"')
    cols = [S2, mix(S2, S3, 0.5), S3]
    for i, (v, err, sol) in enumerate(log[:3]):
        tt = np.linspace(0, sol.t_events[0][0], 400); Y = sol.sol(tt)
        b += poly([P(x, y) for x, y in zip(Y[0], Y[1])], cols[i], 2.2 if i != 1 else 1.4, '' if i != 1 else ' stroke-opacity="0.8"')
        e = P(Y[0, -1], Y[1, -1]); d = (Y[3, -1], -Y[4, -1])   # velocity direction in pixels
        n = math.hypot(*d)
        b += line(e, (e[0] + 26*d[0]/n, e[1] + 26*d[1]/n), cols[i], 2) + arrow_head((e[0] + 26*d[0]/n, e[1] + 26*d[1]/n), math.atan2(d[1], d[0]), cols[i], 8)
    b += dot(P(x0, 0), 5, SUN) + text(P(x0, 0)[0] - 8, cy + 18, 'start', 11, SUN, 'end')
    b += line(P(x0, 0), (P(x0, 0)[0], cy - 30), SUN, 2) + arrow_head((P(x0, 0)[0], cy - 30), -math.pi/2, SUN, 8)
    l1p = P(L1, 0); b += dot(l1p, 3.5, FG) + text(l1p[0], cy + 18, 'L1', 11, FG, weight='600')
    b += moon(lambda x, y: P(x, y), 8)
    # iteration table
    tx = 480
    b += text(tx, 80, 'iteration', 11, MUTED, 'start') + text(tx + 80, 80, 'ẏ₀', 11, MUTED, 'start') + text(tx + 150, 80, 'ẋ at crossing', 11, MUTED, 'start')
    for i, (v, err, _) in enumerate(log):
        col = cols[min(i, 2)]
        b += text(tx + 20, 100 + 18*i, str(i), 11, col, 'start') + text(tx + 80, 100 + 18*i, f'{v:.5f}', 11, col, 'start')
        b += text(tx + 150, 100 + 18*i, f'{err:+.1e}'.replace('e-0', 'e−').replace('e-', 'e−').replace('e+00', ''), 11, col, 'start')
    b += text(tx, 100 + 18*len(log) + 14, 'arrows: velocity at the next', 10.5, MUTED, 'start') + text(tx, 100 + 18*len(log) + 28, 'crossing of the x axis', 10.5, MUTED, 'start')
    b += text(W/2, H - 30, f'Start at x₀ = {x0:.4f} with a guess ẏ₀ = 0.29: the arc comes back at an angle. Each correction uses the STM;', 10.5, MUTED)
    b += text(W/2, H - 14, f'after {len(log) - 1} it crosses perpendicularly and the mirror image closes the orbit (dashed), period {T_c:.2f} time units.', 10.5, MUTED)
    svg('lyapunov-shooting.svg', W, H, b, 'Single shooting for a Lyapunov orbit around L1: the initial guess, in orange, returns to the x axis at an angle; after the corrections the arc, in green, returns perpendicularly and its mirror image closes the orbit. A table lists the initial velocity and the error at each iteration')
    print('lyapunov', [(v, e) for v, e, _ in log], T_c)

    # ================================================================ 4. continuation: L1 and L2 Lyapunov families
    ly2 = lyapunov_family(L2, 5.425, np.arange(0.005, 0.125, 0.005))
    W, H = 700, 420
    fams = [[m for m in ly1 if L1 - m[0] <= 0.071][::2], [m for m in ly2 if L2 - m[0] <= 0.071][::2]]
    trajs = [[propagate([x, 0, 0, 0, v, 0], T, 500) for x, v, T in fam] for fam in fams]
    P = fit([(a, c) for tr in trajs for X in tr for a, c in zip(X[0], X[1])], (20, 44, 660, 320))
    b = text(W/2, 28, 'Continuation: one small step at a time along a family', 14, FG, weight='600')
    b += line(P(0.7, 0), P(1.26, 0), GRID)
    for fam, tr in zip(fams, trajs):
        for i, ((x, v, T), X) in enumerate(zip(fam, tr)):
            col = ramp(i/(len(fam) - 1))
            b += poly([P(a, c) for a, c in zip(X[0], X[1])], col, 1.1)
        for i, (x, v, T) in enumerate(fam):
            b += dot(P(x, 0), 2.6, ramp(i/(len(fam) - 1)))
    b += moon(lambda x, y: P(x, y), 6, True, 14)
    for nm, lx in (('L1', L1), ('L2', L2)):
        q = P(lx, 0); b += dot(q, 3, FG) + text(q[0], q[1] - 8, nm, 11, FG, weight='600')
    b += text(P(L1, 0)[0], H - 36, 'L1 Lyapunov family', 11.5, FG, weight='600') + text(P(L2, 0)[0], H - 36, 'L2 Lyapunov family', 11.5, FG, weight='600')
    b += text(W/2, H - 14, 'Each dot is the starting state of one orbit; each orbit was the initial guess for the next, a bit further from the point.', 10.5, MUTED)
    svg('continuation.svg', W, H, b, 'Planar Lyapunov families around L1 and L2 obtained by continuation: nested closed orbits, from small blue ones near each point to large orange ones, each starting from a dot on the x axis')

    # ================================================================ 5. Poincare section schematic
    W, H = 600, 340
    b = text(W/2, 28, 'A Poincaré section', 14, FG, weight='600')
    plane = [(250, 70), (350, 40), (350, 250), (250, 290)]
    b += f'<path d="M300,120 C400,108 520,140 520,210 C520,285 380,298 260,292 C120,285 80,215 160,178 C200,160 250,153 300,152" fill="none" stroke="{S2}" stroke-width="2.2"/>'
    b += f'<polygon points="{pts(plane)}" fill="{S1}" fill-opacity="0.18" stroke="{S1}" stroke-width="1.5"/>'
    b += dot((300, 120), 5.5, SUN) + text(292, 114, 'x₀', 13, SUN, 'end', '600', True)
    b += dot((300, 152), 5.5, ACC) + text(292, 172, 'P(x₀)', 13, ACC, 'end', '600', True)
    b += arrow_head((519, 222), math.pi/2 + 0.15, S2, 10)
    b += text(470, 120, 't = 0', 12, FG, italic=True) + text(150, 160, 't = T', 12, FG, italic=True)
    b += text(360, 268, 'section', 11, S1, 'start')
    b += text(W/2, H - 14, 'The map P sends each crossing of the section to the next one.', 11, MUTED)
    svg('poincare-section.svg', W, H, b, 'A Poincaré section: a plane crossed by a trajectory, which leaves it at x0 at time zero and returns to pierce it again at P(x0) after a time T')

    # ================================================================ 6. halo orbit and its section
    hz = min(h1, key=lambda m: abs(m[1] - 0.07))
    x0h, z0h, vyh, Th = hz
    Xh = propagate([x0h, 0, z0h, 0, vyh, 0], Th, 600)
    cr = crossings([x0h, 0, z0h, 0, vyh, 0], 6, tmax=3*Th + 0.1)
    W, H = 720, 400
    V = View(-60, 16, 1, 0, 0, centre=(0.86, 0, 0.0))
    corners = [(0.79, 0, -0.07), (0.93, 0, -0.07), (0.93, 0, 0.11), (0.79, 0, 0.11)]
    allp = V.many(*Xh[:3]) + [V(*c) for c in corners]
    F = fit([(u, -v) for u, v in allp], (20, 50, 400, 300))
    V.k = F(1, 0)[0] - F(0, 0)[0]; V.cx, V.cy = F(0, 0)
    b = text(W/2, 28, 'A periodic orbit pierces the section at the same points every time', 14, FG, weight='600')
    sq = [V(*c) for c in corners]
    back = [(a, c, d) for a, c, d in zip(*Xh[:3]) if c > 0]; front = [(a, c, d) for a, c, d in zip(*Xh[:3]) if c <= 0]
    seg = lambda mask: [V(a, c, d) if m else None for a, c, d, m in zip(Xh[0], Xh[1], Xh[2], mask)]
    def runs(mask):
        out, cur = [], []
        for p, m in zip(V.many(*Xh[:3]), mask):
            if m:
                cur.append(p)
            elif cur:
                out.append(cur); cur = []
        if cur:
            out.append(cur)
        return out
    for r in runs(Xh[1] > 0):
        b += poly(r, S1, 2, ' stroke-opacity="0.55"')
    b += f'<polygon points="{pts(sq)}" fill="{S2}" fill-opacity="0.12" stroke="{S2}" stroke-opacity="0.7"/>'
    b += text(sq[3][0] + 4, sq[3][1] - 6, 'xz plane (y = 0)', 10.5, S2, 'start')
    for r in runs(Xh[1] <= 0):
        b += poly(r, S1, 2.2)
    for c in cr[:2]:
        b += dot(V(c[0], 0, c[2]), 4.5, SUN)
    b += poly(V.many(np.array([0.78, 0.95]), np.zeros(2), np.zeros(2)), GRID, 1)
    l1p = V(L1, 0, 0); b += dot(l1p, 3, FG) + text(l1p[0] + 6, l1p[1] + 14, 'L1', 11, FG, 'start', '600')
    k = len(Xh[0])//5; a, c = V(*Xh[:3, k]), V(*Xh[:3, k + 4])
    b += arrow_head(c, math.atan2(c[1] - a[1], c[0] - a[0]), S1, 9)
    b += text(200, H - 34, f'L1 northern halo, period {Th:.2f} time units', 11, FG)
    # the map
    PX, PY, ab = axes_box(470, 70, 210, 250, (0.80, 0.90), (-0.06, 0.10), [0.80, 0.85, 0.90], [-0.05, 0, 0.05, 0.10], 'x', 'z', '{:.2f}')
    b += ab
    for c in cr:
        b += dot((PX(c[0]), PY(c[2])), 4.5, SUN)
    b += text(575, 62, f'{len(cr)} crossings over {len(cr)//2} revolutions', 11, FG)
    svg('halo-section.svg', W, H, b, 'Left: an L1 northern halo orbit crossing the xz plane twice per revolution. Right: its Poincaré map in x and z, two points that stay the same revolution after revolution')
    print('halo crossings', cr[:, [0, 2]])

    # ================================================================ 7. the Earth-Moon periodic orbit and its fixed points
    xp = [-0.7691829735789064, 0, 0, 0, -0.25320891547065794, 0]; Tp = 10.242032389423851
    Xp = propagate(xp, Tp, 3000)
    crp = crossings(xp, 50, tmax=Tp - 0.01)
    if abs(crp[0][0] - xp[0]) > 1e-6:          # the starting point itself counts as crossing 1
        crp = np.vstack([np.array(xp)[None, :], crp])
    W, H = 700, 590
    P = fit([(x, y) for x, y in zip(Xp[0], Xp[1])], (40, 44, 620, 250))
    b = text(W/2, 28, 'Six crossings, always the same', 14, FG, weight='600')
    cy = P(0, 0)[1]
    b += line(P(-0.95, 0), P(1.15, 0), GRID)
    b += poly([P(x, y) for x, y in zip(Xp[0], Xp[1])], S3, 2)
    b += dot(P(-MU, 0), 9, S1) + text(P(-MU, 0)[0], cy - 14, 'Earth', 11, ACC)
    b += moon(lambda x, y: P(x, y), 4, False) + text(P(XM, 0)[0], cy - 44, 'Moon', 11, MOON)
    b += line(P(XM, 0), (P(XM, 0)[0], cy - 38), MOON, 0.8, ' stroke-opacity="0.6"')
    for i, c in enumerate(crp):
        q = P(c[0], 0); dx = -9 if c[3] > 0.01 else 9 if c[3] < -0.01 else 0
        b += dot(q, 4.5, SUN) + text(q[0] + dx, q[1] + 19, str(i + 1), 12, SUN, 'middle', '700')
    k = 200; a, c = P(*Xp[:2, k]), P(*Xp[:2, k + 5])
    b += arrow_head(c, math.atan2(c[1] - a[1], c[0] - a[0]), S3, 10)
    PX, PY, ab = axes_box(110, 330, 540, 190, (-0.9, 1.1), (-0.3, 0.3), [-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1], [-0.2, 0, 0.2], 'x', 'ẋ')
    b += ab
    for i, c in enumerate(crp):
        q = (PX(c[0]), PY(c[3]))
        b += dot(q, 4.5, SUN) + text(q[0] + 10, q[1] - 6, str(i + 1), 11, SUN, 'start', '700')
    b += text(W/2, H - 16, 'Numbers: the order of the crossings in one revolution. Each later revolution lands on the same six points.', 10.5, MUTED)
    svg('six-crossings.svg', W, H, b, 'Top: the periodic Earth-Moon orbit of the article, with its crossings of the x axis numbered. Bottom: its Poincaré map of x-velocity against x, the same numbered points at every revolution')
    print('periodic crossings', crp[:, [0, 3]])

    # ================================================================ 10. the full map
    xs0 = [x for x in np.linspace(0.80, 1.16, 200) if vy_from_C(x, C_MAP) and abs(x - XM) > 0.012]
    idx = np.linspace(0, len(xs0) - 1, 100).round().astype(int)
    xs0 = [xs0[i] for i in idx]
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'poincare-map-c318.npz')
    if os.path.exists(cache):
        z = np.load(cache); res = [z[f'o{i}'] for i in range(len(z.files))]
    else:
        with Pool() as pool:
            res = pool.map(map_orbit, xs0, chunksize=1)
        np.savez_compressed(cache, **{f'o{i}': r for i, r in enumerate(res)})
    W, H = 720, 470
    PX, PY, ab = axes_box(80, 50, 610, 360, (0.80, 1.15), (-1.2, 1.2), [0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15], [-1, -0.5, 0, 0.5, 1], 'x', 'ẋ')
    b = ab + text(W/2, 32, f'Poincaré map around the Moon, C = {C_MAP:.2f}', 14, FG, weight='600')
    b += '<clipPath id="mapclip"><rect x="80" y="50" width="610" height="360"/></clipPath><g clip-path="url(#mapclip)">'
    pal = [S1, S3, S2]
    for i, cr in enumerate(res):
        d = ''.join(f'M{PX(c[0]):.1f},{PY(c[3]):.1f}h0' for c in cr)
        b += f'<path d="{d}" stroke="{pal[i % 3]}" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.85"/>'
    b += '</g>'
    b += f'<line x1="{PX(XM):.1f}" y1="50" x2="{PX(XM):.1f}" y2="410" stroke="{MOON}" stroke-dasharray="3 3" stroke-opacity="0.6"/>' + text(PX(XM) + 4, 64, 'Moon', 11, MOON, 'start')
    b += text(W/2, H - 12, '100 starting points on the x axis, same Jacobi constant; up to 150 crossings of y = 0 (moving up) each.', 10.5, MUTED)
    svg('poincare-map.svg', W, H, b, 'Poincaré map of x-velocity against x for 100 orbits around the Moon with the same Jacobi constant: nested closed curves, the islands, surrounded by a sea of scattered points')
    print('map points', sum(len(r) for r in res))

    # ================================================================ 8 and 9. quasi-periodic and chaotic orbits with their maps
    vdro, Tdro = correct_lyapunov(XM + 0.08, -0.47)
    sq0 = [XM + 0.08, 0, 0, 0.03, vdro, 0]                    # the DRO with a small push in x-velocity
    # the chaotic example: the full-map orbit on the far side of the Moon whose crossings scatter the most
    cand = [(np.std(r[:, 3]), x) for x, r in zip(xs0, res) if len(r) == 150]
    xc = max(cand)[1]
    sc0 = [xc, 0, 0, 0, vy_from_C(xc, C_MAP), 0]
    for name, s0, n_t, col, title, lab in (
            ('quasi-periodic.svg', sq0, 12*Tdro, S1, 'A quasi-periodic orbit: a closed curve on the map',
             'A quasi-periodic orbit around the Moon, a rosette of loops that never quite repeats, and its Poincaré map: the crossings fill two small closed curves'),
            ('chaotic.svg', sc0, 25, S2, 'A chaotic orbit: a cloud of points on the map',
             'A chaotic orbit wandering around the Moon and towards the Earth, and its Poincaré map: scattered crossings with no pattern')):
        X = propagate(s0, n_t, 5000)
        crq = crossings(s0, 400, tmax=60*Tdro) if name.startswith('quasi') else crossings(s0, 150, direction=1, tmax=600, tol=1e-10)
        W, H = 720, 380
        b = text(W/2, 28, title, 14, FG, weight='600')
        span = max(np.ptp(X[0]), np.ptp(X[1]))
        K = 300/span; cxm, cym = (X[0].max() + X[0].min())/2, (X[1].max() + X[1].min())/2
        P = lambda x, y: (190 + K*(x - cxm), 205 - K*(y - cym))
        b += poly([P(a, c) for a, c in zip(X[0], X[1])], col, 0.9, ' stroke-opacity="0.9"')
        b += moon(lambda x, y: P(x, y), 6, True, 14)
        if X[0].min() < 0:
            e = P(-MU, 0); b += dot(e, 8, S1) + text(e[0], e[1] + 22, 'Earth', 11, ACC)
            q = P(L1, 0); b += dot(q, 3, FG) + text(q[0] - 4, q[1] - 8, 'L1', 11, FG, 'end', '600')
        xr = (crq[:, 0].min(), crq[:, 0].max()); vr = (crq[:, 3].min(), crq[:, 3].max())
        padx = 0.08*(xr[1] - xr[0]); padv = 0.1*(vr[1] - vr[0])
        xr = (xr[0] - padx, xr[1] + padx); vr = (vr[0] - padv, vr[1] + padv)
        def tick(r):
            raw = (r[1] - r[0])/4; m = 10**math.floor(math.log10(raw))
            st = min((u*m for u in (1, 2, 5, 10)), key=lambda v: abs(v - raw))
            return [round(v, 6) for v in np.arange(math.ceil(r[0]/st)*st, r[1], st)]
        PX, PY, ab = axes_box(440, 70, 250, 240, xr, vr, tick(xr), tick(vr), 'x', 'ẋ', '{:g}')
        b += ab
        for c in crq:
            b += dot((PX(c[0]), PY(c[3])), 1.8, SUN)
        b += text(565, 62, f'{len(crq)} crossings of y = 0', 11, FG)
        svg(name, W, H, b, lab)
        print(name, len(crq))

