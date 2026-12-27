"""Комнаты в два цвета с проёмами и проходами: общее для этажей 3, 5, 4, К, −3."""
from pl import *
class Rooms:
    def __init__(s, z, H=3.4, sp=1.1, lo='#23395e', up='#b9b6ae', fl='#3c4552', fm='lino', cm='ceiling', ct='#8e9296', mlo='plastic', mup='plaster', rail_='#c9c4b4', base='#15181c', pc=None): s.z = z; s.__dict__.update(H=H, sp=sp, lo=lo, up=up, fl=fl, fm=fm, cm=cm, ct=ct, mlo=mlo, mup=mup, rail_=rail_, base=base, pc=pc or lo)
    def wall(s, x0, y0, x1, y1, holes=(), h=None, lo=None, up=None, mlo=None, mup=None, sp=None, z0=0):
        """holes — (s0, s1, верх) вдоль стены; внутренняя сторона слева по ходу"""
        z, h, sp = s.z, h or s.H, sp or s.sp; lo, up = lo or s.lo, up or s.up; z.wall(x0, y0, x1, y1, z0, z0 + sp, mlo or s.mlo, [(a, b, z0, z0 + min(t, sp)) for a, b, t in holes], C(lo)); z.wall(x0, y0, x1, y1, z0 + sp, z0 + h, mup or s.mup, [(a, b, z0 + sp, z0 + t) for a, b, t in holes if t > sp], C(up)); L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux; cuts = [0]; [cuts.extend((a, b)) for a, b, t in sorted(holes)]; cuts.append(L)
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > .02:
                cx, cy, A_ = x0 + ux * (a + b) / 2 + nx * .012, y0 + uy * (a + b) / 2 + ny * .012, math.degrees(math.atan2(uy, ux)); s.rail_ and bx(z, TM(cx, cy, z0 + sp, A_), (0, 0, 0), (b - a, .022, .05), s.rail_, 'metal', .003); s.base and bx(z, TM(cx, cy, z0 + .06, A_), (0, 0, 0), (b - a, .03, .12), s.base, 'rubber', .004)
    def room(s, x0, y0, x1, y1, holes={}, h=None, fl=None, fm=None, hole=(), z0=0, ceil=True, floor=True, **k):
        z, h = s.z, h or s.H; g = lambda q, f: [f(*w) for w in holes.get(q, [])]
        if floor: z.floor(x0, y0, x1, y1, z0, fm or s.fm, list(hole), C(fl or s.fl))
        if ceil: z.ceil(x0, y0, x1, y1, z0 + h, s.cm, tint=C(s.ct))
        s.wall(x0, y0, x1, y0, g('S', lambda a, b, t: (a - x0, b - x0, t)), h, z0=z0, **k); s.wall(x1, y0, x1, y1, g('E', lambda a, b, t: (a - y0, b - y0, t)), h, z0=z0, **k); s.wall(x1, y1, x0, y1, g('N', lambda a, b, t: (x1 - b, x1 - a, t)), h, z0=z0, **k); s.wall(x0, y1, x0, y0, g('W', lambda a, b, t: (y1 - b, y1 - a, t)), h, z0=z0, **k)
    def pas(s, x0, y0, x1, y1, h, ax, col=None, fr='#c9c4b4', fl=None, fm=None):
        z = s.z; z.floor(x0, y0, x1, y1, 0, fm or s.fm, tint=C(fl or s.fl)); z.ceil(x0, y0, x1, y1, h, 'plaster', tint=C('#9a9c98')); c = C(col or s.pc)
        if ax == 'Y': z.wall(x1, y0, x1, y1, 0, h, 'plaster', (), c); z.wall(x0, y1, x0, y0, 0, h, 'plaster', (), c); [frame(z, 'Y', q, x0, x1, 0, h, .14, .09, fr) for q in (y0, y1)]
        else: z.wall(x0, y0, x1, y0, 0, h, 'plaster', (), c); z.wall(x1, y1, x0, y1, 0, h, 'plaster', (), c); [frame(z, 'X', q, y0, y1, 0, h, .14, .09, fr) for q in (x0, x1)]
def part(z, x0, y0, x1, y1, z0, z1, col='#d8d4c8', m='plastic', tag=None, c=True):
    """перегородка-коробка"""
    bx(z, Matrix(), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), z1 - z0), col, m, .004); c and (z.colb(min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, tag) if tag else z.colb(min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1))
def neon(z, g, col, pts, r=.012, B=9, A=0, e=0, lx=None):
    """неоновая трубка и её свет"""
    p = z.emit(g, col, A, B); q = P(); tub(q, pts, r, (1, 1, 1), 0, 6, max(2, len(pts) * 3 if len(pts) > 2 else 2)); p.merge(q, Matrix()); p.M = [M_['plastic']] * len(p.F)
    if e: z.light('POINT', lx or pts[len(pts) // 2], e, col, 'B', size=.25)
def emitbox(z, g, col, c, s, B=8, A=0, M=None): p = z.emit(g, col, A, B); q = P(); box(q, c, s, (1, 1, 1), 0, .003); p.merge(q, M or Matrix()); p.M = [M_['plastic']] * len(p.F)
